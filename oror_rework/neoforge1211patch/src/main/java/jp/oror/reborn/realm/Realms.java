package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.VillageLedger;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.monster.Pillager;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "村人や邪悪な村人はきちんと銃を作ったり建物建築したり新しい村の場所を探したりして建築する？ 王国の発展まで行ける？
 * 検証して") Until now the villagers made guns, but built 5 x 5 houses only, founded nothing and never became a kingdom; the
 * illagers did none of it. Now a village of the villagers, and a camp of the illagers, grows on its own:
 * <ul>
 * <li>its people bring in material (the more people, the more; stone and wood to spare in the village's chests goes in too)
 * and build, block by block, in the order of Realm.WORKS: homes, fields, a store, the gunsmiths' house, a watch-tower, an
 * inn, barracks, gates, walls, gun bastions, a castle; every stroke of it is done by one of them, there, with his tool (Crew), and one keeps the store in order (Keeper);</li>
 * <li>its homes bring people: children in the villages, recruits in the camps;</li>
 * <li>from the gunsmiths' house on they make guns: the villagers as before (VillageArms), the illagers for their own;</li>
 * <li>as a town it sends four out to look for ground for a new village, 170 to 330 blocks away: they leave, and the new
 * place stands there when its land is next in the world;</li>
 * <li>with its castle built and a daughter village founded it proclaims itself a kingdom.</li>
 * </ul>
 * Nothing is built on fields, paths or anything someone has built, nor in the capital; nothing in land that is not loaded
 * (the material gathers there, up to a limit). All of it stops with the game rule mobGriefing off.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Realms extends SavedData {
    static final Logger LOG = LoggerFactory.getLogger("OROR Realms");
    static final int MOST_FOLK = 8, MOST_DARK = 6, MOST_OWN = 14, MOST_PEOPLE = 32, MOST_DARK_PEOPLE = 26;
    static final String KEY = "OrorRealm";
    /** The CI check's: everything at once. */
    public static boolean hurry;
    /** (the check's) Fast hands and fast years, but as many people as it takes in earnest. */
    static boolean honest;

    final List<Realm> all = new ArrayList<>();
    private long nextCamp;
    private transient Seek seek;

    /** Looks over the map for a new place, one spot a tick. */
    private static final class Seek {
        Realm from;
        boolean dark;
        BlockPos round;
        int i, near, far;
        BlockPos best;
        double least = Double.MAX_VALUE;
    }

    public static Realms get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Realms::new, Realms::load, null), "oror_realms");
    }

    private static Realms load(CompoundTag t, HolderLookup.Provider p) {
        Realms db = new Realms();
        for (Tag r : t.getList("Realms", Tag.TAG_COMPOUND)) {
            db.all.add(Realm.load((CompoundTag) r));
        }
        db.nextCamp = t.getLong("NextCamp");
        return db;
    }

    @Override
    public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
        ListTag l = new ListTag();
        for (Realm r : all) {
            l.add(r.save());
        }
        t.put("Realms", l);
        t.putLong("NextCamp", nextCamp);
        return t;
    }

    /** (r113, Purge) A camp of the illagers' has fallen to the kingdom: it is no more, and settlers of the villagers' come to its ground. */
    public static boolean conquer(ServerLevel level, UUID id) {
        Realms db = get(level);
        for (Realm r : db.all) {
            if (r.dark && r.id.equals(id)) {
                LOG.info("REALM-CONQUERED {\"place\":\"{}\",\"stage\":\"{}\"}", name(level, r), r.title());
                db.remove(r);
                if (db.count(false) < MOST_FOLK) {
                    plant(level, false, r.center, 5).arriveAt = level.getGameTime() + 1200;
                }
                return true;
            }
        }
        return false;
    }

    public List<Realm> all() {
        return all;
    }

    public void remove(Realm r) {
        r.crew = null;
        all.remove(r);
        setDirty();
    }

    /** VillagerBuildMixin: the villagers of a place that grows have their homes built; no 5 x 5 huts there. */
    public static boolean builds(ServerLevel level, BlockPos p) {
        if (level != level.getServer().overworld() || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) {
            return false;
        }
        for (Realm r : get(level).all) {
            if (r.about(p.getX(), p.getZ(), 8)) {
                return true;
            }
        }
        return false;
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        Plan.forget();
        hurry = honest = false;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel level = e.getServer().overworld();
        if (level == null || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING) || !level.tickRateManager().runsNormally()) {
            return;
        }
        Realms db = get(level);
        long now = level.getGameTime();
        boolean surveyed = false;
        for (int i = 0; i < db.all.size(); i++) {
            Realm r = db.all.get(i);
            boolean loaded = level.isLoaded(r.center);
            if (loaded && r.settled) {
                db.build(level, r, now);
                if (!surveyed && r.wards != null && r.wards.best == null) {
                    r.wards.look(level, r, 1_500_000L);                 // (r114, in the tests: six milliseconds of it a second, and the town stood still for seven minutes while its castle's ground was looked for)
                    surveyed = true;
                }
            }
            if ((now + i * 7L) % 20 == 0) {
                db.second(level, r, now, loaded);
            }
        }
        if (db.seek != null) {
            db.look(level, now);
        }
        if (now % 200 == 17) {
            db.adopt(level, now);
        }
        if (now % 1200 == 31) {
            db.camps(level, now);
        }
    }

    // ------------------------------------------------------------------------------------- places that begin to grow
    /** Villages of four and more take up the work; not the capital, nor those the world made as kingdoms. */
    private void adopt(ServerLevel level, long now) {
        // (r114, found in the tests: a kingdom with seven daughters had filled the world's eight places, and four villagers a player had brought together never began) the settlers stop at eight; those who are there already find room beyond that
        if (count(false) >= MOST_OWN) {
            return;
        }
        for (VillageLedger.Village v : RealmBridge.villages(level)) {
            if (!level.isLoaded(v.center) || !level.isPositionEntityTicking(v.center) || of(v.id) != null || near(v.center, 110) != null
                || jp.oror.reborn.village.BuildingGuard.inCapital(v.center, 200) || RealmBridge.madeKingdom(level, v.id)) {
                continue;
            }
            List<Villager> people = level.getEntitiesOfClass(Villager.class, new AABB(v.center).inflate(56, 64, 56), x -> x.isAlive() && !x.getPersistentData().contains("OrorSettlement"));
            int all4 = people.size();
            people.removeIf(x -> below(level, x));
            if (people.size() < 4) {
                if (all4 >= 4) {
                    buried(level, v.center, all4, now);
                }
                continue;
            }
            // (r113, the user: "地下に置いたらどうなるのか") beds in a cellar: the town is laid out on the land over it
            BlockPos middle = v.center;
            int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, middle.getX(), middle.getZ());
            if (top - middle.getY() > DEEP) {
                Villager one = people.get(0);
                middle = one.blockPosition();
            }
            Realm r = new Realm(UUID.randomUUID(), false, middle);
            r.village = v.id;
            r.next = Realm.STAGES[0];
            r.settled = true;
            r.head = people.size();
            r.births = people.size();
            r.born = r.seen = now;
            r.nextFound = now + 48000;
            all.add(r);
            setDirty();
            LOG.info("REALM-ADOPT {\"village\":\"{}\",\"at\":\"{}\",\"people\":{}}", RealmBridge.name(level, v.id), v.center.toShortString(), people.size());
            return;
        }
    }

    /** So far under the open land that nothing can be built there. */
    static final int DEEP = 8;
    static final java.util.Map<Long, Long> TOLD = new java.util.HashMap<>();

    /** (r114, found in the tests: whoever lay in bed under a high roof was underground too, and a village whose people all slept in such houses was given up as a ruin in three minutes) Under the ground is who has the ground over
     *  him: four blocks of earth or rock one upon another, not a roof, however high. */
    static boolean below(ServerLevel level, Mob m) {
        int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, m.getBlockX(), m.getBlockZ());
        if (top - m.getBlockY() <= DEEP) {
            return false;
        }
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int run = 0;
        for (int y = m.getBlockY() + 2; y < top && run < 4; y++) {
            run = Land.earth(level.getBlockState(p.set(m.getBlockX(), y, m.getBlockZ()))) ? run + 1 : 0;
        }
        return run >= 4;
    }

    /** Underground there is no ground to build on, and nobody's cellar is dug up for it: they wait for a way to the open. */
    private static void buried(ServerLevel level, BlockPos at, int people, long now) {
        if (TOLD.getOrDefault(at.asLong(), -1L) > now) {
            return;
        }
        TOLD.put(at.asLong(), now + 24000);
        LOG.info("REALM-BURIED {\"at\":\"{}\",\"people\":{}}", at.toShortString(), people);
        say(level, at, "§7【村】地下の村人" + people + "人は、土地がないので村を広げられません。地上へ出られる道を作ると、上に村を築きはじめます", 64);
    }

    /** From the third day on, now and then, the illagers set up a camp somewhere beyond the players' sight. */
    private void camps(ServerLevel level, long now) {
        if (seek != null || level.getDayTime() < 48000 || now < nextCamp || count(true) >= MOST_DARK || level.players().isEmpty()) {
            return;
        }
        nextCamp = now + 24000 + level.random.nextInt(24000);
        setDirty();
        ServerPlayer p = level.players().get(level.random.nextInt(level.players().size()));
        if (p.isSpectator() || near(p.blockPosition(), 420, true) != null || level.random.nextInt(3) == 0) {
            return;
        }
        seek(null, true, p.blockPosition(), 220, 420);
    }

    /** A party of so many comes to a place and begins (the test's, the command's). */
    static Realm plant(ServerLevel level, boolean dark, BlockPos at, int people) {
        Realms db = get(level);
        long now = level.getGameTime();
        Realm r = new Realm(UUID.randomUUID(), dark, at);
        r.born = r.seen = now;
        r.store = 400;
        r.nextFound = now + 48000;
        for (int i = 0; i < people; i++) {
            Mob m = dark ? illager(level, r, at) : EntityType.VILLAGER.create(level);
            if (m == null) {
                continue;
            }
            m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, 0, 0);
            if (!dark) {
                m.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.SPAWN_EGG, null);
            }
            CompoundTag t = new CompoundTag();
            if (m.save(t)) {
                r.arrivals.add(t);
            }
        }
        db.all.add(r);
        db.setDirty();
        return r;
    }

    /** Material from outside (the master carpenter's). */
    public static void help(ServerLevel level, Realm r, int blocks) {
        r.store += blocks;
        get(level).setDirty();
        tell(level, r, "棟梁の藤吾から、木と人手が届きました（建材" + blocks + "ブロック分）", false);
    }

    void seek(Realm from, boolean dark, BlockPos round, int near, int far) {
        seek = new Seek();
        seek.from = from;
        seek.dark = dark;
        seek.round = round;
        seek.near = near;
        seek.far = far;
    }

    boolean seeking() {
        return seek != null;
    }

    /** (CitadelSites.nearest gives the nearest however far it is.) */
    private static boolean near(CitadelSites.Site s, BlockPos p) {
        return s != null && Math.max(Math.abs(s.center().getX() - p.getX()), Math.abs(s.center().getZ() - p.getZ())) < jp.oror.reborn.citadel.CitadelData.HALF * 16 + 160;
    }

    private void look(ServerLevel level, long now) {
        Seek s = seek;
        if (s.i++ < 18) {
            double a = level.random.nextDouble() * Math.PI * 2, d = s.near + level.random.nextDouble() * (s.far - s.near);
            BlockPos p = s.round.offset((int) (Math.cos(a) * d), 0, (int) (Math.sin(a) * d));
            if (near(p, 270) != null || jp.oror.reborn.village.BuildingGuard.inCapital(p, 200) || near(CitadelSites.nearest(p, 0), p) || village(level, p, 130)
                || !level.getWorldBorder().isWithinBounds(p) || jp.oror.reborn.worldgen.Apart.near(level, p.getX(), p.getZ(), 110)) {
                return;
            }
            double w = Land.promise(level, p.getX(), p.getZ());
            if (w >= 0 && w < s.least) {
                s.least = w;
                s.best = new BlockPos(p.getX(), level.getSeaLevel() + 1, p.getZ());
            }
            return;
        }
        seek = null;
        if (s.from != null && !all.contains(s.from)) {
            return;
        }
        if (s.best == null) {
            LOG.info("REALM-SEEK {\"from\":\"{}\",\"found\":false}", s.from == null ? "-" : name(level, s.from));
            if (s.from != null) {
                s.from.nextFound = now + 12000;
                s.from.farther = Math.min(8, s.from.farther + 1);
                setDirty();
            }
            return;
        }
        if (s.from == null) {
            Realm r = new Realm(UUID.randomUUID(), true, s.best);
            r.born = r.seen = now;
            r.nextFound = now + 48000;
            for (int i = 0; i < 5; i++) {
                Mob m = illager(level, r, s.best);
                CompoundTag t = new CompoundTag();
                if (m != null && m.save(t)) {
                    r.arrivals.add(t);
                }
            }
            all.add(r);
            setDirty();
            LOG.info("REALM-CAMP {\"at\":\"{}\"}", s.best.toShortString());
            say(level, s.round, "§7【噂】" + way(s.round, s.best) + "のほうで、邪悪な村人たちが野営地を築きはじめたらしい", 160);
            return;
        }
        Trek.leave(level, this, s.from, s.best, now);
    }

    private boolean village(ServerLevel level, BlockPos p, int within) {
        for (VillageLedger.Village v : RealmBridge.villages(level)) {
            if (Math.abs(v.center.getX() - p.getX()) < within && Math.abs(v.center.getZ() - p.getZ()) < within) {
                return true;
            }
        }
        return false;
    }

    int count(boolean dark) {
        int n = 0;
        for (Realm r : all) {
            n += r.dark == dark ? 1 : 0;
        }
        return n;
    }

    private Realm of(UUID village) {
        for (Realm r : all) {
            if (village.equals(r.village)) {
                return r;
            }
        }
        return null;
    }

    private Realm near(BlockPos p, int within) {
        Realm f = near(p, within, false);
        return f != null ? f : near(p, within, true);
    }

    private Realm near(BlockPos p, int within, boolean dark) {
        for (Realm r : all) {
            double x = r.center.getX() - p.getX(), z = r.center.getZ() - p.getZ();
            if (r.dark == dark && x * x + z * z < (double) within * within) {
                return r;
            }
        }
        return null;
    }

    /** The place that grows there, if any (the people, the compass). */
    /** What stands in the village that has grown there: a plan's name and its middle (raid/Stations); empty if there is none. */
    public static java.util.Map<String, BlockPos> houses(ServerLevel l, BlockPos p) {
        java.util.Map<String, BlockPos> m = new java.util.HashMap<>();
        Realm r = get(l).at(p);
        if (r != null) {
            r.lots.forEach(x -> m.putIfAbsent(x.plan, x.middle()));
        }
        return m;
    }

    /** MinerGuardMixin: where a miner on his way to that place goes first. */
    public static BlockPos toward(ServerLevel l, net.minecraft.world.entity.npc.Villager v, BlockPos to) {
        return l.dimension() == net.minecraft.world.level.Level.OVERWORLD ? Mine.toward(l, v, to) : to;
    }

    public static void refused(ServerLevel l, net.minecraft.world.entity.npc.Villager v, BlockPos at) {
        Mine.refused(l, v, at);
    }

    /** MinerGuardMixin: the nearest ore he has not given up. */
    public static BlockPos other(ServerLevel l, net.minecraft.world.entity.npc.Villager v) {
        return l.dimension() == net.minecraft.world.level.Level.OVERWORLD ? Mine.other(l, v) : null;
    }

    public static void plug(ServerLevel l, BlockPos p) {
        if (l.dimension() == net.minecraft.world.level.Level.OVERWORLD) {
            Mine.plug(l, p);
        }
    }

    /** MinerGuardMixin: whether that was the wall of a gallery, and he has opened it. */
    public static boolean drift(ServerLevel l, BlockPos p) {
        return l.dimension() == net.minecraft.world.level.Level.OVERWORLD && Mine.drift(l, p);
    }

    public static void why(ServerLevel l, net.minecraft.world.entity.npc.Villager v, BlockPos p, net.minecraft.world.item.ItemStack tool) {
        MinerTest.why(l, v, p, tool);
    }

    public static boolean left(ServerLevel l, net.minecraft.world.entity.npc.Villager v, BlockPos ore) {
        return Mine.left(l, v, ore);
    }

    /** Whether a building of a growing place stands there, or four blocks over it (the miners' guard). */
    public static boolean built(ServerLevel l, BlockPos p) {
        return l.dimension() == net.minecraft.world.level.Level.OVERWORLD && Mine.built(l, p);
    }

    /**
     * (r118, seen: a castle by the sea had shot the kerb of its own moat away) Whether what flies there was let off by one of the very place whose building stands at p: a country's guns leave its own walls whole. The shots of
     * others break them as ever; a siege is a siege.
     */
    public static boolean ownShot(ServerLevel l, BlockPos p, net.minecraft.world.entity.Entity by) {
        if (by instanceof net.minecraft.world.entity.projectile.Projectile shot && shot.getOwner() != null) {
            by = shot.getOwner();
        }
        if (!(by instanceof Mob m) || l.dimension() != net.minecraft.world.level.Level.OVERWORLD) {
            return false;
        }
        Realm r = get(l).at(p);
        if (r == null || !Mine.built(l, p)) {
            return false;
        }
        CompoundTag d = m.getPersistentData();
        return d.hasUUID(KEY) && d.getUUID(KEY).equals(r.id)
            || (r.dark ? m instanceof Raider && !(m.getTarget() instanceof Raider) : !(m instanceof net.minecraft.world.entity.monster.Enemy) && !(m.getTarget() instanceof net.minecraft.world.entity.npc.AbstractVillager));
    }

    /** (r114, seen: a villager cut down a tree that touched a house, and the pack's Tree Harvester, which takes a tree whole, took the house's posts with it) Whether the wood there hangs together with a building's. */
    public static boolean leans(ServerLevel l, BlockPos p) {
        if (l.dimension() != net.minecraft.world.level.Level.OVERWORLD || get(l).at(p) == null) {
            return false;
        }
        java.util.Set<BlockPos> seen = new java.util.HashSet<>(java.util.Set.of(p.immutable()));
        java.util.ArrayDeque<BlockPos> next = new java.util.ArrayDeque<>(seen);
        while (!next.isEmpty() && seen.size() < 240) {
            BlockPos q = next.poll();
            if (Mine.built(l, q)) {
                return true;
            }
            for (BlockPos o : BlockPos.betweenClosed(q.offset(-1, -1, -1), q.offset(1, 1, 1))) {
                if (!seen.contains(o) && l.isLoaded(o) && l.getBlockState(o).is(net.minecraft.tags.BlockTags.LOGS)) {
                    seen.add(o.immutable());
                    next.add(o.immutable());
                }
            }
        }
        return false;
    }

    public Realm at(BlockPos p) {
        for (Realm r : all) {
            if (r.about(p.getX(), p.getZ(), 6)) {
                return r;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the building
    private void build(ServerLevel level, Realm r, long now) {
        if (!hurry && r.crew != null) {
            r.crew.climb();
            r.shop.climb();
            r.works.climb();
            r.pit.climb();
        }
        if (!hurry && now % 5 != 0) {
            return;
        }
        if (r.site != null && (r.work == null || !Works.loaded(level, r, r.work))) {
            r.site = null;
        }
        if (r.work != null && r.site == null && afar(r, r.work)) {
            reach(level, r, r.work);
        }
        if (r.work != null && r.site == null && Works.loaded(level, r, r.work)) {
            Plan p = r.work.bare() ? null : Plan.of(level, r, planName(r.work.plan));
            if (p == null && !r.work.bare()) {
                r.next += Realm.aside(r.work.plan) ? 0 : 1;
                r.work = null;
                setDirty();
                return;
            }
            if (p != null && !Rampart.fits(p, r.work)) {                // begun by the plans of an earlier version: another place for it
                r.work = null;
                setDirty();
                return;
            }
            r.site = new Works(level, r, r.work, p);
        }
        if (r.work != null && now % 40 == 0 && afar(r, r.work) && level.isPositionEntityTicking(r.center)) {
            reach(level, r, r.work);
        }
        if (hurry) {                                                    // the check's fast days: at once
            if (r.site != null) {
                if (r.site.work(level, r, Math.max(160, r.site.size() / 500), false)) {
                    done(level, r, now);
                }
                setDirty();
            }
            return;
        }
        // (r113, "木の伐採や地面の整地とかきちんと自分で") by its people's own hands, or not at all
        if (!level.isPositionEntityTicking(r.center)) {
            r.crew = null;
            r.shop.disband();
            r.works.disband();
            r.pit.disband();
            return;
        }
        if (r.crew == null) {
            r.crew = new Crew();
        }
        if (r.crew.tick(level, r, this, now) && r.site != null) {
            done(level, r, now);
        }
        r.shop.tick(level, r, now);
        long t0 = System.nanoTime();
        r.works.tick(level, r, now);
        r.pit.tick(level, r, now);
        Workshop.spent += System.nanoTime() - t0;
        if (r.site != null) {
            setDirty();
        }
    }

    static String planName(String work) {
        int k = work.indexOf(':');
        String n = k < 0 ? work : work.substring(0, k);
        return n;
    }

    private void done(ServerLevel level, Realm r, long now) {
        Lot lot = r.work;
        if (lot.plan.equals(SkyDock.SHIP)) {
            r.site = null;
            r.work = null;
            r.nextTry = now + (hurry ? 2 : 300);
            SkyDock.launch(level, r, lot, now);
            setDirty();
            return;
        }
        lot.done = true;
        r.lots.add(lot);
        Terrace.prop(level, r, lot);
        Terrace.hollows(level, r, lot);
        int before = r.stage();
        r.site.finish(level, r);
        r.site = null;
        r.work = null;
        r.next += Realm.aside(lot.plan) ? 0 : 1;
        r.tries = 0;
        r.nextTry = now + (hurry ? 2 : 300);
        LOG.info("REALM-BUILT {\"place\":\"{}\",\"dark\":{},\"what\":\"{}\",\"at\":\"{}\",\"stage\":\"{}\",\"people\":{}}", name(level, r), r.dark, lot.plan, lot.middle().toShortString(), r.title(), r.head);
        String said = switch (planName(lot.plan)) {
            case "home_1", "home_2", "home_3" -> r.dark ? "新しいねぐらが建ちました" : "新しい家が建ちました";
            case "field" -> r.dark ? "獣の檻ができました" : "新しい畑ができました";
            case "store" -> "倉庫が建ちました";
            case "forge" -> "銃工房が建ちました。ここから銃を作りはじめます";
            case "tower" -> lot.plan.equals("tower") ? "見張り塔が建ちました" : null;
            case "tavern" -> r.dark ? "酒場が建ちました" : "宿屋が建ちました";
            case "barracks" -> "兵舎が建ちました";
            case "gate" -> "城門が建ちました";
            case "bastion" -> "砲台が据えられました";
            case "battery" -> "町の外に砲兵陣地が築かれました（対空砲・対地砲）";
            case "mine" -> "坑道が掘られました。採掘精錬師が地下で働きはじめます";
            case "skydock" -> "船渠ができました。ここで飛行戦艦を造ります";
            case "factory" -> "工廠が建ちました。注文箱にほしい物の見本を入れると、材料から作ってくれます";
            case "quarry" -> "採掘場ができました。ドリルの枠が、一段ずつ掘り下げていきます";
            case "workshop" -> r.dark ? "機械工房が建ちました。クランクの音がひびきはじめます" : "機械工房が建ちました。水車と手回しの機械で、粉・鉄板・合金を作りはじめます";
            case "keep" -> "城が完成しました";
            default -> lot.plan.equals("run:3") ? "城壁がつながりました" : lot.plan.equals("clear:1") ? "町じゅうの木を切りひらきました" : null;
        };
        if (said != null) {
            tell(level, r, said, false);
        }
        if (lot.plan.equals("forge") && !r.dark) {
            RealmBridge.gunsmiths(level, r.village);
        }
        if (lot.plan.equals("bastion")) {
            gunner(level, r, lot);
        }
        if (lot.plan.equals("battery")) {
            Battery.man(level, r, lot);
        }
        if (lot.plan.equals("store") && !r.dark) {
            RealmBridge.deliver(level, r.village, List.of(new ItemStack(Items.BREAD, 32), new ItemStack(Items.WHEAT_SEEDS, 32), new ItemStack(Items.COAL, 16)));
        }
        if (r.stage() != before) {
            grown(level, r);
        }
        setDirty();
    }

    private void grown(ServerLevel level, Realm r) {
        LOG.info("REALM-STAGE {\"place\":\"{}\",\"dark\":{},\"stage\":\"{}\",\"people\":{},\"guns\":{},\"daughters\":{}}", name(level, r), r.dark, r.title(), r.head, guns(level, r), r.daughters);
        if (!r.dark) {
            RealmBridge.stage(level, r.village, new int[] {0, 1, 2, 3, 3, 4}[r.stage()], r.kingdom);
        }
        tell(level, r, r.dark ? "邪悪な村人の拠点が" + r.title() + "に育ちました" : r.title() + "に発展しました", false);
        level.playSound(null, r.center, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 2F, 1F);
    }

    /** All else is built, and no ground was found for the castle: looked for again every other day, for without it they would never be a kingdom. */
    private void again(ServerLevel level, Realm r, long now) {
        Plan p = Plan.of(level, r, "keep");
        r.nextTry = now + (hurry ? 60 : 24000);
        r.grand = false;
        p = Plan.of(level, r, "keep");
        if (p == null || r.head < (hurry && !honest ? 1 : 10) || r.store < (hurry ? 0 : 120)) {
            return;
        }
        r.tries = 4;
        Lot lot = site(level, r, p);
        if (lot == null && r.keepSide > 0) {
            r.nextTry = now + (hurry ? 2 : 20);
            return;
        }
        LOG.info("REALM-KEEP-AGAIN {\"place\":\"{}\",\"found\":{}}", name(level, r), lot != null);
        if (lot != null) {
            lot.plan = "keep";
            r.work = lot;
            setDirty();
        }
    }

    /** The next work's ground. */
    private void plan(ServerLevel level, Realm r, long now) {
        if (r.work != null && r.next >= Realm.KINGDOM && !r.kingdom && r.has("keep")) {
            crown(level, r, now);                                       // (whatever they are building meanwhile)
        }
        if (r.work != null || now < r.nextTry) {
            return;
        }
        if (r.next >= Realm.KINGDOM && !r.kingdom) {
            if (!r.has("keep")) {
                again(level, r, now);
            }
            crown(level, r, now);
            return;
        }
        // the land for the castle is looked over beforehand, from the day the town has its walls to come
        if (r.stage() >= 3 && r.next < Realm.WORKS.indexOf("keep") && r.wards == null && r.tries == 0 && !r.has("keep") && Plan.grand(level, r)) {
            boolean grand = r.grand;
            r.grand = true;
            Plan k = Plan.of(level, r, "keep");
            r.grand = grand;
            if (k != null) {
                r.wards = new Wards(level, r, k);
                r.keepSide = 1;
                r.keepBest = null;
                r.keepScore = Double.MAX_VALUE;
            }
        }
        boolean mine = !r.dark && r.stage() >= 2 && now >= r.nextMine && r.mineTries < 8 && !r.has("mine");
        boolean shop = !mine && r.stage() >= 2 && now >= r.nextShop && r.shopTries < 8 && r.has("store") && r.has("forge") && !r.has("workshop") && Workshop.present();
        // (r116) a kingdom without a ship lays one down in its dock; one without a dock looks for ground for it
        if (!mine && !shop && SkyDock.wantsShip(r, now)) {
            Lot s = SkyDock.slip(level, r);
            if (s == null) {
                r.nextShip = now + 12000;
            } else if (Works.loaded(level, r, s)) {
                SkyDock.pay(level, r);
                r.work = s;
                setDirty();
                return;
            }
        }
        boolean dock = !mine && !shop && SkyDock.wantsDock(r, now);
        // (r114, the user: "なんか余白多すぎん") what lies bare between the houses is filled as the town grows: gardens, then the small things of a town, in every gap (Infill); when nothing more finds room, the rest is paved and planted
        // (r117) and beyond the walls the works and the quarry, once there is a workshop
        boolean pit = !mine && !shop && !dock && Quarry.wants(r, now), works = !mine && !shop && !dock && !pit && jp.oror.reborn.realm.Factory.wants(r, now);
        dock |= pit || works;                                            // (all three lie out there and wait for the land in the same way)
        String gap = mine || shop || dock ? null : Infill.next(r, r.main(), now);
        boolean garden = gap != null, whole = r.next >= Realm.WORKS.size();
        String yard = mine || shop || dock || garden || !whole ? null : java.util.stream.Stream.of("yard:0", "yard:1", "yard:2", "yard:3").filter(q -> !r.has(q)).findFirst().orElse(null);
        // (r114) and before the walls the batteries, one after the other as the town grows
        boolean battery = !mine && !shop && !dock && !garden && now >= r.nextBattery && r.batteryMiss < 6 && Battery.built(r) < Battery.wanted(r) && jp.oror.reborn.vehicle.Sbw.present();
        if (whole && !mine && !shop && !dock && !garden && !battery && yard == null) {
            return;
        }
        // a town needs its people
        int need = hurry && !honest ? 1 : new int[] {1, 3, 4, 7, 10, 10}[r.stage()];
        if (r.head < need || r.store < (hurry ? 0 : 120)) {
            return;
        }
        String w = mine ? "mine" : shop ? "workshop" : pit ? Quarry.PLAN : works ? jp.oror.reborn.realm.Factory.PLAN : dock ? SkyDock.DOCK : battery ? "battery" : garden ? gap : whole ? yard : Realm.WORKS.get(r.next), name = planName(w);
        int arg = w.indexOf(':') < 0 ? 0 : w.charAt(w.length() - 1) - '0';
        if (Lot.bare(w)) {
            Lot l = new Lot();
            l.plan = w;
            l.x = r.center.getX();
            l.y = r.center.getY();
            l.z = r.center.getZ();
            l.w = l.h = l.d = 1;
            if (Works.loaded(level, r, l)) {
                r.work = l;
                setDirty();
            }
            return;
        }
        if (name.equals("keep")) {                                      // the great castle where there is ground for it, on whatever side; if not, the lesser
            r.grand = r.tries < 2 && Plan.grand(level, r);
        }
        Plan p = Plan.of(level, r, name);
        if (p == null) {
            if (mine) {
                r.mineTries = 99;
            } else if (shop) {
                r.shopTries = 99;
            } else if (pit) {
                r.pitTries = 99;
            } else if (works) {
                r.worksTries = 99;
            } else if (dock) {
                r.dockTries = 99;
            } else if (garden) {
                r.gardenMiss = r.nookMiss = r.miniMiss = 99;
            } else if (battery) {
                r.batteryMiss = 99;
            } else {
                r.next++;
            }
            return;
        }
        int out = dock ? r.half + 80 : r.half + 8;
        if (!level.hasChunksAt(r.center.offset(-out, 0, -out), r.center.offset(out, 0, out))) {
            land(level, r.center, dock ? 11 : 7);                       // (wider than the pack's five chunks about him who is there)
            r.nextTry = now + 40;
            return;
        }
        Lot lot = garden ? Infill.place(level, r, w, p, r.gardenMiss) : switch (name) {
            case "gate" -> edge(level, r, p, w, new int[] {0, r.half, 0, -r.half}[arg], new int[] {-r.half, 0, r.half, 0}[arg], new int[] {2, 3, 0, 1}[arg], 16);
            case "tower", "corner" -> w.equals("tower") ? street(level, r, w, p, 5 + r.tries, 18, r.half - 6, 5)
                : edge(level, r, p, w, arg == 1 || arg == 2 ? r.half : -r.half, arg >= 2 ? r.half : -r.half, arg == 0 || arg == 1 ? 0 : 2, 18);
            case "keep" -> site(level, r, p);
            case "bastion" -> bastion(level, r, p);
            case "field" -> Land.find(level, r, w, p, 14, r.half - 8, 3 + r.tries);
            // (r114) a slope is no hindrance to a house on its own foundations; the nearest to level is taken all the same
            case "mine" -> Land.find(level, r, w, p, 16, r.half - 8, 8 + 2 * r.mineTries);
            case "battery" -> Battery.place(level, r, p, r.batteryMiss);
            case "skydock" -> SkyDock.place(level, r, p, r.dockTries);
            case jp.oror.reborn.realm.Factory.PLAN -> jp.oror.reborn.realm.Factory.place(level, r, p, r.worksTries);
            case Quarry.PLAN -> Quarry.place(level, r, p, r.pitTries);
            case "store", "forge", "tavern" -> street(level, r, w, p, 6 + 2 * r.tries, 11, r.half - 12, 6 + 2 * r.tries);
            case "workshop" -> r.shopTries < 4 ? street(level, r, w, p, 8 + 2 * r.shopTries, 11, r.half - 10, 8 + 2 * r.shopTries) : before(level, r, w, p, r.shopTries - 2);
            default -> street(level, r, w, p, Terrace.soft(r, name) ? 4 + r.tries : 6 + 2 * r.tries, 11, r.half - 6, Terrace.soft(r, name) ? 4 + r.tries : 6 + 2 * r.tries);
        };
        if (lot == null && r.keepSide > 0 && name.equals("keep")) {
            r.nextTry = now + (hurry ? 2 : 20);                         // one side of the town after the other
            return;
        }
        if (mine && lot == null) {
            r.mineTries++;
            r.nextMine = now + (hurry ? 40 : 12000);
            setDirty();
            return;
        }
        if (shop && lot == null) {
            r.shopTries++;
            r.nextShop = now + (hurry ? 40 : 6000);
            setDirty();
            return;
        }
        if ((pit || works) && lot == null) {
            if (pit) {
                r.pitTries++;
                r.nextPit = now + (hurry ? 40 : 6000);
            } else {
                r.worksTries++;
                r.nextWorks = now + (hurry ? 40 : 6000);
            }
            setDirty();
            return;
        }
        if (dock && lot == null) {
            r.dockTries++;
            r.nextDock = now + (hurry ? 40 : 6000);
            setDirty();
            return;
        }
        if (battery) {
            r.nextBattery = now + (hurry ? 40 : 6000);
            if (lot == null) {
                r.batteryMiss++;
                return;
            }
        }
        if (garden) {
            Infill.tried(r, w, lot != null, now, hurry);
            if (lot == null) {
                return;
            }
        }
        if (lot == null && r.tries >= 2 && !name.equals("gate") && !name.equals("tower") && !name.equals("corner") && !name.equals("keep")) {
            // no room within the wall: before it
            lot = before(level, r, w, p, r.tries);
        }
        if (lot == null) {
            // no ground for it: tried again wider, then left out
            r.nextTry = now + (hurry ? 2 : 600);
            if (++r.tries > (Land.edge(w) ? 3 : 4)) {
                LOG.info("REALM-NO-GROUND {\"place\":\"{}\",\"what\":\"{}\",\"why\":\"{}\"}", name(level, r), w, Land.why());
                int before = r.stage();
                r.next++;
                r.tries = 0;
                if (r.stage() != before) {
                    grown(level, r);
                }
            }
            setDirty();
            return;
        }
        lot.plan = w;
        r.work = lot;
        setDirty();
    }

    /** A place in a street; where the land allows none, the nearest to level there is. */
    static Lot street(ServerLevel level, Realm r, String w, Plan p, int steep, int near, int far, int tolerance) {
        Lot l = Land.row(level, r, w, p, steep);
        return l != null || r.tries < 1 ? l : Land.find(level, r, w, p, near, far, tolerance);
    }

    /** (r114, in the tests: a town of the ice between a lake and the crags never had its smithy nor its barracks) Before the wall, wider and on steeper ground at every try: a house stands on its own foundations. */
    static Lot before(ServerLevel level, Realm r, String w, Plan p, int tries) {
        return Land.find(level, r, w, p, r.half + 8, r.half + (tries > 2 ? 56 : 40), 5 + 2 * tries);
    }

    /** A gate or a corner stands where it must, or not at all. */
    static Lot edge(ServerLevel level, Realm r, Plan p, String w, int dx, int dz, int turn, int tolerance) {
        Lot l = new Lot();
        l.plan = w;
        l.turn = turn;
        return Land.fits(level, r, l, p, r.center.getX() + dx, r.center.getZ() + dz, tolerance, true) ? l : null;
    }

    /** Land the castle's builders need, there while someone is in the town (the pack's own five chunks do not reach that far); it goes again six seconds after the last asking. */
    static final net.minecraft.server.level.TicketType<ChunkPos> LAND = net.minecraft.server.level.TicketType.create("oror_castle", java.util.Comparator.comparingLong(ChunkPos::toLong), 120);

    static void land(ServerLevel level, BlockPos at, int by) {
        ChunkPos p = new ChunkPos(at);
        level.getChunkSource().addRegionTicket(LAND, p, by, p);
    }

    /** So many chunks about the middle of a castle, and there is land under all of it and round it. */
    static int wide(int w, int d) {
        return (Math.max(w, d) / 2 + 22 + 15) / 16;
    }

    /** How far from the middle of the town the middle of its castle lies: before the gate, over a strip of open ground. */
    static BlockPos ward(Realm r, Plan p, int side, int across, int out) {
        int q = r.half + 9 + p.d / 2 + out;
        across -= p.door < 0 ? 0 : Math.clamp(p.door - p.w / 2, -30, 30);     // (a castle whose gate is at one end of it is moved along, so that its gate comes nearer the town's)
        return r.center.offset(side == 0 ? across : side == 1 ? q : side == 2 ? -across : -q, 0, side == 0 ? -q : side == 1 ? across : side == 2 ? q : -across);
    }

    /**
     * Whether it is built so far out that its land may sleep while its town is awake. (r117, seen: the dock's ground is up to a hundred and fifty blocks from the middle of the town; its land was not there when its turn came,
     * the work was never begun, and the whole town waited for it: no castle's guns, no kingdom)
     */
    static boolean afar(Realm r, Lot k) {
        return !k.bare() && (k.plan.equals("keep") || Math.max(Math.abs(k.x + k.w / 2 - r.center.getX()), Math.abs(k.z + k.d / 2 - r.center.getZ())) > 64);
    }

    /** Its land, and the land between it and the town, over which the way goes. */
    static void reach(ServerLevel level, Realm r, Lot k) {
        BlockPos a = r.center, b = k.middle();
        land(level, b, k.plan.equals("keep") ? Math.max(6, wide(k.w, k.d)) : wide(k.w, k.d) + 2);
        land(level, new BlockPos((a.getX() + b.getX()) / 2, a.getY(), (a.getZ() + b.getZ()) / 2), Math.max(Math.abs(a.getX() - b.getX()), Math.abs(a.getZ() - b.getZ())) / 32 + 3);
    }

    /**
     * (r114) Where the castle stands. First the land all about the town by its noise (Wards), a little at each call; then place after place of the best as its chunks come, each looked at as it is; the first that will do,
     * or the best of them. null while it goes on (r.keepSide is not 0) and when there is none (it is 0).
     */
    static Lot site(ServerLevel level, Realm r, Plan p) {
        if (r.wards == null || r.wards.of != p) {
            r.wards = new Wards(level, r, p);
            r.keepSide = 1;
            r.keepBest = null;
            r.keepScore = Double.MAX_VALUE;
        }
        if (r.wards.best == null) {
            r.wards.look(level, r, 6_000_000L);
            return null;
        }
        if (r.keepSide <= r.wards.best.size()) {
            Wards.Place c = r.wards.best.get(r.keepSide - 1);
            BlockPos mid = ward(r, p, c.side(), c.across(), c.out());
            land(level, mid, wide(p.w, p.d));
            int h = Math.max(p.w, p.d) / 2 + 22;
            if (!level.hasChunksAt(mid.offset(-h, 0, -h), mid.offset(h, 0, h))) {
                return null;                                            // (it comes)
            }
            survey(level, r, p, c);
            r.keepSide++;
            if (r.keepSide <= r.wards.best.size() && r.keepScore > 45) {
                return null;
            }
        }
        r.keepSide = 0;
        r.wards = null;
        Lot best = r.keepBest;
        r.keepBest = null;
        if (best != null) {
            LOG.info("REALM-KEEP-GROUND {\"place\":\"{}\",\"great\":{},\"side\":{},\"at\":\"{}\",\"above\":{},\"slope\":{},\"tries\":{},\"wetOf100\":{}}", name(level, r), r.grand, best.turn, best.middle().toShortString(),
                best.y - r.center.getY(), best.aux, r.tries, wet(level, best));
        }
        return best;
    }

    /**
     * (r114, the user: "サイズが小さいしチープすぎるんよ") A castle is ninety blocks wide now and stands without the wall, before the gate of one side, its own gate to the town's. Every fourth column of its ground is looked at: it lies on a rise if
     * there is one, not in a gorge; what falls away under it gets a foot of masonry (Terrace), what rises is cut.
     */
    private static void survey(ServerLevel level, Realm r, Plan p, Wards.Place at) {
        int side = at.side();
        java.util.HashMap<Long, Integer> seen = new java.util.HashMap<>();
        int turn = new int[] {0, 1, 2, 3}[side], range = 26 + 8 * r.tries, most = 22 + 6 * r.tries;
        int[] why = new int[5];
        int flattest = 999;
        java.util.Map<net.minecraft.world.level.block.Block, Integer> of = new java.util.HashMap<>();   // (what it was that was built there)
        for (int out = Math.max(0, at.out() - 8); out <= at.out() + 8; out += 8) {
            for (int across = at.across() - 16; across <= at.across() + 16; across += 8) {
                Lot l = new Lot();
                l.plan = "keep";
                l.turn = turn;
                l.w = p.width(turn);
                l.d = p.depth(turn);
                l.h = p.h;
                BlockPos m = ward(r, p, side, across, out);
                l.x = m.getX() - l.w / 2;
                l.z = m.getZ() - l.d / 2;
                int[] g = new int[(l.w / 4 + 1) * (l.d / 4 + 1)];
                int n = 0, sea = 0, deep = 0, built = 0, water = Integer.MIN_VALUE;
                for (int x = l.x; x < l.x + l.w; x += 4) {
                    for (int z = l.z; z < l.z + l.d; z += 4) {
                        int fx = x, fz = z;
                        int v = seen.computeIfAbsent(BlockPos.asLong(x, 0, z), k -> Land.ground(level, fx, fz));
                        if (v == Land.BUILT) {
                            built++;
                            of.merge(Land.met(), 1, Integer::sum);
                        } else if (v == Land.WET) {
                            int[] w = Land.water(level, x, z);
                            sea++;
                            if (w == null) {
                                deep++;
                            } else {
                                water = Math.max(water, w[0]);
                                g[n++] = w[0];
                            }
                        } else {
                            g[n++] = v;
                        }
                    }
                }
                int all = n + deep + built;
                if (n < all * 3 / 4 || built > all / 25 || deep > all / 12 || !seaside && r.tries < 2 && sea > all / 4) {
                    why[built > all / 25 ? 0 : 1]++;
                    continue;
                }
                java.util.Arrays.sort(g, 0, n);
                int lo = g[n / 20], hi = g[n - 1 - n / 20], y = Math.max(g[n * 6 / 10], water == Integer.MIN_VALUE ? Integer.MIN_VALUE : water + 1);
                flattest = Math.min(flattest, hi - lo);
                if (hi - lo > range || Math.abs(y - r.center.getY()) > most || out < Math.abs(y - r.center.getY()) - 2 || y + p.h > level.getMaxBuildHeight() - 4) {
                    why[hi - lo > range ? 2 : 3]++;
                    continue;
                }
                l.y = y;
                l.aux = hi - lo;
                BoundingBox mine = l.box(4);
                boolean free = !jp.oror.reborn.village.BuildingGuard.inCapital(m, 64 + l.w / 2);
                for (Realm o : get(level).all) {
                    for (Lot q : o.lots) {
                        BoundingBox b = q.box(0);
                        free &= q.bare() || b.minX() > mine.maxX() || b.maxX() < mine.minX() || b.minZ() > mine.maxZ() || b.maxZ() < mine.minZ();
                    }
                    free &= o == r || !o.about(m.getX(), m.getZ(), l.w / 2 + 10);
                }
                for (Lot q : r.lots) {
                    BoundingBox b = q.box(0);
                    free &= q.bare() || b.minX() > mine.maxX() || b.maxX() < mine.minX() || b.minZ() > mine.maxZ() || b.maxZ() < mine.minZ();
                }
                if (!free || jp.oror.reborn.worldgen.Apart.near(level, l.x - 16, l.z - 16, l.x + l.w + 16, l.z + l.d + 16)) {
                    why[4]++;
                    continue;
                }
                double score = (seaside ? -300.0 * sea / all : 60.0 * sea / all + (hi - lo) * 1.0 - 0.7 * Math.max(-6, Math.min(14, y - r.center.getY()))) + Math.abs(across) * 0.15 + out * 0.12 + (side == 0 ? -2 : 0);
                score += (Terrace.approach(level, r, l, p) < 0 ? 12 : 0) + 2.0 * Math.max(0, r.center.getY() - 10 - y);       // (not down in a valley under its town)
                if (score < r.keepScore) {
                    r.keepScore = score;
                    r.keepBest = l;
                }
            }
        }
        LOG.info("REALM-KEEP-SURVEY {\"place\":\"{}\",\"great\":{},\"at\":\"{}\",\"of\":\"{}\",\"side\":{},\"tries\":{},\"flattest\":{},\"built\":{},\"water\":{},\"steep\":{},\"highOrLow\":{},\"taken\":{},\"best\":{}}", r.style, r.grand, at,
            of.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).limit(3).<String>map(e -> net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(e.getKey()).getPath() + " " + e.getValue()).collect(java.util.stream.Collectors.joining(", ")),
            side, r.tries, flattest, why[0], why[1], why[2], why[3], why[4],
            r.keepBest == null ? "null" : (int) r.keepScore);
    }

    /** (for the check) The castle in the water where there is some. */
    static boolean seaside;

    /** How many of a hundred points of its ground lie under water. */
    static int wet(ServerLevel level, Lot l) {
        int n = 0;
        for (int i = 0; i < 100; i++) {
            n += Land.ground(level, l.x + i % 10 * (l.w - 1) / 9, l.z + i / 10 * (l.d - 1) / 9) == Land.WET ? 1 : 0;
        }
        return n;
    }

    /** A gun bastion just inside the wall, looking out. */
    static Lot bastion(ServerLevel level, Realm r, Plan p) {
        int q = r.half - 8;
        for (int i = 0; i < 40; i++) {
            int side = level.random.nextInt(4), o = (12 + level.random.nextInt(r.half - 24)) * (level.random.nextBoolean() ? 1 : -1);
            Lot l = new Lot();
            l.plan = "bastion";
            l.turn = new int[] {2, 3, 0, 1}[side];
            int dx = side == 1 ? q : side == 3 ? -q : o, dz = side == 0 ? -q : side == 2 ? q : o;
            if (Land.fits(level, r, l, p, r.center.getX() + dx, r.center.getZ() + dz, 6 + r.tries)) {
                return l;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the people
    private void second(ServerLevel level, Realm r, long now, boolean loaded) {
        // what they bring in: five blocks a head and minute; half of it while no one is there to see, up to a limit
        if (loaded || r.store < 3000) {
            r.store += Math.max(1, r.head) * 5 / 60.0 * (loaded ? 1 : .5) * (hurry ? 100000 : 1);
        }
        if (!r.arrivals.isEmpty() || !r.settled) {
            if (loaded && now >= r.arriveAt && level.isPositionEntityTicking(r.center) && level.hasChunksAt(r.center.offset(-50, 0, -50), r.center.offset(50, 0, 50))) {
                Trek.arrive(level, this, r, now);
            }
            return;
        }
        if (r.trek != null) {
            r.trek.second(level, this, r, now);
        }
        if (!loaded || !level.isPositionEntityTicking(r.center)) {
            return;
        }
        if (r.style.isEmpty()) {
            // whose country this is; one that had begun before there were any builds on as it began
            r.style = r.lots.isEmpty() && r.work == null ? Style.at(level, r.center, r.dark, r.id) : r.dark ? "dark" : "folk";
            LOG.info("REALM-STYLE {\"place\":\"{}\",\"style\":\"{}\"}", name(level, r), r.style);
            setDirty();
        }
        plan(level, r, now);
        Needs.fade(r);
        Terrace.dry(level, r);
        Arsenal.second(level, r, now);
        SkyDock.second(level, r, now);
        if (!r.dark && now % 400 < 20 && r.has("mine")) {
            Mine.staff(level, r, Mine.people(level, r));
            Mine.fuel(level, r);
        }
        if (!r.dark && now % 40 < 20 && r.has("mine")) {
            Mine.mind(level, r, now);
        }
        if (!r.dark && now % 100 < 20) {
            Homeward.tick(level, r, now);
        }
        if (r.dark && now % 100 < 20) {
            strays(level, r);
        }
        if (now % 60 < 20 || hurry) {
            census(level, r, now);
        }
        if (!r.dark && now % 1200 < 20 && r.village != null) {
            int got = RealmBridge.surplus(level, r.village);
            if (got > 0) {
                r.store += got;
                tell(level, r, "倉の石と木を" + got + "ブロック分、建材に回しました", false);
            }
        }
        if (now >= r.nextGun && r.has("forge")) {
            r.nextGun = now + (hurry ? 100 : r.dark ? 2400 : 12000);
            arm(level, r);
        }
        // (r113, the user: "村が飽和したら放浪隊というか開拓隊がちょうどよい土地を探したり") every bed taken for five minutes: whoever finds no place sets out, without waiting for the year
        if (r.full >= (hurry ? 3 : 300) && r.next >= Realm.STAGES[1] && r.head >= 8 && now < r.nextFound && now - r.sentAt > (hurry ? 400 : 36000)) {
            r.nextFound = now;
            LOG.info("REALM-FULL {\"place\":\"{}\",\"people\":{}}", name(level, r), r.head);
            tell(level, r, "家がどこもいっぱいです。新しい土地を探しに出る人をつのっています", false);
        }
        if (now >= r.nextFound && (r.next >= Realm.STAGES[2] || r.full > 0 && r.next >= Realm.STAGES[1]) && r.head >= (hurry && !honest ? 4 : 8) && r.trek == null && seek == null) {
            r.sentAt = now;
            r.full = 0;
            r.nextFound = now + (r.kingdom ? 144000 : 72000);
            if (count(r.dark) < (r.dark ? MOST_DARK : MOST_FOLK)) {
                seek(r, r.dark, r.center, 200, 340 + 90 * r.farther);
            }
        }
        r.seen = now;
        setDirty();
    }

    List<Mob> people(ServerLevel level, Realm r) {
        AABB in = r.land(24, 48);
        List<Mob> out = new ArrayList<>();
        if (r.dark) {
            out.addAll(level.getEntitiesOfClass(Raider.class, in, x -> x.isAlive() && x.getPersistentData().hasUUID(KEY) && x.getPersistentData().getUUID(KEY).equals(r.id)));
        } else {
            out.addAll(level.getEntitiesOfClass(Villager.class, in, x -> x.isAlive() && !below(level, x)));
        }
        return out;
    }

    private void census(ServerLevel level, Realm r, long now) {
        List<Mob> people = people(level, r);
        r.head = people.size();
        if (people.isEmpty() && !r.dark && !level.getEntitiesOfClass(Villager.class, r.land(24, 60), Villager::isAlive).isEmpty()) {
            r.empty = 0;                                                // (all of them in the mine, or in a cellar: they are alive)
            return;
        }
        if (people.isEmpty()) {
            // everyone is dead: after three minutes with the land there the place is given up
            if (level.isPositionEntityTicking(r.center.offset(48, 0, 48)) && level.isPositionEntityTicking(r.center.offset(-48, 0, -48)) && ++r.empty > 60) {
                LOG.info("REALM-FALLEN {\"place\":\"{}\",\"dark\":{},\"stage\":\"{}\"}", name(level, r), r.dark, r.title());
                tell(level, r, r.dark ? r.darkName() + "は滅びました" : "住人がいなくなり、廃村になりました", true);
                remove(r);
            }
            return;
        }
        r.empty = 0;
        int homes = 0;
        for (Lot l : r.lots) {
            homes += l.plan.startsWith("manor") ? 5 : l.plan.startsWith("row") || l.plan.equals("long_2") ? 4 : l.plan.startsWith("shop") || l.plan.equals("cot_1") ? 1 : l.plan.equals("home_1") ? 2 : l.plan.startsWith("home") ? 3 : l.plan.equals("tavern") || l.plan.equals("barracks") ? 4 : l.plan.equals("keep") ? 4 : 0;
        }
        if (r.dark) {
            for (Mob m : people) {
                m.restrictTo(r.center, r.half + 6);
            }
        }
        int room = Math.min(r.dark ? MOST_DARK_PEOPLE : MOST_PEOPLE, (r.dark ? 5 : Math.max(4, r.births)) + homes);
        r.full = r.head >= room ? r.full + (hurry ? 1 : 3) : 0;             // seconds: counted every three
        if (now >= r.nextBirth && r.head < room && r.head >= 2) {
            r.nextBirth = now + (hurry ? 40 : r.dark ? 3600 : 6000);
            if (r.dark) {
                Mob m = illager(level, r, r.center);
                if (m != null && spot(level, r, m)) {
                    level.addFreshEntity(m);
                }
            } else {
                Villager child = EntityType.VILLAGER.create(level);
                if (child != null && spot(level, r, child)) {
                    child.finalizeSpawn(level, level.getCurrentDifficultyAt(r.center), MobSpawnType.SPAWN_EGG, null);
                    if (!hurry) {
                        child.setAge(-24000);
                    }
                    if (r.village != null) {
                        child.getPersistentData().putUUID("OrorVillage", r.village);
                    }
                    level.addFreshEntity(child);
                }
            }
        }
    }

    /** Somewhere open round the middle. */
    static boolean spot(ServerLevel level, Realm r, Mob m) {
        for (int i = 0; i < 24; i++) {
            int x = r.center.getX() + level.random.nextInt(15) - 7, z = r.center.getZ() + level.random.nextInt(15) - 7;
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            m.moveTo(x + .5, y, z + .5, level.random.nextFloat() * 360, 0);
            if (Math.abs(y - r.center.getY()) < 8 && level.noCollision(m) && level.getFluidState(BlockPos.containing(x, y - 1, z)).isEmpty()) {
                return true;
            }
        }
        return false;
    }

    /** One of the camp's own: they stay, and are not the raid's or the patrol's. */
    static Mob illager(ServerLevel level, Realm r, BlockPos at) {
        int q = level.random.nextInt(20);
        EntityType<? extends Mob> t = q < 10 ? EntityType.PILLAGER : q < 17 ? EntityType.VINDICATOR : q < 19 || r.stage() < 2 ? EntityType.WITCH : EntityType.EVOKER;
        Mob m = t.create(level);
        if (m == null) {
            return null;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, level.random.nextFloat() * 360, 0);
        m.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        m.setPersistenceRequired();
        m.getPersistentData().putUUID(KEY, r.id);
        if (m instanceof Raider x) {
            x.setCanJoinRaid(false);
        }
        return m;
    }

    /** The guns the smiths of the village there make at that tier; null if it is no realm's. */
    public static String[] guns(ServerLevel level, BlockPos at, int tier) {
        Realm r = get(level).at(at);
        return r == null ? null : Style.of(r).tier(tier);
    }

    /** (the hands' check: all eight of a camp had gone after something and not come back; the store stood half built for five minutes) Who is far out with no foe near the place comes home. */
    private static void strays(ServerLevel level, Realm r) {
        int h = r.half + 230;
        for (Mob m : level.getEntitiesOfClass(Mob.class, new AABB(r.center).inflate(h, 100, h), x -> x.isAlive() && !x.isPassenger() && !x.isNoAi() && x.getPersistentData().hasUUID(KEY)
            && x.getPersistentData().getUUID(KEY).equals(r.id) && !r.about(x.getX(), x.getZ(), 24))) {
            LivingEntity t = m.getTarget();
            CompoundTag d = m.getPersistentData();
            if (t != null && t.isAlive() && r.about(t.getX(), t.getZ(), 40)) {
                d.remove("OrorStray");
                continue;
            }
            m.setTarget(null);
            m.getNavigation().moveTo(r.center.getX() + .5, r.center.getY() + 1, r.center.getZ() + .5, 1.1);
            int n = d.getInt("OrorStray") + 1;
            d.putInt("OrorStray", n);
            if (n >= 12) {                                              // a minute on the way and no nearer than that: a river, a cliff
                d.remove("OrorStray");
                int x = r.center.getX() + level.random.nextInt(17) - 8, z = r.center.getZ() + level.random.nextInt(17) - 8;
                if (level.isPositionEntityTicking(r.center)) {
                    m.teleportTo(x + .5, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z + .5);
                }
            }
        }
    }

    /** One of the illagers for a machine's seat. */
    static Mob recruit(ServerLevel level, Realm r, BlockPos at) {
        Mob m = EntityType.PILLAGER.create(level);
        if (m == null) {
            return null;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, 0, 0);
        m.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        m.setPersistenceRequired();
        m.getPersistentData().putUUID(KEY, r.id);
        ((Raider) m).setCanJoinRaid(false);
        return level.addFreshEntity(m) ? m : null;
    }

    // ------------------------------------------------------------------------------------- guns
    private void arm(ServerLevel level, Realm r) {
        if (!r.dark) {
            // the village's smiths make them from its chests (VillageArms); the gunsmiths' house brings in what they need
            RealmBridge.deliver(level, r.village, List.of(new ItemStack(Items.IRON_INGOT, 12), new ItemStack(Items.GUNPOWDER, 8), new ItemStack(Items.EMERALD, 8)));
            int made = RealmBridge.gunsMade(level, r.village);
            if (made > r.smithed) {
                r.smithed = made;
                r.idle = 0;
            } else if (++r.idle >= 3) {
                // (r113) no room for a workbench at the well, no smith by trade, no chest with room: the house has its own bench and hands
                r.idle = 0;
                for (Lot l : r.lots) {
                    if (l.plan.equals("forge")) {
                        String gun = RealmBridge.smith(level, r.village, l.middle(), Style.of(r).tier(Math.min(4, Math.max(0, r.stage() - 2) + made % 2)));
                        if (gun != null) {
                            r.smithed = made + 1;
                            level.playSound(null, l.middle(), SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.8F, 1.2F);
                            level.sendParticles(ParticleTypes.LARGE_SMOKE, l.middle().getX() + .5, l.y + 3, l.middle().getZ() + .5, 8, .6, .4, .6, 0.01);
                        }
                        LOG.info("REALM-GUN {\"place\":\"{}\",\"gun\":\"{}\",\"made\":{}}", name(level, r), gun, RealmBridge.gunsMade(level, r.village));
                        break;
                    }
                }
            }
            return;
        }
        Mob who = null;
        for (Mob m : people(level, r)) {
            if (m instanceof Pillager && !m.getTags().contains("OrorHostileGun") && !m.isPassenger()) {
                who = m;
                break;
            }
        }
        ItemStack gun = who == null || r.store < 60 ? ItemStack.EMPTY : RealmBridge.gun(level, Style.of(r).tier(Math.min(4, r.stage() - 1 + r.guns % 2)));
        if (gun.isEmpty()) {
            return;
        }
        r.store -= 60;
        r.guns++;
        who.addTag("OrorHostileGun");
        who.setItemInHand(InteractionHand.MAIN_HAND, gun);
        who.setDropChance(EquipmentSlot.MAINHAND, 0.05F);
        for (Lot l : r.lots) {
            if (l.plan.equals("forge")) {
                level.playSound(null, l.middle(), SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.8F, 1.2F);
                level.sendParticles(ParticleTypes.LARGE_SMOKE, l.middle().getX() + .5, l.y + 3, l.middle().getZ() + .5, 8, .6, .4, .6, 0.01);
            }
        }
        LOG.info("REALM-GUN {\"place\":\"{}\",\"gun\":\"{}\",\"made\":{}}", name(level, r), BuiltInRegistries.ITEM.getKey(gun.getItem()), r.guns);
    }

    int guns(ServerLevel level, Realm r) {
        return r.dark ? r.guns : RealmBridge.gunsMade(level, r.village);
    }

    /** The bastion's gun and the one who serves it (RoyalPilots.motorPool brings the gun out). */
    private static void gunner(ServerLevel level, Realm r, Lot lot) {
        // (r113, the user: "大砲とかはもっと増やして") on each bastion another of the country's great guns
        List<String> of = java.util.Arrays.stream(Style.of(r).cannons()).filter(g -> !g.equals(Battery.SKY) && jp.oror.reborn.vehicle.Sbw.has(g)).toList();
        int nth = (int) r.lots.stream().filter(x -> x.plan.equals("bastion")).count() - 1;
        // (r114, "対空対地両方ね") every second one looks up
        String gun = nth % 2 == 1 && jp.oror.reborn.vehicle.Sbw.has(Battery.SKY) ? Battery.SKY : of.isEmpty() ? "mle_1934" : of.get(Math.floorMod(nth / 2, of.size()));
        LOG.info("REALM-CANNON {\"place\":\"{}\",\"gun\":\"{}\",\"nth\":{}}", name(level, r), gun, nth + 1);
        gun(level, r, new BlockPos(lot.x + lot.w / 2, lot.y + 10, lot.z + lot.d / 2), new float[] {0, 90, 180, 270}[lot.turn & 3], gun);
    }

    /** A gun at its place and the one who serves it. */
    static void gun(ServerLevel level, Realm r, BlockPos at, float yaw, String gun) {
        EntityType<?> t = r.dark ? EntityType.PILLAGER : BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"));
        if (!jp.oror.reborn.vehicle.Sbw.has(gun) || !(t.create(level) instanceof Mob m)) {
            return;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, yaw, 0);
        m.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        m.setPersistenceRequired();
        CompoundTag d = m.getPersistentData();
        d.putUUID(KEY, r.id);
        d.putString("OrorMotor", gun);
        d.putInt("OrorMotorSeats", 1);
        d.putBoolean("OrorMotorStill", true);
        d.putBoolean("OrorFortDepot", true);
        d.putFloat("OrorMotorYaw", yaw);
        jp.oror.reborn.royal.Livery.put(m, Style.of(r).id());
        if (m instanceof Raider x) {
            x.setCanJoinRaid(false);
        }
        level.addFreshEntity(m);
    }

    // ------------------------------------------------------------------------------------- a kingdom
    private void crown(ServerLevel level, Realm r, long now) {
        if (r.kingdom || r.daughters < 1 || !r.has("keep") || r.head < (hurry && !honest ? 4 : 12)) {
            return;
        }
        r.kingdom = true;
        String was = name(level, r);
        if (!r.dark) {
            RealmBridge.stage(level, r.village, 4, true);
        }
        grown(level, r);
        LOG.info("REALM-KINGDOM {\"place\":\"{}\",\"dark\":{},\"people\":{},\"guns\":{},\"daughters\":{},\"buildings\":{}}", name(level, r), r.dark, r.head, guns(level, r), r.daughters, r.lots.size());
        for (ServerPlayer p : level.players()) {
            p.sendSystemMessage(Component.literal(r.dark ? "§4【建国】" + was + "が「" + r.darkName() + "」を名乗りました" : "§6【建国】" + was + "が「" + name(level, r) + "」として独立を宣言しました"));
        }
        for (int i = 0; i < 12; i++) {
            level.sendParticles(ParticleTypes.FIREWORK, r.center.getX() + level.random.nextInt(31) - 15, r.center.getY() + 18 + level.random.nextInt(10), r.center.getZ() + level.random.nextInt(31) - 15, 40, .4, .4, .4, .2);
        }
        EntityType<?> t = r.dark ? EntityType.VINDICATOR : BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"));
        for (int i = 0; i < 4; i++) {
            if (t.create(level) instanceof Mob m && spot(level, r, m)) {
                m.finalizeSpawn(level, level.getCurrentDifficultyAt(r.center), MobSpawnType.EVENT, null);
                m.setPersistenceRequired();
                m.getPersistentData().putUUID(KEY, r.id);
                m.restrictTo(r.center, r.half);
                jp.oror.reborn.royal.Livery.put(m, Style.of(r).id());
                if (r.dark && i == 0) {
                    m.setCustomName(Component.literal("闇の王"));
                    m.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.NETHERITE_AXE));
                    m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.GOLDEN_HELMET));
                    m.setDropChance(EquipmentSlot.MAINHAND, 0F);
                    var hp = m.getAttribute(Attributes.MAX_HEALTH);
                    if (hp != null) {
                        hp.setBaseValue(160);
                        m.setHealth(160);
                    }
                }
                if (m instanceof Raider x) {
                    x.setCanJoinRaid(false);
                }
                level.addFreshEntity(m);
            }
        }
        setDirty();
    }

    // ------------------------------------------------------------------------------------- words
    public static String name(ServerLevel level, Realm r) {
        return r.dark ? r.darkName() : RealmBridge.name(level, r.village);
    }

    static void tell(ServerLevel level, Realm r, String text, boolean everyone) {
        if (!r.dark) {
            RealmBridge.tell(level, r.village, text, everyone);
            return;
        }
        for (ServerPlayer p : level.players()) {
            if (everyone || p.blockPosition().distSqr(r.center) < 200 * 200) {
                p.sendSystemMessage(Component.literal("§8【" + r.darkName() + "】" + text));
            }
        }
    }

    private static void say(ServerLevel level, BlockPos at, String text, int within) {
        for (ServerPlayer p : level.players()) {
            if (p.blockPosition().distSqr(at) < (double) within * within) {
                p.sendSystemMessage(Component.literal(text));
            }
        }
    }

    static String way(BlockPos a, BlockPos b) {
        double t = Math.toDegrees(Math.atan2(b.getX() - a.getX(), -(b.getZ() - a.getZ())));
        return new String[] {"北", "北東", "東", "南東", "南", "南西", "西", "北西"}[Math.floorMod((int) Math.round(t / 45), 8)];
    }
}
