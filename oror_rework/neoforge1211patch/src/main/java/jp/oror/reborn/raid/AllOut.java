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
 * generals, every guard and mage, the tanks and helicopters it has ("あと戦車やヘリはもともとあるよね") and, where it has none or has lost them, some sent to its relief, and its villagers, who take up guns.
 * <ul>
 * <li>What each of them does to a god is a set part of its strength (Raid.royal), small for one and much for all: their blows as blows were nothing to it.</li>
 * <li>What a god's blows take from each in a second has a limit, while it plays and, higher, in earnest: a guard is not gone at the first sweep, a general stands for a minute.</li>
 * <li>When it is over those from without go home, and the villagers lay down what they were given. Who fell is brought back as after every such day (Calamity), and so is a
 * tank or a helicopter of its own that was lost, with its crew.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class AllOut {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    /** Those from without, and their machines; a villager under arms. */
    public static final String TAG = "oror_allout", MILITIA = "oror_militia", ADVENTURER = "oror_adventurer", CHAMPION = "oror_champion";
    private static final String HAND = "OrorMilitiaHand";
    private static final int WAVES = 6, EVERY = 560;
    /** What a god, and what all of them together, lose to the army at most in half a second: the capital has twelve tanks and four helicopters, a small kingdom none. */
    static float most = 0.008F, all = 0.010F;
    static AllOut now;
    static String last = "";

    private record Part(String kind, float share, int gap) {
    }

    /** A tank or a helicopter of the kingdom's own: where it stood before it went out, and who is in it. */
    private record Post(Entity v, String kind, Vec3 at, float yaw, CompoundTag key, List<UUID> crew) {
    }

    private final List<Post> posts = new ArrayList<>();

    private final ServerLevel level;
    private final Calamity.Place place;
    /** The seven (six waves of relief), or a god or two upon a whim (two waves). */
    private final boolean seven;
    final Stations stations;
    /** The gods that came, and the players who stood up to them. */
    private final java.util.Set<SupremeEntity> came = new java.util.HashSet<>();
    private final java.util.Set<UUID> fighters = new java.util.HashSet<>();
    private final java.util.Set<UUID> told_ = new java.util.HashSet<>();
    private final long since;
    private long next;
    private float told;
    private boolean manned;
    private int came_;
    private int wave, machinesSent, relief, shots, rounds, arrows, guns, most_;
    /** The villagers who are firing, and at whom: a burst of three. */
    private final Map<Villager, Object[]> firing = new HashMap<>();
    private final java.util.Set<Villager> gunners = new java.util.LinkedHashSet<>();
    private final List<Entity> machines = new ArrayList<>();
    private final List<Mob> men = new ArrayList<>();
    private final Map<UUID, General> generals = new LinkedHashMap<>();
    private final Map<UUID, Integer> far = new HashMap<>();
    private final Map<UUID, Float> dealt = new HashMap<>();
    private final Map<UUID, LivingEntity> hand = new HashMap<>();
    private final Map<UUID, Long> struck = new HashMap<>();
    private final Map<UUID, Integer> hitsBy = new HashMap<>();
    private final Map<UUID, double[]> losses = new HashMap<>();
    private final Map<String, Float> sum = new TreeMap<>();

    private AllOut(ServerLevel level, Calamity.Place place) {
        this.level = level;
        this.place = place;
        this.since = level.getGameTime();
        this.next = this.since + 100;
        this.seven = Calamity.now != null;
        this.stations = new Stations(level, this, place);
        for (Entity v : level.getEntities((Entity) null, box().inflate(230, 60, 230), x -> x.getTags().contains(RoyalPilots.CREWED) && !x.getTags().contains(TAG) && x.isAlive() && mobile(x) && !Sbw.wreck(x))) {
            this.posts.add(new Post(v, BuiltInRegistries.ENTITY_TYPE.getKey(v.getType()).getPath(), v.position(), v.getYRot(), v.getPersistentData().getCompound(RoyalPilots.KEY).copy(),
                v.getPassengers().stream().map(Entity::getUUID).toList()));
        }
    }

    private static boolean mobile(Entity v) {
        String e = Sbw.vehicle(v) ? Sbw.engine(v) : "";
        return !e.isEmpty() && !e.equals("FIXED") && !e.equals("EMPTY");
    }

    private static boolean fit(Entity v) {
        return v.isAlive() && !v.isRemoved() && !Sbw.wreck(v) && !v.getPassengers().isEmpty();
    }

    static void rise(ServerLevel l, Calamity.Place place) {
        if (now == null && place != null && Raid.enabled()) {
            now = new AllOut(l, place);
            LOG.info("ALLOUT-RISES {\"place\":\"{}\",\"ownTanks\":{},\"ownAircraft\":{}}", place.name(), now.posts.stream().filter(p -> !flies(p.v)).count(), now.posts.stream().filter(p -> flies(p.v)).count());
        }
    }

    // ------------------------------------------------------------------------------------- the clock
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        AllOut a = now;
        if (a == null) {
            return;
        }
        if (Calamity.now == null && (a.seven || a.gods().isEmpty() && a.level.getGameTime() - a.since > 40)) {
            a.end();
            return;
        }
        long t = a.level.getGameTime();
        for (General g : a.generals.values()) {
            if (!g.mob.isRemoved()) {
                g.tick(a.level, t);
            }
        }
        a.gunners.removeIf(v -> !v.isAlive() || v.isRemoved());
        a.gunners.forEach(MobEquipmentUse::clock);                       // (their magazines change, their bolts work: twice in a hundred and ninety-two guns' bursts a round had been fired)
        try {
            if (t % 3 == 0) {
                a.fire(t);
            }
            if (t % 10 == 3) {
                a.step(t);
            }
        } catch (RuntimeException ex) {
            LOG.error("ALLOUT", ex);
            a.end();
        }
    }

    private List<SupremeEntity> gods() {
        List<SupremeEntity> l = this.seven && Calamity.now != null ? new ArrayList<>(Calamity.now.gods) : GodInvasion.gods(this.level, this.place.middle(), this.place.reach() + 160);
        l.removeIf(g -> !g.isAlive() || g.isRemoved());
        return l;
    }

    private void step(long t) {
        List<SupremeEntity> gods = gods();
        this.came.addAll(gods);
        this.machines.removeIf(v -> v.isRemoved() || !v.isAlive() || Sbw.wreck(v) || v.getPassengers().isEmpty());
        this.men.removeIf(m -> m.isRemoved() || !m.isAlive());
        if (gods.isEmpty()) {
            return;
        }
        if (t - this.since >= 60 && t - this.since < 70) {
            say("§6§l総力戦", "§e王国の全軍、全村民が、武器を取る");
            if (!this.posts.isEmpty()) {
                crowd(Component.literal("§6【出撃】§f王国の戦車" + tanks() + "両、航空隊" + helis() + "機、出る！"));
            }
            this.level.playSound(null, this.place.middle(), SoundEvents.RAID_HORN.value(), SoundSource.NEUTRAL, 16F, 1F);
        }
        if (t >= this.next && this.wave < (this.seven ? WAVES : 2)) {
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
            sortie(gods, t);
            this.stations.step(gods, t - this.since, this.place.name().equals("王都"));
            notice(t);
        } else {
            militia(gods, t);
        }
        float whole = 0;
        for (float s : this.dealt.values()) {
            whole += Math.min(most, s);
        }
        for (SupremeEntity g : gods) {
            Float s = this.dealt.remove(g.getUUID());
            LivingEntity by = this.hand.remove(g.getUUID());
            if (s != null && by != null && by.isAlive()) {
                float part = Math.min(most, s) * Math.min(1F, (this.seven ? all : all * 0.6F) / whole);
                this.told += part;
                Raid.royal(g, this.level, by, part);
            }
        }
        if ((t - this.since) % 200 < 10) {
            LOG.info("ALLOUT-STEP {\"t\":{},\"wave\":{},\"tanks\":{},\"helis\":{},\"generals\":{},\"relief\":{},\"militia\":{},\"guns\":{},\"shots\":{},\"rounds\":{},\"arrows\":{},\"dealt\":\"{}\",\"stations\":\"{}\"}", t - this.since, this.wave, tanks(), helis(),
                this.generals.values().stream().filter(g -> g.mob.isAlive()).count(), this.men.size(), this.most_, this.guns, this.shots, this.rounds, this.arrows, parts(), this.stations.told());
            StringBuilder air = new StringBuilder();
            for (Entity v : vehicles()) {
                if (v.isAlive() && "HELICOPTER".equals(Sbw.engine(v))) {
                    CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
                    air.append(air.isEmpty() ? "" : "; ").append(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(v.getType()).getPath()).append(' ').append(p.getString("Mode")).append(" laid=").append(p.getBoolean("Laid")).append(" pressed=").append(p.getInt("Strafed"))
                        .append(" spent=").append(p.getInt("Spent")).append(" off=").append(p.getInt("StrafeOff0")).append('/').append(p.getInt("StrafeOff1")).append(" hits=").append(this.hitsBy.getOrDefault(v.getUUID(), 0));
                }
            }
            LOG.info("ALLOUT-AIR {\"t\":{},\"each\":\"{}\"}", t - this.since, air);
        }
    }

    private String parts() {
        StringBuilder b = new StringBuilder();
        this.sum.forEach((k, v) -> b.append(b.isEmpty() ? "" : " ").append(k).append('=').append(String.format(Locale.ROOT, "%.0f%%", v * 100)));
        return b.toString();
    }

    private long tanks() {
        return this.machines.stream().filter(v -> !flies(v)).count() + this.posts.stream().filter(p -> fit(p.v) && !flies(p.v)).count();
    }

    private long helis() {
        return this.machines.stream().filter(AllOut::flies).count() + this.posts.stream().filter(p -> fit(p.v) && flies(p.v)).count();
    }

    private static boolean flies(Entity v) {
        return "HELICOPTER".equals(Sbw.engine(v)) || "AIRCRAFT".equals(Sbw.engine(v));
    }

    /** (the bar) what stands of the army. */
    static String line() {
        AllOut a = now;
        return a == null ? "" : "　§6総力戦　戦車" + a.tanks() + "　ヘリ" + a.helis();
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

    boolean capital() {
        return this.place.name().equals("王都");
    }

    /** How far from the gods the villagers who fight come from. */
    private double front = 160;

    /** (VillagerBrainThrottleMixin) One of the kingdom's who is neither in the fight nor near it, nor under a player's eyes. */
    public static boolean away(Villager v) {
        AllOut a = now;
        if (a == null || v.level() != a.level || v.getTags().contains(MILITIA) || v.hurtTime > 0) {
            return false;
        }
        for (SupremeEntity g : Calamity.now != null ? Calamity.now.gods : java.util.Set.copyOf(a.came)) {
            if (g.isAlive() && g.distanceToSqr(v) < a.front * a.front) {
                return false;
            }
        }
        return a.level.getNearestPlayer(v, 48) == null;
    }

    AABB box() {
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

    /** Every machine of the kingdom's that is in it. */
    List<Entity> vehicles() {
        List<Entity> l = new ArrayList<>(this.machines);
        this.posts.stream().filter(p -> fit(p.v)).forEach(p -> l.add(p.v));
        return l;
    }

    /** One who comes out of a house of the town to fight: at its door, or, if that is far from it all, where the gods are. */
    RoyalMob join(RoyalRole role, BlockPos from, List<SupremeEntity> gods) {
        RoyalMob m = RoyalRegistry.TYPES.get(role).create(this.level);
        return m != null && join(m, from, gods) ? m : null;
    }

    boolean join(Mob m, BlockPos from, List<SupremeEntity> gods) {
        BlockPos at = this.level.isPositionEntityTicking(from) && nearest(from, gods).blockPosition().closerThan(from, 90) ? jp.oror.reborn.people.PeopleKeeper.stand(this.level, from) : null;
        at = at == null ? open(gods, 12, 30, 1) : at;
        if (at == null) {
            return false;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, this.level.random.nextFloat() * 360F, 0F);
        m.setPersistenceRequired();
        m.addTag(TAG);
        this.men.add(m);
        this.relief++;
        return this.level.addFreshEntity(m);
    }

    private static SupremeEntity nearest(BlockPos p, List<SupremeEntity> gods) {
        return gods.stream().min(java.util.Comparator.comparingDouble(g -> g.blockPosition().distSqr(p))).orElseThrow();
    }

    /** One of the people strikes a god (Stations). */
    void people(SupremeEntity g, float share) {
        LivingEntity by = this.men.stream().filter(LivingEntity::isAlive).findFirst().map(x -> (LivingEntity) x).orElse(null);
        if (by != null) {
            count(g, by, new Part("people", share, 0));
        }
    }

    /** The guild's one notice for every player there. */
    private void notice(long t) {
        if (!this.stations.has("guild") || t - this.since < 100) {
            return;
        }
        for (ServerPlayer p : this.level.players()) {
            if (!p.isSpectator() && p.blockPosition().distSqr(this.place.middle()) < 220 * 220 && this.told_.add(p.getUUID())) {
                p.sendSystemMessage(Component.literal("§6【緊急依頼】§f神を退けよ　§7神に一撃でも当てて、討ち取られるのを見届ければ達成　報酬：1柱ごとにエメラルド40・功績30"));
            }
        }
    }

    // ------------------------------------------------------------------------------------- the town's own
    /** Its own tanks drive in from their parks and its helicopters rise from their pads: each has the nearest god for its foe, or its place to go to. */
    private void sortie(List<SupremeEntity> gods, long t) {
        if (!this.manned) {
            // half of the capital's stand in their hangars with no one in them: their crews run out
            this.manned = true;
            int n = 0;
            for (Post p : this.posts) {
                for (int i = 0; i < 2 && p.v.isAlive() && !Sbw.wreck(p.v) && p.crew.isEmpty() && this.level.isPositionEntityTicking(p.v.blockPosition()); i++) {
                    RoyalMob m = RoyalRegistry.TYPES.get(i == 0 ? RoyalRole.IMPERIAL : RoyalRole.GUARD).create(this.level);
                    if (m != null) {
                        m.moveTo(p.v.getX(), p.v.getY(), p.v.getZ(), p.v.getYRot(), 0F);
                        m.setPersistenceRequired();
                        m.addTag(TAG);
                        this.level.addFreshEntity(m);
                        n += m.startRiding(p.v, true) ? 1 : 0;
                    }
                }
            }
            LOG.info("ALLOUT-CREWS {\"boarded\":{},\"fit\":{},\"of\":{}}", n, this.posts.stream().filter(p -> fit(p.v)).count(), this.posts.size());
        }
        int moved = 0;
        for (Post p : this.posts) {
            if (!fit(p.v)) {
                continue;
            }
            // a hangar four hundred blocks from the square, with a town's streets between: where nobody is by to see it, it has come already
            if (moved < 2 && t - this.since > 200 && !"AIRCRAFT".equals(Sbw.engine(p.v)) && nearest(p.v, gods).distanceToSqr(p.v) > 110 * 110 && this.level.getNearestPlayer(p.v, 60) == null) {
                BlockPos at = open(gods, flies(p.v) ? 44 : 26, flies(p.v) ? 100 : 64, flies(p.v) ? 4 : 3);
                if (at != null && this.level.getNearestPlayer(at.getX(), at.getY(), at.getZ(), 24, false) == null) {
                    CompoundTag k = p.v.getPersistentData().getCompound(RoyalPilots.KEY);
                    k.putLong("Home", at.asLong());
                    k.putDouble("RunwayY", at.getY());
                    k.putString("Mode", "ground");
                    p.v.getPersistentData().put(RoyalPilots.KEY, k);
                    p.v.setDeltaMovement(Vec3.ZERO);
                    p.v.teleportTo(at.getX() + .5, at.getY(), at.getZ() + .5);
                    moved++;
                    this.came_++;
                }
            }
            SupremeEntity g = nearest(p.v, gods);
            double d = Math.sqrt(g.distanceToSqr(p.v));
            CompoundTag k = p.v.getPersistentData().getCompound(RoyalPilots.KEY);
            if (d < (flies(p.v) ? 215 : 90)) {
                k.putUUID("Target", g.getUUID());
                k.putLong("TargetSeen", t);
                for (Entity r : p.v.getPassengers()) {
                    if (r instanceof Mob m && !(m.getTarget() instanceof SupremeEntity) && m.canAttack(g)) {
                        m.setTarget(g);
                    }
                }
            } else {
                k.putLong("Home", g.blockPosition().asLong());
            }
            p.v.getPersistentData().put(RoyalPilots.KEY, k);
        }
    }

    /** The day is over: each back to its post; one that was lost is written down, and its crew with it (Calamity.mend). */
    private void stand() {
        Calamity.Memory m = Calamity.Memory.of(this.level);
        int lost = 0;
        for (Post p : this.posts) {
            if (fit(p.v) || p.crew.isEmpty() && p.v.isAlive() && !p.v.isRemoved() && !Sbw.wreck(p.v)) {
                CompoundTag k = p.v.getPersistentData().getCompound(RoyalPilots.KEY);
                k.remove("Target");
                if (p.v.position().distanceToSqr(p.at) > 400 && this.level.isPositionEntityTicking(BlockPos.containing(p.at))) {
                    p.v.setDeltaMovement(Vec3.ZERO);
                    p.v.teleportTo(p.at.x, p.at.y, p.at.z);
                    p.v.setYRot(p.yaw);
                }
                for (String s : new String[] {"RunwayY", "Mode", "Heading"}) {
                    if (p.key.contains(s)) {
                        k.put(s, p.key.get(s).copy());
                    }
                }
                if (p.key.contains("Home")) {
                    k.putLong("Home", p.key.getLong("Home"));
                }
                p.v.getPersistentData().put(RoyalPilots.KEY, k);
                continue;
            }
            lost++;
            for (UUID u : p.crew) {
                if (this.level.getEntity(u) instanceof Mob x) {
                    x.discard();                                        // he is in the new one
                }
                m.dead.removeIf(q -> q.hasUUID("UUID") && q.getUUID("UUID").equals(u));
            }
            if (!p.v.isRemoved()) {
                p.v.discard();
            }
            CompoundTag q = new CompoundTag();
            q.putString("Kind", p.kind);
            q.putDouble("X", p.at.x);
            q.putDouble("Y", p.at.y);
            q.putDouble("Z", p.at.z);
            q.putFloat("Yaw", p.yaw);
            q.putInt("Seats", p.crew.size());
            CompoundTag k = p.key.copy();
            for (String s : new String[] {"Target", "TargetSeen", "StruckBy", "EndLogged", "FellLogged"}) {
                k.remove(s);
            }
            q.put("Key", k);
            m.machines.add(q);
        }
        if (lost > 0) {
            m.setDirty();
        }
        LOG.info("ALLOUT-OWN {\"machines\":{},\"lost\":{},\"cameFromAfar\":{}}", this.posts.size(), lost, this.came_);
    }

    /** One of its own machines stands again where it stood; false: its ground is not there now. */
    static boolean restore(ServerLevel l, CompoundTag q) {
        Vec3 at = new Vec3(q.getDouble("X"), q.getDouble("Y"), q.getDouble("Z"));
        if (!l.isPositionEntityTicking(BlockPos.containing(at))) {
            return false;
        }
        Entity v = RoyalPilots.deploy(l, at, q.getFloat("Yaw"), q.getString("Kind"), q.getInt("Seats"), null);
        if (v != null) {
            CompoundTag k = v.getPersistentData().getCompound(RoyalPilots.KEY);
            CompoundTag was = q.getCompound("Key");
            for (String s : new String[] {"Home", "Heading", "RunwayY", "Rev"}) {
                if (was.contains(s)) {
                    k.put(s, was.get(s).copy());
                }
            }
            v.getPersistentData().put(RoyalPilots.KEY, k);
            l.sendParticles(ParticleTypes.HAPPY_VILLAGER, at.x, at.y + 2, at.z, 20, 1.5, 1, 1.5, 0);
        }
        return true;
    }

    /** Every soldier has a god to fight; a general cannot be kept from one. */
    private void soldiers(List<SupremeEntity> gods) {
        for (Mob m : this.level.getEntitiesOfClass(Mob.class, box(), x -> x.isAlive() && !x.isNoAi() && !x.isPassenger() && (x instanceof RoyalMob || x instanceof IronGolem || x.getTags().contains(CHAMPION) || GodInvasion.defender(x)))) {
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
        // those nearest the gods first: the capital's sixty were whoever the list began with, streets away, and none of the two hundred with guns came near enough to fire
        List<Villager> all = this.level.getEntitiesOfClass(Villager.class, box(), x -> x.isAlive() && !x.isBaby() && !x.isNoAi() && !x.isPassenger());
        Map<Villager, Double> way = new java.util.IdentityHashMap<>();
        all.forEach(v -> way.put(v, Math.sqrt(nearest(v, gods).distanceToSqr(v))));
        all.sort(java.util.Comparator.comparingDouble(way::get));
        this.front = Math.max(64, all.size() > 60 ? Math.min(160, way.get(all.get(60))) : 160);
        for (Villager v : all) {
            SupremeEntity g = nearest(v, gods);
            double d = way.get(v);
            near += d < 48 ? 1 : 0;
            if (n >= 60 || d > 160) {
                break;
            }
            if ((v.getId() & 1) != half) {
                continue;
            }
            n++;
            arm(v);
            if (v.isSleeping()) {
                v.stopSleeping();
            }
            boolean clear = d < 48 && v.hasLineOfSight(g);
            if ((d > 24 || !clear) && (v.getNavigation().isDone() || (v.getId() / 2 + t / 20) % 4 == 0)) {
                v.getNavigation().moveTo(g, 0.8);
            }
            if (clear) {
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
        if (gun(had)) {
            this.guns++;
            this.gunners.add(v);
            return;                                                     // his own, in his hand
        }
        CompoundTag k = new CompoundTag();
        if (!had.isEmpty()) {
            k.put("Item", had.save(this.level.registryAccess()));
        }
        // his own out of his pocket (the village's gunsmith makes them: VillageArms), or one from an old kingdom's armoury
        ItemStack arms = ItemStack.EMPTY;
        for (int i = 0; i < v.getInventory().getContainerSize() && arms.isEmpty(); i++) {
            if (gun(v.getInventory().getItem(i))) {
                arms = v.getInventory().removeItemNoUpdate(i);
                k.putBoolean("Own", true);
            }
        }
        if (arms.isEmpty()) {
            // (the user: "銃も自分たちで作るよね") where the villagers have built the kingdom up themselves there are the guns their own smiths have made and no others: who has none yet takes a crossbow
            int tier = 1 + this.level.random.nextInt(4);
            if (jp.oror.reborn.realm.Realms.guns(this.level, this.place.middle(), tier) == null) {
                arms = jp.oror.reborn.RealmBridge.gun(this.level, tier);
            }
        }
        this.guns += arms.isEmpty() ? 0 : 1;
        if (!arms.isEmpty()) {
            this.gunners.add(v);
        }
        v.getPersistentData().put(HAND, k);
        v.setItemInHand(InteractionHand.MAIN_HAND, arms.isEmpty() ? new ItemStack(Items.CROSSBOW) : arms);
        v.setDropChance(EquipmentSlot.MAINHAND, 0F);
    }

    private static boolean gun(ItemStack s) {
        return !s.isEmpty() && MobEquipmentUse.kind(s).equals("gun");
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
            if (k.getBoolean("Own")) {
                v.getInventory().addItem(v.getMainHandItem().copy());
            }
            v.setItemInHand(InteractionHand.MAIN_HAND, k.contains("Item") ? ItemStack.parseOptional(v.level().registryAccess(), k.getCompound("Item")) : ItemStack.EMPTY);
            v.setDropChance(EquipmentSlot.MAINHAND, 0.085F);
            d.remove(HAND);
        }
    }

    private void shoot(Villager v, SupremeEntity g) {
        v.getLookControl().setLookAt(g, 60F, 60F);
        v.swing(InteractionHand.MAIN_HAND, true);
        this.shots++;
        count(g, v, new Part("villagers", 0.0003F, 0));
        if (gun(v.getMainHandItem())) {
            this.firing.put(v, new Object[] {g, 3});
            return;
        }
        this.arrows++;
        Arrow a = new Arrow(this.level, v, new ItemStack(Items.ARROW), new ItemStack(Items.CROSSBOW));
        a.pickup = AbstractArrow.Pickup.DISALLOWED;
        a.setBaseDamage(3);
        Vec3 to = g.getEyePosition().subtract(a.position());
        a.shoot(to.x, to.y + to.horizontalDistance() * 0.08, to.z, 2.4F, 3F);
        this.level.addFreshEntity(a);
        this.level.playSound(null, v.blockPosition(), SoundEvents.CROSSBOW_SHOOT, SoundSource.NEUTRAL, 0.7F, 0.9F + this.level.random.nextFloat() * 0.3F);
    }

    /** The rounds of a burst, real ones: the gun's own sound, flash and bullets (MobEquipmentUse); its magazine is changed as it runs dry. */
    private void fire(long t) {
        this.firing.entrySet().removeIf(f -> {
            Villager v = f.getKey();
            SupremeEntity g = (SupremeEntity) f.getValue()[0];
            int left = (int) f.getValue()[1];
            if (left <= 0 || !v.isAlive() || v.isRemoved() || !g.isAlive() || g.isRemoved()) {
                return true;
            }
            f.getValue()[1] = left - 1;
            if (MobEquipmentUse.use(v, g, this.level, "gun")) {
                this.rounds++;
            }
            return false;
        });
    }

    // ------------------------------------------------------------------------------------- what they do to a god
    private static Part part(Entity by, Entity v) {
        if (v != null) {
            String e = Sbw.engine(v);
            return "HELICOPTER".equals(e) || "AIRCRAFT".equals(e) ? new Part("air", 0.003F, 20) : "FIXED".equals(e) || "EMPTY".equals(e) || e.isEmpty() ? new Part("guns", 0.002F, 40) : new Part("tanks", 0.006F, 40);
        }
        if (by.getTags().contains(CHAMPION)) {
            return new Part("champions", 0.004F, 20);
        }
        if (by.getTags().contains(ADVENTURER)) {
            return new Part("adventurers", 0.002F, 15);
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
        if (a == null || by == null || !GodInvasion.foe(g)) {
            return;
        }
        if (by instanceof ServerPlayer p) {
            a.fighters.add(p.getUUID());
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
        a.hitsBy.merge(key, 1, Integer::sum);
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
                case GENERAL -> playing ? 0.005 : 0.012;
                case BODYGUARD, SAGE -> playing ? 0.008 : 0.025;
                case IMPERIAL, ARCHMAGE -> playing ? 0.01 : 0.03;
                case MAGE -> playing ? 0.013 : 0.035;
                case GUARD -> playing ? 0.015 : 0.04;
            };
        }
        if (x.getTags().contains(CHAMPION)) {
            return playing ? 0.008 : 0.02;
        }
        return x instanceof IronGolem ? playing ? 0.015 : 0.04 : playing ? 0.02 : 0.05;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void light(LivingDamageEvent.Pre e) {
        AllOut a = now;
        LivingEntity x = e.getEntity();
        if (a == null || x.level() != a.level || !(e.getSource().getEntity() instanceof SupremeEntity g) || !GodInvasion.foe(g) || !(x instanceof Villager) && !GodInvasion.defender(x) && !x.getTags().contains(CHAMPION)
            || x instanceof RoyalMob m && m.role() == RoyalRole.KING) {
            return;
        }
        if (x instanceof Villager v && v.isBaby() && a.stations.has("inn")) {
            e.setNewDamage(0F);                                         // the children are under the inn's roof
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

    /** (OwnShellsMixin) A machine's plates hold as long as a man does: of its whole strength, so much a second. (The first helicopters were down before they had fired.) */
    public static float plates(Entity v, DamageSource s, float amount) {
        AllOut a = now;
        if (a == null || plating || !(s.getEntity() instanceof SupremeEntity g) || !GodInvasion.foe(g) || !v.getTags().contains(RoyalPilots.CREWED) || !(Sbw.call(v, "getMaxHealth") instanceof Number whole)) {
            return amount;
        }
        long t = a.level.getGameTime();
        double[] w = a.losses.computeIfAbsent(v.getUUID(), k -> new double[] {-1000, 0});
        if (t - w[0] >= 20) {
            w[0] = t;
            w[1] = 0;
        }
        float take = (float) Math.min(amount, Math.max(0, (Whim.playing(g) ? 0.012 : 0.03) * whole.floatValue() - w[1]));
        w[1] += take;
        return take;
    }

    private static boolean plating;

    public static boolean through(Entity v, DamageSource s, float take) {
        plating = true;
        try {
            return v.hurt(s, take);
        } finally {
            plating = false;
        }
    }

    // ------------------------------------------------------------------------------------- how it ends
    private void end() {
        now = null;
        for (General g : this.generals.values()) {
            g.end();
        }
        int slain = (int) this.came.stream().filter(g -> !g.isAlive() && g.getHealth() <= 0F).count();
        if (slain > 0 && this.stations.has("guild")) {
            for (UUID u : this.fighters) {
                if (this.level.getPlayerByUUID(u) instanceof ServerPlayer p) {
                    jp.oror.reborn.people.Guild.emergency(p, slain);
                }
            }
        }
        int left = 0;
        for (Entity x : this.level.getEntitiesOfClass(Entity.class, box().inflate(160, 200, 160), q -> q.getTags().contains(TAG))) {
            left++;
            this.level.sendParticles(ParticleTypes.POOF, x.getX(), x.getY(0.5), x.getZ(), 10, 0.6, 0.6, 0.6, 0.03);
            x.discard();
        }
        this.level.getEntitiesOfClass(Villager.class, box(), v -> v.getTags().contains(MILITIA)).forEach(AllOut::disarm);
        stand();
        last = String.format(Locale.ROOT, "{\"waves\":%d,\"machines\":%d,\"relief\":%d,\"left\":%d,\"villagers\":%d,\"guns\":%d,\"shots\":%d,\"rounds\":%d,\"arrows\":%d,\"own\":%d,\"told\":%.0f,\"dealt\":\"%s\",\"stations\":\"%s\",\"slain\":%d}", this.wave, this.machinesSent, this.relief, left, this.most_, this.guns, this.shots, this.rounds, this.arrows, this.posts.size(), this.told * 100, parts(), this.stations.told(), slain);
        LOG.info("ALLOUT-END {}", last);
    }

    /** The arena's champions are what they are, illagers and worse: on this day they and the town let each other be, and they have eyes for the gods alone. */
    @SubscribeEvent
    public static void champion(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent e) {
        LivingEntity to = e.getNewAboutToBeSetTarget();
        if (to != null && (e.getEntity().getTags().contains(CHAMPION) && !GodInvasion.foe(to) || to.getTags().contains(CHAMPION) && !(e.getEntity() instanceof SupremeEntity))) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void champion(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) {
        if (e.getSource().getEntity() instanceof LivingEntity by && (e.getEntity().getTags().contains(CHAMPION) && !(by instanceof SupremeEntity) || by.getTags().contains(CHAMPION) && !GodInvasion.foe(e.getEntity()))) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void drops(net.neoforged.neoforge.event.entity.living.LivingDropsEvent e) {
        if (e.getEntity().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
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

    void crowd(Component line) {
        for (ServerPlayer p : this.level.players()) {
            if (p.blockPosition().distSqr(this.place.middle()) < 300 * 300) {
                p.sendSystemMessage(line);
            }
        }
    }
}
