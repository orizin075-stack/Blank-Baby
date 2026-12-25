package jp.oror.reborn.realm;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;

/**
 * (r114, "デザインとかは組み直し") The wall about a town as its country builds it: white plaster under a roof of tiles in Wa, red under green glaze in Hua, logs in the North, mud with horns on the red earth, ribs of
 * basalt in the ash, ice in the ice. Before, all of them had the one wall of stone bricks (the dark ones of logs).
 */
final class Rampart {
    /** low: under the third course; mid: over it; post: every sixth; band: the course under the top. crest: 0 merlons, 1 a roof of tiles, 2 points, 3 merlons and slabs. */
    record Kind(BlockState low, BlockState[] mid, BlockState post, BlockState band, int crest, BlockState tooth, Block roofStair, Block roofSlab, Block walk, Block stake) {
    }

    private static Kind k(Block low, Block post, Block band, int crest, Block tooth, Block stair, Block slab, Block walk, Block stake, Block... mid) {
        BlockState[] m = new BlockState[mid.length];
        for (int i = 0; i < m.length; i++) {
            m[i] = mid[i].defaultBlockState();
        }
        return new Kind(low.defaultBlockState(), m, post.defaultBlockState(), band.defaultBlockState(), crest, tooth.defaultBlockState(), stair, slab, walk, stake);
    }

    private static final Map<String, Kind> ALL = Map.ofEntries(
        Map.entry("folk", k(Blocks.COBBLESTONE, Blocks.STONE_BRICKS, Blocks.STONE_BRICKS, 0, Blocks.STONE_BRICKS, Blocks.STONE_BRICK_STAIRS, Blocks.STONE_BRICK_SLAB, Blocks.SPRUCE_SLAB, Blocks.SPRUCE_FENCE, Blocks.STONE_BRICKS, Blocks.COBBLESTONE, Blocks.STONE_BRICKS, Blocks.ANDESITE)),
        Map.entry("folk_wa", k(Blocks.ANDESITE, Blocks.DARK_OAK_LOG, Blocks.WHITE_CONCRETE, 1, Blocks.DEEPSLATE_TILES, Blocks.DEEPSLATE_TILE_STAIRS, Blocks.DEEPSLATE_TILE_SLAB, Blocks.SPRUCE_SLAB, Blocks.DARK_OAK_FENCE, Blocks.WHITE_CONCRETE)),
        Map.entry("folk_heian", k(Blocks.POLISHED_ANDESITE, Blocks.STRIPPED_ACACIA_LOG, Blocks.ACACIA_PLANKS, 1, Blocks.SPRUCE_PLANKS, Blocks.SPRUCE_STAIRS, Blocks.SPRUCE_SLAB, Blocks.OAK_SLAB, Blocks.OAK_FENCE, Blocks.WHITE_CONCRETE)),
        Map.entry("folk_kara", k(Blocks.POLISHED_ANDESITE, Blocks.TUFF_BRICKS, Blocks.TUFF_BRICKS, 0, Blocks.TUFF_BRICKS, Blocks.TUFF_BRICK_STAIRS, Blocks.TUFF_BRICK_SLAB, Blocks.MANGROVE_SLAB, Blocks.MANGROVE_FENCE, Blocks.TUFF_BRICKS)),
        Map.entry("folk_sand", k(Blocks.CUT_SANDSTONE, Blocks.CUT_SANDSTONE, Blocks.PRISMARINE_BRICKS, 3, Blocks.CUT_SANDSTONE, Blocks.SMOOTH_SANDSTONE_STAIRS, Blocks.SMOOTH_SANDSTONE_SLAB, Blocks.JUNGLE_SLAB, Blocks.JUNGLE_FENCE, Blocks.SMOOTH_SANDSTONE)),
        Map.entry("folk_terra", k(Blocks.MUD_BRICKS, Blocks.MUD_BRICKS, Blocks.PACKED_MUD, 3, Blocks.MUD_BRICKS, Blocks.MUD_BRICK_STAIRS, Blocks.MUD_BRICK_SLAB, Blocks.ACACIA_SLAB, Blocks.ACACIA_FENCE, Blocks.TERRACOTTA, Blocks.TERRACOTTA, Blocks.TERRACOTTA, Blocks.MUD_BRICKS)),
        Map.entry("folk_snow", k(Blocks.COBBLESTONE, Blocks.STRIPPED_SPRUCE_LOG, Blocks.SPRUCE_LOG, 2, Blocks.SPRUCE_FENCE, Blocks.SPRUCE_STAIRS, Blocks.SPRUCE_SLAB, Blocks.SPRUCE_SLAB, Blocks.SPRUCE_FENCE, Blocks.SPRUCE_LOG)),
        Map.entry("folk_jungle", k(Blocks.MOSSY_COBBLESTONE, Blocks.CHISELED_STONE_BRICKS, Blocks.STONE_BRICKS, 3, Blocks.MOSSY_STONE_BRICKS, Blocks.MOSSY_STONE_BRICK_STAIRS, Blocks.MOSSY_STONE_BRICK_SLAB, Blocks.JUNGLE_SLAB, Blocks.JUNGLE_FENCE, Blocks.MOSSY_STONE_BRICKS, Blocks.STONE_BRICKS, Blocks.MOSSY_COBBLESTONE)),
        Map.entry("dark", k(Blocks.COBBLED_DEEPSLATE, Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.DEEPSLATE_TILES, 2, Blocks.POLISHED_BLACKSTONE_BRICK_WALL, Blocks.DEEPSLATE_TILE_STAIRS, Blocks.DEEPSLATE_TILE_SLAB, Blocks.DARK_OAK_SLAB, Blocks.DARK_OAK_FENCE, Blocks.DEEPSLATE_BRICKS, Blocks.DEEPSLATE_BRICKS, Blocks.CRACKED_DEEPSLATE_BRICKS, Blocks.COBBLED_DEEPSLATE)),
        Map.entry("dark_ash", k(Blocks.BLACKSTONE, Blocks.BASALT, Blocks.RED_NETHER_BRICKS, 3, Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.POLISHED_BLACKSTONE_BRICK_STAIRS, Blocks.POLISHED_BLACKSTONE_BRICK_SLAB, Blocks.MANGROVE_SLAB, Blocks.MANGROVE_FENCE, Blocks.POLISHED_BLACKSTONE_BRICKS, Blocks.BLACKSTONE, Blocks.CRACKED_POLISHED_BLACKSTONE_BRICKS)),
        Map.entry("dark_ice", k(Blocks.BLUE_ICE, Blocks.PRISMARINE_BRICKS, Blocks.PACKED_ICE, 2, Blocks.SNOW_BLOCK, Blocks.PRISMARINE_BRICK_STAIRS, Blocks.PRISMARINE_BRICK_SLAB, Blocks.SPRUCE_SLAB, Blocks.SPRUCE_FENCE, Blocks.PACKED_ICE)));

    private Rampart() {
    }

    static Kind of(Realm r) {
        return ALL.getOrDefault(Style.of(r).id(), ALL.get(r.dark ? "dark" : "folk"));
    }

    /** The block of the wall h over the ground, top being its last course. */
    static BlockState stone(ServerLevel l, Kind k, int h, int top, boolean post) {
        if (post && h > 0) {
            return k.post;
        }
        if (h == top) {
            return k.band;
        }
        return h < 3 && (h < 2 || k.crest == 1 || k.crest == 2 && k.mid.length == 1) ? k.low : k.mid[l.random.nextInt(k.mid.length)];
    }

    /** What stands on it: i along the wall; the state, and one step higher another or null. */
    static BlockState[] crest(Kind k, int i, boolean post) {
        BlockState slab = k.roofSlab.defaultBlockState();
        return switch (k.crest) {
            case 1 -> new BlockState[] {k.tooth, slab};
            case 2 -> k.tooth.is(Blocks.SNOW_BLOCK) ? new BlockState[] {i % 2 == 0 ? Blocks.PACKED_ICE.defaultBlockState() : null, i % 4 == 0 ? k.tooth : null}
                : new BlockState[] {post || i % 2 == 0 ? k.tooth : k.tooth.is(Blocks.SPRUCE_FENCE) ? k.tooth : null, post ? k.tooth : null};
            case 3 -> new BlockState[] {i % 3 == 2 ? slab : k.tooth, i % 3 == 2 ? null : i % 3 == 0 && k.mid[0].is(Blocks.TERRACOTTA) ? Blocks.MUD_BRICK_WALL.defaultBlockState() : null};
            default -> new BlockState[] {post || i % 2 == 0 ? k.tooth : slab, post ? slab : null};
        };
    }

    /** The eaves of the tiled ones, on either side of the crest: the outer and the inner stair. */
    static BlockState eave(Kind k, Direction up) {
        return k.crest != 1 ? null : k.roofStair.defaultBlockState().setValue(StairBlock.FACING, up).setValue(StairBlock.HALF, Half.BOTTOM);
    }

    static BlockState walk(Kind k) {
        return k.walk.defaultBlockState().setValue(SlabBlock.TYPE, net.minecraft.world.level.block.state.properties.SlabType.TOP);
    }

    // ------------------------------------------------------------------------------------- where a gate or a corner tower stands already
    /** The columns those fill from the ground up. The wall goes on between them, right up to a round tower's side (their plans are of every breadth now, and mud and snow count as ground). */
    static Set<Long> filled(ServerLevel l, Realm r) {
        Set<Long> out = new HashSet<>();
        for (Lot o : r.lots) {
            if (!o.done || !o.plan.startsWith("gate") && !o.plan.startsWith("corner")) {
                continue;
            }
            Plan p = Plan.of(l, r, Realms.planName(o.plan));
            if (p == null || !fits(p, o)) {
                for (int x = o.x; x < o.x + o.w; x++) {
                    for (int z = o.z; z < o.z + o.d; z++) {
                        out.add(BlockPos.asLong(x, 0, z));
                    }
                }
                continue;
            }
            java.util.Map<Long, Integer> n = new java.util.HashMap<>();
            for (Plan.Part q : p.parts) {
                if (q.y() >= 1 && q.y() <= 4 && !q.state().isAir()) {
                    BlockPos b = p.at(q, o.turn, o.x, o.y, o.z);
                    n.merge(BlockPos.asLong(b.getX(), 0, b.getZ()), 1, Integer::sum);
                }
            }
            n.forEach((c, m) -> {
                if (m >= 3) {
                    out.add(c);
                }
            });
            if (o.plan.startsWith("gate")) {                            // its passage stays open: two to either side of its middle
                boolean along = (o.turn & 1) == 0;
                for (int q = -2; q <= 2; q++) {
                    for (int d = 0; d < (along ? o.d : o.w); d++) {
                        out.add(along ? BlockPos.asLong(o.x + o.w / 2 + q, 0, o.z + d) : BlockPos.asLong(o.x + d, 0, o.z + o.d / 2 + q));
                    }
                }
            }
        }
        return out;
    }

    /** Whether the plan is the one that place was laid out by (a world of an earlier version has buildings of other plans). */
    static boolean fits(Plan p, Lot o) {
        return p.width(o.turn) == o.w && p.depth(o.turn) == o.d && p.h == o.h;
    }

    static Lot at(Realm r, int x, int z) {
        for (Lot o : r.lots) {
            if (o.done && !o.bare() && x >= o.x && x < o.x + o.w && z >= o.z && z < o.z + o.d) {
                return o;
            }
        }
        return null;
    }
}
