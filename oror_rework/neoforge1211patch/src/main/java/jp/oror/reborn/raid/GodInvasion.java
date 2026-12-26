package jp.oror.reborn.raid;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.CharacterSpec;
import jp.oror.reborn.EncounterRules;
import jp.oror.reborn.OrorReborn;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ボスが村人王国を襲撃したらどうなるかとか") A god's raid on a town: /oror godraid start &lt;god&gt; (operators)
 * brings the god down 48 blocks from where the command is given, and it goes for the people there. A god by itself never
 * looks for villagers or guards (most only strike back), and the kingdom's guards do not see a god as an enemy until it
 * has hurt them, so without this the two stood side by side. While the raid is on:
 * <ul>
 * <li>once a second the god, if it has nobody to fight, takes the nearest of the people within 64 blocks (else it makes
 * for the town's middle); whoever strikes it is still its first target, as always;</li>
 * <li>the guards, the king's people and the golems within 64 blocks who have no other enemy take up arms against it.</li>
 * </ul>
 * It comes down in the streets, and one that gets stuck among the buildings is upon its foe from the sky (r113).
 * It ends when the god falls, when nobody is left within 96 blocks of the middle, or after ten minutes: the god leaves.
 * Kept with the god (OrorInvasion), so it goes on after a restart. Nothing here is looked at in a world without one.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodInvasion {
    public static final String KEY = "OrorInvasion";
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static final int SIGHT = 64, TOWN = 96, LASTS = 12000;
    private static final Set<SupremeEntity> ACTIVE = new LinkedHashSet<>();
    /** How the last raid ended (for the check): god id and "repelled", "ruined", "left" or "stopped". */
    public static volatile String lastEnd = "";

    private GodInvasion() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("godraid").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").then(Commands.argument("god", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(CharacterSpec.ALL.keySet(), b))
                .executes(c -> command(c.getSource(), StringArgumentType.getString(c, "god")))))
            .then(Commands.literal("stop").executes(c -> stop(c.getSource())))));
    }

    private static int command(CommandSourceStack src, String id) {
        if (!CharacterSpec.ALL.containsKey(id)) {
            src.sendFailure(Component.literal("その神はいません: " + id + "（/ororboss list で一覧）"));
            return 0;
        }
        ServerLevel level = src.getLevel();
        BlockPos at = BlockPos.containing(src.getPosition());
        if (residents(level, at, TOWN).isEmpty()) {
            src.sendFailure(Component.literal("近く（96ブロック以内）に村人も衛兵もいません。村や王国の中で実行してください"));
            return 0;
        }
        SupremeEntity god = begin(level, id, at);
        if (god == null) {
            src.sendFailure(Component.literal("神の降りる場所がありません"));
            return 0;
        }
        return 1;
    }

    private static int stop(CommandSourceStack src) {
        int n = 0;
        for (SupremeEntity g : new ArrayList<>(ACTIVE)) {
            if (g.isAlive()) {
                end(g, "stopped", "§e【神の襲撃】" + g.spec.name + "は去っていった");
                n++;
            }
        }
        int k = n;
        src.sendSuccess(() -> Component.literal("神の襲来を止めました: " + k), true);
        return n;
    }

    /** Where those of the town stood when it began (Calamity brings the slain back there). */
    private static final java.util.Map<UUID, net.minecraft.world.phys.Vec3> HOMES = new java.util.HashMap<>();

    /** The kings as they were before it: their four forms and three returns are spent in such a fight, and given back after it. */
    private static final java.util.Map<UUID, CompoundTag> KINGS = new java.util.HashMap<>();

    static CompoundTag king(LivingEntity x) {
        CompoundTag t = KINGS.get(x.getUUID());
        return t == null ? null : t.copy();
    }

    /** Where everyone within so far of it stands, and how the king is. */
    public static void note(ServerLevel level, BlockPos middle, int radius) {
        for (LivingEntity r : residents(level, middle, radius)) {
            HOMES.putIfAbsent(r.getUUID(), r.position());
            if (r instanceof RoyalMob m && m.role() == jp.oror.reborn.royal.RoyalRole.KING && !KINGS.containsKey(m.getUUID())) {
                CompoundTag t = new CompoundTag();
                m.saveWithoutId(t);
                KINGS.put(m.getUUID(), t);
            }
        }
    }

    static net.minecraft.world.phys.Vec3 home(LivingEntity x) {
        return HOMES.getOrDefault(x.getUUID(), x.position());
    }

    /** Those upon that place now. */
    static List<SupremeEntity> gods(ServerLevel l, BlockPos middle, int r) {
        List<SupremeEntity> x = new ArrayList<>(ACTIVE);
        x.removeIf(g -> g.level() != l || g.blockPosition().distSqr(middle) > (double) r * r);
        return x;
    }

    static boolean raging() {
        return !ACTIVE.isEmpty();
    }

    /** One that has come upon a town is its people's foe before it has hurt them (RoyalSovereign.hostile, by WildFoeMixin). */
    public static boolean foe(LivingEntity e) {
        return e instanceof SupremeEntity g && ACTIVE.contains(g);
    }

    /** Two that have come together do not hurt each other, nor turn on each other (the seven's own word on it is Calamity's). */
    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.HIGHEST)
    public static void harm(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) {
        if (Calamity.now == null && ACTIVE.size() > 1 && e.getEntity() instanceof SupremeEntity a && e.getSource().getEntity() instanceof SupremeEntity b && a != b && ACTIVE.contains(a) && ACTIVE.contains(b)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void aim(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent e) {
        if (ACTIVE.size() > 1 && e.getEntity() instanceof SupremeEntity a && e.getNewAboutToBeSetTarget() instanceof SupremeEntity b && ACTIVE.contains(a) && ACTIVE.contains(b)) {
            e.setCanceled(true);
        }
    }

    /** One a player stands up to stays until it is done with; who did is remembered with the god. */
    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOWEST)
    public static void struck(net.neoforged.neoforge.event.entity.living.LivingDamageEvent.Post e) {
        if (e.getEntity() instanceof SupremeEntity g && ACTIVE.contains(g) && g.getPersistentData().contains(KEY) && e.getSource().getEntity() instanceof ServerPlayer p) {
            CompoundTag t = g.getPersistentData().getCompound(KEY);
            t.putLong("Until", Math.max(t.getLong("Until"), g.level().getGameTime() + 1200));
            CompoundTag f = t.getCompound("Fighters");
            f.putBoolean(p.getUUID().toString(), true);
            t.put("Fighters", f);
        }
    }

    /** What it leaves to those who fought it (the seven's own is Calamity's). */
    private static void spoils(ServerLevel level, SupremeEntity g) {
        if (g.getTags().contains(Calamity.TAG)) {
            return;
        }
        for (String id : g.getPersistentData().getCompound(KEY).getCompound("Fighters").getAllKeys()) {
            if (level.getPlayerByUUID(UUID.fromString(id)) instanceof ServerPlayer p) {
                Calamity.box(p, "神の置き土産 ― " + g.spec.name);
                p.giveExperiencePoints(3000);
            }
        }
    }

    /** The god comes down some 48 blocks from the middle; null if it finds no place at all. */
    public static SupremeEntity begin(ServerLevel level, String id, BlockPos middle) {
        SupremeEntity god = null;
        double turn = level.random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 8 && god == null; i++) {
            double a = turn + i * Math.PI / 4;
            BlockPos p = middle.offset((int) (Math.cos(a) * 48), 0, (int) (Math.sin(a) * 48));
            if (level.hasChunkAt(p)) {
                god = EncounterRules.spawn(level, id, p, 8);
            }
        }
        if (god == null) {
            // a god of the sea on dry land, or a town with no gap for its size: over the roofs
            god = (SupremeEntity) OrorReborn.TYPES.get(id).get().create(level);
            if (god == null) {
                return null;
            }
            BlockPos p = middle.offset((int) (Math.cos(turn) * 48), 0, (int) (Math.sin(turn) * 48));
            god.moveTo(p.getX() + 0.5, level.getHeight(Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()) + 1, p.getZ() + 0.5, 0F, 0F);
            if (!level.addFreshEntity(god)) {
                return null;
            }
        }
        // (r113) in the streets, not on a roof: from there a god the size of a house neither reached anyone nor was reached
        BlockPos street = street(level, god, middle, null, 28, 60);
        if (street != null) {
            god.moveTo(street.getX() + 0.5, street.getY(), street.getZ() + 0.5, god.getYRot(), 0F);
        }
        CompoundTag t = new CompoundTag();
        t.putLong("Middle", middle.asLong());
        t.putLong("Until", level.getGameTime() + LASTS);
        god.getPersistentData().put(KEY, t);
        // in earnest: a guardian god spares villagers and players otherwise
        god.arena = true;
        god.setPersistenceRequired();
        note(level, middle, 160);
        ACTIVE.add(god);
        lastEnd = "";
        tell(level, middle, "§4【神の襲撃】§c" + god.spec.name + "が襲ってきた！");
        LOG.info("GOD-INVASION {} at {} on {}", id, god.blockPosition().toShortString(), middle.toShortString());
        return god;
    }

    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.getEntity() instanceof SupremeEntity g && g.getPersistentData().contains(KEY)) {
            ACTIVE.add(g);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        ACTIVE.clear();
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 5 == 0 && KingStand.now != null) {
            KingStand.tick(new ArrayList<>(ACTIVE), e.getServer().overworld().getGameTime());
        }
        if (ACTIVE.isEmpty() || e.getServer().getTickCount() % 20 != 0) {
            if (ACTIVE.isEmpty() && !HOMES.isEmpty() && !Calamity.wrath()) {
                HOMES.clear();
                KINGS.clear();
            }
            return;
        }
        for (SupremeEntity g : new ArrayList<>(ACTIVE)) {
            if (!(g.level() instanceof ServerLevel level) || !g.getPersistentData().contains(KEY)) {
                ACTIVE.remove(g);
            } else if (g.isRemoved() || !g.isAlive()) {
                ACTIVE.remove(g);
                if (!g.isAlive() && g.getRemovalReason() != net.minecraft.world.entity.Entity.RemovalReason.UNLOADED_TO_CHUNK) {
                    lastEnd = g.spec.id + " repelled";
                    tell(level, middle(g), "§6【神の襲撃】" + g.spec.name + "を討ち取った！");
                    spoils(level, g);
                }
            } else {
                drive(level, g);
            }
        }
    }

    private static BlockPos middle(SupremeEntity g) {
        return BlockPos.of(g.getPersistentData().getCompound(KEY).getLong("Middle"));
    }

    private static void drive(ServerLevel level, SupremeEntity god) {
        CompoundTag t = god.getPersistentData().getCompound(KEY);
        BlockPos middle = middle(god);
        Whim.look(god);
        if (level.getGameTime() > t.getLong("Until")) {
            end(god, "left", "§e【神の襲撃】" + god.spec.name + "は飽きて去っていった");
            return;
        }
        LivingEntity target = god.getTarget();
        if (stuck(level, god, t, target)) {
            target = god.getTarget();
        }
        if (target == null || !god.validEnemy(target)) {
            LivingEntity near = null;
            double best = Double.MAX_VALUE;
            for (LivingEntity r : residents(level, god.blockPosition(), SIGHT)) {
                double d = r.distanceToSqr(god);
                if (d < best && god.validEnemy(r)) {
                    best = d;
                    near = r;
                }
            }
            if (near == null) {                                             // nobody of the town about: whoever else is there
                for (ServerPlayer p : level.players()) {
                    double d = p.distanceToSqr(god);
                    if (d < best && d < TOWN * TOWN && god.validEnemy(p)) {
                        best = d;
                        near = p;
                    }
                }
            }
            if (near != null) {
                t.putInt("Alone", 0);
                god.setTarget(near);
            } else if (residents(level, middle, TOWN).isEmpty()) {
                end(god, "ruined", "§4【神の襲撃】立っている者はもういない……" + god.spec.name + "は去っていった");
                return;
            } else if (alone(t) && upon(level, god, null)) {
                // (r114, the raids' check: those who were left lived a hundred blocks off, and Bahamut walked up and down the empty square for two minutes)
                t.putInt("Alone", 0);
            } else {
                god.getNavigation().moveTo(middle.getX() + 0.5, middle.getY(), middle.getZ() + 0.5, 1.0);
                if (god.spec.airborne()) {
                    net.minecraft.world.phys.Vec3 to = net.minecraft.world.phys.Vec3.atCenterOf(middle).subtract(god.position());
                    if (to.lengthSqr() > 64) {
                        god.setDeltaMovement(to.normalize().scale(0.6));
                    }
                }
            }
        }
        for (LivingEntity r : residents(level, god.blockPosition(), SIGHT)) {
            if (r instanceof Mob m && defender(m) && !m.isNoAi() && (m.getTarget() == null || !m.getTarget().isAlive()) && m.canAttack(god)) {
                m.setTarget(god);
            }
        }
    }

    /**
     * (r113, the raids' check: Bahamut, Brutality and the Fallen Savior stood where they had come down, wedged among the
     * buildings, for two minutes, and nobody came to blows) A god that has not moved a block nor hurt anyone for eight
     * seconds, its foe out of its reach, is upon him: it comes down in the open next to him, or next to someone who is in
     * the open. True if it did.
     */
    private static boolean stuck(ServerLevel level, SupremeEntity god, CompoundTag t, LivingEntity target) {
        double moved = god.position().distanceToSqr(t.getDouble("X"), t.getDouble("Y"), t.getDouble("Z"));
        boolean busy = god.getLastHurtMob() != null && god.tickCount - god.getLastHurtMobTimestamp() < 60;
        if (moved > 4 || busy) {
            t.putDouble("X", god.getX());
            t.putDouble("Y", god.getY());
            t.putDouble("Z", god.getZ());
            t.putInt("Still", 0);
            return false;
        }
        int still = t.getInt("Still") + 1;
        t.putInt("Still", still);
        if (still < 8 || target != null && god.distanceTo(target) < god.getBbWidth() + 3 && god.hasLineOfSight(target)) {
            return false;
        }
        t.putInt("Still", 0);
        return upon(level, god, target);
    }

    /** Six seconds that nobody of the town has been in sight. */
    private static boolean alone(CompoundTag t) {
        int n = t.getInt("Alone") + 1;
        t.putInt("Alone", n);
        return n >= 6;
    }

    /** The god comes down in the open next to its foe, or next to someone of the town who is in the open. */
    private static boolean upon(ServerLevel level, SupremeEntity god, LivingEntity target) {
        LivingEntity prey = target;
        BlockPos to = prey == null ? null : street(level, god, prey.blockPosition(), prey, 0, 18);
        if (to == null) {
            List<LivingEntity> all = residents(level, middle(god), TOWN);
            java.util.Collections.shuffle(all, new java.util.Random(level.random.nextLong()));
            for (LivingEntity r : all.subList(0, Math.min(12, all.size()))) {
                if (god.validEnemy(r) && (to = street(level, god, r.blockPosition(), r, 0, 18)) != null) {
                    prey = r;
                    break;
                }
            }
        }
        if (to == null) {
            return false;
        }
        level.sendParticles(ParticleTypes.REVERSE_PORTAL, god.getX(), god.getY(0.5), god.getZ(), 80, 0.8, 1.2, 0.8, 0.2);
        god.teleportTo(to.getX() + 0.5, to.getY(), to.getZ() + 0.5);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, god.getX(), god.getY() + 0.5, god.getZ(), 1, 0, 0, 0, 0);
        level.playSound(null, to, net.minecraft.sounds.SoundEvents.WARDEN_ROAR, net.minecraft.sounds.SoundSource.HOSTILE, 3F, 0.7F);
        god.setTarget(prey);
        LOG.info("GOD-INVASION {} upon {} at {}", god.spec.id, prey.getName().getString(), to.toShortString());
        return true;
    }

    /** Open ground under the sky with room for the god, no roof: at about the height of the one it is for (or of the middle's people). */
    public static BlockPos street(ServerLevel level, SupremeEntity god, BlockPos about, LivingEntity prey, int from, int to) {
        int height = about.getY();
        if (prey == null) {
            // the height most of the town's people stand at
            int[] ys = residents(level, about, TOWN).stream().mapToInt(r -> r.blockPosition().getY()).sorted().toArray();
            if (ys.length > 0) {
                height = ys[ys.length / 2];
            }
        }
        for (int i = 0; i < 48; i++) {
            double a = level.random.nextDouble() * Math.PI * 2, d = from + (to - from) * Math.sqrt(level.random.nextDouble());
            int x = about.getX() + (int) (Math.cos(a) * d), z = about.getZ() + (int) (Math.sin(a) * d);
            if (!level.hasChunk(x >> 4, z >> 4)) {
                continue;
            }
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            if (Math.abs(y - height) > 3 || !level.getFluidState(new BlockPos(x, y - 1, z)).isEmpty() && !god.spec.aquatic()) {
                continue;
            }
            AABB body = god.getDimensions(god.getPose()).makeBoundingBox(x + 0.5, y + 0.05, z + 0.5);
            if (level.noCollision(god, body)) {
                return new BlockPos(x, y, z);
            }
        }
        return null;
    }

    private static void end(SupremeEntity god, String how, String line) {
        ACTIVE.remove(god);
        lastEnd = god.spec.id + " " + how;
        if (god.level() instanceof ServerLevel level) {
            tell(level, middle(god), line);
            level.sendParticles(ParticleTypes.REVERSE_PORTAL, god.getX(), god.getY(0.5), god.getZ(), 120, 0.8, 1.2, 0.8, 0.2);
        }
        god.discard();
    }

    /** Those who fight for the town: the king's people, the guards, the golems. */
    public static boolean defender(LivingEntity e) {
        return e instanceof RoyalMob || e instanceof IronGolem || RoyalMob.civilian(e) && !(e instanceof net.minecraft.world.entity.npc.Villager);
    }

    /** The town's people: villagers, guards, golems, the king's people. */
    public static List<LivingEntity> residents(ServerLevel level, BlockPos at, int radius) {
        return level.getEntitiesOfClass(LivingEntity.class, new AABB(at).inflate(radius), x -> x.isAlive() && RoyalMob.civilian(x));
    }

    private static void tell(Level level, BlockPos at, String line) {
        for (var p : level.players()) {
            if (p instanceof ServerPlayer && p.blockPosition().distSqr(at) < 256 * 256) {
                p.displayClientMessage(Component.literal(line), false);
            }
        }
    }

    /** The raids going on (for the check). */
    public static boolean active(UUID god) {
        return ACTIVE.stream().anyMatch(g -> g.getUUID().equals(god));
    }
}
