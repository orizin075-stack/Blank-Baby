package jp.oror.reborn.raid;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import jp.oror.reborn.MobEquipmentUse;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.purge.General;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import jp.oror.reborn.vehicle.RoyalPilots;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "七禍戦だけど将軍とか村人とかも参加しての総力戦よ もちろんへりやせんしゃもさんかするよ") The seven upon a kingdom are met by all of it, not by its king alone: its
 * generals, every guard and mage, tanks and helicopters called in from without in wave after wave, and its villagers, who take up crossbows and guns.
 * <ul>
 * <li>What each of them does to a god is a set part of its strength (Raid.royal), small for one and much for all: their blows as blows were nothing to it.</li>
 * <li>What a god's blows take from each in a second has a limit, while it plays and, higher, in earnest: a guard is not gone at the first sweep, a general stands for a minute.</li>
 * <li>When it is over those from without go home, and the villagers lay down what they were given. Who fell is brought back as after every such day (Calamity).</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class AllOut {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    /** Those from without, and their machines; a villager under arms. */
    static final String TAG = "oror_allout", MILITIA = "oror_militia";
    private static final String HAND = "OrorMilitiaHand";
    private static final int WAVES = 6, EVERY = 560;
    /** No god loses more than this to the army in half a second. */
    static float most = 0.012F;
    /** All of the army's parts at once (the check's tuning). */
    static float might = 1F;
    static AllOut now;
    static String last = "";

    private record Part(String kind, float share, int gap) {
    }

    private final ServerLevel level;
    private final Calamity.Place place;
    private final long since;
    private long next;
    private int wave, machinesSent, relief, shots, most_;
    private final List<Entity> machines = new ArrayList<>();
    private final List<Mob> men = new ArrayList<>();
    private final Map<UUID, General> generals = new LinkedHashMap<>();
    private final Map<UUID, Integer> far = new HashMap<>();
    private final Map<UUID, Float> dealt = new HashMap<>();
    private final Map<UUID, LivingEntity> hand = new HashMap<>();
    private final Map<UUID, Long> struck = new HashMap<>();
    private final Map<UUID, double[]> losses = new HashMap<>();
    private final Map<String, Float> sum = new TreeMap<>();

    private AllOut(ServerLevel level, Calamity.Place place) {
        this.level = level;
        this.place = place;
        this.since = level.getGameTime();
        this.next = this.since + 100;
    }

    static void rise(Calamity.Op o) {
        if (now == null) {
            now = new AllOut(o.level, o.place);
            LOG.info("ALLOUT-RISES {\"place\":\"{}\"}", o.place.name());
        }
    }

    // ------------------------------------------------------------------------------------- the clock
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        AllOut a = now;
        if (a == null) {
            return;
        }
        if (Calamity.now == null) {
            a.end();
            return;
        }
        long t = a.level.getGameTime();
        for (General g : a.generals.values()) {
            if (!g.mob.isRemoved()) {
                g.tick(a.level, t);
            }
        }
        if (t % 10 != 3) {
            return;
        }
        try {
            a.step(t);
        } catch (RuntimeException ex) {
            LOG.error("ALLOUT", ex);
            a.end();
        }
    }

    private void step(long t) {
        List<SupremeEntity> gods = new ArrayList<>(Calamity.now.gods);
        gods.removeIf(g -> !g.isAlive() || g.isRemoved());
        this.machines.removeIf(v -> v.isRemoved() || !v.isAlive() || Sbw.wreck(v) || v.getPassengers().isEmpty());
        this.men.removeIf(m -> m.isRemoved() || !m.isAlive());
        if (gods.isEmpty()) {
            return;
        }
        if (t - this.since >= 60 && t - this.since < 70) {
            say("§6§l総力戦", "§e王国の全軍、全村民が、武器を取る");
            this.level.playSound(null, this.place.middle(), SoundEvents.RAID_HORN.value(), SoundSource.NEUTRAL, 16F, 1F);
        }
        if (t >= this.next && this.wave < WAVES) {
            this.next = t + EVERY;
            wave(gods, ++this.wave);
        }
        if (t % 20 == 3) {
            for (SupremeEntity g : gods) {
                if (!Raid.active(g)) {
                    Raid.begin(g, this.level, true);
                }
            }
            soldiers(gods);
        } else {
            militia(gods, t);
        }
        for (SupremeEntity g : gods) {
            Float s = this.dealt.remove(g.getUUID());
            LivingEntity by = this.hand.remove(g.getUUID());
            if (s != null && by != null && by.isAlive()) {
                Raid.royal(g, this.level, by, Math.min(most, s * might));
            }
        }
        if ((t - this.since) % 200 < 10) {
            LOG.info("ALLOUT-STEP {\"t\":{},\"wave\":{},\"tanks\":{},\"helis\":{},\"generals\":{},\"relief\":{},\"militia\":{},\"shots\":{},\"dealt\":\"{}\"}", t - this.since, this.wave, tanks(), helis(),
                this.generals.values().stream().filter(g -> g.mob.isAlive()).count(), this.men.size(), this.most_, this.shots, parts());
        }
    }

    private String parts() {
        StringBuilder b = new StringBuilder();
        this.sum.forEach((k, v) -> b.append(b.isEmpty() ? "" : " ").append(k).append('=').append(String.format(Locale.ROOT, "%.0f%%", v * 100)));
        return b.toString();
    }

    private long tanks() {
        return this.machines.stream().filter(v -> !heli(v)).count();
    }

    private long helis() {
        return this.machines.stream().filter(AllOut::heli).count();
    }

    private static boolean heli(Entity v) {
        return "HELICOPTER".equals(Sbw.engine(v));
    }

    /** (the bar) what stands of the army. */
    static String line() {
        AllOut a = now;
        return a == null || a.wave == 0 ? "" : "　§6援軍 第" + a.wave + "陣　戦車" + a.tanks() + "　ヘリ" + a.helis();
    }

    // ------------------------------------------------------------------------------------- from without
    private void wave(List<SupremeEntity> gods, int w) {
        int tanks = (w >= 3 ? 4 : 3) - (int) tanks(), helis = (w >= 3 ? 3 : 2) - (int) helis(), nt = 0, nh = 0;
        for (int i = 0; i < tanks; i++) {
            nt += machine(i % 3 == 2 ? "bmp_2" : this.level.random.nextBoolean() ? "t_90a" : "m_1a_2", gods) ? 1 : 0;
        }
        for (int i = 0; i < helis; i++) {
            nh += machine(i == 0 ? "mi_28" : "ah_6", gods) ? 1 : 0;
        }
        boolean general = false;
        if (w == 1 && town(RoyalRole.GENERAL) == 0 || w == 4) {
            general = soldier(RoyalRole.GENERAL, gods) != null;
        }
        RoyalRole[] ranks = {RoyalRole.IMPERIAL, RoyalRole.GUARD, RoyalRole.MAGE, RoyalRole.IMPERIAL, RoyalRole.GUARD, RoyalRole.GUARD, RoyalRole.IMPERIAL, RoyalRole.MAGE, RoyalRole.BODYGUARD, RoyalRole.ARCHMAGE};
        for (int i = 0; i < Math.min(ranks.length, 6 + w); i++) {
            soldier(ranks[i], gods);
        }
        String what = "戦車" + nt + "両　ヘリ" + nh + "機" + (general ? "　§6村人将軍 出陣" : "");
        say("§6援軍 第" + w + "陣", "§e" + what);
        this.level.playSound(null, this.place.middle(), SoundEvents.RAID_HORN.value(), SoundSource.NEUTRAL, 14F, 0.9F + 0.04F * w);
        LOG.info("ALLOUT-WAVE {\"wave\":{},\"tanks\":{},\"helis\":{},\"general\":{},\"men\":{}}", w, nt, nh, general, this.men.size());
    }

    private long town(RoyalRole role) {
        return this.level.getEntitiesOfClass(RoyalMob.class, box(), m -> m.isAlive() && m.role() == role && !m.isNoAi()).size();
    }

    private AABB box() {
        int r = this.place.reach() + 70;
        return new AABB(this.place.middle()).inflate(r, 110, r);
    }

    /** Open ground some way from the gods, where something of that size can stand; null if there is none. */
    private BlockPos open(List<SupremeEntity> gods, int near, int far, int half) {
        Entity g = gods.get(this.level.random.nextInt(gods.size()));
        for (int i = 0; i < 60; i++) {
            double a = this.level.random.nextDouble() * Math.PI * 2, r = near + this.level.random.nextDouble() * (far - near + i);
            int x = (int) (g.getX() + Math.cos(a) * r), z = (int) (g.getZ() + Math.sin(a) * r);
            BlockPos p = new BlockPos(x, 0, z);
            if (!this.level.isLoaded(p) || !this.level.isPositionEntityTicking(p)) {
                continue;
            }
            int y = this.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            boolean good = true;
            for (int dx = -half; dx <= half && good; dx += Math.max(1, half)) {
                for (int dz = -half; dz <= half && good; dz += Math.max(1, half)) {
                    int h = this.level.getHeight(Heightmap.Types.MOTION_BLOCKING, x + dx, z + dz);
                    good = Math.abs(h - y) <= 1 && this.level.getFluidState(new BlockPos(x + dx, h - 1, z + dz)).isEmpty();
                }
            }
            if (good && Math.abs(y - this.place.middle().getY()) < 24) {
                return new BlockPos(x, y, z);
            }
        }
        return null;
    }

    private boolean machine(String id, List<SupremeEntity> gods) {
        boolean air = id.equals("mi_28") || id.equals("ah_6");
        BlockPos at = open(gods, air ? 44 : 26, air ? 90 : 56, air ? 4 : 3);
        if (at == null) {
            return false;
        }
        Vec3 c = Vec3.atBottomCenterOf(at), to = gods.get(0).position().subtract(c);
        Entity v = RoyalPilots.deploy(this.level, c, (float) Math.toDegrees(Math.atan2(-to.x, to.z)), id, 2, m -> m.addTag(TAG));
        if (v == null) {
            return false;
        }
        v.addTag(TAG);
        CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
        p.putInt("Rev", 1_000_000);
        if (!air) {
            p.putLong("Home", BlockPos.containing(gods.get(0).position()).asLong());
        }
        v.getPersistentData().put(RoyalPilots.KEY, p);
        this.machines.add(v);
        this.machinesSent++;
        return true;
    }

    private RoyalMob soldier(RoyalRole role, List<SupremeEntity> gods) {
        BlockPos at = open(gods, 14, 34, 1);
        RoyalMob m = at == null ? null : RoyalRegistry.TYPES.get(role).create(this.level);
        if (m == null) {
            return null;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, this.level.random.nextFloat() * 360F, 0F);
        m.setPersistenceRequired();
        m.addTag(TAG);
        this.level.addFreshEntity(m);
        this.men.add(m);
        this.relief++;
        return m;
    }

    // ------------------------------------------------------------------------------------- the town's own
    /** Every soldier has a god to fight; a general cannot be kept from one. */
    private void soldiers(List<SupremeEntity> gods) {
        for (Mob m : this.level.getEntitiesOfClass(Mob.class, box(), x -> x.isAlive() && !x.isNoAi() && !x.isPassenger() && (x instanceof RoyalMob || x instanceof IronGolem || GodInvasion.defender(x)))) {
            if (m instanceof RoyalMob r && r.role() == RoyalRole.KING || m.getPersistentData().contains("OrorMotor")) {
                continue;
            }
            SupremeEntity g = nearest(m, gods);
            double d = Math.sqrt(g.distanceToSqr(m));
            if (!(m.getTarget() instanceof SupremeEntity s) || !gods.contains(s) || s.distanceToSqr(m) > (d + 24) * (d + 24)) {
                if (d < 64 && m.canAttack(g)) {
                    m.setTarget(g);
                } else if (m.getNavigation().isDone()) {
                    m.getNavigation().moveTo(g, 1.2);
                }
            }
            if (m instanceof RoyalMob r && r.role() == RoyalRole.GENERAL) {
                General w = this.generals.get(m.getUUID());
                if (w == null) {
                    w = new General(r);
                    this.generals.put(m.getUUID(), w);
                    crowd(Component.literal("§6村人将軍：§f「全軍、王に続け！　一歩も退くな！」"));
                }
                for (ServerPlayer p : this.level.players()) {
                    if (p.distanceToSqr(m) < 110 * 110) {
                        w.bar.addPlayer(p);
                    } else {
                        w.bar.removePlayer(p);
                    }
                }
                int n = d > 22 ? this.far.merge(m.getUUID(), 1, Integer::sum) : 0;
                if (n == 0) {
                    this.far.remove(m.getUUID());
                } else if (n >= 5) {
                    this.far.remove(m.getUUID());
                    BlockPos at = GodInvasion.street(this.level, g, g.blockPosition(), g, 3, 12);
                    if (at != null) {
                        this.level.sendParticles(ParticleTypes.FLASH, m.getX(), m.getY(0.5), m.getZ(), 1, 0, 0, 0, 0);
                        m.teleportTo(at.getX() + .5, at.getY(), at.getZ() + .5);
                        m.setTarget(g);
                    }
                }
            }
        }
        this.generals.values().removeIf(g -> {
            if (g.mob.isAlive() && !g.mob.isRemoved()) {
                return false;
            }
            g.end();
            crowd(Component.literal("§4村人将軍、討ち死に").withStyle(s -> s.withBold(true)));
            LOG.info("ALLOUT-GENERAL-FALLS {\"t\":{}}", this.level.getGameTime() - this.since);
            return true;
        });
    }

    private static SupremeEntity nearest(Entity m, List<SupremeEntity> gods) {
        SupremeEntity best = gods.get(0);
        for (SupremeEntity g : gods) {
            if (g.distanceToSqr(m) < best.distanceToSqr(m)) {
                best = g;
            }
        }
        return best;
    }

    /** The villagers: who is near a god shoots, who is not comes nearer. Sixty at a time, each every other second. */
    private void militia(List<SupremeEntity> gods, long t) {
        int half = (int) (t / 20 % 2), n = 0, near = 0;
        for (Villager v : this.level.getEntitiesOfClass(Villager.class, box(), x -> x.isAlive() && !x.isBaby() && !x.isNoAi() && !x.isPassenger())) {
            SupremeEntity g = nearest(v, gods);
            double d = Math.sqrt(g.distanceToSqr(v));
            near += d < 48 ? 1 : 0;
            if ((v.getId() & 1) != half || n >= 60) {
                continue;
            }
            n++;
            arm(v);
            if (v.isSleeping()) {
                v.stopSleeping();
            }
            if (d > 24) {
                v.getNavigation().moveTo(g, 0.8);
            }
            if (d < 48 && v.hasLineOfSight(g)) {
                shoot(v, g);
            }
        }
        this.most_ = Math.max(this.most_, near);
    }

    private void arm(Villager v) {
        if (v.getTags().contains(MILITIA)) {
            return;
        }
        v.addTag(MILITIA);
        ItemStack had = v.getMainHandItem();
        if (MobEquipmentUse.supported(had)) {
            return;                                                     // he has his own
        }
        CompoundTag k = new CompoundTag();
        if (!had.isEmpty()) {
            k.put("Item", had.save(this.level.registryAccess()));
        }
        v.getPersistentData().put(HAND, k);
        v.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack((v.getId() >> 1) % 3 == 0 ? Items.BOW : Items.CROSSBOW));
        v.setDropChance(EquipmentSlot.MAINHAND, 0F);
    }

    /** What he was given is laid down; what he had is his again. */
    static void disarm(LivingEntity x) {
        if (!(x instanceof Villager v) || !v.getTags().contains(MILITIA)) {
            return;
        }
        v.removeTag(MILITIA);
        CompoundTag d = v.getPersistentData();
        if (d.contains(HAND)) {
            CompoundTag k = d.getCompound(HAND);
            v.setItemInHand(InteractionHand.MAIN_HAND, k.contains("Item") ? ItemStack.parseOptional(v.level().registryAccess(), k.getCompound("Item")) : ItemStack.EMPTY);
            v.setDropChance(EquipmentSlot.MAINHAND, 0.085F);
            d.remove(HAND);
        }
    }

    private void shoot(Villager v, SupremeEntity g) {
        v.getLookControl().setLookAt(g, 60F, 60F);
        v.swing(InteractionHand.MAIN_HAND, true);
        Arrow a = new Arrow(this.level, v, new ItemStack(Items.ARROW), new ItemStack(Items.CROSSBOW));
        a.pickup = AbstractArrow.Pickup.DISALLOWED;
        a.setBaseDamage(3);
        Vec3 to = g.getEyePosition().subtract(a.position());
        a.shoot(to.x, to.y + to.horizontalDistance() * 0.08, to.z, 2.4F, 3F);
        this.level.addFreshEntity(a);
        this.level.playSound(null, v.blockPosition(), SoundEvents.CROSSBOW_SHOOT, SoundSource.NEUTRAL, 0.7F, 0.9F + this.level.random.nextFloat() * 0.3F);
        this.shots++;
        count(g, v, new Part("villagers", 0.0003F, 0));
    }

    // ------------------------------------------------------------------------------------- what they do to a god
    private static Part part(Entity by, Entity v) {
        if (v != null) {
            String e = Sbw.engine(v);
            return "HELICOPTER".equals(e) || "AIRCRAFT".equals(e) ? new Part("air", 0.003F, 20) : "FIXED".equals(e) || "EMPTY".equals(e) || e.isEmpty() ? new Part("guns", 0.002F, 40) : new Part("tanks", 0.006F, 40);
        }
        if (by instanceof RoyalMob m) {
            return switch (m.role()) {
                case GENERAL -> new Part("generals", 0.008F, 15);
                case BODYGUARD, ARCHMAGE, SAGE -> new Part("soldiers", 0.0015F, 15);
                case IMPERIAL, MAGE -> new Part("soldiers", 0.001F, 15);
                case GUARD -> new Part("soldiers", 0.0006F, 15);
                default -> null;                                        // the king: KingStand
            };
        }
        return by instanceof LivingEntity && GodInvasion.defender((LivingEntity) by) ? new Part("soldiers", 0.0006F, 20) : null;
    }

    /** Raid.enter: a blow of theirs at one of the seven, before anything it can do about it. */
    static void struck(SupremeEntity g, DamageSource s) {
        AllOut a = now;
        Entity by = s.getEntity();
        if (a == null || by == null || !g.getTags().contains(Calamity.TAG)) {
            return;
        }
        Entity v = Sbw.vehicle(by) ? by : by.getVehicle() != null && Sbw.vehicle(by.getVehicle()) ? by.getVehicle() : null;
        LivingEntity who = by instanceof LivingEntity l ? l : by.getFirstPassenger() instanceof LivingEntity c ? c : null;
        Part p = part(by, v);
        if (p == null || who == null || who instanceof ServerPlayer) {
            return;
        }
        long t = a.level.getGameTime();
        UUID key = v == null ? by.getUUID() : v.getUUID();
        if (t - a.struck.getOrDefault(key, -1000L) < p.gap) {
            return;
        }
        a.struck.put(key, t);
        a.count(g, who, p);
    }

    private void count(SupremeEntity g, LivingEntity by, Part p) {
        this.dealt.merge(g.getUUID(), p.share, Float::sum);
        this.hand.merge(g.getUUID(), by, (x, y) -> x.isAlive() && x instanceof RoyalMob r && r.role() == RoyalRole.GENERAL ? x : y);
        this.sum.merge(p.kind, p.share, Float::sum);
    }

    // ------------------------------------------------------------------------------------- what a god does to them
    /** Of his whole health, what a man of the kingdom loses at most in a second: to one that plays, to one in earnest. */
    private static double limit(LivingEntity x, boolean playing) {
        if (x instanceof RoyalMob m) {
            return switch (m.role()) {
                case KING -> 1;
                case GENERAL -> playing ? 0.012 : 0.022;
                case BODYGUARD, SAGE -> playing ? 0.12 : 0.3;
                case IMPERIAL, ARCHMAGE -> playing ? 0.15 : 0.4;
                case MAGE -> playing ? 0.25 : 0.6;
                case GUARD -> playing ? 0.3 : 0.8;
            };
        }
        return x instanceof IronGolem ? playing ? 0.25 : 0.6 : playing ? 0.45 : 1;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void light(LivingDamageEvent.Pre e) {
        AllOut a = now;
        LivingEntity x = e.getEntity();
        if (a == null || x.level() != a.level || !(e.getSource().getEntity() instanceof SupremeEntity g) || !g.getTags().contains(Calamity.TAG) || !(x instanceof Villager) && !GodInvasion.defender(x)
            || x instanceof RoyalMob m && m.role() == RoyalRole.KING) {
            return;
        }
        long t = a.level.getGameTime();
        double[] w = a.losses.computeIfAbsent(x.getUUID(), k -> new double[] {-1000, 0});
        if (t - w[0] >= 20) {
            w[0] = t;
            w[1] = 0;
        }
        double room = Math.max(0, limit(x, Whim.playing(g)) * x.getMaxHealth() - w[1]);
        float take = (float) Math.min(e.getNewDamage(), room);
        w[1] += take;
        e.setNewDamage(take);
    }

    // ------------------------------------------------------------------------------------- how it ends
    private void end() {
        now = null;
        for (General g : this.generals.values()) {
            g.end();
        }
        int left = 0;
        for (Entity x : this.level.getEntitiesOfClass(Entity.class, box().inflate(160, 200, 160), q -> q.getTags().contains(TAG))) {
            left++;
            this.level.sendParticles(ParticleTypes.POOF, x.getX(), x.getY(0.5), x.getZ(), 10, 0.6, 0.6, 0.6, 0.03);
            x.discard();
        }
        this.level.getEntitiesOfClass(Villager.class, box(), v -> v.getTags().contains(MILITIA)).forEach(AllOut::disarm);
        last = String.format(Locale.ROOT, "{\"waves\":%d,\"machines\":%d,\"relief\":%d,\"left\":%d,\"villagers\":%d,\"shots\":%d,\"dealt\":\"%s\"}", this.wave, this.machinesSent, this.relief, left, this.most_, this.shots, parts());
        LOG.info("ALLOUT-END {}", last);
    }

    /** What was left of it when the world was closed is not there when it opens again. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide || !e.loadedFromDisk() || now != null) {
            return;
        }
        if (e.getEntity().getTags().contains(TAG)) {
            e.setCanceled(true);
        } else if (e.getEntity() instanceof Villager v) {
            disarm(v);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
    }

    private void say(String big, String small) {
        for (ServerPlayer p : this.level.players()) {
            if (p.blockPosition().distSqr(this.place.middle()) < 300 * 300) {
                Calamity.title(p, big, small);
            }
        }
    }

    private void crowd(Component line) {
        for (ServerPlayer p : this.level.players()) {
            if (p.blockPosition().distSqr(this.place.middle()) < 300 * 300) {
                p.sendSystemMessage(line);
            }
        }
    }
}
