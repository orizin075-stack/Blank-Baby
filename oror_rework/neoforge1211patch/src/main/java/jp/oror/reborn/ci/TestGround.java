package jp.oror.reborn.ci;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;

/** (r113) Dry, level ground for the checks that need a field of their own. */
public final class TestGround {
    private TestGround() {
    }

    /** The driest, most level place (its surface's height) of the 5 x 5 tried around there, step blocks apart. */
    public static BlockPos dry(ServerLevel level, int x, int z, int half, int step) {
        var gen = level.getChunkSource().getGenerator();
        var random = level.getChunkSource().randomState();
        BlockPos best = null;
        int bestScore = Integer.MAX_VALUE;
        for (int i = -2; i <= 2; i++) {
            for (int j = -2; j <= 2; j++) {
                int cx = x + i * step, cz = z + j * step, lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE, wet = 0, sum = 0;
                for (int dx = -half; dx <= half; dx += half) {
                    for (int dz = -half; dz <= half; dz += half) {
                        int h = gen.getBaseHeight(cx + dx, cz + dz, Heightmap.Types.OCEAN_FLOOR_WG, level, random);
                        lo = Math.min(lo, h);
                        hi = Math.max(hi, h);
                        sum += h;
                        wet += h <= level.getSeaLevel() ? 1 : 0;
                    }
                }
                int score = hi - lo + wet * 100;
                if (score < bestScore) {
                    bestScore = score;
                    best = new BlockPos(cx, Math.max(level.getSeaLevel() + 1, sum / 9), cz);
                }
            }
        }
        return best;
    }

    /** A green of (2 half + 1) squared at y - 1, open for up blocks over it. */
    public static void level(ServerLevel level, BlockPos a, int half, int up) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = -half; x <= half; x++) {
            for (int z = -half; z <= half; z++) {
                for (int h = up; h >= 0; h--) {
                    m.set(a.getX() + x, a.getY() + h, a.getZ() + z);
                    if (!level.getBlockState(m).isAir()) {
                        level.setBlock(m, Blocks.AIR.defaultBlockState(), 2 | 16);
                    }
                }
                level.setBlock(m.set(a.getX() + x, a.getY() - 1, a.getZ() + z), Blocks.GRASS_BLOCK.defaultBlockState(), 2 | 16);
                level.setBlock(m.set(a.getX() + x, a.getY() - 2, a.getZ() + z), Blocks.STONE.defaultBlockState(), 2 | 16);
                level.setBlock(m.set(a.getX() + x, a.getY() - 3, a.getZ() + z), Blocks.STONE.defaultBlockState(), 2 | 16);
            }
        }
    }
}
