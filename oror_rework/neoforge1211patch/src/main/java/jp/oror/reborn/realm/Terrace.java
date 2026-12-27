package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

/**
 * (r113, then "地形に合わせて生成されるようにして") How a building sits on ground that is not flat. The hill stays a hill: on its low side the building stands on a wall of the country's own stone that spreads
 * as it goes down, with buttresses; on its high side a walk is cut round it and the hill held back by a wall as high as the hill is there; from the door steps go down, or up, to the ground as it
 * was. Where the houses of the forest folk overhang, posts. Before, a flat place was made for each: earth heaped under it and the hill cut away in a slope of steps all round.
 */
final class Terrace {
    /** What a country builds its foundations of. */
    record Stones(BlockState[] mix, BlockState trim, Block stair, Block slab, Block wall, Block post, Block lamp, boolean stilts) {
        /** The wall itself, one stone all over. */
        BlockState at(int x, int y, int z) {
            return this.mix[0];
        }

        /**
         * The wall over the ground it rises from. (r114, from the builders' lesson the user sent: rough stone strewn through a whole wall is the beginner's mistake, it only soils what is smooth, and
         * a change of colour has to mean something. Here four sorts lay at random.) Clean masonry; damp and moss climb a block or three out of the earth, in patches; a course of dressed stone runs round
         * every sixth row.
         */
        BlockState at(int x, int y, int z, int ground) {
            int up = y - ground;
            if (up > 3) {
                return Math.floorMod(y, 6) == 0 ? this.trim : this.mix[0];
            }
            int a = Math.floorDiv(x, 3) * 71 + Math.floorDiv(z, 3) * 113, patch = Math.floorMod(a ^ a >> 3, 10), grain = Math.floorMod(x * 73 + y * 151 + z * 37 + (x ^ z) * 13, 10);
            int soiled = up <= 1 ? 6 : up == 2 ? 3 : 1;
            return (patch + grain) / 2 >= soiled ? this.mix[0] : this.mix[grain % 3 == 0 && this.mix.length > 2 ? 2 : 1 % this.mix.length];
        }
    }

    private static Stones s(Block trim, Block stair, Block slab, Block wall, Block post, Block lamp, boolean stilts, Block... mix) {
        BlockState[] m = new BlockState[mix.length];
        for (int i = 0; i < m.length; i++) {
            m[i] = mix[i].defaultBlockState();
        }
        return new Stones(m, trim.defaultBlockState(), stair, slab, wall, post, lamp, stilts);
    }

    private static final Map<String, Stones> ALL = Map.ofEntries(
        Map.entry("folk", s(Blocks.POLISHED_ANDESITE, Blocks.STONE_BRICK_STAIRS, Blocks.STONE_BRICK_SLAB, Blocks.COBBLESTONE_WALL, Blocks.OAK_LOG, Blocks.LANTERN, false, Blocks.STONE_BRICKS, Blocks.COBBLESTONE, Blocks.MOSSY_COBBLESTONE)),
        Map.entry("folk_wa", s(Blocks.POLISHED_ANDESITE, Blocks.ANDESITE_STAIRS, Blocks.ANDESITE_SLAB, Blocks.ANDESITE_WALL, Blocks.DARK_OAK_LOG, Blocks.LANTERN, false, Blocks.STONE, Blocks.ANDESITE, Blocks.MOSSY_COBBLESTONE)),
        Map.entry("folk_heian", s(Blocks.SMOOTH_STONE, Blocks.STONE_STAIRS, Blocks.SMOOTH_STONE_SLAB, Blocks.ANDESITE_WALL, Blocks.STRIPPED_OAK_LOG, Blocks.LANTERN, false, Blocks.STONE, Blocks.ANDESITE, Blocks.MOSSY_COBBLESTONE)),
        Map.entry("folk_kara", s(Blocks.POLISHED_ANDESITE, Blocks.STONE_BRICK_STAIRS, Blocks.STONE_BRICK_SLAB, Blocks.TUFF_BRICK_WALL, Blocks.STRIPPED_MANGROVE_LOG, Blocks.LANTERN, false, Blocks.TUFF_BRICKS, Blocks.TUFF, Blocks.TUFF)),
        Map.entry("folk_sand", s(Blocks.CUT_SANDSTONE, Blocks.SANDSTONE_STAIRS, Blocks.SANDSTONE_SLAB, Blocks.SANDSTONE_WALL, Blocks.STRIPPED_JUNGLE_LOG, Blocks.LANTERN, false, Blocks.SMOOTH_SANDSTONE, Blocks.SANDSTONE, Blocks.SANDSTONE)),
        Map.entry("folk_terra", s(Blocks.CUT_RED_SANDSTONE, Blocks.MUD_BRICK_STAIRS, Blocks.MUD_BRICK_SLAB, Blocks.MUD_BRICK_WALL, Blocks.STRIPPED_ACACIA_LOG, Blocks.LANTERN, false, Blocks.MUD_BRICKS, Blocks.PACKED_MUD, Blocks.PACKED_MUD)),
        Map.entry("folk_snow", s(Blocks.POLISHED_ANDESITE, Blocks.COBBLESTONE_STAIRS, Blocks.COBBLESTONE_SLAB, Blocks.COBBLESTONE_WALL, Blocks.SPRUCE_LOG, Blocks.LANTERN, false, Blocks.STONE_BRICKS, Blocks.COBBLESTONE, Blocks.MOSSY_STONE_BRICKS)),
        Map.entry("folk_jungle", s(Blocks.SMOOTH_STONE, Blocks.MOSSY_COBBLESTONE_STAIRS, Blocks.MOSSY_COBBLESTONE_SLAB, Blocks.MOSSY_COBBLESTONE_WALL, Blocks.JUNGLE_LOG, Blocks.LANTERN, true, Blocks.MOSSY_STONE_BRICKS, Blocks.MOSSY_COBBLESTONE, Blocks.MOSS_BLOCK)),
        Map.entry("dark", s(Blocks.POLISHED_DEEPSLATE, Blocks.COBBLED_DEEPSLATE_STAIRS, Blocks.COBBLED_DEEPSLATE_SLAB, Blocks.COBBLED_DEEPSLATE_WALL, Blocks.DARK_OAK_LOG, Blocks.SOUL_LANTERN, false, Blocks.DEEPSLATE_BRICKS, Blocks.COBBLED_DEEPSLATE, Blocks.COBBLED_DEEPSLATE)),
        Map.entry("dark_ash", s(Blocks.POLISHED_BLACKSTONE, Blocks.POLISHED_BLACKSTONE_BRICK_STAIRS, Blocks.POLISHED_BLACKSTONE_BRICK_SLAB, Blocks.POLISHED_BLACKSTONE_BRICK_WALL, Blocks.MANGROVE_LOG, Blocks.LANTERN, false, Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.BLACKSTONE, Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS)),
        Map.entry("dark_ice", s(Blocks.DEEPSLATE_TILES, Blocks.DEEPSLATE_BRICK_STAIRS, Blocks.DEEPSLATE_BRICK_SLAB, Blocks.DEEPSLATE_BRICK_WALL, Blocks.SPRUCE_LOG, Blocks.SOUL_LANTERN, false, Blocks.DEEPSLATE_BRICKS, Blocks.COBBLED_DEEPSLATE, Blocks.COBBLED_DEEPSLATE)));

    /** What a country's streets are paved with, and their kerbs. (The streets of Edo and of the court's city were of beaten earth between gutters of stone.) */
    private static final Map<String, Block[]> PAVE = Map.ofEntries(
        Map.entry("folk", new Block[] {Blocks.POLISHED_ANDESITE, Blocks.STONE_BRICKS}),
        Map.entry("folk_wa", new Block[] {Blocks.PACKED_MUD, Blocks.POLISHED_ANDESITE}),
        Map.entry("folk_heian", new Block[] {Blocks.PACKED_MUD, Blocks.SMOOTH_STONE}),
        Map.entry("folk_kara", new Block[] {Blocks.POLISHED_ANDESITE, Blocks.STONE_BRICKS}),
        Map.entry("folk_sand", new Block[] {Blocks.SMOOTH_SANDSTONE, Blocks.CUT_SANDSTONE}),
        Map.entry("folk_terra", new Block[] {Blocks.PACKED_MUD, Blocks.MUD_BRICKS}),
        Map.entry("folk_snow", new Block[] {Blocks.STONE_BRICKS, Blocks.POLISHED_ANDESITE}),
        Map.entry("folk_jungle", new Block[] {Blocks.STONE_BRICKS, Blocks.MOSSY_STONE_BRICKS}),
        Map.entry("dark", new Block[] {Blocks.DEEPSLATE_BRICKS, Blocks.POLISHED_DEEPSLATE}),
        Map.entry("dark_ash", new Block[] {Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.POLISHED_BLACKSTONE}),
        Map.entry("dark_ice", new Block[] {Blocks.DEEPSLATE_TILES, Blocks.POLISHED_DEEPSLATE}));

    static Block[] pave(Realm r) {
        return PAVE.getOrDefault(Style.of(r).id(), PAVE.get(r.dark ? "dark" : "folk"));
    }

    static Stones of(Realm r) {
        return ALL.getOrDefault(Style.of(r).id(), ALL.get(r.dark ? "dark" : "folk"));
    }

    private Terrace() {
    }

    /** The fields, the pens and the tents lie on earth, as they did. */
    static boolean soft(Realm r, String plan) {
        return r.dark && plan.startsWith("home_1") || plan.startsWith("field") || Infill.any(plan) || plan.startsWith("pen") || plan.startsWith("tent") || plan.startsWith("square");
    }

    /** What stands for show, or against guns. */
    static boolean grand(String plan) {
        return plan.startsWith("keep") || plan.startsWith("gate") || plan.startsWith("corner") || plan.startsWith("tower") || plan.startsWith("bastion") || plan.startsWith("battery") || plan.startsWith("skydock");
    }

    // ------------------------------------------------------------------------------------- the way in
    static Direction out(Lot lot) {
        return new Direction[] {Direction.SOUTH, Direction.WEST, Direction.NORTH, Direction.EAST}[lot.turn & 3];
    }

    /** The first open place before the door, on the floor's level: past the last of the building that is on the ground there. */
    static BlockPos sill(Lot lot, Plan p) {
        int dx = p.w / 2, edge = -1;
        if (p.door >= 0) {
            dx = p.door;
        }
        for (Plan.Part q : p.door >= 0 ? List.<Plan.Part>of() : p.parts) {
            if (q.state().getBlock() instanceof DoorBlock && q.state().getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER && q.y() <= 2 && q.z() > edge && p.last(q.x()) - q.z() <= 3) {
                dx = q.x();
                edge = q.z();
            }
        }
        BlockPos in = at(lot, p, dx, Math.max(0, p.last(dx)));
        return in.relative(out(lot));
    }

    /** Where a place of the plan's comes, as it is turned. */
    private static BlockPos at(Lot lot, Plan p, int x, int z) {
        return switch (lot.turn & 3) {
            case 1 -> new BlockPos(lot.x + p.d - 1 - z, lot.y, lot.z + x);
            case 2 -> new BlockPos(lot.x + p.w - 1 - x, lot.y, lot.z + p.d - 1 - z);
            case 3 -> new BlockPos(lot.x + z, lot.y, lot.z + p.w - 1 - x);
            default -> new BlockPos(lot.x + x, lot.y, lot.z + z);
        };
    }

    /** Is there somewhere to stand, no more than so much over or under this. */
    /** The height of the realm's own paving there, no more than so many blocks from a height, with room for a man over it; or BUILT. */
    private static int street(ServerLevel l, Realm r, int x, int y, int z, int by) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        Stones k = of(r);
        for (int i = 0; i <= 2 * by; i++) {                             // the nearest first
            int h = y + (i % 2 == 0 ? i / 2 : -(i + 1) / 2);
            BlockState s = l.getBlockState(p.set(x, h, z));
            // (r114, in the tests: a shelter of somebody's stood at the top of a slope, and the floor of a cave under that slope was taken for the street before the door) what the realm paves its ways with, and nothing else
            if (!(s.is(Blocks.DIRT_PATH) || s.is(k.stair) || s.is(k.trim.getBlock()) || s.is(Infill.paving(r)) || paved(r, k, s))) {
                continue;
            }
            if (!s.getCollisionShape(l, p).isEmpty() && l.getBlockState(p.set(x, h + 1, z)).getCollisionShape(l, p).isEmpty() && l.getBlockState(p.set(x, h + 2, z)).getCollisionShape(l, p).isEmpty()) {
                return h;
            }
        }
        return Land.BUILT;
    }

    private static boolean paved(Realm r, Stones k, BlockState s) {
        for (BlockState m : k.mix) {
            if (s.is(m.getBlock())) {
                return true;
            }
        }
        for (Block b : pave(r)) {
            if (s.is(b)) {
                return true;
            }
        }
        return false;
    }

    /** How many steps from the door to the ground; -1 if it would be a cliff or a lake. */
    static int approach(ServerLevel l, Realm r, Lot lot, Plan p) {
        int[] m = meets(l, r, sill(lot, p), out(lot), lot.y);
        return m == null ? -1 : m[0];
    }

    /** Where steps from a floor meet the ground, or a street: {how many places on, how high it is there, 1 if that is a street}; null if it would be a cliff or a lake. */
    private static int[] meets(ServerLevel l, Realm r, BlockPos a, Direction d, int floor) {
        for (int i = 0; i <= 15; i++) {
            int x = a.getX() + d.getStepX() * i, z = a.getZ() + d.getStepZ() * i, g = lies(l, r, x, z);
            if (g == Land.WET) {
                return null;
            }
            if (g == Land.BUILT) {
                // (r114, in the tests: a street four blocks over the door, one pace before it: it cannot be cut, and nobody came in) a street or a yard counts if one gets up or down to it in so many steps
                int h = i == 0 ? Land.BUILT : street(l, r, x, floor, z, i + 1);
                return h == Land.BUILT ? null : new int[] {i, h, 1};
            }
            if (Math.abs(g - floor) <= i) {
                return new int[] {i, g, 0};
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the ground
    record Op(BlockPos at, BlockState state) {
    }

    /** What is to be dug and what set before the first course is laid. foot[0] gets the end of the steps. */
    static void shape(ServerLevel l, Realm r, Lot lot, Plan p, java.util.function.BiPredicate<Integer, Integer> taken, List<Op> cut, List<Op> fill, List<BlockPos> trunks, BlockPos[] foot) {
        Stones k = of(r);
        boolean grand = grand(lot.plan), keep = lot.plan.startsWith("keep"), stilts = k.stilts && !grand && !lot.plan.equals("store") && !lot.plan.equals("forge") && !lot.plan.equals("workshop") && !lot.plan.equals("barracks");
        int f = lot.y, ring = keep ? 11 : grand ? 8 : 6, walk = keep ? 2 : 1, lean = keep ? 3 : 4, most = keep ? 4 : grand ? 2 : 1;
        int w = lot.w + 2 * ring, d = lot.d + 2 * ring, x0 = lot.x - ring, z0 = lot.z - ring;
        // how far each place is from the building as it stands on the ground (not from the square drawn round it)
        int[][] far = new int[w][d];
        for (int[] row : far) {
            java.util.Arrays.fill(row, 99);
        }
        for (Plan.Part q : p.parts) {
            if (q.y() == 0 && !q.state().isAir()) {
                BlockPos b = p.at(q, lot.turn, lot.x, lot.y, lot.z);
                far[b.getX() - x0][b.getZ() - z0] = 0;
            }
        }
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < d; j++) {
                for (int[] o : new int[][] {{-1, 0}, {0, -1}, {-1, -1}, {-1, 1}}) {
                    int a = i + o[0], b = j + o[1];
                    if (a >= 0 && b >= 0 && b < d) {
                        far[i][j] = Math.min(far[i][j], far[a][b] + 1);
                    }
                }
            }
        }
        for (int i = w - 1; i >= 0; i--) {
            for (int j = d - 1; j >= 0; j--) {
                for (int[] o : new int[][] {{1, 0}, {0, 1}, {1, 1}, {1, -1}}) {
                    int a = i + o[0], b = j + o[1];
                    if (a < w && b >= 0 && b < d) {
                        far[i][j] = Math.min(far[i][j], far[a][b] + 1);
                    }
                }
            }
        }
        Set<Long> steps = new HashSet<>();
        foot[0] = steps(l, r, lot, p, k, keep ? 2 : grand ? 2 : lot.plan.startsWith("home") ? 0 : 1, taken, cut, fill, trunks, steps, out(lot), sill(lot, p));
        if (lot.plan.startsWith("gate")) {                               // one goes through it
            Direction back = out(lot).getOpposite();
            BlockPos in = at(lot, p, p.w / 2, 0).relative(back);
            steps(l, r, lot, p, k, 2, taken, cut, fill, trunks, steps, back, in);
        }
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < d; j++) {
                int x = x0 + i, z = z0 + j, q = far[i][j];
                if (q > ring || steps.contains(BlockPos.asLong(x, 0, z)) || q > 0 && taken.test(x, z)) {
                    continue;
                }
                int g = Land.ground(l, x, z);
                boolean edge = q == 0 && (i == 0 || j == 0 || i == w - 1 || j == d - 1 || far[i - 1][j] + far[i + 1][j] + far[i][j - 1] + far[i][j + 1] > 0);
                if (g == Land.WET) {
                    wet(l, k, x, z, f, q, walk, lean, most, edge, stilts, fill);
                    continue;
                }
                if (g == Land.BUILT) {
                    continue;
                }
                BlockState skin = l.getBlockState(new BlockPos(x, g, z)), under = skin.is(BlockTags.DIRT) ? Blocks.DIRT.defaultBlockState() : skin;
                if (q == 0) {
                    clear(l, r, x, z, Math.min(f, g), f + lot.h, cut, trunks);
                    under(l, k, x, z, Math.min(f, g + 1), edge, fill);
                    if (g < f) {
                        boolean post = stilts && f - g > 1;
                        fill.add(new Op(new BlockPos(x, g, z), under));
                        for (int y = g + 1; y < f; y++) {
                            boolean beam = post && y == f - 1 && edge;
                            if (!post || edge && Math.floorMod(x + z, 3) == 0 || Math.floorMod(x - lot.x, 4) == 1 && Math.floorMod(z - lot.z, 4) == 1) {
                                fill.add(new Op(new BlockPos(x, y, z), post ? k.post.defaultBlockState() : edge ? k.at(x, y, z, g) : under));
                            } else if (beam) {
                                fill.add(new Op(new BlockPos(x, y, z), k.post.defaultBlockState().setValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS,
                                    far[Math.max(0, i - 1)][j] > 0 || far[Math.min(w - 1, i + 1)][j] > 0 ? Direction.Axis.Z : Direction.Axis.X)));
                            }
                        }
                    }
                    continue;
                }
                if (g > f && q <= walk) {                                // the walk round it, cut into the hill
                    clear(l, r, x, z, f, Math.max(g, f + (q == 1 ? 6 : 4)) + 1, cut, trunks);
                    fill.add(new Op(new BlockPos(x, f, z), g - f > 2 ? k.at(x, f, z) : skin));
                    continue;
                }
                if (g > f && q == walk + 1 && g - f >= 2) {              // what holds the hill back
                    for (int y = f + 1; y <= g; y++) {
                        fill.add(new Op(new BlockPos(x, y, z), y == g ? k.trim : k.at(x, y, z, f)));
                    }
                    if (g - f >= 4 && l.getBlockState(new BlockPos(x, g + 1, z)).canBeReplaced()) {
                        fill.add(new Op(new BlockPos(x, g + 1, z), k.wall.defaultBlockState()));
                    }
                    continue;
                }
                if (g >= f || stilts) {
                    continue;
                }
                // the foot, wider the deeper it goes; a buttress every sixth
                boolean rib = grand && Math.floorMod(Math.abs(x - lot.x - lot.w / 2) + 0, 6) == 0 != (Math.floorMod(Math.abs(z - lot.z - lot.d / 2), 6) == 0);
                int out = rib ? q - 1 : q, top = q > most + (rib ? 1 : 0) ? Integer.MIN_VALUE : f - lean * out - (rib ? 1 : 0);
                if (top > g) {
                    clear(l, r, x, z, g, top + 2, cut, trunks);
                    fill.add(new Op(new BlockPos(x, g, z), under));
                    for (int y = g + 1; y <= top; y++) {
                        fill.add(new Op(new BlockPos(x, y, z), y == top && rib ? k.trim : k.at(x, y, z, g)));
                    }
                } else if (g < f - 1 && f - lean * (q - 1) > g && q <= most + 2 && l.random.nextInt(5) < 2) {
                    // where the wall meets the grass the earth has heaped a little
                    clear(l, r, x, z, g, g + 2, cut, trunks);
                    fill.add(new Op(new BlockPos(x, g, z), under));
                    fill.add(new Op(new BlockPos(x, g + 1, z), skin));
                }
            }
        }
        // (r114: a pool of lava, a shaft, a mushroom's foot under a castle's floor were nobody's ground, and it hung over them) whatever it is: down to what bears, forty at most
        if (!stilts) {
            Set<Long> done = new HashSet<>();
            fill.forEach(o -> done.add(o.at.asLong()));
            Set<Long> gone = new HashSet<>();                           // (a trunk that is still to be felled bears nothing)
            cut.forEach(o -> gone.add(o.at.asLong()));
            for (int i = 0; i < w; i++) {
                for (int j = 0; j < d; j++) {
                    if (far[i][j] != 0) {
                        continue;
                    }
                    int x = x0 + i, z = z0 + j;
                    for (int y = f - 1; y > f - 40; y--) {
                        BlockPos q = new BlockPos(x, y, z);
                        BlockState s = l.getBlockState(q);
                        if (done.contains(q.asLong()) || s.getFluidState().isEmpty() && s.isCollisionShapeFullBlock(l, q) && !s.is(BlockTags.LEAVES) && !s.is(BlockTags.LOGS) && !gone.contains(q.asLong())) {
                            break;
                        }
                        fill.add(new Op(q, y > f - 4 ? k.at(x, y, z) : Blocks.STONE.defaultBlockState()));
                    }
                    // (r114, in the tests: sand over a cave bore the edge of a castle until it ran away) sand and gravel bear only what they lie on
                    for (int y = f - 1; y > f - 12; y--) {
                        BlockPos q = new BlockPos(x, y, z);
                        if (done.contains(q.asLong()) || !(l.getBlockState(q).getBlock() instanceof net.minecraft.world.level.block.FallingBlock)) {
                            continue;
                        }
                        int low = y;
                        while (low > y - 12 && l.getBlockState(q.atY(low)).getBlock() instanceof net.minecraft.world.level.block.FallingBlock) {
                            low--;
                        }
                        BlockState on = l.getBlockState(q.atY(low));
                        if (on.isAir() || on.canBeReplaced() || !on.getFluidState().isEmpty()) {
                            fill.add(new Op(q.atY(low + 1), k.at(x, low + 1, z)));
                        }
                        break;
                    }
                }
            }
        }
        fill.sort(java.util.Comparator.comparingInt(o -> o.at.getY()));
    }

    /**
     * (r114, in the tests: three places of a tent's floor lay over the edge of an undercut cliff) When a house stands: whatever of its floor has air under it is borne by stone down to the ground, twelve blocks at most.
     * Not where the country builds on posts, nor over water (a landing on piles).
     */
    static void prop(ServerLevel l, Realm r, Lot lot) {
        String name = lot.plan.replaceAll(":.*", "");
        Stones k = of(r);
        if (k.stilts || lot.bare() || name.equals("square") || Infill.any(name)) {
            return;
        }
        Plan p = Plan.of(l, r, name);
        if (p == null) {
            return;
        }
        int laid = 0, back = 0;
        StringBuilder where = new StringBuilder();
        boolean soft = soft(r, lot.plan);                                   // (tents and fields lie on earth)
        for (Plan.Part q : p.parts) {
            if (q.y() != 0 || q.state().isAir()) {
                continue;
            }
            BlockPos b = p.at(q, lot.turn, lot.x, lot.y, lot.z).below();
            if (!l.isLoaded(b)) {
                continue;
            }
            // (r114, in the tests: gravel at the corner of a garden, over the edge of a cliff, had run away; and in the floor of a castle on the sea there were six places of water) the floor is whole when the house is done
            BlockState on = l.getBlockState(b.above()), was = Plan.turned(q.state(), lot.turn);
            boolean gone = was.getFluidState().isEmpty() && (on.isAir() || on.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock);
            if (gone) {
                back++;
                if (back <= 6) {
                    where.append(b.above().toShortString()).append(' ').append(was.getBlock()).append(" now ").append(on.getBlock()).append("; ");
                }
            }
            if (!l.getBlockState(b).isAir() || on.isAir() && !gone) {
                if (gone) {
                    Land.put(l, b.above(), was);
                }
                continue;
            }
            int low = 0;
            while (low < 12 && l.getBlockState(b.below(low)).isAir()) {
                low++;
            }
            if (low == 12 || !l.getBlockState(b.below(low)).getFluidState().isEmpty()) {
                low = Math.min(low, 2);
            }
            for (int y = 0; y < low && laid < 600; y++, laid++) {
                Land.put(l, b.below(y), soft ? Blocks.DIRT.defaultBlockState() : k.at(b.getX(), b.getY() - y, b.getZ()));
            }
            if (gone) {
                Land.put(l, b.above(), was);
            }
        }
        if (back > 0) {
            Realms.LOG.info("REALM-FLOOR {\"what\":\"{}\",\"at\":\"{}\",\"putBack\":{},\"where\":\"{}\"}", lot.plan, lot.middle().toShortString(), back, where);
        }
    }

    /**
     * (r117, seen twice in ten tests: long after a castle by the sea was built, a dozen blocks in a row of its moat's kerb were gone and the water ran out over its yard; a shot, or something out of the sea) They look their
     * castle's floor over, twelve hundred blocks a second, and where water stands that has no place in it, the stone is put back. What is dry is left as it is: whoever digs there digs in peace.
     */
    static void dry(ServerLevel l, Realm r) {
        Realm.Lot k = r.castle();
        if (k == null || !k.done || r.store < 60) {
            return;
        }
        Plan p = Plan.of(l, r, "keep");
        if (p == null || !Rampart.fits(p, k)) {
            return;
        }
        int back = 0;
        StringBuilder where = new StringBuilder();
        for (int n = 0; n < 1200; n++) {
            if (r.dryAt >= p.parts.size() || p.parts.get(r.dryAt).y() != 0) {      // (the lowest course comes first in a plan)
                r.dryAt = 0;
                break;
            }
            Plan.Part q = p.parts.get(r.dryAt++);
            if (q.state().isAir() || !q.state().getFluidState().isEmpty()) {
                continue;
            }
            BlockPos b = p.at(q, k.turn, k.x, k.y, k.z);
            // (nothing there but water: the steps down to a moat are wet with the block still there, and look well so)
            if (!l.isLoaded(b) || back >= 16 || !(l.getBlockState(b).getBlock() instanceof net.minecraft.world.level.block.LiquidBlock)) {
                continue;
            }
            if (back++ < 3) {
                where.append(b.toShortString()).append("; ");
                if (back == 1) {                                            // (the checks: who was it?)
                    l.getEntities((net.minecraft.world.entity.Entity) null, new net.minecraft.world.phys.AABB(b).inflate(28), x -> !(x instanceof net.minecraft.world.entity.item.ItemEntity)).stream()
                        .map(x -> net.minecraft.world.entity.EntityType.getKey(x.getType()).toString()).distinct().limit(12).forEach(x -> where.append(x).append(' '));
                }
            }
            Land.put(l, b, Plan.turned(q.state(), k.turn));
            r.store -= 1;
        }
        if (back > 0) {
            Realms.LOG.info("REALM-DRY {\"place\":\"{}\",\"putBack\":{},\"where\":\"{}\"}", Realms.name(l, r), back, where);
        }
    }

    /**
     * (r114, in the tests: a groove a block deep between a house's wall and the steps of its neighbour; who fell into it had walls on three sides and a stair two high on the fourth, and stood there all day) Round about a new
     * building: a hollow of a few places that one can get into but not out of is filled as high as its lowest edge wants it.
     */
    static void hollows(ServerLevel l, Realm r, Lot lot) {
        String name = lot.plan.replaceAll(":.*", "");
        if (lot.bare() || grand(name) || name.equals("mine") || name.equals("square") || name.startsWith("field") || name.startsWith("garden") || name.startsWith("hall_4") || name.startsWith("long_1")) {
            return;                                                         // (the works of war, the pits of the mine, gardens and ponds are as they are meant)
        }
        List<BlockPos> doors = new ArrayList<>();
        for (Lot o : r.lots) {
            if (!o.bare() && Math.abs(o.x + o.w / 2 - lot.x - lot.w / 2) < (o.w + lot.w) / 2 + 16 && Math.abs(o.z + o.d / 2 - lot.z - lot.d / 2) < (o.d + lot.d) / 2 + 16) {
                Plan q = Plan.of(l, r, o.plan.replaceAll(":.*", ""));
                if (q != null) {
                    doors.add(sill(o, q));
                }
            }
        }
        int m = 7, x0 = lot.x - m, z0 = lot.z - m, w = lot.w + 2 * m, d = lot.d + 2 * m;
        if (!l.hasChunksAt(new BlockPos(x0, lot.y, z0), new BlockPos(x0 + w, lot.y, z0 + d))) {
            return;
        }
        final int no = Integer.MIN_VALUE;
        int[][] stand = new int[w][d];
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = 0; i < w; i++) {
            for (int j = 0; j < d; j++) {
                stand[i][j] = no;
                boolean ring = i < m + 2 || j < m + 2 || i >= w - m - 2 || j >= d - m - 2;
                if (!ring) {
                    continue;
                }
                int free = 0;
                for (int y = lot.y + 6; y > lot.y - 12; y--) {
                    p.set(x0 + i, y, z0 + j);
                    BlockState s = l.getBlockState(p);
                    if (s.getCollisionShape(l, p).isEmpty() && s.getFluidState().isEmpty()) {
                        free++;
                        continue;
                    }
                    if (free >= 2 && s.getFluidState().isEmpty()) {
                        stand[i][j] = y + 1;
                        break;
                    }
                    free = 0;
                    if (!s.getFluidState().isEmpty()) {
                        break;
                    }
                }
            }
        }
        boolean[][] seen = new boolean[w][d];
        for (int i = m - 6; i < w - m + 6; i++) {
            for (int j = m - 6; j < d - m + 6; j++) {
                if (seen[i][j] || stand[i][j] == no) {
                    continue;
                }
                List<int[]> cells = new ArrayList<>(List.of(new int[] {i, j}));
                seen[i][j] = true;
                int edge = Integer.MAX_VALUE;
                boolean out = false;
                for (int n = 0; n < cells.size() && !out; n++) {
                    int[] c = cells.get(n);
                    for (Direction q : Direction.Plane.HORIZONTAL) {
                        int a = c[0] + q.getStepX(), b = c[1] + q.getStepZ();
                        if (a < 0 || b < 0 || a >= w || b >= d) {
                            out = true;
                            continue;
                        }
                        int h = stand[a][b];
                        for (int y = 0; y < 2 && !out; y++) {                // a door, a gate, a ladder: there is a way out
                            BlockState t = l.getBlockState(p.set(x0 + a, stand[c[0]][c[1]] + y, z0 + b)), u = l.getBlockState(p.set(x0 + c[0], stand[c[0]][c[1]] + y, z0 + c[1]));
                            out = t.getBlock() instanceof DoorBlock || t.getBlock() instanceof net.minecraft.world.level.block.FenceGateBlock || t.is(BlockTags.CLIMBABLE) || u.is(BlockTags.CLIMBABLE) || t.is(BlockTags.TRAPDOORS) || u.is(BlockTags.TRAPDOORS);
                        }
                        if (h == no) {
                            continue;                                       // a wall (or the inside of the house: there is a door to it, or none)
                        }
                        if (h > stand[c[0]][c[1]] + 1) {
                            edge = Math.min(edge, h);
                        } else if (h < stand[c[0]][c[1]]) {
                            out = true;
                        } else if (!seen[a][b]) {
                            seen[a][b] = true;
                            cells.add(new int[] {a, b});
                        }
                    }
                    out |= cells.size() > 3;
                }
                final int x = x0 + i, z = z0 + j;
                if (out || edge != stand[i][j] + 2 || doors.stream().anyMatch(q -> Math.abs(q.getX() - x) + Math.abs(q.getZ() - z) < 7)) {      // (a block deep, no more; and nothing before a door)
                    continue;
                }
                for (int[] c : cells) {
                    for (int y = stand[c[0]][c[1]]; y < edge - 1 && y < stand[c[0]][c[1]] + 4; y++) {
                        BlockPos b = new BlockPos(x0 + c[0], y, z0 + c[1]);
                        if (l.getBlockState(b).canBeReplaced()) {
                            Land.put(l, b, of(r).mix[0]);
                        }
                    }
                }
                Realms.LOG.info("REALM-HOLLOW {\"what\":\"{}\",\"at\":\"{}, {}, {}\",\"places\":{},\"up\":{}}", lot.plan, x0 + i, stand[i][j], z0 + j, cells.size(), edge - stand[i][j] - 1);
            }
        }
    }

    /** The hollows close under the turf: a cave's roof is no ground for a house, and sand over one runs away as soon as it is touched. They are filled first. */
    private static void under(ServerLevel l, Stones k, int x, int z, int top, boolean edge, List<Op> fill) {
        for (int y = top - 1; y > top - 14; y--) {
            BlockPos b = new BlockPos(x, y, z);
            BlockState s = l.getBlockState(b);
            if (s.isAir() || s.canBeReplaced() || !s.getFluidState().isEmpty() || y > top - 4 && s.getBlock() instanceof net.minecraft.world.level.block.FallingBlock) {
                if (y > top - 9 || edge) {
                    fill.add(new Op(b, k.at(x, y, z)));
                }
            }
        }
    }

    /** In water: the walls stand on the bed; or posts do. */
    private static void wet(ServerLevel l, Stones k, int x, int z, int f, int q, int walk, int lean, int most, boolean edge, boolean stilts, List<Op> fill) {
        int[] w = Land.water(l, x, z);
        if (w == null || q > most) {
            return;
        }
        // (r114, seen: a pond that lay a block higher than the castle's floor ran in when the bank was dug away) a dike of stone round it as high as the water - and beyond the walk that is cut round it, for a pond three away came in over that - and the water within is let out
        boolean high = w[0] >= f && !stilts;
        int top = q == 0 ? f - 1 : high && q <= walk + 1 ? w[0] : f - lean * q;
        if (high && q == 0) {
            for (int y = f; y <= w[0]; y++) {
                fill.add(new Op(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState()));
            }
        }
        if (stilts) {
            if (q == 0 && Math.floorMod(x + z, 3) == 0) {
                for (int y = w[1] + 1; y <= top; y++) {
                    fill.add(new Op(new BlockPos(x, y, z), k.post.defaultBlockState()));
                }
            }
            return;
        }
        boolean solid = q > 0 || edge || Math.floorMod(x, 5) == 2 && Math.floorMod(z, 5) == 2;
        for (int y = solid ? w[1] + 1 : Math.max(w[1] + 1, f - 2); y <= top; y++) {
            fill.add(new Op(new BlockPos(x, y, z), k.at(x, y, z, w[0])));
        }
    }

    /** Everything that grows, and the earth, above a height. */
    private static void clear(ServerLevel l, Realm r, int x, int z, int from, int to, List<Op> cut, List<BlockPos> trunks) {
        for (int y = to; y > from; y--) {
            BlockPos b = new BlockPos(x, y, z);
            BlockState s = l.getBlockState(b);
            if (s.isAir()) {
                continue;
            }
            if (s.is(BlockTags.LOGS)) {
                if (!l.getBlockState(b.below()).is(BlockTags.LOGS)) {
                    trunks.add(b);
                }
            } else if (Land.tree(s) || Land.wild(s) || s.is(Infill.paving(r))) {      // (the paving about a neighbour, on higher ground)
                cut.add(new Op(b, Blocks.AIR.defaultBlockState()));
            }
        }
    }

    /** The ground there, or the alley's paving on it. */
    private static int lies(ServerLevel l, Realm r, int x, int z) {
        int g = Land.ground(l, x, z);
        if (g == Land.BUILT) {
            int y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
            return Infill.alley(l, r, new BlockPos(x, y, z)) ? y : g;
        }
        return g;
    }

    /** (the tests) Why the last steps end where they do. */
    static String ended = "";

    /** From the floor before the door to the ground as it is there, a step a block, down or up. */
    private static BlockPos steps(ServerLevel l, Realm r, Lot lot, Plan p, Stones k, int half, java.util.function.BiPredicate<Integer, Integer> taken, List<Op> cut, List<Op> fill, List<BlockPos> trunks, Set<Long> own,
                                  Direction out, BlockPos from) {
        Direction side = out.getClockWise();
        int cur = lot.y;
        BlockPos c = from;
        // (r114, in the tests: four paces before a store lay its street, two blocks over the door, and between them a cleft of the ground ten deep; the steps went down into the cleft, and came to the foot of the street) straight
        // to where they are to end, over what is cut out of the land before it
        int[] end = meets(l, r, from, out, lot.y);
        ended = "far";
        for (int i = 0; i < 28; i++, c = c.relative(out)) {
            if (taken.test(c.getX(), c.getZ())) {
                ended = "a neighbour at " + i;
                break;
            }
            if (end != null && end[2] == 1 && i == end[0]) {
                ended = "a street at " + i;
                break;
            }
            int[] gs = new int[2 * half + 1];
            int n = 0;
            for (int q = -half; q <= half; q++) {
                int g = lies(l, r, c.getX() + side.getStepX() * q, c.getZ() + side.getStepZ() * q);
                if (g == Land.WET) {                                    // (r114, in the tests: a castle by a river, its gate over the water, and no step led down from it) down to a landing on the water, where the way's own bridge begins
                    int[] w = Land.water(l, c.getX() + side.getStepX() * q, c.getZ() + side.getStepZ() * q);
                    g = w == null ? g : w[0] + 1;
                }
                if (g != Land.WET && g != Land.BUILT) {
                    gs[n++] = g;
                }
            }
            if (n == 0) {
                ended = "no ground at " + i + " " + Land.met();
                break;
            }
            java.util.Arrays.sort(gs, 0, n);
            int g = end != null && i < end[0] ? end[1] : gs[n / 2];
            boolean flat = end != null && i < end[0] && g == cur;       // (as high as it will be, and not yet there)
            if (g == cur && !flat) {
                // (r114, in the tests: the steps ended on a ledge a block broad, and beyond it the cliff went on down, six blocks) only where the ground goes on from there; else the ledge is a landing
                BlockPos on = c.relative(out);
                int next = lies(l, r, on.getX(), on.getZ()), after = lies(l, r, on.getX() + out.getStepX(), on.getZ() + out.getStepZ());
                boolean drop = next != Land.WET && next != Land.BUILT && next < cur - 1 || Math.abs(next - cur) <= 1 && after != Land.WET && after != Land.BUILT && after < cur - 3;
                if (drop && i < 24 && i > 0) {
                    continue;
                }
                ended = "ground at " + i;
                break;
            }
            boolean down = g < cur;
            int at = down || flat ? cur : cur + 1;
            BlockState step = flat ? k.trim : k.stair.defaultBlockState().setValue(StairBlock.FACING, down ? out.getOpposite() : out);
            for (int q = -half - 1; q <= half + 1; q++) {
                int x = c.getX() + side.getStepX() * q, z = c.getZ() + side.getStepZ() * q;
                boolean rail = Math.abs(q) > half;
                if (taken.test(x, z) || rail && half == 0) {
                    continue;
                }
                int h = lies(l, r, x, z);
                if (h == Land.WET) {
                    int[] w = Land.water(l, x, z);
                    if (w != null && at > w[0]) {
                        own.add(BlockPos.asLong(x, 0, z));
                        clear(l, r, x, z, at, at + 5, cut, trunks);
                        for (int y = w[1] + 1; y < at; y++) {
                            fill.add(new Op(new BlockPos(x, y, z), k.at(x, y, z, w[0])));
                        }
                        fill.add(new Op(new BlockPos(x, at, z), rail ? k.trim : step));
                        if (rail) {
                            fill.add(new Op(new BlockPos(x, at + 1, z), k.wall.defaultBlockState()));
                        }
                    }
                    continue;
                }
                if (h == Land.BUILT) {
                    continue;
                }
                own.add(BlockPos.asLong(x, 0, z));
                clear(l, r, x, z, Math.min(at, h), Math.max(h, at + 4) + 1, cut, trunks);
                for (int y = h + 1; y < at; y++) {
                    fill.add(new Op(new BlockPos(x, y, z), k.at(x, y, z, h)));
                }
                if (h > at) {
                    for (int y = rail ? at : h; rail && y <= h; y++) {
                        fill.add(new Op(new BlockPos(x, y, z), k.at(x, y, z, at)));
                    }
                }
                if (!rail) {
                    fill.add(new Op(new BlockPos(x, at, z), step));
                } else if (h <= at) {
                    fill.add(new Op(new BlockPos(x, at, z), k.trim));
                    fill.add(new Op(new BlockPos(x, at + 1, z), i % 4 == 0 ? k.trim : k.wall.defaultBlockState()));
                    if (i % 4 == 0) {
                        fill.add(new Op(new BlockPos(x, at + 2, z), k.lamp.defaultBlockState()));
                    }
                }
            }
            cur += flat ? 0 : down ? -1 : 1;
        }
        // before the last step, or the door itself, nothing hangs or grows in the way: a great oak's bough lay across a castle's gate
        for (int i = 0; i < 4; i++) {
            for (int q = -half - 1; q <= half + 1; q++) {
                int x = c.getX() + out.getStepX() * i + side.getStepX() * q, z = c.getZ() + out.getStepZ() * i + side.getStepZ() * q, g = lies(l, r, x, z);
                if (g == Land.WET) {                                    // (r114, in the tests: a gate in a mangrove swamp, and nobody came out of it: the roots stood in the water right before it) over the water as well
                    int[] w = Land.water(l, x, z);
                    g = w == null ? g : w[0];
                }
                if (g != Land.WET && g != Land.BUILT && !taken.test(x, z) && Math.abs(g - cur) < 6) {
                    clear(l, r, x, z, g, g + 6, cut, trunks);
                }
            }
        }
        return c.atY(cur);
    }

    /** (after the world was left and come back to) The end of the steps that are there. */
    static BlockPos foot(ServerLevel l, Lot lot, Plan p) {
        BlockPos c = sill(lot, p);
        for (int i = 0; i < 28 && Land.ground(l, c.getX(), c.getZ()) == Land.BUILT; i++) {
            c = c.relative(out(lot));
        }
        return c;
    }

    // ------------------------------------------------------------------------------------- the paths
    /** One step's breadth of a path: never more than a block up or down from the last, stairs where it is one, a deck on posts over water. last: how high it was a step ago; beside: how high its other lane is here. */
    static int path(ServerLevel l, Realm r, int x, int z, int last, int beside, Direction way, int n) {
        return path(l, r, x, z, last, beside, way, n, 0);
    }

    /** What lies there of an earlier path, that a street now goes over; or BUILT. */
    static int trodden(ServerLevel l, Realm r, int x, int z) {
        return trodden(l, r, of(r), x, z);
    }

    private static int trodden(ServerLevel l, Realm r, Stones k, int x, int z) {
        int y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1;
        BlockState s = l.getBlockState(new BlockPos(x, y, z));
        boolean ours = s.is(Blocks.DIRT_PATH) || s.is(k.stair) || s.is(k.trim.getBlock());
        for (BlockState m : k.mix) {
            ours |= s.is(m.getBlock());
        }
        for (Block b : pave(r)) {
            ours |= s.is(b);
        }
        ours |= s.is(Blocks.COARSE_DIRT);
        return ours && Land.earth(l.getBlockState(new BlockPos(x, y - 1, z))) ? y : Land.BUILT;
    }

    /** street: 0 a path, 1 a paved street, 2 its kerb. */
    static int path(ServerLevel l, Realm r, int x, int z, int last, int beside, Direction way, int n, int street) {
        Stones k = of(r);
        int g = Land.ground(l, x, z);
        if (street > 0 && g == Land.BUILT) {
            g = trodden(l, r, k, x, z);
        }
        if (g == Land.BUILT) {
            return Integer.MIN_VALUE;
        }
        if (g == Land.WET) {
            int[] w = Land.water(l, x, z);
            if (w == null) {
                return Integer.MIN_VALUE;
            }
            int h = beside != Integer.MIN_VALUE ? beside : Math.max(w[0] + 1, last == Integer.MIN_VALUE ? w[0] + 1 : last - 1);
            Land.put(l, new BlockPos(x, h, z), (r.dark ? Blocks.DARK_OAK_PLANKS : k.stilts ? Blocks.JUNGLE_PLANKS : Blocks.SPRUCE_PLANKS).defaultBlockState());
            if (n % 4 == 0) {
                for (int y = w[1] + 1; y < h; y++) {
                    Land.put(l, new BlockPos(x, y, z), k.post.defaultBlockState());
                }
            }
            return h;
        }
        if (beside != Integer.MIN_VALUE && Math.abs(g - beside) > 3) {
            return Integer.MIN_VALUE;                                   // a drop beside the path: it is one broad there
        }
        // (r114) over a cliff no ramp of its own is built, fifteen high: the path breaks off and goes on below
        if (last != Integer.MIN_VALUE && Math.abs(g - last) > 7) {
            last = Integer.MIN_VALUE;
        }
        int h = beside != Integer.MIN_VALUE ? beside : last == Integer.MIN_VALUE ? g : Math.max(last - 1, Math.min(last + 1, g));
        BlockPos p = new BlockPos(x, h, z);
        for (int y = Math.max(g, h) + 3; y > h; y--) {
            BlockPos b = new BlockPos(x, y, z);
            BlockState s = l.getBlockState(b);
            if (s.is(BlockTags.LOGS)) {
                Land.fell(l, b);
            } else if (!s.isAir() && (Land.wild(s) || Land.tree(s))) {
                Land.air(l, b);
            }
        }
        for (int y = g + 1; y < h; y++) {
            Land.put(l, new BlockPos(x, y, z), k.at(x, y, z, g));
        }
        // (r114, the user: "もっときれいに") one stone to a street, its kerb of another; a path is trodden earth, not both strewn together
        BlockState top = l.getBlockState(p.above()).isAir() && l.getBlockState(p).is(BlockTags.DIRT) ? Blocks.DIRT_PATH.defaultBlockState() : r.dark ? Blocks.COARSE_DIRT.defaultBlockState() : k.mix[0];
        if (street > 0) {
            top = pave(r)[street == 2 ? 1 : 0].defaultBlockState();
        }
        if (last != Integer.MIN_VALUE && h > last) {
            Land.put(l, p, k.stair.defaultBlockState().setValue(StairBlock.FACING, way));
        } else {
            Land.put(l, p, last != Integer.MIN_VALUE && h < last ? k.at(x, h, z) : top);
            if (last != Integer.MIN_VALUE && h < last) {
                Land.put(l, p.above(), k.stair.defaultBlockState().setValue(StairBlock.FACING, way.getOpposite()));
            }
        }
        return h;
    }
}
