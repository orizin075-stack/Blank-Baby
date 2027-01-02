package jp.oror.reborn.perf;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;

/** (r119) Whether a creature need look for its block at all (BlockSearchMixin). */
public final class BlockSearch {
    /** How often it looked, how often there was nothing to look for, how often the land was not there yet. */
    public static long looked, nothing, notYet;

    private BlockSearch() {
    }

    public static boolean worth(ServerLevel l, BlockPos at, int across, int up, Block what) {
        boolean there = what == null;
        for (int x = SectionPos.blockToSectionCoord(at.getX() - across); x <= SectionPos.blockToSectionCoord(at.getX() + across); x++) {
            for (int z = SectionPos.blockToSectionCoord(at.getZ() - across); z <= SectionPos.blockToSectionCoord(at.getZ() + across); z++) {
                LevelChunk c = l.getChunkSource().getChunkNow(x, z);
                if (c == null) {
                    notYet++;
                    return false;
                }
                for (int y = at.getY() - up; !there && y <= at.getY() + up + 15; y += 16) {
                    int i = c.getSectionIndex(Math.min(y, at.getY() + up));
                    if (i >= 0 && i < c.getSectionsCount()) {
                        LevelChunkSection s = c.getSection(i);
                        there = !s.hasOnlyAir() && s.maybeHas(b -> b.is(what));
                    }
                }
            }
        }
        if (there) {
            looked++;
        } else {
            nothing++;
        }
        return there;
    }
}
