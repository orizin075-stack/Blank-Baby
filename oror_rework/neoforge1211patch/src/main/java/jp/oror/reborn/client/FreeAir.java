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
    private static Level of;

    private FreeAir() {
    }

    /** True: certainly nothing in the way of that small box on that short way. */
    public static boolean clear(Level l, AABB box, Vec3 by) {
        if (!l.isClientSide || !RenderSystem.isOnRenderThread()) {
            return false;
        }
        double x = (box.minX + box.maxX) / 2, y = (box.minY + box.maxY) / 2, z = (box.minZ + box.maxZ) / 2;
        if ((box.maxX - box.minX) / 2 + Math.abs(by.x) >= 1 || (box.maxY - box.minY) / 2 + Math.abs(by.y) >= 1 || (box.maxZ - box.minZ) / 2 + Math.abs(by.z) >= 1) {
            return false;
        }
        if (of != l || CELLS.size() > 20000) {
            of = l;
            CELLS.clear();
        }
        int cx = Mth.floor(x), cy = Mth.floor(y), cz = Mth.floor(z);
        long k = BlockPos.asLong(cx, cy, cz), now = l.getGameTime(), had = CELLS.getOrDefault(k, Long.MIN_VALUE);
        if (had != Long.MIN_VALUE && now >= had >> 1 && now - (had >> 1) < LASTS) {
            return (had & 1) != 0;
        }
        boolean free = look(l, cx, cy, cz);
        CELLS.put(k, now << 1 | (free ? 1 : 0));
        return free;
    }

    private static boolean look(Level l, int cx, int cy, int cz) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int y = cy - 2; y <= cy + 1; y++) {                        // (a fence stands half a block over its own)
            for (int x = cx - 1; x <= cx + 1; x++) {
                for (int z = cz - 1; z <= cz + 1; z++) {
                    BlockState s = l.getBlockState(p.set(x, y, z));
                    if (!s.isAir() && !s.getCollisionShape(l, p).isEmpty()) {
                        return false;
                    }
                }
            }
        }
        return true;
    }
}
