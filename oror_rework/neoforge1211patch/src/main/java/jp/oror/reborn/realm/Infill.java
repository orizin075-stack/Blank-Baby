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
    private static final int[] GARDENS = {0, 0, 3, 7, 11, 20}, NOOKS = {0, 2, 6, 14, 26, 70}, MINIS = {0, 0, 4, 12, 24, 70};
    private static final int[] TURNS = {6, 1, 4, 5, 2, 3}, SMALL = {1, 3, 5, 2, 6, 4}, LEAST = {1, 2, 3, 1, 2, 4};
    /** In the way {x, z, what}: an alley's paving, a bed's flowers (0 a path, 1 a lamp, 2 a tree: Works). */
    static final int ALLEY = 3, BED = 4;

    private Infill() {
    }

    static boolean small(String plan) {
        return plan.startsWith("nook") || plan.startsWith("mini");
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
        if (now < r.nextGarden || !whole && main <= r.gardenAt && r.filled >= 3) {
            return null;
        }
        if (main > r.gardenAt) {
            r.gardenAt = main;
            r.filled = 0;
            if (!whole) {                                               // (a new house has made new gaps)
                r.gardenMiss = r.nookMiss = r.miniMiss = 0;
            }
        }
        int st = whole ? 5 : r.stage(), g = count(r, "garden"), n = count(r, "nook"), m = count(r, "mini");
        if (g < GARDENS[st] && r.gardenMiss < 3 && (g * 2 <= n + 1 || whole)) {
            return "garden_" + TURNS[g % 6];
        }
        if (n < NOOKS[st] && r.nookMiss < 3) {
            return "nook_" + SMALL[n % 6];
        }
        if (g < GARDENS[st] && r.gardenMiss < 3) {
            return "garden_" + TURNS[g % 6];
        }
        return m < MINIS[st] && r.miniMiss < 3 ? "mini_" + LEAST[m % 6] : null;
    }

    /** It is laid out, or there was no room for it. */
    static void tried(Realm r, String w, boolean found, long now, boolean hurry) {
        if (found) {
            r.filled++;
            return;
        }
        if (w.startsWith("garden")) {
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
        int h = r.half, n = 2 * h + 1, s = Math.max(p.w, p.d), cx = r.center.getX(), cz = r.center.getZ(), room = r.next >= Realm.WORKS.size() ? 0 : 18;
        boolean[][] t = taken(r, 1);
        int[][] sum = new int[n + 1][n + 1];
        for (int x = 0; x < n; x++) {
            for (int z = 0; z < n; z++) {
                sum[x + 1][z + 1] = sum[x][z + 1] + sum[x + 1][z] - sum[x][z] + (t[x][z] ? 1 : 0);
            }
        }
        record Gap(int x, int z, double score) {
        }
        List<Gap> all = new ArrayList<>();
        for (int x = 1; x + s < n; x++) {
            for (int z = 1; z + s < n; z++) {
                if (full(sum, x, z, s) > 0) {
                    continue;
                }
                int snug = (full(sum, x - 1, z, 1, s) > s / 2 ? 1 : 0) + (full(sum, x + s, z, 1, s) > s / 2 ? 1 : 0) + (full(sum, x, z - 1, s, 1) > s / 2 ? 1 : 0) + (full(sum, x, z + s, s, 1) > s / 2 ? 1 : 0);
                all.add(new Gap(x, z, Math.hypot(x + s / 2.0 - h, z + s / 2.0 - h) * .35 - 7 * snug + l.random.nextDouble()));
            }
        }
        all.sort(java.util.Comparator.comparingDouble(Gap::score));
        int looked = 0;
        for (Gap g : all) {
            if (room > 0 && roomy(sum, g.x, g.z, s, room, n)) {
                continue;
            }
            if (++looked > 160) {
                break;
            }
            int x = g.x - h, z = g.z - h, mx = x + s / 2, mz = z + s / 2;
            Lot o = new Lot();
            o.plan = w;
            o.turn = looks(t, g.x, g.z, s, n, mx, mz);
            if (Land.fits(l, r, o, p, cx + mx, cz + mz, 3 + miss) && Math.abs(o.y - r.center.getY()) <= 20) {
                return o;
            }
        }
        return null;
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
        for (int i = 0; i < 12; i++) {
            r.nextGarden = 0;
            String w = next(r, r.main(), l.getGameTime());
            if (w == null) {
                break;
            }
            Plan p = Plan.of(l, r, w);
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
                int u = Math.floorMod(x, 6), v = Math.floorMod(z, 6);
                if (!near && u == 0 && v == 0) {
                    way.add(new int[] {cx + x, cz + z, 1});
                }
                way.add(new int[] {cx + x, cz + z, near || u == 0 || v == 0 ? ALLEY : u == 3 && v == 3 ? 2 : BED});
            }
        }
        return way;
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

    static void bed(ServerLevel l, Realm r, int x, int z) {
        BlockPos p = ground(l, x, z);
        if (p == null) {
            return;
        }
        String id = Style.of(r).id();
        Block soil = switch (id) {
            case "folk_wa" -> Blocks.MOSS_BLOCK;
            case "folk_terra" -> Blocks.COARSE_DIRT;
            case "folk_snow", "dark", "dark_ice" -> Blocks.PODZOL;
            case "dark_ash" -> Blocks.CRIMSON_NYLIUM;
            default -> Blocks.GRASS_BLOCK;
        };
        Block[] of = switch (id) {
            case "folk" -> new Block[] {Blocks.RED_TULIP, Blocks.ALLIUM, Blocks.OXEYE_DAISY, Blocks.CORNFLOWER, Blocks.PINK_TULIP};
            case "folk_wa" -> new Block[] {Blocks.PINK_TULIP, Blocks.LILY_OF_THE_VALLEY, Blocks.AZURE_BLUET, Blocks.FERN};
            case "folk_kara" -> new Block[] {Blocks.RED_TULIP, Blocks.ORANGE_TULIP, Blocks.PINK_TULIP, Blocks.ALLIUM};
            case "folk_sand" -> new Block[] {Blocks.ORANGE_TULIP, Blocks.DANDELION, Blocks.POPPY, Blocks.FERN};
            case "folk_terra" -> new Block[] {Blocks.ORANGE_TULIP, Blocks.DANDELION, Blocks.POPPY, Blocks.DEAD_BUSH};
            case "folk_snow", "dark_ice" -> new Block[] {Blocks.BLUE_ORCHID, Blocks.WHITE_TULIP, Blocks.CORNFLOWER, Blocks.FERN};
            case "folk_jungle" -> new Block[] {Blocks.BLUE_ORCHID, Blocks.ORANGE_TULIP, Blocks.ALLIUM, Blocks.FERN};
            case "dark_ash" -> new Block[] {Blocks.CRIMSON_FUNGUS, Blocks.CRIMSON_ROOTS, Blocks.CRIMSON_ROOTS};
            default -> new Block[] {Blocks.ALLIUM, Blocks.CRIMSON_ROOTS, Blocks.DEAD_BUSH};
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
