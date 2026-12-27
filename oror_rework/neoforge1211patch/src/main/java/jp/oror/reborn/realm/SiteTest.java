package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import jp.oror.reborn.ci.WorldShot;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.pathfinder.Path;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * CI check "sites" (/oror sites test, SITES-RESULT), the user: "実際にきちんと入るか確かめてあと地形に合わせて生成されるようにして". For each of the ten countries a stretch of its own land that is
 * not flat; there its castle, its houses and its towers are sited and built as a growing town sites and builds them. Of each building: does it stand on something everywhere, and can one
 * walk from the middle of the town to its door and in? Pictures of all ten are taken.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SiteTest {
    public static volatile boolean resultLogged;
    /** (r114) As a town grows: its gates and walls, then the castle without them, which has to be reached through a gate. */
    private static final String[] WHAT = {"square", "gate:0", "gate:1", "gate:2", "gate:3", "corner:0", "corner:1", "corner:2", "corner:3", "run:0", "run:1", "run:2", "run:3", "keep", "home_3", "tavern", "barracks", "tower", "home_2", "forge", "workshop", "store", "home_1", "home_2", "bastion", "battery", "skydock", "clear:1"};
    /** (keeps) Only what tells whether there is ground for a castle and a way to it. */
    private static final String[] FOR_KEEPS = {"square", "gate:0", "gate:1", "gate:2", "gate:3", "corner:0", "corner:1", "corner:2", "corner:3", "run:0", "run:1", "run:2", "run:3", "keep"};
    /** (castlewar) What stands when the castle is fought for. */
    private static final String[] FOR_WAR = {"square", "keep", "home_3", "tavern", "tower", "home_2"};
    private static Run run;

    private static final class Run {
        ServerLevel level;
        final List<Style> styles = new ArrayList<>(Style.ALL.values());
        int at = -1, stage, tries, ring, n;
        long since;
        Realm realm;
        BlockPos from;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
        int built, wanted, floating, unreached;
        Works work;
        Lot lot;
        String ended = "";
        // the castle's war
        boolean war, drakes;
        double near;
        Drakes raid;
        String[] what = WHAT;
        CastleWar.Siege siege;
        int fought, held;
        long next;
        int look;
    }

    private SiteTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("sites").then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            quiet(run.level, true);
            resultLogged = false;
            return 1;
        }).then(Commands.argument("lands", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(c -> {
            // (sitesa, sitesb, sitesc) some of the countries, each on the land it has in the whole test: three runs beside one another in place of a long one
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            quiet(run.level, true);
            List<String> lands = List.of(com.mojang.brigadier.arguments.StringArgumentType.getString(c, "lands").split(" "));
            run.styles.removeIf(x -> !lands.contains(x.id()));
            resultLogged = false;
            return 1;
        }))).then(Commands.literal("keeps").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            run.what = FOR_KEEPS;
            quiet(run.level, true);
            resultLogged = false;
            return 1;
        })).then(Commands.literal("war").requires(s -> s.hasPermission(2)).then(Commands.argument("lands", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(c -> {
            // (r114, "castlewar") each of these countries' castles on its own land, its men in it, an army before it; the first of them once more without its men: it has to fall
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            run.war = true;
            run.what = FOR_WAR;
            List<String> lands = List.of(com.mojang.brigadier.arguments.StringArgumentType.getString(c, "lands").split(" "));
            run.styles.removeIf(x -> !lands.contains(x.id()));
            resultLogged = false;
            return 1;
        }))).then(Commands.literal("drakes").requires(s -> s.hasPermission(2)).then(Commands.argument("lands", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(c -> {
            // (castledrake) the same, and four wild dragons come at each from behind
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            run.war = run.drakes = true;
            run.what = new String[] {"square", "keep"};
            List<String> lands = List.of(com.mojang.brigadier.arguments.StringArgumentType.getString(c, "lands").split(" "));
            run.styles.removeIf(x -> !lands.contains(x.id()));
            resultLogged = false;
            return 1;
        })))));
    }

    /** (r114, seen: holes of seventy blocks under a castle's edge, each time in another country's) no creepers and no guns that fire at them while it is looked at what was built on what. */
    private static void quiet(ServerLevel l, boolean on) {
        l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_DOMOBSPAWNING).set(!on, l.getServer());
        l.getGameRules().getRule(net.minecraft.world.level.GameRules.RULE_MOBGRIEFING).set(!on, l.getServer());
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("SITES", ex);
            r.failed.add((r.at < 0 ? "-" : r.styles.get(r.at).id()) + " " + ex.getClass().getSimpleName());
            next(r);
        }
    }

    /** The town and its castle. */
    private static BoundingBox box(Realm m) {
        BlockPos c = m.center;
        BoundingBox b = new BoundingBox(c.getX() - m.half - 8, c.getY() - 4, c.getZ() - m.half - 8, c.getX() + m.half + 8, c.getY() + 40, c.getZ() + m.half + 8);
        Lot k = m.castle();
        return k == null ? b : new BoundingBox(Math.min(b.minX(), k.x - 14), Math.min(b.minY(), k.y - 4), Math.min(b.minZ(), k.z - 14), Math.max(b.maxX(), k.x + k.w + 14), Math.max(b.maxY(), k.y + k.h + 2), Math.max(b.maxZ(), k.z + k.d + 14));
    }

    private static void next(Run r) {
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        r.forced.clear();
        r.stage = 0;
        r.work = null;
        if (r.realm != null) {
            CastleWar.TRIED.remove(r.realm);
            CastleWar.LIVE.remove(r.realm.id);
        }
        r.realm = null;
        r.siege = null;
        r.n = 0;
        if (++r.at >= r.styles.size()) {
            run = null;
            if (!r.war) {
                quiet(r.level, false);
            }
            if (r.war && r.held * 2 < r.styles.size()) {                // with nobody of the players there the castle holds more often than not
                r.failed.add("only " + r.held + " held of " + r.styles.size());
            }
            Realms.LOG.info((r.war ? "CASTLEWAR" : "SITES") + "-RESULT {\"built\":{},\"wanted\":{},\"floating\":{},\"unreached\":{},\"failed\":\"{}\",\"pass\":{}}", r.built, r.wanted, r.floating, r.unreached, String.join("; ", r.failed), r.failed.isEmpty());
            resultLogged = true;
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        if (r.at < 0) {
            next(r);
            return;
        }
        Style s = r.styles.get(r.at);
        switch (r.stage) {
            case 0 -> {
                r.from = new BlockPos(3000 * (new ArrayList<>(Style.ALL.values()).indexOf(s) + 1), 64, -9000);
                r.ring = 0;
                r.stage = 1;
            }
            case 1 -> {
                // land of its own kind that rises and falls eight to twenty-two blocks over the town
                long t0 = System.nanoTime();
                var gen = l.getChunkSource().getGenerator();
                var rnd = l.getChunkSource().randomState();
                UUID id = new UUID(0, 0);
                while (System.nanoTime() - t0 < 30_000_000L) {
                    int k = r.ring++, a = (int) (Math.sqrt(k) * 90);
                    double way = k * 2.399963;
                    int x = r.from.getX() + (int) (Math.cos(way) * a), z = r.from.getZ() + (int) (Math.sin(way) * a);
                    String is = Style.at(l, new BlockPos(x, 80, z), s.dark(), id);
                    boolean plain = !s.dark() && List.of("folk", "folk_wa", "folk_heian", "folk_kara").contains(s.id());
                    if (r.ring < 6000 && !(plain ? List.of("folk", "folk_wa", "folk_heian", "folk_kara").contains(is) : is.equals(s.id()))) {
                        continue;
                    }
                    int lo = 999, hi = -999, mid = 0;
                    for (int i = -2; i <= 2 && lo > l.getSeaLevel(); i++) {
                        for (int j = -2; j <= 2; j++) {
                            int h = gen.getBaseHeight(x + i * 34, z + j * 34, Heightmap.Types.OCEAN_FLOOR_WG, l, rnd);
                            lo = Math.min(lo, h);
                            hi = Math.max(hi, h);
                            mid = i == 0 && j == 0 ? h : mid;
                        }
                    }
                    if (lo <= l.getSeaLevel() || hi - lo < 8 || hi - lo > (r.ring < 6000 ? 22 : 40)) {
                        if (r.ring > 9000) {
                            r.failed.add(s.id() + " no land");
                            next(r);
                            return;
                        }
                        continue;
                    }
                    // (r114: a town of the ice stood among crags, half its houses found no ground) hills, not cliffs: from one point to the next fourteen blocks on seldom more than six up or down
                    int[][] hs = new int[12][12];
                    int crag = 0;
                    for (int i = 0; i < 12; i++) {
                        for (int j = 0; j < 12; j++) {
                            hs[i][j] = gen.getBaseHeight(x + i * 14 - 77, z + j * 14 - 77, Heightmap.Types.OCEAN_FLOOR_WG, l, rnd);
                            crag += i > 0 && Math.abs(hs[i][j] - hs[i - 1][j]) > 6 ? 1 : 0;
                            crag += j > 0 && Math.abs(hs[i][j] - hs[i][j - 1]) > 6 ? 1 : 0;
                        }
                    }
                    if (crag > 26 && r.ring < 6000) {
                        continue;
                    }
                    Realms.LOG.info("SITE-LAND {\"style\":\"{}\",\"at\":\"{}, {}, {}\",\"from\":{},\"to\":{},\"looked\":{}}", s.id(), x, mid, z, lo, hi, r.ring);
                    r.realm = new Realm(UUID.randomUUID(), s.dark(), new BlockPos(x, mid, z));
                    r.realm.style = s.id();
                    r.realm.store = 1.0E9;
                    r.realm.next = Realm.WORKS.indexOf("keep") + 1;
                    for (int i = -10; i <= 10; i++) {
                        for (int j = -10; j <= 10; j++) {               // (the castle's own land comes when it has found its place)
                            ChunkPos p = new ChunkPos((x >> 4) + i, (z >> 4) + j);
                            l.setChunkForced(p.x, p.z, true);
                            r.forced.add(p);
                        }
                    }
                    r.since = now;
                    r.stage = 2;
                    return;
                }
            }
            case 2 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) && now - r.since > 60) {
                    // (r114, seen from above: a fortress of the illagers stood in the middle of a town of the test's, and its houses found no ground) other land, where nothing of anybody's stands
                    int stands = 0, all = 0;
                    for (int x = -r.realm.half; x <= r.realm.half; x += 6) {
                        for (int z = -r.realm.half; z <= r.realm.half; z += 6, all++) {
                            stands += Land.ground(l, r.realm.center.getX() + x, r.realm.center.getZ() + z) == Land.BUILT ? 1 : 0;
                        }
                    }
                    if (stands * 12 > all && r.ring < 9000) {
                        Realms.LOG.info("SITE-TAKEN {\"style\":\"{}\",\"at\":\"{}\",\"built\":{},\"of\":{}}", s.id(), r.realm.center.toShortString(), stands, all);
                        r.forced.forEach(p -> l.setChunkForced(p.x, p.z, false));
                        r.forced.clear();
                        r.realm = null;
                        r.stage = 1;
                        return;
                    }
                    int g = Land.ground(l, r.realm.center.getX(), r.realm.center.getZ());
                    if (g != Land.WET && g != Land.BUILT) {
                        r.realm.center = r.realm.center.atY(g);
                    }
                    r.stage = 3;
                } else if (now - r.since > 6000) {
                    r.failed.add(s.id() + " its land did not come");
                    next(r);
                }
            }
            case 3 -> {
                if (r.work != null) {
                    if (r.work.work(l, r.realm, 900, false)) {
                        look(r, s);
                        r.work = null;
                    }
                    return;
                }
                if (r.n >= r.what.length) {
                    BlockPos c = r.realm.center;
                    if (r.war) {
                        r.realm.settled = true;
                        CastleWar.TRIED.add(r.realm);
                        r.stage = 4;
                        r.since = now;
                        r.next = now + 200;
                        return;
                    }
                    r.work = r.what == FOR_KEEPS ? null : Infill.finish(l, r.realm);                 // (r114, "余白多すぎん") what is bare between them
                    if (r.work != null) {
                        r.lot = r.work.lot();
                        return;
                    }
                    Realms.LOG.info("SITE-FILLED {\"style\":\"{}\",\"gardens\":{},\"nooks\":{},\"minis\":{}}", s.id(), r.realm.lots.stream().filter(q -> q.plan.startsWith("garden")).count(),
                        r.realm.lots.stream().filter(q -> q.plan.startsWith("nook")).count(), r.realm.lots.stream().filter(q -> q.plan.startsWith("mini")).count());
                    WorldShot.take(l, "site_" + s.id(), box(r.realm), 2);
                    next(r);
                    return;
                }
                String w = r.what[r.n++], name = w.replaceAll(":.*", "");
                if (Lot.bare(w)) {
                    Lot run = new Lot();
                    run.plan = w;
                    run.x = r.realm.center.getX();
                    run.y = r.realm.center.getY();
                    run.z = r.realm.center.getZ();
                    run.w = run.h = run.d = 1;
                    r.lot = run;
                    r.work = new Works(l, r.realm, run, null);
                    return;
                }
                if (w.equals("square")) {
                    Lot mid = new Lot();
                    mid.plan = w;
                    Plan q = Plan.of(l, r.realm, w);
                    mid.w = q.w;
                    mid.h = q.h;
                    mid.d = q.d;
                    mid.x = r.realm.center.getX() - q.w / 2;
                    mid.y = r.realm.center.getY();
                    mid.z = r.realm.center.getZ() - q.d / 2;
                    r.lot = mid;
                    r.work = new Works(l, r.realm, mid, q);
                    return;
                }
                if (name.equals("keep")) {                              // as Realms goes about it: the great one twice, then the lesser
                    r.realm.tries = r.look;
                    r.realm.grand = r.look < 2 && Plan.grand(l, r.realm);
                    Plan q = Plan.of(l, r.realm, name);
                    Lot k = q == null ? null : Realms.site(l, r.realm, q);
                    if (k == null && (r.realm.keepSide > 0 || ++r.look < 4)) {
                        r.n--;
                        return;
                    }
                    r.look = 0;
                    r.wanted++;
                    if (k == null) {
                        r.failed.add(s.id() + " no ground for " + w);
                        return;
                    }
                    if (!r.realm.grand) {
                        Realms.LOG.info("SITE-SMALL {\"style\":\"{}\",\"why\":\"no ground for the great castle\"}", s.id());
                    }
                    k.plan = w;
                    r.lot = k;
                    BlockPos c = r.realm.center;
                    for (int i = Math.min(c.getX() - 80, k.x - 70) >> 4; i <= Math.max(c.getX() + 80, k.x + k.w + 70) >> 4; i++) {
                        for (int j = Math.min(c.getZ() - 80, k.z - 70) >> 4; j <= Math.max(c.getZ() + 80, k.z + k.d + 70) >> 4; j++) {
                            ChunkPos o = new ChunkPos(i, j);
                            if (!r.forced.contains(o)) {
                                l.setChunkForced(i, j, true);
                                r.forced.add(o);
                            }
                        }
                    }
                    r.since = now;
                    r.stage = 5;
                    return;
                }
                Plan p = Plan.of(l, r.realm, name);
                int side = w.charAt(w.length() - 1) - '0';
                r.wanted++;
                Lot lot = null;
                Land.why();
                for (int t = 0; t < (name.equals("skydock") ? 10 : 4) && lot == null; t++) {       // (as often as they look for it in a realm: SkyDock.wantsDock)
                    r.realm.tries = Math.min(t, 3);
                    lot = p == null ? null : name.equals("gate") ? Realms.edge(l, r.realm, p, w, new int[] {0, r.realm.half, 0, -r.realm.half}[side], new int[] {-r.realm.half, 0, r.realm.half, 0}[side], new int[] {2, 3, 0, 1}[side], 16)
                        : name.equals("corner") ? Realms.edge(l, r.realm, p, w, side == 1 || side == 2 ? r.realm.half : -r.realm.half, side >= 2 ? r.realm.half : -r.realm.half, side < 2 ? 0 : 2, 18)
                        : name.equals("battery") ? Battery.place(l, r.realm, p, t) : name.equals("skydock") ? SkyDock.place(l, r.realm, p, t) : name.equals("bastion") || name.equals("field") ? Land.find(l, r.realm, w, p, 12, r.realm.half + 16, 6 + 2 * t) : Realms.street(l, r.realm, w, p, 6 + 2 * t, 12, r.realm.half + 16, 6 + 2 * t);
                }
                for (int t = 2; t < 5 && lot == null && p != null && !Land.edge(w) && !List.of("tower", "battery", "bastion", "field", "skydock").contains(name); t++) {
                    lot = Realms.before(l, r.realm, w, p, t);           // (as Realms does: no room within the wall, before it)
                }
                if (lot == null) {
                    Realms.LOG.info("SITE {\"style\":\"{}\",\"what\":\"{}\",\"none\":true,\"why\":\"{}\"}", s.id(), w, Land.why());
                    if (!name.equals("gate") && !name.equals("corner")) {
                        r.failed.add(s.id() + " no ground for " + w);
                    }
                    return;
                }
                lot.plan = w;
                r.lot = lot;
                r.work = new Works(l, r.realm, lot, p);
                r.ended = Terrace.ended;
            }
            case 4 -> war(r, s, now);
            case 5 -> {
                if (r.forced.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null)) {
                    r.work = new Works(l, r.realm, r.lot, Plan.of(l, r.realm, "keep"));
                    r.stage = 3;
                } else if (now - r.since > 6000) {
                    r.failed.add(s.id() + " its castle's land did not come");
                    next(r);
                }
            }
            default -> next(r);
        }
    }

    /** Its men have taken their places: the army comes. Then once more, for the first of them, with nobody on the walls. */
    private static void war(Run r, Style s, long now) {
        CastleWar.Castle c = CastleWar.of(r.level, r.realm);
        if (c == null) {
            r.failed.add(s.id() + " no castle to fight for");
            next(r);
            return;
        }
        if (r.drakes) {
            if (r.raid == null) {
                if (now < r.next + 200) {
                    return;
                }
                r.built++;
                r.raid = Drakes.begin(c, now);
            }
            String how = r.raid.step(now);
            if (how != null) {
                if (how.isEmpty()) {
                    r.held++;
                } else {
                    r.failed.add(s.id() + " " + how);
                }
                r.raid = null;
                next(r);
            }
            return;
        }
        if (r.siege == null) {
            if (now < r.next) {
                return;
            }
            if (r.fought == 0 && c.men.size() < 6) {
                r.failed.add(s.id() + " only " + c.men.size() + " men");
            }
            r.built++;
            r.siege = CastleWar.begin(c, now);
            r.near = 999;
            return;
        }
        if (r.fought == 1 && now % 10 == 0) {                           // (r114, seen in the log: with the men away the gunners at the guns shot down all twenty-one of them) nobody means the gunners as well
            for (Mob m : r.level.getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(c.mid).inflate(170, 90, 170), x -> !r.siege.army.contains(x) && !(x instanceof net.minecraft.world.entity.animal.Animal))) {
                m.discard();
            }
        }
        for (Mob m : r.siege.army) {                                    // (the new gun works leave none to come so far: only what stood before the gate can have it fall, and be poured on)
            if (m.isAlive()) {
                r.near = Math.min(r.near, Math.sqrt(c.mid.distSqr(m.blockPosition())));
            }
        }
        if (now % 200 == 0) {
            StringBuilder b = new StringBuilder();
            for (Mob m : r.siege.army) {
                b.append(String.format(Locale.ROOT, " %s@%d,%d,%d/%d", EntityType.getKey(m.getType()).getPath().substring(0, 3), m.getBlockX() - c.mid.getX(), m.getBlockY() - c.mid.getY(), m.getBlockZ() - c.mid.getZ(), m.getPersistentData().getInt(CastleWar.WAY)));
            }
            CastleWar.LOG.info("CASTLE-STEP {\"style\":\"{}\",\"ms\":{},\"t\":{},\"wave\":{},\"army\":{},\"slain\":{},\"men\":{},\"gate\":{},\"broken\":{},\"hall\":{},\"where\":\"{}\"}", s.id(), Math.round(r.level.getServer().getAverageTickTimeNanos() / 1e5) / 10.0, (now - r.siege.began) / 20, r.siege.wave, r.siege.army.size(), r.siege.slain,
                c.men.size(), (int) c.hp, c.broken, r.siege.taken, b.toString().trim());
        }
        if (r.siege.how == null) {
            return;
        }
        String how = r.siege.how;
        boolean empty = r.fought == 1;
        if (c.closed == 0 && !empty && r.near < 12) {
            r.failed.add(s.id() + " its gate never fell");
        }
        if (c.pours == 0 && !empty && r.near < 3) {
            r.failed.add(s.id() + " nothing was poured");
        }
        r.held += how.equals("held") ? 1 : 0;
        if (how.equals("withdrawn") || empty && !how.equals("fallen") && !(c.brokenN > 0 && c.sprung > 5)) {     // (the traps of a great castle may be the end of a small army: its gate was broken, and it was on its way to the throne)
            r.failed.add(s.id() + (empty ? " without men " : " ") + how + " sent " + r.siege.sentAll);
        }
        if (empty && c.sprung == 0) {
            r.failed.add(s.id() + " no trap went off on the way to the throne");
        }
        r.siege = null;
        r.next = now + 100;
        if (r.at == 0 && r.fought == 0) {
            r.fought = 1;
            c.men.forEach(net.minecraft.world.entity.Entity::discard);
            c.men = List.of();
            c.r.shaken = Long.MAX_VALUE;                                // nobody comes in their place
            c.broken = false;
            c.hp = CastleWar.GATE;
            return;
        }
        r.fought = 0;
        next(r);
    }

    /** What stands there now: on what, and can one get in. */
    private static void look(Run r, Style s) {
        ServerLevel l = r.level;
        Lot lot = r.lot;
        lot.done = true;
        r.realm.lots.add(lot);
        Terrace.prop(l, r.realm, lot);
        Terrace.hollows(l, r.realm, lot);
        r.built++;
        String name = lot.plan.replaceAll(":.*", "");
        if (lot.bare() || name.equals("square") || Infill.any(name)) {
            return;
        }
        Plan p = Plan.of(l, r.realm, name);
        int hang = 0, under = 0, posts = 0;
        for (Plan.Part q : p.parts) {
            if (q.y() != 0 || q.state().isAir()) {
                continue;
            }
            under++;
            BlockPos b = p.at(q, lot.turn, lot.x, lot.y, lot.z).below();
            BlockState o = l.getBlockState(b);
            if (o.isAir() || !o.getFluidState().isEmpty() || o.canBeReplaced()) {
                if (hang++ % 25 == 0) {
                    Realms.LOG.info("SITE-HANGS {\"style\":\"{}\",\"what\":\"{}\",\"at\":\"{}\",\"in\":\"{}, {}\",\"stands\":\"{}\",\"on\":\"{}\"}", s.id(), lot.plan, b.toShortString(), q.x(), q.z(), l.getBlockState(b.above()), o);
                }
            }
        }
        boolean stilts = Terrace.of(r.realm).stilts();
        BlockPos sill = Terrace.sill(lot, p), in = sill.relative(Terrace.out(lot).getOpposite(), name.equals("keep") ? 6 : 3).above();
        BlockPos foot = Terrace.soft(r.realm, lot.plan) || r.work.foot() == null ? Works.door(lot) : r.work.foot();
        int reach = -1;
        for (int[] o : new int[][] {{3, 3}, {-3, 3}, {7, 0}, {0, 7}, {-7, 0}, {0, -7}, {10, 0}, {0, 10}}) {     // (from beside whatever stands in the middle of the square)
            if (reach < 0) {
                reach = walk(l, r.realm.center.offset(o[0], 0, o[1]), foot, 6);
            }
        }
        if (reach < 0 && name.equals("keep")) {
            Realms.LOG.info("SITE-FAR {\"style\":\"{}\",\"foot\":\"{}\",\"way\":\"{}\",\"road\":{},\"gates\":{}}", s.id(), foot.toShortString(), lastWay, r.work.road(), r.realm.lots.stream().filter(q -> q.plan.startsWith("gate")).count());
        }
        int enter = walk(l, foot, name.equals("bastion") || name.equals("gate") || name.equals("corner") ? sill.above() : in, 3);
        boolean ok = (hang == 0 || stilts) && enter >= 0 && (reach >= 0 || !name.equals("keep"));
        r.floating += stilts ? 0 : hang;
        r.unreached += enter < 0 ? 1 : 0;
        if (enter < 0) {                                                // where the way ends, and what stands about it
            StringBuilder b = new StringBuilder();
            for (int f = -2; f <= 6; f++) {
                b.append(f).append('[');
                for (int y = -2; y <= 5; y++) {
                    BlockState o = l.getBlockState(sill.relative(Terrace.out(lot), f).above(y));
                    b.append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(o.getBlock()).getPath()).append(' ');
                }
                b.append("] ");
            }
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            net.minecraft.core.Direction d = Terrace.out(lot), side = d.getClockWise();
            for (int q = -1; q <= 1; q++) {
                for (int f = -1; f <= Math.min(26, foot.distManhattan(sill)) + 3; f++) {
                    StringBuilder col = new StringBuilder();
                    String was = "";
                    for (int y = Math.min(foot.getY(), sill.getY()) - 9; y <= Math.max(foot.getY(), sill.getY()) + 7; y++) {
                        BlockState o = l.getBlockState(m.set(sill.getX() + d.getStepX() * f + side.getStepX() * q, y, sill.getZ() + d.getStepZ() * f + side.getStepZ() * q));
                        String is = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(o.getBlock()).getPath();
                        if (!is.equals(was)) {
                            col.append(y).append(' ').append(is).append(", ");
                            was = is;
                        }
                    }
                    Realms.LOG.info("SITE-SHUT-AT {\"side\":{},\"out\":{},\"at\":\"{}, {}\",\"up\":\"{}\"}", q, f, m.getX(), m.getZ(), col);
                }
            }
            for (Lot o : r.realm.lots) {
                if (o != lot && !o.bare() && foot.getX() >= o.x - 4 && foot.getX() < o.x + o.w + 4 && foot.getZ() >= o.z - 4 && foot.getZ() < o.z + o.d + 4) {
                    Realms.LOG.info("SITE-SHUT-BY {\"what\":\"{}\",\"from\":\"{}, {}, {}\",\"size\":\"{} {} {}\"}", o.plan, o.x, o.y, o.z, o.w, o.h, o.d);
                }
            }
            Realms.LOG.info("SITE-SHUT-WHY {\"steps\":\"{}\",\"road\":\"{}\"}", r.ended, r.work.road());
            Realms.LOG.info("SITE-SHUT {\"style\":\"{}\",\"what\":\"{}\",\"foot\":\"{}\",\"sill\":\"{}\",\"way\":\"{}\",\"before\":\"{}\"}", s.id(), lot.plan, foot.toShortString(), sill.toShortString(), lastWay, b);
        }
        if (!ok) {
            r.failed.add(s.id() + " " + lot.plan + (hang > 0 && !stilts ? " hangs " + hang : "") + (enter < 0 ? " no way in" : "") + (reach < 0 ? " no way from the town" : ""));
        }
        Realms.LOG.info(String.format(Locale.ROOT, "SITE {\"style\":\"%s\",\"what\":\"%s\",\"at\":\"%d, %d, %d\",\"turn\":%d,\"slope\":%d,\"above\":%d,\"ground\":%d,\"hangs\":%d,\"steps\":%d,\"toTheTown\":%d,\"in\":%d,\"ok\":%b}", s.id(), lot.plan, lot.x + lot.w / 2,
            lot.y, lot.z + lot.d / 2, lot.turn, lot.aux, lot.y - r.realm.center.getY(), under, hang, foot.distManhattan(sill), reach, enter, ok));
    }

    private static String lastWay = "";

    /** How long a man's way is from one place to another; -1 if he finds none. */
    private static int walk(ServerLevel l, BlockPos a, BlockPos b, int near) {
        Mob m = EntityType.VINDICATOR.create(l);
        if (m == null) {
            return -1;
        }
        // on the ground there, not on the eaves over it
        int y = a.getY() + 3;
        while (y > a.getY() - 6 && !(l.getBlockState(new BlockPos(a.getX(), y, a.getZ())).getCollisionShape(l, a).isEmpty() && !l.getBlockState(new BlockPos(a.getX(), y - 1, a.getZ())).getCollisionShape(l, a).isEmpty())) {
            y--;
        }
        m.moveTo(a.getX() + .5, y, a.getZ() + .5, 0, 0);
        m.setOnGround(true);
        m.getAttribute(Attributes.FOLLOW_RANGE).setBaseValue(420);                // (a path is never longer than that)
        if (m.getNavigation() instanceof net.minecraft.world.entity.ai.navigation.GroundPathNavigation g) {
            g.setCanOpenDoors(true);
        }
        m.getNavigation().setMaxVisitedNodesMultiplier(500F);               // (of sixteen for each block of the range he was made with, twelve: two thousand places were not enough for the way to a castle)
        Path w = m.getNavigation().createPath(b, near);
        m.discard();
        lastWay = "from " + a.getX() + " " + y + " " + a.getZ() + (w == null ? " none" : " " + w.getNodeCount() + " to " + (w.getEndNode() == null ? "nowhere" : w.getEndNode().asBlockPos().toShortString()));
        return w != null && (w.canReach() || w.getEndNode() != null && w.getEndNode().asBlockPos().distManhattan(b) <= near + 1) ? w.getNodeCount() : -1;
    }
}
