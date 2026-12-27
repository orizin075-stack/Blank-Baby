package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "works" (/oror workstest, WORKS-RESULT), the user: "クリエイトの施設見学して大体のアイテムを採掘生産できるように". How much of what there is can be made from what the land gives, mod by mod, and by what steps; do the works and the
 * quarry of each of the eleven countries find ground and stand whole; do the hands of one make what is asked for (and send back what they cannot); does the rig go down, and what does it bring up; what does it weigh.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WorksTest {
    public static volatile boolean resultLogged;
    private static final String[] ALL = {"folk", "folk_wa", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "folk_jungle", "dark", "dark_ash", "dark_ice"};
    private static final String[] ASK = {"minecraft:iron_pickaxe", "create:precision_mechanism", "minecraft:nether_star", "minecraft:diamond_chestplate", "create:brass_ingot"};
    private static final String[] TELL = {"minecraft:iron_ingot", "minecraft:bread", "minecraft:enchanting_table", "minecraft:netherite_ingot", "minecraft:beacon", "minecraft:elytra", "create:precision_mechanism", "create:mechanical_crafter",
        "create:track", "minecraft:tnt", "minecraft:piston", "minecraft:golden_apple", "superbwarfare:ak_47", "tacz:ammo", "irons_spellbooks:arcane_ingot", "minecraft:shulker_box"};
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int stage, at, tries, built;
        long since, t0, sum, count;
        Realm realm;
        Works work;
        Lot lot, pit;
        String kind = Factory.PLAN;
        int asked, blocks;
        double without;
        final List<Mob> folk = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>(), made = new ArrayList<>();
    }

    private WorksTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("workstest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            run.since = run.level.getGameTime();
            resultLogged = false;
            c.getSource().getServer().tickRateManager().requestGameToSprint(200000);
            return 1;
        })));
    }

    @SubscribeEvent
    public static void pre(ServerTickEvent.Pre e) {
        if (run != null) {
            run.t0 = System.nanoTime();
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        r.sum += System.nanoTime() - r.t0;
        r.count++;
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("WORKS", ex);
            r.failed.add("stage " + r.stage + ": " + ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void to(Run r, int stage, long now) {
        r.stage = stage;
        r.since = now;
        r.sum = r.count = 0;
    }

    private static Item item(String id) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        long t = now - r.since;
        switch (r.stage) {
            case 0 -> {                                                 // what can be made
                Makings m = Makings.of(l);
                if (m == null) {
                    if (t > 200000) {
                        r.failed.add("the reckoning never ended");
                        to(r, 1, now);
                    }
                    return;
                }
                int can = 0, all = 0;
                StringBuilder by = new StringBuilder();
                for (var e : m.census().entrySet()) {
                    can += e.getValue()[0];
                    all += e.getValue()[1];
                    if (e.getValue()[1] >= 40) {
                        by.append(e.getKey()).append(' ').append(e.getValue()[0]).append('/').append(e.getValue()[1]).append(", ");
                    }
                }
                Realms.LOG.info("WORKS-CAN {\"can\":{},\"of\":{},\"recipes\":{},\"unread\":{},\"land\":{},\"ms\":{},\"mods\":\"{}\"}", can, all, m.recipes, m.unread, m.land.size(), m.took, by);
                StringBuilder none = new StringBuilder();
                int n = 0;
                for (Item i : BuiltInRegistries.ITEM) {                  // of the game's own, what they cannot
                    if (BuiltInRegistries.ITEM.getKey(i).getNamespace().equals("minecraft") && !m.can(i) && !BuiltInRegistries.ITEM.getKey(i).getPath().endsWith("spawn_egg")) {
                        none.append(BuiltInRegistries.ITEM.getKey(i).getPath()).append(' ');
                        n++;
                    }
                }
                Realms.LOG.info("WORKS-CANNOT {\"many\":{},\"what\":\"{}\"}", n, none.toString().trim());
                for (String s : TELL) {
                    Item i = item(s);
                    Makings.Plan p = i == Items.AIR || !m.can(i) ? null : m.plan(i, 1);
                    Realms.LOG.info("WORKS-HOW {\"what\":\"{}\",\"labour\":{},\"batch\":{},\"steps\":{},\"raw\":\"{}\",\"way\":\"{}\"}", s, p == null ? -1 : (int) p.labour(), p == null ? 0 : Factory.batch(m, i), p == null ? 0 : p.steps().size(),
                        p == null ? i == Items.AIR ? "not in the pack" : "no way: " + m.why(i) : p.raw(), p == null ? "" : p.steps().stream().map(x -> x.how() + ":" + BuiltInRegistries.ITEM.getKey(x.out()).getPath() + "x" + x.many()).toList());
                }
                if (can < 2500) {
                    r.failed.add("only " + can + " of " + all + " things can be made");
                }
                for (String s : new String[] {"minecraft:iron_ingot", "minecraft:diamond_pickaxe", "create:brass_ingot", "create:precision_mechanism", "minecraft:bookshelf", "minecraft:rail"}) {
                    if (!m.can(item(s))) {
                        r.failed.add("no way to " + s + " (" + m.why(item(s)) + ")");
                    }
                }
                if (m.can(Items.NETHER_STAR) || m.can(Items.ELYTRA) || m.can(Items.BEDROCK)) {
                    r.failed.add("a way to what only the great ones give");
                }
                to(r, 1, now);
            }
            case 1 -> {                                                 // of each country, first the works, then the quarry
                if (r.at >= ALL.length) {
                    Realms.LOG.info("WORKS-BUILT {\"built\":{},\"of\":{}}", r.built, 2 * ALL.length);
                    land(r, "folk", now, 9);
                    to(r, 10, now);
                    return;
                }
                if (r.realm == null && !land(r, ALL[r.at], now, 6)) {
                    r.failed.add(ALL[r.at] + ": no land");
                    next(r, now);
                    return;
                }
                to(r, 2, now);
            }
            case 2 -> {
                if (t < 60 || !r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null)) {
                    return;
                }
                settle(l, r);
                for (String k : new String[] {Factory.PLAN, Quarry.PLAN}) {
                    Plan p = Plan.of(l, r.realm, k);
                    Lot o = null;
                    int miss = 0;
                    for (; miss < 8 && o == null && p != null; miss++) {
                        o = k.equals(Factory.PLAN) ? Factory.place(l, r.realm, p, miss) : Quarry.place(l, r.realm, p, miss);
                    }
                    if (o == null) {
                        r.failed.add(ALL[r.at] + ": no ground for the " + k);
                        continue;
                    }
                    o.plan = k;
                    Works w = new Works(l, r.realm, o, p);
                    for (int i = 0; i < 400 && !w.work(l, r.realm, 700, false); i++) {
                        // at once
                    }
                    o.done = true;
                    r.realm.lots.add(o);
                    int gone = 0;
                    for (Plan.Part q : p.parts) {
                        gone += l.getBlockState(p.at(q, o.turn, o.x, o.y, o.z)).is(q.state().getBlock()) ? 0 : 1;
                    }
                    if (k.equals(Factory.PLAN)) {
                        r.realm.works.survey(l, r.realm);
                        int n = r.realm.works.places.size(), cranks = r.realm.works.places.values().stream().mapToInt(x -> x.cranks.size()).sum();
                        Realms.LOG.info("WORKS-SITE {\"style\":\"{}\",\"what\":\"{}\",\"at\":\"{}\",\"miss\":{},\"missing\":{},\"of\":{},\"benches\":{},\"cranks\":{},\"desk\":{}}", ALL[r.at], k, o.middle().toShortString(), miss, gone, p.parts.size(), n, cranks,
                            r.realm.works.orders != null && r.realm.works.goods != null);
                        if (n < 10 || r.realm.works.orders == null || r.realm.works.goods == null) {
                            r.failed.add(ALL[r.at] + ": benches " + n + " " + r.realm.works.places.keySet());
                        }
                    } else {
                        Realms.LOG.info("WORKS-SITE {\"style\":\"{}\",\"what\":\"{}\",\"at\":\"{}\",\"miss\":{},\"missing\":{},\"of\":{}}", ALL[r.at], k, o.middle().toShortString(), miss, gone, p.parts.size());
                    }
                    if (gone > p.parts.size() / 40) {
                        r.failed.add(ALL[r.at] + ": " + k + " lacks " + gone + " of " + p.parts.size());
                    }
                    r.built++;
                }
                next(r, now);
            }
            case 10 -> {                                                // one town of twelve at work
                if (t < 60 || !r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null)) {
                    return;
                }
                settle(l, r);
                r.realm.store = 5000;
                r.realm.head = 16;
                for (String k : new String[] {Factory.PLAN, Quarry.PLAN}) {
                    Plan p = Plan.of(l, r.realm, k);
                    Lot o = null;
                    for (int miss = 0; miss < 8 && o == null && p != null; miss++) {
                        o = k.equals(Factory.PLAN) ? Factory.place(l, r.realm, p, miss) : Quarry.place(l, r.realm, p, miss);
                    }
                    if (o == null) {
                        r.failed.add("no ground for the town's " + k);
                        end(r);
                        return;
                    }
                    o.plan = k;
                    Works w = new Works(l, r.realm, o, p);
                    for (int i = 0; i < 400 && !w.work(l, r.realm, 700, false); i++) {
                        // at once
                    }
                    o.done = true;
                    r.realm.lots.add(o);
                    r.lot = k.equals(Factory.PLAN) ? o : r.lot;
                    r.pit = k.equals(Quarry.PLAN) ? o : r.pit;
                }
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 500);
                for (int i = 0; i < 14; i++) {
                    Mob m = EntityType.VILLAGER.create(l);
                    BlockPos at = Works.door(i < 9 ? r.lot : r.pit).offset(l.random.nextInt(7) - 3, 0, l.random.nextInt(7) - 3);
                    m.moveTo(at.getX() + .5, l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ()), at.getZ() + .5, 0, 0);
                    m.setPersistenceRequired();
                    m.getPersistentData().putUUID(Realms.KEY, r.realm.id);
                    l.addFreshEntity(m);
                    r.folk.add(m);
                }
                to(r, 11, now);
            }
            case 11 -> {
                if (t < 200) {
                    return;
                }
                if (t == 200) {
                    r.without = r.sum / 1.0E6 / r.count;
                    r.sum = r.count = 0;
                    r.blocks = Quarry.blocks;
                }
                if (!l.isDay()) {
                    l.setDayTime(l.getDayTime() / 24000 * 24000 + 24000 + 500);
                }
                if (now % 5 == 0) {
                    r.realm.works.tick(l, r.realm, now);
                    r.realm.pit.tick(l, r.realm, now);
                }
                r.realm.works.climb();
                r.realm.pit.climb();
                if (r.realm.works.orders != null && l.getBlockEntity(r.realm.works.orders) instanceof RandomizableContainerBlockEntity c && l.getBlockEntity(r.realm.works.goods) instanceof RandomizableContainerBlockEntity g) {
                    if (c.isEmpty() && (r.realm.works.order == null || r.realm.works.order.own)) {
                        if (r.asked > 0 && r.made.size() < r.asked) {
                            Item was = item(ASK[r.asked - 1]);
                            int n = 0, notes = 0;
                            for (int i = 0; i < g.getContainerSize(); i++) {
                                n += g.getItem(i).is(was) ? g.getItem(i).getCount() : 0;
                                notes += g.getItem(i).is(Items.PAPER) ? 1 : 0;
                            }
                            r.made.add(ASK[r.asked - 1] + "=" + (n - 1) + "@" + t / 20);
                            boolean cannot = was == Items.NETHER_STAR;
                            if (cannot != (n == 1) || notes == 0) {
                                r.failed.add(ASK[r.asked - 1] + ": " + n + " in the chest, " + notes + " notes");
                            }
                            g.clearContent();
                        }
                        if (r.asked < ASK.length) {
                            c.setItem(0, new ItemStack(item(ASK[r.asked++])));
                            c.setChanged();
                        }
                    }
                }
                boolean all = r.made.size() >= ASK.length && r.realm.pit.depth() >= 14;
                if (!all && t < 16000) {
                    return;
                }
                Realms.LOG.info("WORKS-DAY {\"made\":\"{}\",\"own\":{},\"refused\":{},\"depth\":{},\"dug\":{},\"pile\":\"{}\",\"seconds\":{},\"ms\":{},\"msWithout\":{}}", r.made, Factory.made, Factory.refused, r.realm.pit.depth(), Quarry.blocks - r.blocks,
                    r.realm.pile.entrySet().stream().sorted(Map.Entry.<Item, Integer>comparingByValue().reversed()).limit(14).map(x -> BuiltInRegistries.ITEM.getKey(x.getKey()).getPath() + " " + x.getValue()).toList(), t / 20,
                    String.format(java.util.Locale.ROOT, "%.2f", r.sum / 1.0E6 / r.count), String.format(java.util.Locale.ROOT, "%.2f", r.without));
                if (r.made.size() < ASK.length) {
                    r.failed.add("asked " + r.asked + ", done " + r.made + (r.realm.works.order == null ? "" : ", at " + (int) r.realm.works.order.done + " of " + (int) r.realm.works.order.all));
                }
                if (r.realm.pit.depth() < 8) {
                    r.failed.add("the quarry is " + r.realm.pit.depth() + " deep");
                }
                end(r);
            }
            default -> end(r);
        }
    }

    private static boolean land(Run r, String style, long now, int wide) {
        ServerLevel l = r.level;
        double least = Double.MAX_VALUE;
        BlockPos best = null;
        for (int far = 0; far < 5 && best == null; far++) {              // (the sea may lie there: then farther on)
            int cx = 52000 + r.at % 4 * 1400 + far * 6100, cz = 31000 + r.at / 4 * 1400 + far * 2300;
            for (int x = -500; x <= 500; x += 100) {
                for (int z = -500; z <= 500; z += 100) {
                    double w = Land.promise(l, cx + x, cz + z);
                    if (w >= 0 && w < least && !jp.oror.reborn.worldgen.Apart.near(l, cx + x, cz + z, 90)) {
                        least = w;
                        best = new BlockPos(cx + x, 70, cz + z);
                    }
                }
            }
        }
        if (best == null) {
            return false;
        }
        Realm q = new Realm(UUID.randomUUID(), style.startsWith("dark"), best);
        q.style = style;
        q.half = 14;
        q.store = 1.0E9;
        q.next = Realm.WORKS.size();
        q.settled = true;
        q.nextFound = q.nextBirth = Long.MAX_VALUE;
        r.realm = q;
        for (int a = -wide; a <= wide; a++) {
            for (int b = -wide; b <= wide; b++) {
                ChunkPos p = new ChunkPos((best.getX() >> 4) + a, (best.getZ() >> 4) + b);
                l.setChunkForced(p.x, p.z, true);
                r.forced.add(p);
            }
        }
        return true;
    }

    private static void settle(ServerLevel l, Run r) {
        BlockPos c = r.realm.center;
        int g = Land.ground(l, c.getX(), c.getZ());
        r.realm.center = c.atY(g == Land.WET || g == Land.BUILT ? l.getSeaLevel() + 1 : g);
        Lot castle = new Lot();
        castle.plan = "keep";
        castle.x = c.getX();
        castle.y = 60;
        castle.z = c.getZ();
        castle.w = castle.d = castle.h = 1;
        castle.done = true;
        r.realm.lots.add(castle);
    }

    private static void next(Run r, long now) {
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.forced.clear();
        r.realm = null;
        r.at++;
        to(r, 1, now);
    }

    private static void end(Run r) {
        run = null;
        if (r.realm != null) {
            r.realm.works.disband();
            r.realm.pit.disband();
        }
        r.folk.forEach(Entity::discard);
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        Realms.LOG.info("WORKS-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
