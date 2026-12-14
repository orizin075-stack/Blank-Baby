package jp.oror.reborn.perf;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.status.ChunkStatus;

/**
 * (r100) Lionfish API looks, every tick, at twelve points round the feet of each falling or standing living entity for
 * a fluid it might stand on (and then asks the mods whether it may); the points fall in the two-by-two-by-two blocks
 * below and beside the entity's block. Here that look is passed over when none of the chunk sections holding those
 * blocks has any block with a fluid in its palette: then every one of the twelve points is dry and the look would have
 * found nothing. Sections with a fluid somewhere, unloaded chunks and the global palette are looked at as before.
 * A fiftieth of the server's tick at night in a dark forest, by the CI's profile.
 */
public final class FluidGate {
    private FluidGate() {
    }

    /** In place of Lionfish's "instanceof LivingEntity": false sends its handler straight to "return as it was". */
    public static boolean living(Object o) {
        if (!(o instanceof LivingEntity e)) {
            return false;
        }
        try {
            return !dry(e.level(), e.blockPosition());
        } catch (RuntimeException ex) {
            return true;
        }
    }

    private static boolean dry(Level level, BlockPos p) {
        int x0 = SectionPos.blockToSectionCoord(p.getX() - 1);
        int x1 = SectionPos.blockToSectionCoord(p.getX());
        int y0 = SectionPos.blockToSectionCoord(p.getY() - 1);
        int y1 = SectionPos.blockToSectionCoord(p.getY());
        int z0 = SectionPos.blockToSectionCoord(p.getZ() - 1);
        int z1 = SectionPos.blockToSectionCoord(p.getZ());
        for (int cx = x0; cx <= x1; cx++) {
            for (int cz = z0; cz <= z1; cz++) {
                ChunkAccess chunk = level.getChunk(cx, cz, ChunkStatus.FULL, false);
                if (chunk == null) {
                    return false;
                }
                for (int cy = y0; cy <= y1; cy++) {
                    int index = chunk.getSectionIndexFromSectionY(cy);
                    if (index < 0 || index >= chunk.getSectionsCount()) {
                        continue;
                    }
                    LevelChunkSection section = chunk.getSection(index);
                    if (!section.hasOnlyAir() && section.maybeHas(s -> !s.getFluidState().isEmpty())) {
                        return false;
                    }
                }
            }
        }
        return true;
    }
}
