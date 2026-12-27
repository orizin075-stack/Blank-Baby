package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "workshop" (/oror workshop test, WORKSHOP-RESULT), the user: "CreateModとかも村人が使ったりできるようにしたいけど重いよね". The workshop of each of the eleven countries on natural land: does its wheel turn
 * in the water, does the press get the wheel's speed; in four of them the people of the place, with wheat, iron and stone in the chest: is it ground, pressed, mixed and baked by their hands, the cranks
 * still when nobody is at them; and what it costs: the server's tick with all eleven running, and the same with their machines taken out.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WorkshopTest {
    public static volatile boolean resultLogged;
    private static final String[] ALL = {"folk", "folk_wa", "folk_jungle", "dark", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "dark_ash", "dark_ice"};
    private static final int PEOPLED = 4, LONG = 7000, MEASURE = 500;
    private static Run run;

    private static final class Site {
        Realm realm;
        Lot lot;
        Works work;
        final List<Mob> people = new ArrayList<>();
        final List<BlockPos> machines = new ArrayList<>();
        final Map<Workshop.Job, Integer> made = new HashMap<>();
        float wheel, press, crank;
    }

    private static final class Run {
        ServerLevel level;
        int stage, n;
        long since, began, sum, count, from;
        double with, busy, without;
        final List<Site> sites = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
    }

    private WorkshopTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("workshop").then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            resultLogged = false;
            return 1;
        }))));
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
            Realms.LOG.error("WORKSHOP", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.stage) {
            case 0 -> {
                if (!Workshop.present()) {
                    r.failed.add("no Create in this pack");
                    end(r);
                    return;
                }
                for (int i = 0; i < ALL.length; i++) {
                    double least = Double.MAX_VALUE;
                    BlockPos best = null;
                    int cx = 26000 + i % 4 * 700, cz = 14000 + i / 4 * 700;
                    for (int x = -240; x <= 240; x += 80) {
                        for (int z = -240; z <= 240; z += 80) {
                            double w = Land.promise(l, cx + x, cz + z);
                            if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, cx + x, cz + z, 60)) {
                                least = w;
                                best = new BlockPos(cx + x, 70, cz + z);
                            }
                        }
                    }
                    if (best == null) {
                        r.failed.add("no land for " + ALL[i]);
                        continue;
                    }
                    Site s = new Site();
                    s.realm = new Realm(UUID.randomUUID(), ALL[i].startsWith("dark"), best);
                    s.realm.style = ALL[i];
                    s.realm.store = 1.0E9;
                    s.realm.next = Realm.WORKS.size();
                    s.realm.nextFound = s.realm.nextBirth = Long.MAX_VALUE;
                    r.sites.add(s);
                    for (int a = -3; a <= 3; a++) {
                        for (int b = -3; b <= 3; b++) {
                            ChunkPos p = new ChunkPos((best.getX() >> 4) + a, (best.getZ() >> 4) + b);
                            l.setChunkForced(p.x, p.z, true);
                            r.forced.add(p);
                        }
                    }
                }
                r.since = now;
                r.stage = 1;
            }
            case 1 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) && now - r.since > 60) {
                    r.stage = 2;
                } else if (now - r.since > 9000) {
                    r.failed.add("its land did not come");
                    end(r);
                }
            }
            case 2 -> {
                if (r.n >= r.sites.size()) {
                    r.stage = 3;
                    r.since = now;
                    return;
                }
                Site s = r.sites.get(r.n);
                if (s.work == null) {
                    int g = Land.ground(l, s.realm.center.getX(), s.realm.center.getZ());
                    s.realm.center = s.realm.center.atY(g == Land.WET || g == Land.BUILT ? l.getSeaLevel() + 1 : g);
                    Plan p = Plan.of(l, s.realm, "workshop");
                    for (int t = 0; t < 6 && s.lot == null && p != null; t++) {
                        s.lot = Land.find(l, s.realm, "workshop", p, 4, 28, 6 + 4 * t);
                    }
                    if (s.lot == null) {
                        r.failed.add("no ground for " + s.realm.style);
                        r.n++;
                        return;
                    }
                    s.lot.plan = "workshop";
                    s.work = new Works(l, s.realm, s.lot, p);
                }
                if (s.work.work(l, s.realm, 600, false)) {
                    s.lot.done = true;
                    s.realm.lots.add(s.lot);
                    Plan p = Plan.of(l, s.realm, "workshop");
                    for (Plan.Part q : p.parts) {
                        if (Workshop.id(q.state()).startsWith("create:")) {
                            s.machines.add(p.at(q, s.lot.turn, s.lot.x, s.lot.y, s.lot.z));
                        }
                    }
                    r.n++;
                }
            }
            case 3 -> {
                if (now - r.since < 260) {                              // the water has to come down the race, and the wheel looks at it every three seconds
                    return;
                }
                for (Site s : r.sites) {
                    int lost = 0;
                    StringBuilder what = new StringBuilder();
                    for (BlockPos b : s.machines) {
                        String id = Workshop.id(l.getBlockState(b));
                        if (!id.startsWith("create:")) {
                            lost++;
                            what.append(b.toShortString()).append(' ').append(id).append("; ");
                        }
                    }
                    s.wheel = speed(l, s, "large_water_wheel");
                    s.press = speed(l, s, "mechanical_press");
                    s.crank = speed(l, s, "hand_crank");
                    Realms.LOG.info("WORKSHOP-WHEEL {\"style\":\"{}\",\"at\":\"{}\",\"machines\":{},\"lost\":{},\"what\":\"{}\",\"wheel\":{},\"press\":{},\"crank\":{}}", s.realm.style, s.lot == null ? "-" : s.lot.middle().toShortString(),
                        s.machines.size(), lost, what.toString().trim(), s.wheel, s.press, s.crank);
                    if (s.lot == null) {
                        continue;
                    }
                    if (lost > 0) {
                        r.failed.add(s.realm.style + ": " + lost + " machines not there");
                    }
                    if (s.wheel == 0 || s.press == 0) {
                        r.failed.add(s.realm.style + ": the wheel stands");
                    }
                    if (s.crank != 0) {
                        r.failed.add(s.realm.style + ": a crank turns by itself");
                    }
                }
                r.sum = r.count = 0;
                r.stage = 4;
                r.since = now;
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 1000);
                l.getServer().tickRateManager().requestGameToSprint(LONG + 2 * MEASURE + 2000);
            }
            case 4 -> {                                                 // all eleven, nobody at the cranks
                if (now - r.since < MEASURE) {
                    return;
                }
                r.with = r.sum / 1.0E6 / r.count;
                for (int i = 0; i < Math.min(PEOPLED, r.sites.size()); i++) {
                    people(l, r.sites.get(i));
                }
                Workshop.MADE.clear();
                Workshop.baked = Workshop.turns = 0;
                r.sum = r.count = 0;
                r.began = now;
                r.stage = 5;
            }
            case 5 -> {
                boolean all = true;
                for (int i = 0; i < Math.min(PEOPLED, r.sites.size()); i++) {
                    Site s = r.sites.get(i);
                    if (s.lot == null) {
                        continue;
                    }
                    s.realm.head = 12;
                    s.realm.shop.climb();
                    if (now % 5 == 0) {
                        s.realm.shop.tick(l, s.realm, now);
                    }
                    all &= made(l, s, "create:wheat_flour", "create:dough", "minecraft:bread") >= 8 && made(l, s, "create:iron_sheet") >= 8 && made(l, s, "create:andesite_alloy") >= 4 && made(l, s, "minecraft:bread") > 0;
                }
                if (!all && now - r.began < LONG) {
                    return;
                }
                r.busy = r.sum / 1.0E6 / r.count;
                for (int i = 0; i < Math.min(PEOPLED, r.sites.size()); i++) {
                    Site s = r.sites.get(i);
                    if (s.lot == null) {
                        continue;
                    }
                    int flour = made(l, s, "create:wheat_flour", "create:dough", "minecraft:bread"), bread = made(l, s, "minecraft:bread"), plates = made(l, s, "create:iron_sheet"), alloy = made(l, s, "create:andesite_alloy");
                    Realms.LOG.info("WORKSHOP-MADE {\"style\":\"{}\",\"flour\":{},\"bread\":{},\"plates\":{},\"alloy\":{},\"parts\":{},\"seconds\":{},\"people\":\"{}\"}", s.realm.style, flour, bread, plates, alloy, Workshop.parts(l, s.realm, false),
                        (now - r.began) / 20, s.people.stream().map(m -> (m.isAlive() ? "" : "dead ") + m.blockPosition().toShortString()).toList());
                    if (flour < 8 || plates < 8 || alloy < 4 || bread < 1) {
                        r.failed.add(s.realm.style + ": flour " + flour + " bread " + bread + " plates " + plates + " alloy " + alloy);
                    }
                    if (s.people.stream().anyMatch(m -> !m.isAlive())) {
                        r.failed.add(s.realm.style + ": one of them died");
                    }
                    s.realm.shop.disband();
                    s.people.forEach(Entity::discard);
                }
                r.stage = 6;
                r.since = now;
            }
            case 6 -> {
                if (now - r.since == 60) {
                    for (Site s : r.sites) {
                        if (s.lot != null && speed(l, s, "hand_crank") != 0) {
                            r.failed.add(s.realm.style + ": the cranks went on after them");
                        }
                        for (BlockPos b : s.machines) {
                            l.setBlock(b, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_SUPPRESS_DROPS);
                        }
                    }
                }
                if (now - r.since == 200) {
                    r.sum = r.count = 0;
                }
                if (now - r.since < 200 + MEASURE) {
                    return;
                }
                r.without = r.sum / 1.0E6 / r.count;
                Realms.LOG.info(String.format(java.util.Locale.ROOT, "WORKSHOP-WEIGHT {\"workshops\":%d,\"machines\":%d,\"idleMs\":%.3f,\"workingMs\":%.3f,\"withoutMs\":%.3f,\"eachMs\":%.4f}", r.sites.size(),
                    r.sites.stream().mapToInt(s -> s.machines.size()).sum(), r.with, r.busy, r.without, (r.with - r.without) / Math.max(1, r.sites.size())));
                end(r);
            }
            default -> {
            }
        }
    }

    /** Eight of them before the hall, and in its first chest what the machines take. */
    private static void people(ServerLevel l, Site s) {
        if (s.lot == null) {
            return;
        }
        s.realm.store = 100;
        List<RandomizableContainerBlockEntity> chests = Keeper.chests(l, s.realm);
        if (!chests.isEmpty()) {
            RandomizableContainerBlockEntity c = chests.get(0);
            for (ItemStack st : List.of(new ItemStack(Items.WHEAT, 32), new ItemStack(Items.IRON_INGOT, 24), new ItemStack(Items.ANDESITE, 16), new ItemStack(Items.IRON_NUGGET, 16))) {
                net.minecraft.world.level.block.entity.HopperBlockEntity.addItem(null, c, st, null);
            }
        }
        BlockPos at = Works.door(s.lot);
        for (int i = 0; i < 8; i++) {
            Mob m = s.realm.dark ? EntityType.VINDICATOR.create(l) : EntityType.VILLAGER.create(l);
            BlockPos q = at;
            for (int t = 0; t < 40; t++) {
                BlockPos o = at.offset(l.random.nextInt(13) - 6, 0, l.random.nextInt(13) - 6);
                int g = Land.ground(l, o.getX(), o.getZ());
                BlockPos up = new BlockPos(o.getX(), g + 1, o.getZ());
                if (g != Land.WET && g != Land.BUILT && Math.abs(g - at.getY()) < 4 && Keeper.free(l, up)) {
                    q = up;
                    break;
                }
            }
            m.moveTo(q.getX() + .5, q.getY(), q.getZ() + .5, 0, 0);
            m.setPersistenceRequired();
            m.getPersistentData().putUUID(Realms.KEY, s.realm.id);
            l.addFreshEntity(m);
            s.people.add(m);
        }
    }

    private static int made(ServerLevel l, Site s, String... of) {
        List<String> want = List.of(of);
        int n = 0;
        for (RandomizableContainerBlockEntity c : Keeper.chests(l, s.realm)) {
            for (int i = 0; i < c.getContainerSize(); i++) {
                ItemStack st = c.getItem(i);
                n += !st.isEmpty() && want.contains(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(st.getItem()).toString()) ? st.getCount() : 0;
            }
        }
        return n;
    }

    /** How fast that machine turns (Create's own reckoning); 0: it stands, or is not there. */
    private static float speed(ServerLevel l, Site s, String what) {
        float most = 0;
        for (BlockPos b : s.machines) {
            BlockEntity be = Workshop.id(l.getBlockState(b)).equals("create:" + what) ? l.getBlockEntity(b) : null;
            if (be != null) {
                try {
                    most = Math.max(most, Math.abs((float) be.getClass().getMethod("getSpeed").invoke(be)));
                } catch (ReflectiveOperationException ex) {
                    Realms.LOG.error("WORKSHOP", ex);
                }
            }
        }
        return most;
    }

    private static void end(Run r) {
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.sites.forEach(s -> s.people.forEach(Entity::discard));
        run = null;
        Realms.LOG.info("WORKSHOP-RESULT {\"built\":{},\"failed\":\"{}\",\"pass\":{}}", r.sites.stream().filter(s -> s.lot != null).count(), String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
