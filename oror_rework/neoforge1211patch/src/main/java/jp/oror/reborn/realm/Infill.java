package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r114, the user: "なんか余白多すぎん") No bare ground in a town. Seen from straight above, two fifths of a grown one lay under grass, its houses strewn about on it. What is left between the houses and is too small for one of them is
 * filled: first with the gardens, eleven across, then with what a town has at every corner, seven and five across (tools/mc/nooks.py: a kitchen garden, a shed, a stall, a well, a little square, a great tree; a bed of flowers, the winter's
 * wood). About every building the ground is paved as it is finished, and when nothing more finds room the rest is: alleys, and beds of flowers with a tree in each where the land left more.
 */
final class Infill {
    private static final int[] GARDENS = {0, 0, 2, 4, 6, 9}, COTS = {0, 1, 4, 9, 16, 44}, NOOKS = {0, 1, 4, 8, 14, 40}, MINIS = {0, 0, 2, 6, 12, 40}, EXTRA = {0, 1, 3, 6, 10, 99};
    private static final int[] TURNS = {6, 4, 1, 5, 3, 2}, SMALL = {3, 1, 4, 2, 5, 3, 2, 6}, LEAST = {2, 3, 4, 2, 3, 1};
    /**
     * (r114, the user: "街だけど木が多すぎじゃない？　もっといろいろ建物を置いた方がいいと思う") What a town builds besides the list of its needs, along its streets (tools/mc/shops.py): shops, each with the bench of its trade, a covered market, a house of
     * prayer, a school, baths, a granary, and houses for those who work there. Marked ":9".
     */
    private static final String[] MORE = {"row_1", "long_1", "shop_2", "manor_2", "hall_4", "row_2", "hall_2", "home_2", "long_2", "shop_3", "row_3", "hall_1", "home_3", "manor_1", "row_1", "shop_4", "hall_3", "row_2", "home_1", "shop_5",
        "long_2", "home_2", "row_3", "hall_5", "shop_1", "long_1", "row_1", "home_3", "shop_2", "row_2", "home_1", "shop_3", "manor_2", "home_2", "row_3", "shop_4", "home_1", "shop_5", "long_2", "home_2", "row_1", "home_3", "shop_2", "home_1", "shop_3", "row_2",
        "home_1", "shop_1", "home_2", "home_1", "home_1"};
    /** The sheds: so many at each stage; which, in turn. */
    static final int[] SHEDS = {0, 1, 4, 10, 16, 30}, LEANS = {1, 3, 4, 2, 5, 6, 3, 2};
    /** In the way {x, z, what}: an alley's paving, a bed's flowers (0 a path, 1 a lamp, 2 a tree: Works). */
    static final int ALLEY = 3, BED = 4, HEDGE = 5, CROP = 6, FLAG = 7, SPAN = 8, RUNNEL = 9;


    private Infill() {
    }

    static boolean small(String plan) {
        return plan.startsWith("nook") || plan.startsWith("mini") || plan.startsWith("cot") || plan.startsWith("shed");
    }

    static boolean any(String plan) {
        return small(plan) || plan.startsWith("garden");
    }

    private static int count(Realm r, String of) {
        int n = 0;
        for (Lot o : r.lots) {
            n += o.plan.startsWith(of) ? 1 : 0;
        }
        return n;
    }

    /** What is to be laid out next in a gap; null: nothing for now. main: how many of the real buildings stand - three gaps are filled after each of them, and all of them once they all stand. */
    static String next(Realm r, int main, long now) {
        boolean whole = r.next >= Realm.WORKS.size();
        if (now < r.nextGarden || !whole && main <= r.gardenAt && r.filled >= (r.stage() < 3 ? 1 : 2)) {
            return null;
        }
        if (main > r.gardenAt) {
            r.gardenAt = main;
            r.filled = 0;
            if (!whole) {                                               // (a new house has made new gaps)
                r.gardenMiss = r.nookMiss = r.miniMiss = r.homeMiss = r.cotMiss = r.shedMiss = 0;
            }
        }
        int st = whole ? 5 : r.stage(), k = 0;
        for (Lot o : r.lots) {
            k += o.plan.endsWith(":9") ? 1 : 0;
        }
        // (one that finds no room makes way for the next of the list; after ten of them the streets are full)
        if (k < EXTRA[st] && r.homeMiss < (whole ? 10 : 2) && k + r.homeMiss < MORE.length) {
            return MORE[k + r.homeMiss] + ":9";
        }
        int c = count(r, "cot");
        if (c < COTS[st] && r.cotMiss < 3) {
            return "cot_" + new int[] {1, 2, 3, 1, 3}[c % 5];
        }
        int e = count(r, "shed");                                       // (r114, "余白が多いし") long low roofs in the gaps that are not square
        if (e < SHEDS[st] && r.shedMiss < 6 && (e <= c || whole)) {
            return "shed_" + LEANS[(e + r.shedMiss) % LEANS.length];
        }
        int g = count(r, "garden"), n = count(r, "nook"), m = count(r, "mini");
        if (g < GARDENS[st] && r.gardenMiss < 3 && (g * 2 <= n + 1 || whole)) {
            return "garden_" + TURNS[g % 6];
        }
        if (n < NOOKS[st] && r.nookMiss < 3) {
            return "nook_" + SMALL[n % SMALL.length];
        }
        if (g < GARDENS[st] && r.gardenMiss < 3) {
            return "garden_" + TURNS[g % 6];
        }
        return m < MINIS[st] && r.miniMiss < 3 ? "mini_" + LEAST[m % LEAST.length] : null;
    }

    /** It is laid out, or there was no room for it. */
    static void tried(Realm r, String w, boolean found, long now, boolean hurry) {
        if (found) {
            r.filled++;
            return;
        }
        if (w.endsWith(":9")) {
            r.homeMiss++;
        } else if (w.startsWith("cot")) {
            r.cotMiss++;
        } else if (w.startsWith("shed")) {
            r.shedMiss++;
        } else if (w.startsWith("garden")) {
            r.gardenMiss++;
        } else if (w.startsWith("nook")) {
            r.nookMiss++;
        } else {
            r.miniMiss++;
        }
        r.nextGarden = now + (hurry ? 2 : 60);
    }

    /** What of the town's square is taken: a building and a pace about it, a street, the foot of the wall. */
    private static boolean[][] taken(Realm r, int by) {
        int h = r.half, n = 2 * h + 1, cx = r.center.getX(), cz = r.center.getZ();
        boolean[][] t = new boolean[n][n];
        for (int x = -h; x <= h; x++) {
            for (int z = -h; z <= h; z++) {
                t[x + h][z + h] = r.street(x, z) != 0 || Math.max(Math.abs(x), Math.abs(z)) > h - 4;
            }
        }
        for (Lot o : r.lots) {
            if (o.bare()) {
                continue;
            }
            for (int x = Math.max(-h, o.x - cx - by); x <= Math.min(h, o.x - cx + o.w - 1 + by); x++) {
                for (int z = Math.max(-h, o.z - cz - by); z <= Math.min(h, o.z - cz + o.d - 1 + by); z++) {
                    t[x + h][z + h] = true;
                }
            }
        }
        return t;
    }

    /** The nearest gap to the middle that takes it, snug against what stands there; while houses are still to come none that a house would fit into. */
    static Lot place(ServerLevel l, Realm r, String w, Plan p, int miss) {
        if (w.endsWith(":9")) {
            return Land.row(l, r, w, p, 9);
        }
        int h = r.half, n = 2 * h + 1, cx = r.center.getX(), cz = r.center.getZ(), room = r.next >= Realm.WORKS.size() ? 0 : 18;
        boolean[][] t = taken(r, 1);
        int[][] sum = new int[n + 1][n + 1];
        for (int x = 0; x < n; x++) {
            for (int z = 0; z < n; z++) {
                sum[x + 1][z + 1] = sum[x][z + 1] + sum[x + 1][z] - sum[x][z] + (t[x][z] ? 1 : 0);
            }
        }
        // the ground of all that is free, read once: what is wood, stone or water of somebody's is no place, nor what falls more than a plot of that size can level
        int[][] g = new int[n][n];
        for (int x = 0; x < n; x++) {
            for (int z = 0; z < n; z++) {
                g[x][z] = t[x][z] ? Land.BUILT : Land.plot(l, r, cx + x - h, cz + z - h);
            }
        }
        int big = Math.max(p.w, p.d), most = (big > 9 ? 4 : 3) + miss;
        record Gap(int x, int z, int across, double score) {
        }
        List<Gap> all = new ArrayList<>();
        for (int across = 0; across < (p.w == p.d ? 1 : 2); across++) {     // (as drawn, and turned a quarter)
            int sw = across == 0 ? p.w : p.d, sd = across == 0 ? p.d : p.w;
            for (int x = 1; x + sw < n; x++) {
                next:
                for (int z = 1; z + sd < n; z++) {
                    if (full(sum, x, z, sw, sd) > 0) {
                        continue;
                    }
                    int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
                    for (int i = 0; i < sw; i++) {
                        for (int j = 0; j < sd; j++) {
                            int y = g[x + i][z + j];
                            if (y == Land.BUILT || y == Land.WET) {
                                continue next;
                            }
                            lo = Math.min(lo, y);
                            hi = Math.max(hi, y);
                        }
                    }
                    if (hi - lo > most) {
                        continue;
                    }
                    int snug = (full(sum, x - 1, z, 1, sd) > sd / 2 ? 1 : 0) + (full(sum, x + sw, z, 1, sd) > sd / 2 ? 1 : 0) + (full(sum, x, z - 1, sw, 1) > sw / 2 ? 1 : 0) + (full(sum, x, z + sd, sw, 1) > sw / 2 ? 1 : 0);
                    all.add(new Gap(x, z, across, Math.hypot(x + sw / 2.0 - h, z + sd / 2.0 - h) * .35 - 7 * snug + (hi - lo) * 2 + l.random.nextDouble()));
                }
            }
        }
        all.sort(java.util.Comparator.comparingDouble(Gap::score));
        int looked = 0;
        for (Gap q : all) {
            int sw = q.across == 0 ? p.w : p.d, sd = q.across == 0 ? p.d : p.w;
            if (room > 0 && roomy(sum, q.x, q.z, big, room, n)) {
                continue;
            }
            if (++looked > 160) {
                break;
            }
            int x = q.x - h, z = q.z - h, mx = x + sw / 2, mz = z + sd / 2;
            Lot o = new Lot();
            o.plan = w;
            o.turn = sw == sd ? looks(t, q.x, q.z, sw, n, mx, mz) : front(sum, q.x, q.z, sw, sd, q.across);
            if (Land.fits(l, r, o, p, cx + mx, cz + mz, most) && Math.abs(o.y - r.center.getY()) <= 24) {
                return o;
            }
        }
        return null;
    }

    /** Of the two ways something long can stand there the one with less before its front. */
    private static int front(int[][] sum, int x, int z, int w, int d, int across) {
        int a = across == 0 ? full(sum, x, z + d, w, 1) : full(sum, x - 1, z, 1, d), b = across == 0 ? full(sum, x, z - 1, w, 1) : full(sum, x + w, z, 1, d);
        return a <= b ? across : across + 2;
    }

    /** Its front to the street or the open side that is nearest. */
    private static int looks(boolean[][] t, int x, int z, int s, int n, int mx, int mz) {
        int best = Land.facing(mx, mz), least = 99;
        int[][] to = {{0, 1}, {-1, 0}, {0, -1}, {1, 0}};                 // 0 south, 1 west, 2 north, 3 east
        for (int k = 0; k < 4; k++) {
            int q = 0, a = x + s / 2, b = z + s / 2;
            for (int i = s / 2 + 1; i < s / 2 + 8; i++, q++) {
                int c = a + to[k][0] * i, d = b + to[k][1] * i;
                if (c < 0 || d < 0 || c >= n || d >= n || t[c][d]) {
                    break;
                }
            }
            if (7 - q < least) {
                least = 7 - q;
                best = k;
            }
        }
        return best;
    }

    private static int full(int[][] sum, int x, int z, int s) {
        return full(sum, x, z, s, s);
    }

    private static int full(int[][] sum, int x, int z, int w, int d) {
        int a = Math.max(0, x), b = Math.max(0, z), c = Math.min(sum.length - 1, x + w), e = Math.min(sum.length - 1, z + d);
        return sum[c][e] - sum[a][e] - sum[c][b] + sum[a][b];
    }

    /** Does that gap lie in one where a house would stand? */
    private static boolean roomy(int[][] sum, int x, int z, int s, int room, int n) {
        for (int a = Math.max(0, x + s - room); a <= x && a + room <= n; a++) {
            for (int b = Math.max(0, z + s - room); b <= z && b + room <= n; b++) {
                if (full(sum, a, b, room) == 0) {
                    return true;
                }
            }
        }
        return false;
    }

    /** (TownRaise, SiteTest) The next thing to be laid out in a town whose houses all stand; null when nothing is bare any more. */
    static Works finish(ServerLevel l, Realm r) {
        r.next = Realm.WORKS.size();
        for (int i = 0; i < 40; i++) {
            r.nextGarden = 0;
            String w = next(r, r.main(), l.getGameTime());
            if (w == null) {
                break;
            }
            Plan p = Plan.of(l, r, Realms.planName(w));
            Lot lot = p == null ? null : place(l, r, w, p, r.gardenMiss);
            tried(r, w, lot != null, l.getGameTime(), true);
            if (lot != null) {
                lot.plan = w;
                return new Works(l, r, lot, p);
            }
        }
        for (int q = 0; q < 4; q++) {
            if (!r.has("yard:" + q)) {
                Lot lot = new Lot();
                lot.plan = "yard:" + q;
                lot.x = r.center.getX();
                lot.y = r.center.getY();
                lot.z = r.center.getZ();
                lot.w = lot.h = lot.d = 1;
                return new Works(l, r, lot, null);
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the ground between
    /** How broad the paving about it is. */
    static int by(Lot lot) {
        return any(lot.plan) || lot.plan.startsWith("field") ? 1 : 2;
    }

    /** No building within a pace: a post there is in nobody's way. */
    private static boolean open(Realm r, int x, int z) {
        for (Lot o : r.lots) {
            if (!o.bare() && x >= o.x - 1 && x <= o.x + o.w && z >= o.z - 1 && z <= o.z + o.d) {
                return false;
            }
        }
        return true;
    }

    /** The ground about a building that is finished, a pace broad, two before its front: paved as the alleys are. */
    static void apron(Realm r, Lot lot, List<int[]> way) {
        if (Math.max(Math.abs(lot.middle().getX() - r.center.getX()), Math.abs(lot.middle().getZ() - r.center.getZ())) > r.half - 4) {
            return;
        }
        int by = by(lot);
        for (int[] c : new int[][] {{lot.x - by, lot.z - by}, {lot.x + lot.w - 1 + by, lot.z + lot.d - 1 + by}}) {
            if (open(r, c[0], c[1])) {
                way.add(new int[] {c[0], c[1], 1});                    // a lamp at two of its corners, where the alleys cross
            }
        }
        for (int x = lot.x - by; x < lot.x + lot.w + by; x++) {
            for (int z = lot.z - by; z < lot.z + lot.d + by; z++) {
                if (x < lot.x || z < lot.z || x >= lot.x + lot.w || z >= lot.z + lot.d) {
                    way.add(new int[] {x, z, ALLEY});
                }
            }
        }
    }

    /** All that is left of a quarter of the town, when nothing more finds room in it: alleys along what stands there, and where the land has left more, beds between alleys, a tree in each. */
    static List<int[]> yard(Realm r, int q) {
        boolean east = Style.of(r).id().equals("folk_wa") || Style.of(r).id().equals("folk_heian") || Style.of(r).id().equals("folk_kara");       // (no beds within clipped hedges there)
        List<int[]> way = new ArrayList<>();
        boolean[][] t = taken(r, 0);
        int h = r.half, cx = r.center.getX(), cz = r.center.getZ(), n = 2 * h + 1;
        for (int i = 3; i < h - 3; i++) {
            for (int e = 3; e < h - 3; e++) {
                int j = (i & 1) == 0 ? e : h - 1 - e;                   // (up one row, down the next: they walk behind their work)
                int x = q == 0 || q == 3 ? -i : i, z = q < 2 ? -j : j, a = x + h, b = z + h;
                if (t[a][b]) {
                    continue;
                }
                boolean near = false;
                for (int u = -1; u <= 1; u++) {
                    for (int v = -1; v <= 1; v++) {
                        near |= t[Math.max(0, Math.min(n - 1, a + u))][Math.max(0, Math.min(n - 1, b + v))];
                    }
                }
                int u = Math.floorMod(x, 9), v = Math.floorMod(z, 9), k = Math.floorMod(Math.floorDiv(x, 9) * 7 + Math.floorDiv(z, 9) * 11 + r.id.hashCode(), 12);
                if (!near && u == 0 && v == 0) {
                    way.add(new int[] {cx + x, cz + z, 1});
                }
                way.add(new int[] {cx + x, cz + z, near || u == 0 || v == 0 ? ALLEY : pattern(east && (k == 0 || k == 6 || k % 8 == 3) ? 2 : k, u, v)});
            }
        }
        if (q == 0 && watered(r)) {
            int[] lanes = r.lanes();
            for (int k = 0; k < 4; k++) {
                for (int u = -h + 9; u <= h - 9; u++) {
                    int x = k < 2 ? lanes[k] - 2 : u, z = k < 2 ? u : lanes[k] - 2;
                    if (r.street(x, z) == 0) {
                        way.add(new int[] {cx + x, cz + z, RUNNEL, k < 2 ? 0 : 1});
                    }
                }
            }
        }
        return way;
    }

    // ------------------------------------------------------------------------------------- what real towns have (the user: "実際の街並みとかも調べてみ")
    /** In the villages of Huizhou the lanes follow the water, and in many a post town of Wa it runs beside the street. */
    private static boolean watered(Realm r) {
        String id = Style.of(r).id();
        return id.equals("folk_heian") || id.equals("folk_wa");
    }

    /** Trees in the street: a thing of promenades and of warm lands; the old towns of the west, of the north and of the red earth had none. */
    static boolean shaded(Realm r) {
        String id = Style.of(r).id();
        return id.equals("folk_heian") || id.equals("folk_wa") || id.equals("folk_jungle") || id.equals("folk_sand");
    }

    /** Where something stands over a street, counted from the middle: over an avenue the older, inner gate, before the lane that crosses; over a lane one at each end of a quarter - and in the Sands a room every few steps, for the shade. */
    static int[] spans(Realm r, boolean avenue, int lane) {
        boolean sand = Style.of(r).id().equals("folk_sand");
        int c = Math.abs(lane);
        return avenue ? sand ? new int[] {c - 6, 20, c + 16} : new int[] {c - 6} : sand ? new int[] {-c - 18, -c + 9, -20, -9, 9, 20, c - 9, c + 18} : new int[] {-c - 9, -9, 9, c + 9};
    }

    /** An arch, a wooden gate, a room over the street (tools/mc/spans.py): its feet beside the paving, nothing of anybody's touched. */
    static void span(ServerLevel l, Realm r, int x, int z, boolean alongX, int wide) {
        Plan p = Plan.of(l, r, "span_" + wide);
        int y = top(l, x, z);
        if (p == null || !paved(l, r, new BlockPos(x, y, z))) {
            return;
        }
        int turn = alongX ? 1 : 0, x0 = x - p.width(turn) / 2, z0 = z - p.depth(turn) / 2, off = wide / 2 + 1;
        for (int s = -1; s <= 1; s += 2) {
            int a = top(l, alongX ? x : x + s * off, alongX ? z + s * off : z);
            if (Math.abs(a - y) > 3) {
                return;                                                 // a cliff beside the street
            }
        }
        for (Plan.Part q : p.parts) {
            BlockPos b = p.at(q, turn, x0, y + 1, z0);
            if (q.state().isAir() || inside(r, b)) {
                continue;
            }
            if (q.y() == 0) {
                for (int v = 1; v <= 4 && (l.getBlockState(b.below(v)).isAir() || l.getBlockState(b.below(v)).canBeReplaced()); v++) {
                    Land.put(l, b.below(v), Terrace.of(r).trim());
                }
            }
            BlockState here = l.getBlockState(b);
            if (here.isAir() || here.canBeReplaced() || here.is(BlockTags.LEAVES) || Land.wild(here)) {
                Land.put(l, b, Plan.turned(q.state(), turn));
            }
        }
    }

    private static boolean inside(Realm r, BlockPos b) {
        for (Lot o : r.lots) {
            if (!o.bare() && b.getX() >= o.x && b.getX() < o.x + o.w && b.getZ() >= o.z && b.getZ() < o.z + o.d) {
                return true;
            }
        }
        return false;
    }

    private static int top(ServerLevel l, int x, int z) {
        return l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
    }

    private static boolean paved(ServerLevel l, Realm r, BlockPos p) {
        BlockState s = l.getBlockState(p);
        return s.is(Terrace.pave(r)[0]) || s.is(Terrace.pave(r)[1]);
    }

    /** One step of the water beside a lane, in a gutter of stone one walks over: where it lies level, and has a bank on both sides. */
    static void runnel(ServerLevel l, Realm r, int x, int z, boolean alongX) {
        int y = top(l, x, z);
        BlockPos p = new BlockPos(x, y, z);
        if (!paved(l, r, p) || !l.getBlockState(p.above()).isAir() || inside(r, p) || !l.getBlockState(p.below()).isCollisionShapeFullBlock(l, p.below())) {
            return;
        }
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) {
            BlockState s = l.getBlockState(p.relative(d));
            if (!s.is(Blocks.STONE_BRICK_SLAB) && !s.isCollisionShapeFullBlock(l, p.relative(d))) {
                return;
            }
        }
        Land.put(l, p, Blocks.STONE_BRICK_SLAB.defaultBlockState().setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED, true));
    }

    /** What grows on that place of a square of eight between the alleys: a flower garden within its hedge, corn in rows, a little court with its tree, herbs between low hedges, an orchard, a lawn with one great tree. */
    private static int pattern(int k, int u, int v) {
        boolean rim = u == 1 || v == 1 || u == 8 || v == 8, tree = u == 4 && v == 4;
        return switch (k) {
            case 0, 6 -> rim ? (u == 4 || v == 4 ? BED : HEDGE) : tree ? FLAG : BED;
            case 1, 7, 10 -> v == 5 ? ALLEY : CROP;
            case 2, 8, 9 -> u >= 3 && u <= 5 && v >= 3 && v <= 5 ? BED : (u == 1 || u == 8) && (v == 1 || v == 8) ? BED : FLAG;
            case 3, 11 -> u % 3 == 1 ? HEDGE : u % 3 == 2 ? BED : ALLEY;
            default -> tree && k == 5 ? 2 : Math.abs(u - 4) + Math.abs(v - 4) < 4 ? BED : FLAG;
        };
    }

    /** What the alleys are paved with: the kerbs' stone. */
    static Block paving(Realm r) {
        return Terrace.pave(r)[1];
    }

    /** Whether that is a piece of an alley's paving, on the ground, in no street: a building may take its place. */
    static boolean alley(ServerLevel l, Realm r, BlockPos p) {
        return l.getBlockState(p).is(paving(r)) && r.street(p.getX() - r.center.getX(), p.getZ() - r.center.getZ()) == 0 && Land.earth(l.getBlockState(p.below()));
    }

    static void pave(ServerLevel l, Realm r, int x, int z) {
        BlockPos p = ground(l, x, z);
        if (p != null) {
            Land.put(l, p, paving(r).defaultBlockState());
        }
    }

    /** (Works) One place of a way that is no path. */
    static void lay(ServerLevel l, Realm r, int x, int z, int what) {
        BlockPos p = what == BED || what == ALLEY ? null : ground(l, x, z);
        String id = Style.of(r).id();
        switch (what) {
            case BED -> bed(l, r, x, z);
            case FLAG -> {
                if (p != null) {
                    Land.put(l, p, Terrace.pave(r)[0].defaultBlockState());
                }
            }
            case HEDGE -> {
                if (p != null && l.getBlockState(p.above()).isAir()) {
                    BlockState leaf = (switch (id) {
                        case "folk_wa", "folk_heian", "folk_kara" -> Blocks.AZALEA_LEAVES;
                        case "folk_sand", "folk_jungle" -> Blocks.JUNGLE_LEAVES;
                        case "folk_terra" -> Blocks.ACACIA_LEAVES;
                        case "folk_snow", "dark_ice" -> Blocks.SPRUCE_LEAVES;
                        case "dark" -> Blocks.DARK_OAK_LEAVES;
                        case "dark_ash" -> Blocks.NETHER_WART_BLOCK;
                        default -> (x + z) % 5 == 0 ? Blocks.FLOWERING_AZALEA_LEAVES : Blocks.OAK_LEAVES;
                    }).defaultBlockState();
                    Land.put(l, p.above(), leaf.hasProperty(net.minecraft.world.level.block.LeavesBlock.PERSISTENT) ? leaf.setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true) : leaf);
                }
            }
            case CROP -> {
                if (p != null && l.getBlockState(p.above()).isAir()) {
                    Land.put(l, p, Blocks.FARMLAND.defaultBlockState().setValue(net.minecraft.world.level.block.FarmBlock.MOISTURE, 7));
                    int k = Math.floorMod(Math.floorDiv(x, 9) + Math.floorDiv(z, 9) * 3 + x % 2, 4);
                    Land.put(l, p.above(), k == 0 ? Blocks.CARROTS.defaultBlockState().setValue(net.minecraft.world.level.block.CropBlock.AGE, 7) : k == 1 ? Blocks.POTATOES.defaultBlockState().setValue(net.minecraft.world.level.block.CropBlock.AGE, 7)
                        : k == 2 ? Blocks.BEETROOTS.defaultBlockState().setValue(net.minecraft.world.level.block.BeetrootBlock.AGE, 3) : Blocks.WHEAT.defaultBlockState().setValue(net.minecraft.world.level.block.CropBlock.AGE, 7));
                }
            }
            default -> pave(l, r, x, z);
        }
    }

    static void bed(ServerLevel l, Realm r, int x, int z) {
        BlockPos p = ground(l, x, z);
        if (p == null) {
            return;
        }
        String id = Style.of(r).id();
        Block soil = switch (id) {
            case "folk_wa", "folk_heian" -> Blocks.MOSS_BLOCK;
            case "folk_terra" -> Blocks.COARSE_DIRT;
            case "folk_snow", "dark", "dark_ice" -> Blocks.PODZOL;
            case "dark_ash" -> Blocks.CRIMSON_NYLIUM;
            default -> Blocks.GRASS_BLOCK;
        };
        Block[] of = switch (id) {
            case "folk" -> new Block[] {Blocks.RED_TULIP, Blocks.ALLIUM, Blocks.OXEYE_DAISY, Blocks.CORNFLOWER, Blocks.PINK_TULIP};
            case "folk_wa", "folk_heian" -> new Block[] {Blocks.FERN, Blocks.AZALEA, Blocks.LILY_OF_THE_VALLEY, Blocks.FERN};
            case "folk_kara" -> new Block[] {Blocks.RED_TULIP, Blocks.ORANGE_TULIP, Blocks.PINK_TULIP, Blocks.ALLIUM};
            case "folk_sand" -> new Block[] {Blocks.ORANGE_TULIP, Blocks.DANDELION, Blocks.POPPY, Blocks.FERN};
            case "folk_terra" -> new Block[] {Blocks.ORANGE_TULIP, Blocks.DANDELION, Blocks.POPPY, Blocks.DEAD_BUSH};
            case "folk_snow", "dark_ice" -> new Block[] {Blocks.BLUE_ORCHID, Blocks.WHITE_TULIP, Blocks.CORNFLOWER, Blocks.FERN};
            case "folk_jungle" -> new Block[] {Blocks.BLUE_ORCHID, Blocks.ORANGE_TULIP, Blocks.ALLIUM, Blocks.FERN};
            case "dark_ash" -> new Block[] {Blocks.CRIMSON_FUNGUS, Blocks.CRIMSON_ROOTS, Blocks.CRIMSON_ROOTS};
            default -> new Block[] {Blocks.ALLIUM, Blocks.FERN, Blocks.DEAD_BUSH, Blocks.ALLIUM, Blocks.CRIMSON_ROOTS};
        };
        Land.put(l, p, soil.defaultBlockState());
        int k = Math.floorMod(x * 31 + z * 17 + x * z, 11);
        BlockState f = of[k % of.length].defaultBlockState();
        if (k < 7 && l.getBlockState(p.above()).isAir() && f.canSurvive(l, p.above())) {
            Land.put(l, p.above(), f);
        }
    }

    /** The ground's top block there, what grew on it taken away; null: water, a tree, a building's foot, the open side of a cliff. */
    private static BlockPos ground(ServerLevel l, int x, int z) {
        int y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        BlockPos p = new BlockPos(x, y, z);
        BlockState s = l.getBlockState(p);
        boolean path = s.is(Blocks.DIRT_PATH);
        if (!path && !Land.earth(s) || !s.getFluidState().isEmpty() || !path && !Land.earth(l.getBlockState(p.below()))) {
            return null;
        }
        BlockState over = l.getBlockState(p.above());
        if (over.is(BlockTags.LOGS) || !over.getFluidState().isEmpty() || !over.isAir() && !Land.wild(over)) {
            return null;
        }
        for (int q = 2; q >= 1; q--) {
            if (!l.getBlockState(p.above(q)).isAir() && Land.wild(l.getBlockState(p.above(q)))) {
                Land.air(l, p.above(q));
            }
        }
        return p;
    }
}
