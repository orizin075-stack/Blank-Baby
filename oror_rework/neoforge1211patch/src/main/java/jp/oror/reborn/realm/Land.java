package jp.oror.reborn.realm;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.core.QuartPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/** (r113) The ground the growing places build on: only natural ground, never a field, a path or what someone has built. */
final class Land {
    static final int WET = Integer.MIN_VALUE, BUILT = Integer.MAX_VALUE;

    private Land() {
    }

    /** (r119) What each state was found to be: a search for a house's place asks it of tens of thousands of blocks, the same few hundred states over and over. */
    private static final java.util.Map<BlockState, Boolean> EARTH = new java.util.IdentityHashMap<>();

    static boolean earth(BlockState s) {
        synchronized (EARTH) {
            return EARTH.computeIfAbsent(s, Land::soil);
        }
    }

    private static boolean soil(BlockState s) {
        return s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY) || s.is(Blocks.SNOW_BLOCK)
            || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE) || s.is(BlockTags.TERRACOTTA) || s.is(Blocks.CALCITE) || s.is(Blocks.POWDER_SNOW)
            || s.is(Blocks.PACKED_ICE) || natural().contains(s.getBlock());                                 // (r114) the frozen peaks are made of it, and no castle of ice found room there
    }

    private static java.util.Set<Block> natural, grown;

    private static void names() {
        java.util.Set<Block> n = new java.util.HashSet<>(List.of(Blocks.DRIPSTONE_BLOCK, Blocks.SUSPICIOUS_GRAVEL, Blocks.SUSPICIOUS_SAND, Blocks.MAGMA_BLOCK, Blocks.INFESTED_STONE, Blocks.SMOOTH_BASALT));
        java.util.Set<Block> g = new java.util.HashSet<>(List.of(Blocks.BEE_NEST, Blocks.COCOA, Blocks.MOSS_CARPET, Blocks.LILY_PAD, Blocks.BIG_DRIPLEAF, Blocks.BIG_DRIPLEAF_STEM, Blocks.SMALL_DRIPLEAF, Blocks.POINTED_DRIPSTONE,
            Blocks.AZALEA, Blocks.FLOWERING_AZALEA, Blocks.BAMBOO_SAPLING, Blocks.COBWEB,
            Blocks.MANGROVE_ROOTS));                                    // (r114, seen: the roots of a mangrove swamp were taken for a building, and the steps from a castle's bridge ended in the air over them)
        for (Block b : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
            net.minecraft.resources.ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b);
            String at = id.getNamespace(), p = id.getPath();
            if (at.equals("iceandfire") && (p.matches("(frozen|chared|crackled)_(dirt|grass|stone|gravel|cobblestone|dirt_path|grass_path)") || p.equals("ash")) || at.equals("create") && p.matches("limestone|ochrum|veridium|crimsite|scoria|scorchia|asurine")
                || p.endsWith("_ore")) {
                n.add(b);
            } else if (at.equals("iceandfire") && p.matches("pixie_house_.*|(fire|frost|lightning)_lily|dragon_ice_spikes")) {
                g.add(b);
            }
        }
        natural = n;
        grown = g;
    }

    /** (r114, seen: of four gates a town had one, for want of ground) The stone and the scorched and frozen earth that the other mods lay into the land, and the ores: ground like any other. */
    private static java.util.Set<Block> natural() {
        if (natural == null) {
            names();
        }
        return natural;
    }

    /** What else grows or hangs in a wood: a bees' nest in its oak was a house to the surveyors. */
    private static java.util.Set<Block> grown() {
        if (grown == null) {
            names();
        }
        return grown;
    }

    /** What may be cleared away for a building: the ground, and what grows on it. */
    static boolean wild(BlockState s) {
        return earth(s) || tree(s) || s.is(Blocks.SNOW) || s.canBeReplaced() || s.is(BlockTags.FLOWERS) || s.is(BlockTags.SAPLINGS) || s.is(Blocks.SUGAR_CANE) || s.is(Blocks.CACTUS)
            || s.is(Blocks.BAMBOO) || s.is(Blocks.BROWN_MUSHROOM) || s.is(Blocks.RED_MUSHROOM) || s.is(Blocks.BROWN_MUSHROOM_BLOCK) || s.is(Blocks.RED_MUSHROOM_BLOCK) || s.is(Blocks.MUSHROOM_STEM)
            || s.is(Blocks.SWEET_BERRY_BUSH) || s.is(Blocks.PUMPKIN) || s.is(Blocks.MELON) || s.is(Blocks.ICE) || s.is(BlockTags.COAL_ORES) || s.is(BlockTags.IRON_ORES) || s.is(BlockTags.COPPER_ORES) || grown().contains(s.getBlock());
    }

    static boolean tree(BlockState s) {
        return s.is(BlockTags.LOGS) || s.is(BlockTags.LEAVES);
    }

    static boolean fungus(BlockState s) {
        return s.is(Blocks.BROWN_MUSHROOM_BLOCK) || s.is(Blocks.RED_MUSHROOM_BLOCK) || s.is(Blocks.MUSHROOM_STEM);
    }

    /** All of the great mushroom that has a block here, into the set; what is set in a neighbour's house stays. */
    static void cap(ServerLevel l, Realm r, Lot mine, BlockPos at, Set<BlockPos> all) {
        ArrayDeque<BlockPos> todo = new ArrayDeque<>();
        todo.add(at.immutable());
        int n = 0;
        while (!todo.isEmpty() && n < 400) {
            BlockPos p = todo.poll();
            if (all.contains(p) || !l.isLoaded(p) || !fungus(l.getBlockState(p)) || Realms.built(l, p)
                || r.lots.stream().anyMatch(o -> o != mine && !o.bare() && p.getX() >= o.x && p.getX() < o.x + o.w && p.getZ() >= o.z && p.getZ() < o.z + o.d && p.getY() <= o.y + o.h)) {
                continue;
            }
            all.add(p);
            n++;
            for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, -1, -1), p.offset(1, 1, 1))) {
                if (!all.contains(q)) {
                    todo.add(q.immutable());
                }
            }
        }
    }

    /** The height of the ground's top block, under trees and grass; WET or BUILT. */
    static int ground(ServerLevel l, int x, int z) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos(x, l.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
        for (int i = 0; i < 48; i++) {
            BlockState s = l.getBlockState(m);
            if (!s.getFluidState().isEmpty()) {
                return WET;
            }
            // (r114, in the tests: the mossy boulders of the old pine woods were taken for walls, and the towns of the north found no ground to build on) there they are rock like any other
            if (earth(s) || s.is(Blocks.MOSSY_COBBLESTONE) && l.getBiome(m).is(net.minecraft.tags.BiomeTags.IS_TAIGA)) {
                return m.getY();
            }
            if (!s.isAir() && !wild(s)) {
                met = s.getBlock();
                return BUILT;
            }
            m.move(0, -1, 0);
        }
        met = Blocks.AIR;
        return BUILT;
    }

    /** What it was that ground() last took for built; how often each has been the reason (why). */
    private static Block met = Blocks.AIR;

    static Block met() {
        return met;
    }

    private static final java.util.Map<Block, Integer> MET = new java.util.HashMap<>();

    /** Where ground() is WET: {the water's top block, the ground under it}; null if it is no water, or deeper than sixteen, or what lies there is not the ground. */
    static int[] water(ServerLevel l, int x, int z) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos(x, l.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
        int top = Integer.MIN_VALUE;
        for (int i = 0; i < 48; i++) {
            BlockState s = l.getBlockState(m);
            if (s.getFluidState().is(net.minecraft.tags.FluidTags.WATER)) {
                top = top == Integer.MIN_VALUE ? m.getY() : top;
            } else if (top != Integer.MIN_VALUE) {
                if (!s.is(Blocks.MANGROVE_ROOTS)) {
                    return earth(s) && top - m.getY() <= 16 ? new int[] {top, m.getY()} : null;
                }
            } else if (!s.isAir() && !wild(s)) {
                return null;
            }
            m.move(0, -1, 0);
        }
        return null;
    }

    private static final int[] NO = new int[7];
    private static final String[] NO_FOR = {"not there", "water", "built", "steep", "a lake", "no way to its door", "a neighbour"};

    private static boolean no(int why) {
        NO[why]++;
        if (why == 2) {
            MET.merge(met, 1, Integer::sum);
        }
        return false;
    }

    /** (the checks) Why there was no place, since it was last asked. */
    static String why() {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < NO.length; i++) {
            if (NO[i] > 0) {
                b.append(b.isEmpty() ? "" : ", ").append(NO_FOR[i]).append(' ').append(NO[i]);
                NO[i] = 0;
            }
        }
        MET.entrySet().stream().sorted((p, q) -> q.getValue() - p.getValue()).limit(4).forEach(e -> b.append("; ").append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(e.getKey()).getPath()).append(' ').append(e.getValue()));
        MET.clear();
        return b.toString();
    }

    /** A place for a building with its middle there: its floor's height, or WET if it cannot be. lot gets its box. */
    static boolean fits(ServerLevel l, Realm r, Lot lot, Plan p, int cx, int cz, int tolerance) {
        return fits(l, r, lot, p, cx, cz, tolerance, false);
    }

    private static final it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap ONCE = new it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap();
    private static final java.util.Map<Long, Block> ONCE_MET = new java.util.HashMap<>();
    private static ServerLevel onceIn;
    private static long onceAt = -1;

    /** (r119: a town that looked for its houses' places stood still for a quarter of a second) The ground of a column, looked at once in a tick however many plots lie over it. */
    private static int once(ServerLevel l, int x, int z) {
        if (onceIn != l || onceAt != l.getGameTime()) {
            onceIn = l;
            onceAt = l.getGameTime();
            ONCE.clear();
            ONCE_MET.clear();
        }
        long k = (long) x << 32 | z & 0xffffffffL;
        if (ONCE.containsKey(k)) {
            met = ONCE_MET.getOrDefault(k, met);
            return ONCE.get(k);
        }
        int g = ground(l, x, z);
        ONCE.put(k, g);
        if (g == BUILT) {
            ONCE_MET.put(k, met);
        }
        return g;
    }

    /** (r114, seen: the footpaths of the first houses ran across every free place of a hilly town, and four others found no ground) After the third search a trodden path is ground like any other; it is dug over (Works). */
    private static int site(ServerLevel l, Realm r, int x, int z) {
        int g = once(l, x, z);
        if (g == BUILT && r.tries >= 2) {
            int y = l.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
            return l.getBlockState(new BlockPos(x, y, z)).is(Blocks.DIRT_PATH) ? y : Infill.alley(l, r, new BlockPos(x, y, z)) ? y : g;
        }
        if (g == BUILT) {                                               // (the paving about the houses is taken up again for a new one)
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
            return Infill.alley(l, r, new BlockPos(x, y, z)) ? y : g;
        }
        return g;
    }

    /** (Infill) The same for a plot between the houses: a footpath there is taken up, the plot's own paving takes its place. */
    static int plot(ServerLevel l, Realm r, int x, int z) {
        int g = site(l, r, x, z);
        if (g == BUILT) {
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
            return l.getBlockState(new BlockPos(x, y, z)).is(Blocks.DIRT_PATH) ? y : g;
        }
        return g;
    }

    /** quay: it may stand in the water, on a quay they fill up themselves (Works.level); a village by a river or the sea had no ground for its castle, and so was never a kingdom. */
    static boolean fits(ServerLevel l, Realm r, Lot lot, Plan p, int cx, int cz, int tolerance, boolean quay) {
        lot.w = p.width(lot.turn);
        lot.d = p.depth(lot.turn);
        lot.h = p.h;
        lot.x = cx - lot.w / 2;
        lot.z = cz - lot.d / 2;
        BlockPos a = new BlockPos(lot.x - 5, l.getMinBuildHeight(), lot.z - 5), b = new BlockPos(lot.x + lot.w + 5, l.getMinBuildHeight(), lot.z + lot.d + 5);
        if (!l.hasChunksAt(a, b)) {
            return no(0);
        }
        // nine points first, then every column
        int[] some = new int[9];
        int n = 0, sea = Integer.MIN_VALUE, wet = 0, odd = 0;
        boolean edge = edge(lot.plan) && r.tries >= 2;                   // (r114) a gate has one place only: a boulder or an old path is no reason to leave the wall without it
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                some[n] = lies(l, r, lot, lot.x + i * (lot.w - 1) / 2, lot.z + j * (lot.d - 1) / 2);
                int[] w = quay && some[n] == WET ? water(l, lot.x + i * (lot.w - 1) / 2, lot.z + j * (lot.d - 1) / 2) : null;
                if (w != null) {
                    some[n] = w[0];
                    sea = Math.max(sea, w[0]);
                }
                if (some[n] == BUILT && edge && !own(l, lot.x + i * (lot.w - 1) / 2, lot.z + j * (lot.d - 1) / 2) && odd++ < 3 && n > 0) {
                    some[n] = some[n - 1];
                }
                if (some[n] == WET || some[n] == BUILT) {
                    return no(some[n] == WET ? 1 : 2);
                }
                n++;
            }
        }
        java.util.Arrays.sort(some);
        if (some[8] - some[0] > tolerance) {
            return no(3);
        }
        lot.y = Math.max(some[4], sea == Integer.MIN_VALUE ? some[4] : sea + 1);
        boolean set = lot.plan != null && !Terrace.soft(r, lot.plan);
        if (set && sea == Integer.MIN_VALUE) {
            // (r113) the castle a little up the slope, on its wall; a house level with the ground at its door, if that is no far cry from the middle of it
            if (Terrace.grand(lot.plan)) {
                lot.y = some[lot.plan.startsWith("keep") ? 5 : 4];
            } else {
                BlockPos s = Terrace.sill(lot, p);
                int g = lies(l, r, lot, s.getX(), s.getZ());
                lot.y = g == WET || g == BUILT ? some[4] : Math.max(some[2], Math.min(some[6], g));
            }
        }
        for (int x = lot.x - 1; x <= lot.x + lot.w; x++) {
            for (int z = lot.z - 1; z <= lot.z + lot.d; z++) {
                int g = lies(l, r, lot, x, z);
                int[] w = quay && g == WET ? water(l, x, z) : null;
                if (w != null) {
                    if (w[0] > lot.y) {
                        return no(1);
                    }
                    g = w[0];
                    wet++;
                }
                if (g == BUILT && edge && odd++ < lot.w * lot.d / 7 && !own(l, x, z)) {
                    continue;
                }
                if (g == WET || g == BUILT || Math.abs(g - lot.y) > tolerance) {
                    return no(g == WET ? 1 : g == BUILT ? 2 : 3);
                }
            }
        }
        lot.aux = some[8] - some[0] + wet / 40;                         // (the less water the better)
        // (r114) a house may have a puddle under it, which is filled up; it does not stand in a lake
        boolean house = quay && !lot.plan.startsWith("keep");
        if (house && wet * (edge ? 3 : 12) > lot.w * lot.d * 2) {
            return no(4);
        }
        if (set && !edge && (!quay || house) && Terrace.approach(l, r, lot, p) < 0) {
            return no(5);                                               // no way up to its door
        }
        // (r114) in a street they stand close; (r115, the user: "なんか一部の建物重なってない？") but not eaves in eaves, nor a roof against the next tower's wall: an alley a block wide is left between any two of them, two beside what is tall
        int alley = tall(lot.plan) ? 2 : 1;
        BoundingBox mine = lot.box(edge ? 0 : Infill.any(lot.plan) ? 1 : set && !Terrace.grand(lot.plan) ? Math.max(alley, lot.aux <= 4 ? 1 : 2) : 3);
        for (Lot o : r.lots) {
            if (!o.bare() && meets(o.box(!edge && tall(o.plan) && !Infill.any(lot.plan) ? 1 : 0), mine)) {
                return no(6);
            }
        }
        return !BuildingGuard.inCapital(new BlockPos(cx, lot.y, cz), 64);
    }

    /** What rises over the roofs about it. */
    private static boolean tall(String plan) {
        return plan != null && (plan.startsWith("tower") || plan.startsWith("hall_") || plan.startsWith("corner") || plan.startsWith("gate"));
    }

    private static int lies(ServerLevel l, Realm r, Lot lot, int x, int z) {
        int g = Infill.any(lot.plan) ? plot(l, r, x, z) : site(l, r, x, z);
        // (r114, seen: the gate before the castle was never built, for the castle's own road and its steps lay there) a gate stands over the road
        return g == BUILT && edge(lot.plan) ? Terrace.trodden(l, r, x, z) : g;
    }

    /** The plans that have one place in the wall and no other. */
    static boolean edge(String plan) {
        return plan != null && (plan.startsWith("gate") || plan.startsWith("corner"));
    }

    /** Whether something of somebody's stands there: a chest, a furnace, a bed, whatever keeps something. */
    private static boolean own(ServerLevel l, int x, int z) {
        int top = l.getHeight(Heightmap.Types.WORLD_SURFACE, x, z);
        for (int y = top; y > top - 8; y--) {
            BlockPos p = new BlockPos(x, y, z);
            if (l.getBlockState(p).hasBlockEntity() || l.getBlockState(p).is(BlockTags.BEDS) || l.getBlockState(p).is(BlockTags.DOORS)) {
                return true;
            }
        }
        return false;
    }

    private static boolean meets(BoundingBox a, BoundingBox b) {
        return a.minX() <= b.maxX() && a.maxX() >= b.minX() && a.minZ() <= b.maxZ() && a.maxZ() >= b.minZ();
    }

    /** Which way a building looks that stands there: to the middle. */
    static int facing(int dx, int dz) {
        return Math.abs(dz) >= Math.abs(dx) ? dz <= 0 ? 0 : 2 : dx > 0 ? 1 : 3;
    }

    /** The best ground for a plan between two distances from the middle; null if there is none. */
    static Lot find(ServerLevel l, Realm r, String name, Plan p, int near, int far, int tolerance) {
        Lot best = null;
        double least = Double.MAX_VALUE;
        double turn = l.random.nextDouble() * Math.PI * 2;
        boolean ward = keepGround(r);
        // four ways to turn it where it stands askew of the middle: a long house may lie along the slope
        for (int q = near; q <= far; q += 4) {
            int n = Math.max(8, q * 6 / 7);
            for (int i = 0; i < n; i++) {
                double a = turn + Math.PI * 2 * i / n;
                int dx = (int) Math.round(Math.cos(a) * q), dz = (int) Math.round(Math.sin(a) * q);
                Lot t = new Lot();
                t.plan = name;
                t.turn = facing(dx, dz);
                int hw = p.width(t.turn) / 2, hd = p.depth(t.turn) / 2;
                // the ways from the middle to the gates stay open, and the lanes
                if (!name.equals("keep") && r.across(dx - hw, dz - hd, dx - hw + p.width(t.turn) - 1, dz - hd + p.depth(t.turn) - 1)) {
                    continue;
                }
                int reach = Math.max(Math.abs(dx) + hw, Math.abs(dz) + hd), least_ = Math.max(Math.abs(dx) - hw, Math.abs(dz) - hd);
                if (reach > r.half - 3 && least_ < r.half + 4) {      // inside the wall or outside it, never on it
                    continue;
                }
                int cx = r.center.getX() + dx, cz = r.center.getZ() + dz;
                if (ward && least_ >= r.half + 4 && Math.min(Math.abs(dx), Math.abs(dz)) <= 52 + Math.max(hw, hd)) {
                    continue;
                }
                if (!fits(l, r, t, p, cx, cz, tolerance) || Math.abs(t.y - r.center.getY()) > 14) {
                    continue;
                }
                double score = (q - near) * 0.35 + t.aux * 2.2 + Math.abs(t.y - r.center.getY()) * 0.6 + l.random.nextDouble() * 3;
                if (score < least) {
                    least = score;
                    best = t;
                }
            }
        }
        return best;
    }

    /**
     * (r114, "街も同じ感じで作っていって") A place in a street: its front to the avenue or the lane, a step back from it, close by the next house in the same row. (They stood about on the grass, each for itself, all looking
     * to the middle.) What is nearer the middle is built first; the inn and the store want the avenue, the smiths' smoke a lane.
     */
    static Lot row(ServerLevel l, Realm r, String name, Plan p, int tolerance) {
        int[] n = r.lanes();
        int[][] streets = {{0, 0, 3}, {1, 0, 3}, {0, n[0], 2}, {0, n[1], 2}, {1, n[2], 2}, {1, n[3], 2}};
        record Try(int dx, int dz, int turn, double score) {
        }
        List<Try> all = new java.util.ArrayList<>();
        for (int[] s : streets) {
            for (int side = -1; side <= 1; side += 2) {
                int turn = s[0] == 0 ? side > 0 ? 1 : 3 : side > 0 ? 2 : 0, w = p.width(turn), d = p.depth(turn), deep = s[0] == 0 ? w : d, along = s[0] == 0 ? d : w;
                int low = side > 0 ? s[1] + s[2] + 1 : s[1] - s[2] - deep;          // where it begins, across the street
                if (Math.max(Math.abs(low), Math.abs(low + deep - 1)) > r.half - 4) {
                    continue;
                }
                for (int a = -r.half + 5; a + along - 1 <= r.half - 5; a++) {
                    int x0 = s[0] == 0 ? low : a, z0 = s[0] == 0 ? a : low;
                    if (r.across(x0, z0, x0 + w - 1, z0 + d - 1)) {
                        continue;
                    }
                    if (taken(r, x0, z0, w, d)) {                       // (the best places by the score are those beside the houses that stand, and most of them in one: the search looked at nothing else and found no ground)
                        continue;
                    }
                    int cx = x0 + w / 2, cz = z0 + d / 2;
                    double score = Math.hypot(cx, cz) * 0.3 + l.random.nextDouble() * 5;
                    boolean avenue = s[2] == 3;
                    score += switch (Realms.planName(name)) {
                        case "hall_4", "hall_2" -> avenue ? -14 : 0;          // (the market and the house of prayer by the square, as in Djenne, Suzdal, Luang Prabang)
                        case "hall_1", "hall_3" -> avenue ? -6 : 0;
                        case "tavern", "store" -> avenue ? -8 : 0;
                        case "forge" -> avenue ? 8 : 0;
                        case "tower" -> avenue ? -4 : 0;
                        default -> 0;
                    };
                    for (Lot o : r.lots) {                              // a neighbour in the row
                        int ox = o.x - r.center.getX(), oz = o.z - r.center.getZ();
                        if (o.bare() || o.turn != turn || !(s[0] == 0 ? side > 0 ? ox == x0 : ox + o.w == x0 + w : side > 0 ? oz == z0 : oz + o.d == z0 + d)) {
                            continue;
                        }
                        int gap = s[0] == 0 ? Math.max(oz - (z0 + d), z0 - (oz + o.d)) : Math.max(ox - (x0 + w), x0 - (ox + o.w));
                        // (r114, the user: "実際の街並みとかも調べてみ") the houses of an old town stand close along the street, on narrow deep plots; between every third pair a broader passage leads to the workshops and sheds behind
                        // (r115: their eaves were in one another's roofs) an alley's breadth apart, never wall to wall
                        boolean way = Math.floorMod(o.x * 31 + o.z * 17, 3) == 0;
                        score += gap < 0 || gap > 6 ? 0 : gap == 0 ? 6 : gap == 1 ? way ? -4 : -12 : gap == 2 ? way ? -12 : -9 : gap == 3 ? -4 : 4;
                    }
                    int c1 = s[0] == 0 ? n[2] : n[0], c2 = s[0] == 0 ? n[3] : n[1], e = a + along - 1;       // the ends of the block: the streets that cross
                    for (int[] c : new int[][] {{0, 3}, {c1, 2}, {c2, 2}}) {
                        int to = a > c[0] ? a - c[0] - c[1] - 1 : c[0] - c[1] - 1 - e;
                        score += to < 0 || to > 6 ? 0 : to <= 1 ? -5 : 3;
                    }
                    all.add(new Try(cx, cz, turn, score));
                }
            }
        }
        all.sort(java.util.Comparator.comparingDouble(Try::score));
        Lot best = null;
        double least = Double.MAX_VALUE;
        int looked = 0;
        for (Try t : all) {
            if (t.score >= least || looked > 420) {
                break;
            }
            Lot o = new Lot();
            o.plan = name;
            o.turn = t.turn;
            looked++;
            if (!fits(l, r, o, p, r.center.getX() + t.dx, r.center.getZ() + t.dz, tolerance + Math.max(p.w, p.d) / 6, !Terrace.soft(r, name)) || Math.abs(o.y - r.center.getY()) > 20) {
                continue;
            }
            double score = t.score + o.aux * 2.2 + Math.abs(o.y - r.center.getY()) * 0.6;
            if (score < least) {
                least = score;
                best = o;
            }
        }
        return best;
    }

    /** Does a house stand on any of this ground (from the town's middle)? */
    private static boolean taken(Realm r, int x0, int z0, int w, int d) {
        int x = r.center.getX() + x0, z = r.center.getZ() + z0;
        for (Lot o : r.lots) {
            if (!o.bare() && x < o.x + o.w && x + w > o.x && z < o.z + o.d && z + d > o.z) {
                return true;
            }
        }
        return false;
    }

    /** (r114) Until the castle stands the ground before the four gates is kept free for it. */
    static boolean keepGround(Realm r) {
        return r.next <= Realm.WORKS.lastIndexOf("keep") || !r.has("keep");
    }

    // ------------------------------------------------------------------------------------- the map, before the land is there
    /** How good a place for a new village the map shows there (0 best), or -1. */
    static double promise(ServerLevel l, int x, int z) {
        var gen = l.getChunkSource().getGenerator();
        var random = l.getChunkSource().randomState();
        int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE, sum = 0;
        for (int i = -1; i <= 1; i++) {
            for (int j = -1; j <= 1; j++) {
                int h = gen.getBaseHeight(x + i * 44, z + j * 44, Heightmap.Types.OCEAN_FLOOR_WG, l, random);
                if (h <= l.getSeaLevel()) {
                    return -1;
                }
                lo = Math.min(lo, h);
                hi = Math.max(hi, h);
                sum += h;
            }
        }
        var biome = gen.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(x), QuartPos.fromBlock(sum / 9), QuartPos.fromBlock(z), random.sampler());
        if (biome.is(BiomeTags.IS_OCEAN) || biome.is(BiomeTags.IS_RIVER) || biome.is(BiomeTags.IS_BEACH)) {
            return -1;
        }
        if (hi - lo > 18) {
            return -1;
        }
        // (r113, "ちょうどよい土地を探したり") level first; then wood and grass about it rather than sand, ice or bare rock, and not up on a mountain
        double w = hi - lo;
        w -= biome.is(BiomeTags.IS_FOREST) || biome.is(net.neoforged.neoforge.common.Tags.Biomes.IS_PLAINS) ? 3 : 0;
        w += biome.is(BiomeTags.IS_BADLANDS) || biome.is(net.neoforged.neoforge.common.Tags.Biomes.IS_DESERT) || biome.is(net.neoforged.neoforge.common.Tags.Biomes.IS_SNOWY) || biome.is(BiomeTags.IS_MOUNTAIN) ? 5 : 0;
        w += sum / 9 > l.getSeaLevel() + 45 ? 3 : 0;
        return Math.max(0, w + 3);
    }

    // ------------------------------------------------------------------------------------- trees
    /** (r114, seen: a bare trunk before the door of a smithy; its crown had gone with the next tree's, and without leaves it was a house's post) The trunks on a new building's own ground, looked at while they had their crowns. */
    private static final Set<Long> SURE = new HashSet<>();

    static void sure(java.util.Collection<BlockPos> trunks) {
        if (SURE.size() > 4000) {
            SURE.clear();
        }
        trunks.forEach(t -> SURE.add(t.asLong()));
    }

    /** What a mangrove stands on: its roots under the trunk go with it, and the water comes back where it stood in them. */
    private static void roots(ServerLevel l, BlockPos trunk) {
        ArrayDeque<BlockPos> todo = new ArrayDeque<>(List.of(trunk.below()));
        Set<BlockPos> seen = new HashSet<>();
        while (!todo.isEmpty() && seen.size() < 160) {
            BlockPos p = todo.poll();
            if (Math.abs(p.getX() - trunk.getX()) > 5 || Math.abs(p.getZ() - trunk.getZ()) > 5 || !l.isLoaded(p) || !l.getBlockState(p).is(Blocks.MANGROVE_ROOTS) || !seen.add(p)) {
                continue;
            }
            for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
                todo.add(p.relative(d));
            }
        }
        for (BlockPos p : seen) {
            l.setBlock(p, l.getFluidState(p).createLegacyBlock(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        }
    }

    /** Takes a whole tree away, so that no crown is left hanging over a new roof; the logs that came of it (none: it was no tree, or part of a house). */
    static ItemStack fell(ServerLevel l, BlockPos at) {
        boolean sure = SURE.contains(at.asLong());
        ItemStack wood = whole(l, at);
        SURE.remove(at.asLong());
        if (wood.isEmpty() && sure && earth(l.getBlockState(at.below()))) {
            // (r114, in the tests: a trunk before a smithy's door, and beside it a boulder: "part of a house", and it stood there for good) it grew on this ground, that was seen: the trunk itself comes down, no more
            BlockPos.MutableBlockPos m = at.mutable();
            int n = 0;
            while (n < 24 && l.getBlockState(m).is(BlockTags.LOGS) && !Realms.built(l, m)) {
                wood = new ItemStack(l.getBlockState(m).getBlock(), ++n);
                l.levelEvent(2001, m, Block.getId(l.getBlockState(m)));
                air(l, m.immutable());
                m.move(0, 1, 0);
            }
        }
        return wood;
    }

    private static ItemStack whole(ServerLevel l, BlockPos at) {
        Set<BlockPos> logs = new HashSet<>();
        ArrayDeque<BlockPos> todo = new ArrayDeque<>();
        todo.add(at.immutable());
        while (!todo.isEmpty() && logs.size() < 640) {
            BlockPos p = todo.poll();
            if (!l.isLoaded(p) || !l.getBlockState(p).is(BlockTags.LOGS) || !logs.add(p)) {
                continue;
            }
            if (Realms.built(l, p)) {
                return ItemStack.EMPTY;                                // it leans on a house: the house's posts are not its own
            }
            for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, 0, -1), p.offset(1, 1, 1))) {
                if (!logs.contains(q)) {
                    BlockState s = l.getBlockState(q);
                    if (!s.isAir() && !wild(s) && s.getFluidState().isEmpty() && !s.is(Blocks.VINE) && !s.is(Blocks.BEE_NEST) && !s.is(Blocks.COCOA)
                        && !s.is(BlockTags.LOGS) && s.isCollisionShapeFullBlock(l, q)) {
                        return ItemStack.EMPTY;                        // planks, stone or glass at it: part of a house
                    }
                    todo.add(q.immutable());
                }
            }
        }
        // the posts of a house are logs too: a tree has leaves
        Set<BlockPos> leaves = new HashSet<>();
        for (BlockPos p : logs) {
            // (inside a thick trunk there are none)
            if (l.getBlockState(p.north()).is(BlockTags.LOGS) && l.getBlockState(p.south()).is(BlockTags.LOGS) && l.getBlockState(p.east()).is(BlockTags.LOGS)) {
                continue;
            }
            for (BlockPos q : BlockPos.betweenClosed(p.offset(-3, -1, -3), p.offset(3, 3, 3))) {
                BlockState s = l.isLoaded(q) ? l.getBlockState(q) : Blocks.AIR.defaultBlockState();
                // (leaves someone has set stay, and make no tree of a cabin)
                if (s.is(BlockTags.LEAVES) && !(s.hasProperty(net.minecraft.world.level.block.LeavesBlock.PERSISTENT) && s.getValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT))) {
                    leaves.add(q.immutable());
                }
            }
        }
        if (!SURE.contains(at.asLong()) && leaves.size() < 6 || logs.isEmpty()) {
            return ItemStack.EMPTY;
        }
        ItemStack wood = new ItemStack(l.getBlockState(at).getBlock(), Math.min(64, logs.size()));
        // it comes down before one's eyes: the breaking of some of it
        int seen = 0;
        for (BlockPos p : logs) {
            if (seen++ < 8) {
                l.levelEvent(2001, p, Block.getId(l.getBlockState(p)));
            }
        }
        for (BlockPos p : leaves) {
            if (seen++ % 9 == 0) {
                l.levelEvent(2001, p, Block.getId(l.getBlockState(p)));
            }
        }
        for (BlockPos p : logs) {
            air(l, p);
        }
        roots(l, at);
        for (BlockPos p : leaves) {
            air(l, p);
        }
        // what hung on it falls with it; the leaves beyond learn that their trunk is gone (and wither as the game has it)
        leaves.addAll(logs);
        for (BlockPos p : leaves) {
            for (net.minecraft.core.Direction d : net.minecraft.core.Direction.values()) {
                BlockPos q = p.relative(d);
                BlockState s = l.isLoaded(q) ? l.getBlockState(q) : Blocks.AIR.defaultBlockState();
                if (s.is(Blocks.VINE) || s.is(Blocks.COCOA)) {
                    BlockPos.MutableBlockPos m = q.mutable();
                    while (l.getBlockState(m).is(Blocks.VINE) || l.getBlockState(m).is(Blocks.COCOA)) {
                        l.setBlock(m, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                        m.move(0, -1, 0);
                    }
                } else if (s.is(BlockTags.LEAVES)) {
                    l.scheduleTick(q, s.getBlock(), 1);
                }
            }
        }
        return wood;
    }

    static void air(ServerLevel l, BlockPos p) {
        l.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        // snow or grass left without its ground
        BlockPos up = p.above();
        BlockState s = l.getBlockState(up);
        if (!s.isAir() && !tree(s) && !s.canSurvive(l, up)) {
            l.setBlock(up, Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        }
    }

    static void put(ServerLevel l, BlockPos p, BlockState s) {
        l.setBlock(p, s, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
    }
}
