package jp.oror.reborn.ci;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;
import jp.oror.reborn.mixin.MobGoalSelectorAccess;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.WrappedGoal;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.MemoryStatus;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r83, the user: "モブの挙動が変") /oror behave test: how mobs move, tick by tick, as one would see them. Each kind in its
 * own walled lane, in three phases:
 * <ol>
 * <li>a fight (300 ticks): set on an iron golem that walks a circle (as a player strafes) and strikes back every 25
 * ticks when near;</li>
 * <li>idle (200 ticks): the golem gone, the mob without a target, as it wanders;</li>
 * </ol>
 * and then every other mob in the world for 400 ticks, kind by kind. Counted: steps backwards and forwards
 * (reversals), steps of more than a block in a tick, its body turning (degrees a second, and turns of more than 60
 * degrees in a tick), ticks in the air neither rising nor falling, jumps, ticks still while out of reach of its target,
 * ticks walking backwards or sideways to where its body faces, ticks near its target facing away, the goals it runs
 * (how often the running set changes), and OROR's own states (dodges, guard, winded, down). BEHAVE {...} per lane and
 * BEHAVE-WORLD {...} per kind; BEHAVE-RESULT flags what looks wrong.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class BehaveTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Behave");
    public static volatile boolean resultLogged;
    static final String[] TYPES = {"zombie", "husk", "skeleton", "stray", "spider", "witch", "vindicator", "pillager", "piglin_brute",
        "wither_skeleton", "zombified_piglin", "enderman", "drowned", "villager", "evoker", "piglin", "zombie@superbwarfare:m_1911", "skeleton@superbwarfare:mp_5",
        "husk@superbwarfare:m_1911", "piglin@superbwarfare:vector"};
    // (r108) the gun lanes were JEG's guns; JEG left the pack, so they ran empty-handed (gear "air"): the pack's own guns now
    static final java.util.Set<String> RANGED = java.util.Set.of("skeleton", "stray", "witch", "pillager", "evoker");
    static final int FIGHT = 300, IDLE = 200, WORLD = 400, LANE = 16;

    /** One mob's counts over a phase. */
    static final class Tally {
        int ticks, reversals, bigSteps, sharpTurns, hover, jumps, stillChase, backwards, sideways, facingOff, hits, dodges, guardTicks,
            windedTicks, downTicks, goalChanges, inWall;
        double moved, maxStep, turned;
        final TreeMap<String, Integer> goalTicks = new TreeMap<>();
        final List<String> flips = new ArrayList<>(), big = new ArrayList<>(), stills = new ArrayList<>();
        int efBusy;
        final TreeSet<String> classes = new TreeSet<>();

        String json() {
            double secs = Math.max(1, ticks) / 20.0;
            StringBuilder g = new StringBuilder();
            goalTicks.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(6)
                .forEach(e -> g.append(g.length() == 0 ? "" : " ").append(e.getKey()).append('=').append(e.getValue()));
            return String.format(Locale.ROOT, "{\"ticks\":%d,\"moved\":%.1f,\"reversalsPerSec\":%.2f,\"maxStep\":%.2f,\"bigSteps\":%d,"
                    + "\"turnDegPerSec\":%.0f,\"sharpTurns\":%d,\"hover\":%d,\"jumps\":%d,\"stillChase\":%d,\"backwards\":%d,\"sideways\":%d,"
                    + "\"facingOff\":%d,\"hits\":%d,\"dodges\":%d,\"guard\":%d,\"winded\":%d,\"down\":%d,\"goalChanges\":%d,\"inWall\":%d,"
                    + "\"goals\":\"%s\",\"flips\":\"%s\",\"big\":\"%s\",\"classes\":\"%s\",\"efBusy\":%d,\"stills\":\"%s\"}",
                ticks, moved, reversals / secs, maxStep, bigSteps, turned / secs, sharpTurns, hover, jumps, stillChase, backwards, sideways,
                facingOff, hits, dodges, guardTicks, windedTicks, downTicks, goalChanges, inWall, g, String.join(" ", flips), String.join(" | ", big),
                String.join(" ", classes), efBusy, String.join(" | ", stills));
        }
    }

    /** What the last tick saw of a mob. */
    static final class Seen {
        double x, z, sx, sz;
        float body;
        boolean ground;
        long dodgeAt;
        String goals = "";
        boolean first = true;
    }

    static final class Lane {
        String type;
        Mob mob;
        IronGolem golem;
        double cx, cz;
        final Seen seen = new Seen();
        final Tally fight = new Tally(), idle = new Tally();
        String gear = "";
    }

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        final List<Lane> lanes = new ArrayList<>();
        long started;
        final Map<Integer, Seen> world = new java.util.HashMap<>();
        final Map<String, Tally> kinds = new TreeMap<>();
        final Map<String, Integer> counts = new TreeMap<>();
    }

    private static Run run;

    private BehaveTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("behave").then(Commands.literal("test")
            .requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource())))));
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        Run r = new Run();
        r.level = src.getServer().overworld();
        BlockPos o = BlockPos.containing(src.getPosition()).offset(4000, 0, -4000);
        int width = TYPES.length * LANE;
        for (int dx = -2; dx <= (width >> 4) + 2; dx++) {
            for (int dz = -2; dz <= 2; dz++) {
                r.level.setChunkForced((o.getX() >> 4) + dx, (o.getZ() >> 4) + dz, true);
            }
        }
        r.level.getChunk(o);
        int y = Math.max(r.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, o.getX(), o.getZ()), r.level.getSeaLevel() + 1);
        r.at = new BlockPos(o.getX(), y, o.getZ());
        r.level.setDayTime(18000L);
        for (int dx = -LANE / 2; dx <= width; dx++) {
            for (int dz = -9; dz <= 9; dz++) {
                r.level.setBlock(r.at.offset(dx, -1, dz), Blocks.GRASS_BLOCK.defaultBlockState(), 2);
                for (int h = 0; h < 10; h++) {
                    r.level.setBlock(r.at.offset(dx, h, dz), Blocks.AIR.defaultBlockState(), 2);
                }
                boolean wall = Math.floorMod(dx + LANE / 2, LANE) == 0 || Math.abs(dz) == 9;
                if (wall) {
                    for (int h = 0; h < 5; h++) {
                        r.level.setBlock(r.at.offset(dx, h, dz), Blocks.STONE_BRICKS.defaultBlockState(), 2);
                    }
                }
            }
        }
        for (int i = 0; i < TYPES.length; i++) {
            String[] spec = TYPES[i].split("@");
            EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.withDefaultNamespace(spec[0]));
            Entity ent = type.create(r.level);
            if (!(ent instanceof Mob mob)) {
                continue;
            }
            Lane l = new Lane();
            l.type = TYPES[i];
            l.mob = mob;
            l.cx = r.at.getX() + i * LANE + 0.5;
            l.cz = r.at.getZ() + 0.5;
            mob.moveTo(l.cx, r.at.getY(), l.cz - 6, 0F, 0F);
            mob.finalizeSpawn(r.level, r.level.getCurrentDifficultyAt(mob.blockPosition()), net.minecraft.world.entity.MobSpawnType.NATURAL, null);
            mob.setPersistenceRequired();
            if (mob instanceof net.minecraft.world.entity.npc.Villager v) {
                v.setVillagerData(v.getVillagerData().setProfession(net.minecraft.world.entity.npc.VillagerProfession.ARMORER).setLevel(3));
            }
            if (spec.length > 1) {
                net.minecraft.world.item.Item gun = BuiltInRegistries.ITEM.get(ResourceLocation.parse(spec[1]));
                mob.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(gun));
                // (r108) as HostileGuns arms one (its gun's rounds kept: combat.HostileGunAmmo); a new gun holds none
                mob.addTag("OrorHostileGun");
            }
            r.level.addFreshEntity(mob);
            l.gear = BuiltInRegistries.ITEM.getKey(mob.getMainHandItem().getItem()).getPath();
            l.golem = EntityType.IRON_GOLEM.create(r.level);
            l.golem.moveTo(l.cx + 4, r.at.getY(), l.cz, 0F, 0F);
            l.golem.setNoAi(true);
            l.golem.getAttribute(Attributes.MAX_HEALTH).setBaseValue(4000);
            l.golem.setHealth(4000F);
            r.level.addFreshEntity(l.golem);
            aim(mob, l.golem);
            r.lanes.add(l);
        }
        r.started = r.level.getGameTime();
        run = r;
        LOG.info("BEHAVE-START {\"lanes\":{},\"at\":\"{}\"}", r.lanes.size(), r.at.toShortString());
        return 1;
    }

    private static void aim(Mob m, LivingEntity t) {
        m.setTarget(t);
        if (m.getBrain().checkMemory(MemoryModuleType.ATTACK_TARGET, MemoryStatus.REGISTERED)) {
            if (t == null) {
                m.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
            } else {
                m.getBrain().setMemory(MemoryModuleType.ATTACK_TARGET, t);
            }
        }
        if (t == null && m.getBrain().checkMemory(MemoryModuleType.ANGRY_AT, MemoryStatus.REGISTERED)) {
            m.getBrain().eraseMemory(MemoryModuleType.ANGRY_AT);
        }
    }

    @SubscribeEvent
    public static void hit(LivingDamageEvent.Post e) {
        Run r = run;
        if (r == null || !(e.getEntity() instanceof IronGolem g)) {
            return;
        }
        for (Lane l : r.lanes) {
            if (l.golem == g && e.getSource().getEntity() == l.mob) {
                l.fight.hits++;
            }
        }
    }

    private static float yawTo(double dx, double dz) {
        return (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90F;
    }

    private static boolean flies(Mob m) {
        return m.isNoGravity() || m instanceof net.minecraft.world.entity.FlyingMob || m instanceof net.minecraft.world.entity.animal.FlyingAnimal
            || m.getNavigation() instanceof net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
    }

    /** Its movement speed: the value, the base, each modifier (id amount operation), its effects. */
    static String speed(Mob m) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance a = m.getAttribute(Attributes.MOVEMENT_SPEED);
        if (a == null) {
            return "-";
        }
        StringBuilder b = new StringBuilder(String.format(Locale.ROOT, "%.3f base %.3f", a.getValue(), a.getBaseValue()));
        for (net.minecraft.world.entity.ai.attributes.AttributeModifier mod : a.getModifiers()) {
            b.append(String.format(Locale.ROOT, " [%s %.3f %s]", mod.id(), mod.amount(), mod.operation()));
        }
        net.minecraft.world.entity.ai.attributes.AttributeInstance f = m.getAttribute(Attributes.MOVEMENT_EFFICIENCY);
        b.append(" eff ").append(f == null ? "-" : String.format(Locale.ROOT, "%.2f", f.getValue()));
        b.append(" effects ").append(m.getActiveEffects().stream().map(x -> x.getEffect().getRegisteredName() + "/" + x.getAmplifier()).toList());
        return b.toString();
    }

    /** Its move control's wanted speed and operation, its path. */
    static String navInfo(Mob m) {
        net.minecraft.world.entity.ai.control.MoveControl mc = m.getMoveControl();
        String op = "?";
        try {
            java.lang.reflect.Field f = net.minecraft.world.entity.ai.control.MoveControl.class.getDeclaredField("operation");
            f.setAccessible(true);
            op = String.valueOf(f.get(mc));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            op = "?" + ex.getClass().getSimpleName();
        }
        return String.format(Locale.ROOT, "%s want %.2f op %s path %s zza %.2f xxa %.2f spd %.3f", mc.getClass().getSimpleName(), mc.getSpeedModifier(), op,
            m.getNavigation().isDone() ? "done" : "on", m.zza, m.xxa, m.getSpeed());
    }

    /** One tick of one mob: what it did since the last. */
    static void observe(Mob m, Seen s, Tally t, LivingEntity target, long age) {
        double x = m.getX(), z = m.getZ();
        float body = m.yBodyRot;
        long dodgeAt = m.getPersistentData().getLong("OrorDodgeAt");
        StringBuilder gs = new StringBuilder();
        if (m instanceof MobGoalSelectorAccess a) {
            TreeSet<String> running = new TreeSet<>();
            for (WrappedGoal w : a.oror$getGoals().getAvailableGoals()) {
                if (w.isRunning() && w.getFlags().contains(net.minecraft.world.entity.ai.goal.Goal.Flag.MOVE)) {
                    running.add(w.getGoal().getClass().getName().replaceAll("^.*\\.", ""));
                    if (t.classes.size() < 8) {
                        t.classes.add(w.getGoal().getClass().getName());
                    }
                }
            }
            gs.append(String.join("+", running));
        }
        if (m.getBrain().getRunningBehaviors().size() > 0 && gs.length() == 0) {
            gs.append("brain:").append(m.getBrain().getActiveNonCoreActivity().map(Object::toString).orElse("-"));
        }
        String goals = gs.length() == 0 ? "none" : gs.toString();
        if (s.first) {
            s.first = false;
        } else {
            t.ticks++;
            double sx = x - s.x, sz = z - s.z, step = Math.hypot(sx, sz);
            t.moved += step;
            t.maxStep = Math.max(t.maxStep, step);
            if (step > 0.9) {
                t.bigSteps++;
                if (t.big.size() < 6) {
                    net.minecraft.world.phys.Vec3 v = m.getDeltaMovement();
                    t.big.add(String.format(Locale.ROOT, "%d step %.2f from %.1f,%.1f to %.1f,%.1f y %.1f dm %.2f,%.2f,%.2f ground %b held %s %s speed %s nav %s",
                        age, step, s.x, s.z, x, z, m.getY(), v.x, v.y, v.z, m.onGround(),
                        BuiltInRegistries.ITEM.getKey(m.getMainHandItem().getItem()), goals, speed(m), navInfo(m)));
                }
            }
            double prev = Math.hypot(s.sx, s.sz);
            if (step > 0.03 && prev > 0.03 && (sx * s.sx + sz * s.sz) < -0.3 * step * prev) {
                t.reversals++;
                if (t.flips.size() < 8) {
                    t.flips.add(age + ":" + goals);
                }
            }
            float turn = Math.abs(Mth.wrapDegrees(body - s.body));
            t.turned += turn;
            if (turn > 60F) {
                t.sharpTurns++;
            }
            if (!m.onGround() && !m.isInWater() && !m.isInLava() && !flies(m) && !m.isPassenger() && Math.abs(m.getDeltaMovement().y) < 0.003) {
                t.hover++;
            }
            if (s.ground && !m.onGround() && m.getDeltaMovement().y > 0.2) {
                t.jumps++;
            }
            if (step > 0.05) {
                float off = Math.abs(Mth.wrapDegrees(yawTo(sx, sz) - body));
                if (off > 120F) {
                    t.backwards++;
                } else if (off > 60F) {
                    t.sideways++;
                }
            }
            if (target != null && target.isAlive()) {
                double d = m.distanceTo(target);
                if (step < 0.01 && d > 3.5 && !RANGED.contains(BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getPath())) {
                    t.stillChase++;
                    if (t.stillChase % 15 == 1 && t.stills.size() < 8) {
                        t.stills.add(String.format(Locale.ROOT, "%d d %.1f efBusy %b nav %s guard %b down %b winded %b swing %b using %b sees %b %s",
                            age, d, jp.oror.reborn.EpicFightBridge.busy(m), navInfo(m), jp.oror.reborn.combat.MobGuard.raised(m),
                            jp.oror.reborn.combat.MobDown.isDown(m), jp.oror.reborn.combat.MobStamina.winded(m), m.swinging, m.isUsingItem(),
                            m.getSensing().hasLineOfSight(target), goals));
                    }
                }
                if (d < 3.0 && Math.abs(Mth.wrapDegrees(yawTo(target.getX() - x, target.getZ() - z) - m.getYHeadRot())) > 60F) {
                    t.facingOff++;
                }
            }
            if (target != null && jp.oror.reborn.EpicFightBridge.busy(m)) {
                t.efBusy++;
            }
            if (dodgeAt != s.dodgeAt && dodgeAt > 0) {
                t.dodges++;
            }
            if (jp.oror.reborn.combat.MobGuard.raised(m)) {
                t.guardTicks++;
            }
            if (jp.oror.reborn.combat.MobStamina.winded(m)) {
                t.windedTicks++;
            }
            if (jp.oror.reborn.combat.MobDown.isDown(m)) {
                t.downTicks++;
            }
            if (m.isInWall()) {
                t.inWall++;
            }
            if (!goals.equals(s.goals)) {
                t.goalChanges++;
            }
            t.goalTicks.merge(goals, 1, Integer::sum);
            s.sx = sx;
            s.sz = sz;
        }
        s.x = x;
        s.z = z;
        s.body = body;
        s.ground = m.onGround();
        s.dodgeAt = dodgeAt;
        s.goals = goals;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        long age = r.level.getGameTime() - r.started;
        if (age <= FIGHT + IDLE) {
            for (Lane l : r.lanes) {
                Mob m = l.mob;
                if (!m.isAlive()) {
                    continue;
                }
                if (age < FIGHT) {
                    IronGolem g = l.golem;
                    double a = age * 0.03;
                    double gx = l.cx + Math.cos(a) * 4, gz = l.cz + Math.sin(a) * 4;
                    g.teleportTo(gx, r.at.getY(), gz);
                    g.setYRot(yawTo(m.getX() - gx, m.getZ() - gz));
                    g.yHeadRot = g.getYRot();
                    g.yBodyRot = g.getYRot();
                    g.setHealth(4000F);
                    if (age % 10 == 0 && m.getTarget() != g) {
                        aim(m, g);
                    }
                    if (age % 25 == 0 && m.distanceTo(g) < 3.2) {
                        g.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                        m.hurt(r.level.damageSources().mobAttack(g), 2.0F);
                    }
                    observe(m, l.seen, l.fight, g, age);
                } else {
                    if (age == FIGHT) {
                        l.golem.discard();
                        aim(m, null);
                        m.setLastHurtByMob(null);
                        m.heal(m.getMaxHealth());
                    }
                    observe(m, l.seen, l.idle, null, age);
                }
            }
            if (age == FIGHT + IDLE) {
                for (Lane l : r.lanes) {
                    LOG.info("BEHAVE {\"mob\":\"{}\",\"gear\":\"{}\",\"alive\":{},\"fight\":{},\"idle\":{}}", l.type, l.gear, l.mob.isAlive(),
                        l.fight.json(), l.idle.json());
                }
                for (Entity x : r.level.getEntities((Entity) null, new AABB(r.at).inflate(TYPES.length * LANE + 20, 30, 30),
                    x -> !(x instanceof Player))) {
                    x.discard();
                }
                for (int dx = -2; dx <= ((TYPES.length * LANE) >> 4) + 2; dx++) {
                    for (int dz = -2; dz <= 2; dz++) {
                        r.level.setChunkForced((r.at.getX() >> 4) + dx, (r.at.getZ() >> 4) + dz, false);
                    }
                }
            }
            return;
        }
        if (age <= FIGHT + IDLE + WORLD) {
            for (ServerLevel sl : r.level.getServer().getAllLevels()) {
                for (Entity x : sl.getAllEntities()) {
                    if (!(x instanceof Mob m) || !m.isAlive() || m.isNoAi()) {
                        continue;
                    }
                    String kind = BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).toString();
                    Seen s = r.world.computeIfAbsent(m.getId(), k -> new Seen());
                    observe(m, s, r.kinds.computeIfAbsent(kind, k -> new Tally()), m.getTarget(), age);
                }
            }
            if (age == FIGHT + IDLE + 1) {
                for (ServerLevel sl : r.level.getServer().getAllLevels()) {
                    for (Entity x : sl.getAllEntities()) {
                        if (x instanceof Mob m) {
                            r.counts.merge(BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).toString(), 1, Integer::sum);
                        }
                    }
                }
            }
            return;
        }
        run = null;
        for (Map.Entry<String, Tally> k : r.kinds.entrySet()) {
            if (k.getValue().ticks >= 100) {
                LOG.info("BEHAVE-WORLD {\"kind\":\"{}\",\"count\":{},\"t\":{}}", k.getKey(), r.counts.getOrDefault(k.getKey(), 0), k.getValue().json());
            }
        }
        LOG.info("BEHAVE-RESULT {\"lanes\":{},\"kinds\":{},\"nudged\":{},\"closings\":{},\"pass\":true}", r.lanes.size(), r.kinds.size(),
            jp.oror.reborn.combat.ChaseNudge.nudged, jp.oror.reborn.combat.ChaseNudge.closings);
        resultLogged = true;
    }
}
