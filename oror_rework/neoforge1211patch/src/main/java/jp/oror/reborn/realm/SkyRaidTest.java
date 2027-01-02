package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.sky.CastleWard;
import jp.oror.reborn.sky.ShipPlan;
import jp.oror.reborn.sky.SkyFleet;
import jp.oror.reborn.sky.SkyPlane;
import jp.oror.reborn.sky.SkyRaid;
import jp.oror.reborn.sky.SkyShip;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "plunder" (/oror plundertest, PLUNDER-RESULT), the user: "飛空要塞や戦艦や空母も　防衛で邪悪は移動略奪　バリアも". A place with a store on natural land, its chests filled, ten villagers and four guards: does a dark
 * battleship come, let its men down, do they take the harvest and the metal and leave the rest, is no villager hurt, does it go; when it is shot down on its way, does all of it lie in a chest; does the ward take the first
 * blows, break, and stand up again; do the aircraft of a carrier start, strike and come home; do the great ships stay in the air; what do they weigh.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SkyRaidTest {
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int stage, tries, before, wheat, places;
        long since, sum, count, from;
        double without, with;
        Realm realm;
        Lot store;
        Works work;
        BlockPos center;
        SkyShip ship, other;
        String last = "", phases = "";
        int planes, home, burst, broke;
        float hull, ward;
        final List<Mob> folk = new ArrayList<>(), men = new ArrayList<>(), beasts = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
        final StringBuilder told = new StringBuilder();
    }

    private SkyRaidTest() {
    }

    /** Who died of what, while it runs. */
    private static final java.util.Map<UUID, String> DIED = new java.util.HashMap<>();

    @SubscribeEvent
    public static void died(net.neoforged.neoforge.event.entity.living.LivingDeathEvent e) {
        if (run != null && e.getEntity() instanceof net.minecraft.world.entity.npc.AbstractVillager) {
            DIED.put(e.getEntity().getUUID(), e.getSource().getMsgId() + "/" + e.getSource().getEntity() + "/" + e.getSource().getDirectEntity());
        }
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("plundertest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            resultLogged = false;
            c.getSource().getServer().tickRateManager().requestGameToSprint(200000);
            return 1;
        })));
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.from = System.nanoTime();
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        r.sum += System.nanoTime() - r.from;
        r.count++;
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("PLUNDER", ex);
            r.failed.add("stage " + r.stage + ": " + ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void to(Run r, int stage, long now) {
        r.stage = stage;
        r.since = now;
        r.sum = r.count = 0;
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        long t = now - r.since;
        switch (r.stage) {
            case 0 -> {
                double least = Double.MAX_VALUE;
                BlockPos best = null;
                int cx = 47000 + r.tries * 900, cz = 27000;
                for (int x = -600; x <= 600; x += 100) {
                    for (int z = -600; z <= 600; z += 100) {
                        double w = Land.promise(l, cx + x, cz + z);
                        if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, cx + x, cz + z, 90)) {
                            least = w;
                            best = new BlockPos(cx + x, 70, cz + z);
                        }
                    }
                }
                if (best == null && r.before < 6) {                      // (the sea may lie there: then farther on)
                    r.before++;
                    r.tries += 7;
                    return;
                }
                r.before = 0;
                if (best == null) {
                    r.failed.add("no land");
                    end(r);
                    return;
                }
                r.center = best;
                for (int a = -9; a <= 9; a++) {
                    for (int b = -9; b <= 9; b++) {
                        ChunkPos p = new ChunkPos((best.getX() >> 4) + a, (best.getZ() >> 4) + b);
                        l.setChunkForced(p.x, p.z, true);
                        r.forced.add(p);
                    }
                }
                to(r, 1, now);
            }
            case 1 -> {
                if (t < 60 || !r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null)) {
                    return;
                }
                int g = Land.ground(l, r.center.getX(), r.center.getZ());
                r.center = r.center.atY(g == Land.WET || g == Land.BUILT ? l.getSeaLevel() + 1 : g + 1);
                Realm q = new Realm(UUID.randomUUID(), false, r.center);
                q.style = "folk";
                q.store = 2000;
                q.next = 7;
                q.settled = true;
                q.nextFound = q.nextBirth = q.nextTry = q.nextMade = q.nextGun = Long.MAX_VALUE;
                r.realm = q;
                Plan p = Plan.of(l, q, "store");
                // (r117, seen: no store is so small any more that it stood between two lanes of a place of forty, and the check went from land to land for ever) in its street as the towns set it; else beside the place
                for (int m = 0; m < 6 && r.store == null && p != null; m++) {
                    r.store = Land.find(l, q, "store", p, 4, 28, 6 + 4 * m);
                    r.store = r.store != null || m < 3 ? r.store : Land.find(l, q, "store", p, 28, 60, 6 + 4 * m);
                }
                if (r.store == null) {
                    r.forced.forEach(c -> l.setChunkForced(c.x, c.z, false));
                    r.forced.clear();
                    Realms.LOG.info("PLUNDER-NO-PLACE {\"at\":\"{}\",\"plan\":\"{}\",\"why\":\"{}\"}", r.center.toShortString(), p == null ? "none" : p.w + "x" + p.d, Land.why());
                    if (++r.places > 12) {
                        r.failed.add("no place for the store in " + r.places + " lands");
                        end(r);
                        return;
                    }
                    r.tries++;
                    to(r, 0, now);
                    return;
                }
                r.store.plan = "store";
                r.work = new Works(l, q, r.store, p);
                to(r, 2, now);
            }
            case 2 -> {
                if (!r.work.work(l, r.realm, 700, false)) {
                    if (t > 6000) {
                        r.failed.add("the store was not built");
                        end(r);
                    }
                    return;
                }
                r.store.done = true;
                r.realm.lots.add(r.store);
                Realms.get(l).all().add(r.realm);
                int n = 0;
                for (int cx = r.store.x >> 4; cx <= r.store.x + r.store.w >> 4; cx++) {
                    for (int cz = r.store.z >> 4; cz <= r.store.z + r.store.d >> 4; cz++) {
                        for (var be : List.copyOf(l.getChunk(cx, cz).getBlockEntities().values())) {
                            if (be instanceof RandomizableContainerBlockEntity c && r.store.box(0).isInside(c.getBlockPos())) {
                                c.setLootTable(null);
                                c.clearContent();
                                c.setItem(0, new ItemStack(Items.WHEAT, 64));
                                c.setItem(1, new ItemStack(Items.IRON_INGOT, 32));
                                c.setItem(2, new ItemStack(Items.OAK_LOG, 48));
                                c.setItem(3, new ItemStack(Items.DIAMOND_SWORD));       // (nothing for them)
                                n++;
                            }
                        }
                    }
                }
                r.told.append("chests ").append(n).append('/').append(Booty.chests(l, r.realm.id).size());
                r.before = count(r, Items.WHEAT) + count(r, Items.IRON_INGOT) + count(r, Items.OAK_LOG);
                for (int i = 0; i < 14; i++) {
                    Entity m = i < 10 ? EntityType.VILLAGER.create(l) : BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard")).create(l);
                    int x = r.center.getX() + l.random.nextInt(21) - 10, z = r.center.getZ() + l.random.nextInt(21) - 10;
                    if (m instanceof Mob q) {
                        q.moveTo(x + .5, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z + .5, 0, 0);
                        q.finalizeSpawn(l, l.getCurrentDifficultyAt(q.blockPosition()), MobSpawnType.EVENT, null);
                        q.setPersistenceRequired();
                        l.addFreshEntity(q);
                        (i < 10 ? r.folk : r.men).add(q);
                    }
                }
                to(r, 3, now);
            }
            case 3 -> {                                                 // how heavy the place is by itself; then she comes
                if (t < 300) {
                    return;
                }
                r.without = r.sum / 1.0E6 / r.count;
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 1000);
                // (r118, seen: a village of the world's own stood beside the land of the trial, and its guards beat the ship off before she had landed anybody; or she went after them and out of the land that was awake)
                l.getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(r.center).inflate(200), x -> !r.folk.contains(x) && !r.men.contains(x)).forEach(Entity::discard);
                List<SkyShip> s = SkyRaid.begin(l, r.center, 40, r.realm.id, "試しの村", List.of("dark"), null, null);
                if (s.isEmpty()) {
                    r.failed.add("no ship came");
                    end(r);
                    return;
                }
                r.ship = s.get(0);
                to(r, 4, now);
            }
            case 4 -> {
                String at = r.ship.told();
                if (at != null) {
                    String phase = at.substring(0, at.indexOf('/'));
                    if (!phase.equals(r.last)) {
                        r.last = phase;
                        r.phases += phase + "@" + t / 20 + " ";
                    }
                    if (!phase.equals("GONE")) {
                        r.told.setLength(0);
                        r.told.append(at);
                    }
                }
                if (!r.ship.isRemoved() && t < 7000) {
                    return;
                }
                int left = count(r, Items.WHEAT) + count(r, Items.IRON_INGOT) + count(r, Items.OAK_LOG), swords = count(r, Items.DIAMOND_SWORD), alive = (int) r.folk.stream().filter(Entity::isAlive).count();
                Realms.LOG.info("PLUNDER-ONE {\"phases\":\"{}\",\"told\":\"{}\",\"goods\":{},\"left\":{},\"swords\":{},\"folk\":{},\"guards\":{},\"seconds\":{},\"msWithout\":{},\"ms\":{}}", r.phases.trim(), r.told, r.before, left, swords,
                    alive, r.men.stream().filter(Entity::isAlive).count(), t / 20, f(r.without), f(r.sum / 1.0E6 / r.count));
                if (!r.phases.contains("PLUNDERS") || !r.phases.contains("GONE")) {
                    r.failed.add("she did not do what she came for: " + r.phases);
                }
                if (left >= r.before) {
                    r.failed.add("nothing was taken");
                }
                if (alive < 9) {
                    StringBuilder by = new StringBuilder();
                    for (Entity x : r.folk) {
                        if (!x.isAlive()) {
                            String why = DIED.getOrDefault(x.getUUID(), String.valueOf(x.getRemovalReason()));
                            by.append(' ').append(why.replace('"', '\'')).append('@').append(x.blockPosition().toShortString());
                        }
                    }
                    r.failed.add("villagers hurt: " + alive + " of 10 left:" + by);
                }
                if (!r.ship.isRemoved()) {
                    r.failed.add("she did not go");
                    gone(r.ship);
                }
                // the second is shot down with what she has
                List<SkyShip> s = SkyRaid.begin(l, r.center, 40, r.realm.id, "試しの村", List.of("dark_ash"), null, null);
                r.ship = s.isEmpty() ? null : s.get(0);
                if (r.ship == null) {
                    r.failed.add("no second ship");
                    to(r, 7, now);
                    return;
                }
                r.hull = r.ship.life();
                r.ward = r.ship.ward.left();
                to(r, 5, now);
            }
            case 5 -> {                                                 // blow after blow: the ward first
                if (t % 4 != 0) {
                    return;
                }
                boolean stood = r.ship.ward.stands();
                Mob by = r.men.stream().filter(Entity::isAlive).findFirst().orElse(null);
                Entity skin = r.ship.skin(r.ship.position().add(0, -20, 0));
                skin.hurt(by == null ? l.damageSources().generic() : l.damageSources().mobAttack(by), 60F);
                if (stood && r.ship.life() < r.hull) {
                    r.failed.add("the hull was hurt behind a ward that stood: " + r.ship.life());
                    r.hull = 0;
                }
                if (stood && !r.ship.ward.stands()) {
                    r.told.setLength(0);
                    r.told.append("ward gone after ").append(r.ship.ward.took).append(" blows; ");
                    r.broke++;
                }
                if (!r.ship.ward.stands() && r.ship.life() < r.ship.most() * .9F || t > 2000) {
                    if (r.broke == 0) {
                        r.failed.add("the ward never broke");
                    }
                    to(r, 6, now);
                }
            }
            case 6 -> {                                                 // does it stand up again; then her end, and what is left of her
                if (t < 520) {
                    if (t == 440) {
                        r.told.append("again ").append((int) r.ship.ward.left()).append("; ");
                        if (!r.ship.ward.stands()) {
                            r.failed.add("the ward did not come back");
                        }
                    }
                    return;
                }
                if (!r.ship.isRemoved()) {
                    if (t % 2 == 0) {
                        r.ship.skin(r.ship.position()).hurt(l.damageSources().generic(), 4000F);
                    }
                    r.wheat = r.ship.getBlockX();
                    r.tries = r.ship.getBlockZ();
                    if (t > 6000) {
                        r.failed.add("she does not come down");
                        gone(r.ship);
                    }
                    return;
                }
                int chests = 0, things = 0;
                for (int cx = r.wheat - 24 >> 4; cx <= r.wheat + 24 >> 4; cx++) {
                    for (int cz = r.tries - 24 >> 4; cz <= r.tries + 24 >> 4; cz++) {
                        for (var be : l.getChunk(cx, cz).getBlockEntities().values()) {
                            if (be instanceof ChestBlockEntity c && c.getLootTable() == null && c.countItem(Items.EMERALD) > 0) {
                                chests++;
                                for (int i = 0; i < c.getContainerSize(); i++) {
                                    things += c.getItem(i).getCount();
                                }
                            }
                        }
                    }
                }
                Realms.LOG.info("PLUNDER-TWO {\"told\":\"{}\",\"chests\":{},\"things\":{}}", r.told, chests, things);
                if (chests == 0) {
                    r.failed.add("no chest where she fell");
                }
                l.getEntitiesOfClass(ItemEntity.class, new AABB(r.center).inflate(150, 100, 150)).forEach(Entity::discard);
                to(r, 7, now);
            }
            case 7 -> {                                                 // the kingdom's carrier against what flies and a dark ship; shots of others burst on her ward
                r.ship = SkyFleet.launch(l, ShipPlan.CARRIER, Vec3.atCenterOf(r.center).add(0, 78, -70), 90, r.center, null);
                r.other = SkyFleet.launch(l, "dark", Vec3.atCenterOf(r.center).add(0, 78, 50), 90, r.center, null);
                for (int i = 0; i < 4; i++) {
                    Mob m = EntityType.PHANTOM.create(l);
                    m.moveTo(r.center.getX() + i * 6 - 9, r.center.getY() + 60, r.center.getZ() + 20, 0, 0);
                    var h = m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
                    h.setBaseValue(200);
                    m.setHealth(200);
                    m.setPersistenceRequired();
                    l.addFreshEntity(m);
                    r.beasts.add(m);
                }
                to(r, 8, now);
            }
            case 8 -> {
                List<SkyPlane> up = l.getEntitiesOfClass(SkyPlane.class, new AABB(r.center).inflate(300, 300, 300));
                r.planes = Math.max(r.planes, up.size());
                r.burst = Math.max(r.burst, r.ship.ward.burst + r.other.ward.burst);
                if (r.ship.landed > r.home) {
                    r.home = r.ship.landed;
                }
                boolean done = r.other.isRemoved() || r.other.order() == SkyShip.Order.LOST;
                if (t < 3600 && (!done || r.home == 0 || t < 1200)) {
                    return;
                }
                r.with = r.sum / 1.0E6 / r.count;
                long left = r.beasts.stream().filter(Entity::isAlive).count();
                Realms.LOG.info("PLUNDER-CARRIER {\"aloft\":{},\"started\":{},\"home\":{},\"lost\":{},\"burst\":{},\"beasts\":{},\"dark\":{},\"darkWard\":{},\"mine\":{},\"wardMine\":{},\"seconds\":{},\"ms\":{},\"msWithout\":{}}", r.planes, r.ship.started,
                    r.home, r.ship.planesLost, r.burst, left, (int) r.other.life(), (int) r.other.ward.left(), (int) r.ship.life(), (int) r.ship.ward.left(), t / 20, f(r.with), f(r.without));
                if (r.planes < 2) {
                    r.failed.add("no aircraft: " + r.planes);
                }
                if (r.home == 0) {
                    r.failed.add("none of her aircraft came home");
                }
                if (r.burst == 0) {
                    r.failed.add("no shot burst on a ward");
                }
                up.forEach(q -> Realms.LOG.info("PLUNDER-PLANE {\"dark\":{},\"told\":\"{}\"}", q.dark(), q.told()));
                r.beasts.forEach(Entity::discard);
                up.forEach(Entity::discard);
                gone(r.ship);
                gone(r.other);
                to(r, 9, now);
            }
            case 9 -> {                                                 // the great ones side by side, and a castle's ward
                if (t == 100) {
                    r.without = r.sum / 1.0E6 / r.count;
                    r.ship = SkyFleet.launch(l, ShipPlan.DARK_FORT, Vec3.atCenterOf(r.center).add(0, 110, 0), 0, r.center, null);
                    r.other = SkyFleet.launch(l, ShipPlan.DARK_CARRIER, Vec3.atCenterOf(r.center).add(70, 100, 0), 0, r.center, null);
                    CastleWard w = CastleWard.raise(l, new AABB(r.center).inflate(20, 10, 20), false, 400);
                    if (w == null) {
                        r.failed.add("no ward over the castle");
                    }
                    r.sum = r.count = 0;
                }
                if (t < 700) {
                    return;
                }
                Realms.LOG.info("PLUNDER-GREAT {\"fort\":\"{} men {} life {} ward {}\",\"carrier\":\"{} men {}\",\"ms\":{},\"msWithout\":{},\"wards\":{}}", r.ship.order(), r.ship.getPassengers().size(), (int) r.ship.life(), (int) r.ship.ward.left(),
                    r.other.order(), r.other.getPassengers().size(), f(r.sum / 1.0E6 / r.count), f(r.without), l.getEntitiesOfClass(CastleWard.class, new AABB(r.center).inflate(60)).size());
                if (r.ship.isRemoved() || r.other.isRemoved()) {
                    r.failed.add("a great ship is gone");
                }
                gone(r.ship);
                gone(r.other);
                end(r);
            }
            default -> end(r);
        }
    }

    private static String f(double v) {
        return String.format(java.util.Locale.ROOT, "%.2f", v);
    }

    private static int count(Run r, net.minecraft.world.item.Item what) {
        int n = 0;
        for (BlockPos p : Booty.chests(r.level, r.realm.id)) {
            n += r.level.getBlockEntity(p) instanceof RandomizableContainerBlockEntity c ? c.countItem(what) : 0;
        }
        return n;
    }

    private static void gone(SkyShip s) {
        if (s != null && !s.isRemoved()) {
            List.copyOf(s.getPassengers()).forEach(Entity::discard);
            s.discard();
        }
    }

    private static void end(Run r) {
        run = null;
        gone(r.ship);
        gone(r.other);
        r.folk.forEach(Entity::discard);
        r.men.forEach(Entity::discard);
        if (r.realm != null) {
            Realms.get(r.level).all().remove(r.realm);
        }
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        Realms.LOG.info("PLUNDER-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
