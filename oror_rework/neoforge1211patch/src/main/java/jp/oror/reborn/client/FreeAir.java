package jp.oror.reborn.client;

import com.mojang.blaze3d.systems.RenderSystem;
import it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") Smoke rises through empty air. Every puff of a campfire asked some forty blocks about itself, every tick, whether it strikes against one of them: in the nether kingdom a third to two fifths of all that
 * the drawing thread did, with two thousand puffs about the chimneys of the capital no less. Here the question is asked once a second for a whole cell of a block and its neighbours; where there is nothing to strike against, no puff in
 * that cell asks again. Where there is something each asks as before. They move and look as they did.
 */
public final class FreeAir {
    private static final Long2LongOpenHashMap CELLS = new Long2LongOpenHashMap();
    private static final int LASTS = 20;
    private static final long SOLID = (1L << 36) - 1, GREAT = 1L << 36, TIME = (1L << 26) - 1, NEVER = -1L;
    private static final double EPS = 1.0E-7;

    static {
        CELLS.defaultReturnValue(NEVER);
    }

    private static Level of;

    private FreeAir() {
    }

    /** What lies about the cell a puff is in, for that puff; kept by the puff itself (ParticleFreeAirMixin), which stays some ten ticks in one cell. */
    public static long about(Level l, long k) {
        if (of != l || CELLS.size() > 20000) {
            of = l;
            CELLS.clear();
        }
        long had = CELLS.get(k), now = l.getGameTime();
        if (!fresh(had, now)) {
            had = (now & TIME) << 37 | look(l, BlockPos.getX(k), BlockPos.getY(k), BlockPos.getZ(k));
            CELLS.put(k, had);
        }
        return had;
    }

    /** Looked at within the last second. */
    public static boolean fresh(long had, long now) {
        return had != NEVER && ((now & TIME) - (had >>> 37) & TIME) < LASTS;
    }

    /** Whether that box on that short way can be asked about here at all: the drawing thread's own world, and no farther than one block about its middle. */
    public static boolean mine(Level l, AABB box, Vec3 by) {
        return l.isClientSide && RenderSystem.isOnRenderThread() && (box.maxX - box.minX) / 2 + Math.abs(by.x) < 1 && (box.maxY - box.minY) / 2 + Math.abs(by.y) < 1 && (box.maxZ - box.minZ) / 2 + Math.abs(by.z) < 1;
    }

    public static long cell(AABB box) {
        return BlockPos.asLong(Mth.floor((box.minX + box.maxX) / 2), Mth.floor((box.minY + box.maxY) / 2), Mth.floor((box.minZ + box.maxZ) / 2));
    }

    /** True: certainly nothing in the way. (r120) Near a wall or over a chimney too, as long as none of the blocks the box passes through has anything to strike against, and none about it is greater than its own block. */
    public static boolean clear(long about, long k, AABB box, Vec3 by) {
        long solid = about & SOLID;
        if (solid == 0) {
            return true;
        }
        if ((about & GREAT) != 0) {
            return false;
        }
        int cx = BlockPos.getX(k), cy = BlockPos.getY(k), cz = BlockPos.getZ(k);
        int x0 = at(box.minX + Math.min(0, by.x) - EPS, cx), x1 = at(box.maxX + Math.max(0, by.x) + EPS, cx), y0 = at(box.minY + Math.min(0, by.y) - EPS, cy), y1 = at(box.maxY + Math.max(0, by.y) + EPS, cy),
            z0 = at(box.minZ + Math.min(0, by.z) - EPS, cz), z1 = at(box.maxZ + Math.max(0, by.z) + EPS, cz);
        for (int y = y0; y <= y1; y++) {
            for (int x = x0; x <= x1; x++) {
                for (int z = z0; z <= z1; z++) {
                    if ((solid >> bit(x, y, z) & 1) != 0) {
                        return false;
                    }
                }
            }
        }
        return true;
    }

    private static int at(double v, int middle) {
        return Mth.clamp(Mth.floor(v) - middle, -1, 1);
    }

    private static int bit(int x, int y, int z) {
        return ((y + 2) * 3 + x + 1) * 3 + z + 1;
    }

    /** Of the thirty-six blocks about that one: which have anything to strike against (bits 0-35), and whether any such is greater than its own block, as a fence or a wall is (bit 36; the game says so too of every block whose shape may change). */
    private static long look(Level l, int cx, int cy, int cz) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        long r = 0;
        for (int y = -2; y <= 1; y++) {                                 // (a fence stands half a block over its own)
            for (int x = -1; x <= 1; x++) {
                for (int z = -1; z <= 1; z++) {
                    BlockState s = l.getBlockState(p.set(cx + x, cy + y, cz + z));
                    if (!s.isAir() && !s.getCollisionShape(l, p).isEmpty()) {
                        r |= 1L << bit(x, y, z) | (s.hasLargeCollisionShape() ? GREAT : 0);
                    }
                }
            }
        }
        return r;
    }
}
