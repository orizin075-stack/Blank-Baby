package jp.oror.reborn.perf;

import it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;
import java.util.stream.Stream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;

/**
 * (053) Alex's Caves looks for its magnets round every entity of the server, every tick (MagnetUtil.tickMagnetism: one
 * search for the attracting magnets and one for the repelling, five blocks round the entity, reading the blocks there),
 * whether or not there is a magnet anywhere near: a third of the server thread in the hundred-man battle (052's CI
 * profile), most of it finding nothing.
 * <p>
 * Here the answer is shared by the points of a 2 x 2 x 2 cell of blocks: the cell's search is the same search from the
 * cell's upper corner, two blocks wider (anything within reach of a point of the cell is within reach of that corner
 * plus the 1.8 blocks between them), made once and remembered for two seconds; while it found none, an entity's search
 * in that cell answers "none" at once, exactly as its own search would have. Where it found a magnet the search is made
 * as before. A magnet set down shows within two seconds. Only on the server's own thread; on any error the search is
 * made as before.
 * <p>
 * The first form of this (one look per 16-block section, from the section's middle and 14 blocks wider) cost more than
 * it saved: that search reads 45 times the blocks of an entity's own, and most sections hold only a few entities (in the
 * capital it was half the server thread, 053's CI profile). The cell's search reads 2.5 times an entity's, and an entity
 * standing at its post asks it once every two seconds instead of forty times.
 */
public final class MagnetRegions {
    private static final String UTIL = "com.github.alexmodguy.alexscaves.server.entity.util.MagnetUtil";
    private static final int TTL = 40;
    private static final int WIDER = 2;
    private static final Map<ResourceKey<Level>, Long2LongOpenHashMap> ATTRACTING = new HashMap<>(), REPELLING = new HashMap<>();
    private static volatile Method attracting, repelling;
    private static volatile boolean broken;
    private static boolean probing;
    private static final Map<ResourceKey<Level>, Long2LongOpenHashMap> SECTIONS = new HashMap<>();
    private static volatile Block[] scarlet, azure;
    private static volatile boolean noBlocks;
    private static boolean told;

    private MagnetRegions() {
    }

    /** True if the search from pos, this far, can only find no magnet of this kind (answered from its cell's search). */
    public static boolean none(BlockPos pos, ServerLevel level, int range, boolean attract) {
        if (broken || probing || range < 0 || range > 8 || level.getServer().getRunningThread() != Thread.currentThread()) {
            return false;
        }
        int cx = pos.getX() >> 1, cy = pos.getY() >> 1, cz = pos.getZ() >> 1;
        if (cx < -(1 << 23) || cx >= 1 << 23 || cz < -(1 << 23) || cz >= 1 << 23 || cy < -(1 << 11) || cy >= 1 << 11) {
            return false;
        }
        long key = ((cx & 0xFFFFFFL) << 40) | ((cz & 0xFFFFFFL) << 16) | ((cy & 0xFFFL) << 4) | range;
        Long2LongOpenHashMap seen = (attract ? ATTRACTING : REPELLING).computeIfAbsent(level.dimension(), k -> new Long2LongOpenHashMap());
        long now = level.getGameTime();
        long v = seen.get(key);
        if (v != 0 && Math.abs(v) > now) {
            return v > 0;
        }
        boolean none;
        probing = true;
        try {
            // (r98) first the cheap look: no section within reach holds a magnet block of this kind (its palette has
            // none) and no Alex's Caves point of interest is within reach; only where one may be is the search made
            if (clear(level, cx, cy, cz, range + WIDER, attract, now)) {
                none = true;
                if (!told) {
                    told = true;
                    org.slf4j.LoggerFactory.getLogger("OROR Perf").info("MAGNET-PALETTE magnet searches answered from the sections' block palettes where no magnet block is near");
                }
                return remember(seen, key, true, now);
            }
            Method m = method(attract);
            // the cell's points are (2cx or 2cx+1, ...): within one block of its upper corner on each axis, so 1.8 blocks
            // away at most, whether the search reaches as a cube or a ball
            BlockPos corner = new BlockPos(2 * cx + 1, 2 * cy + 1, 2 * cz + 1);
            @SuppressWarnings("unchecked")
            Stream<BlockPos> found = (Stream<BlockPos>) m.invoke(null, corner, level, range + WIDER);
            none = found.findAny().isEmpty();
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            broken = true;
            return false;
        } finally {
            probing = false;
        }
        return remember(seen, key, none, now);
    }

    private static boolean remember(Long2LongOpenHashMap seen, long key, boolean none, long now) {
        if (seen.size() > 200000) {
            seen.clear();
        }
        seen.put(key, none ? now + TTL : -(now + TTL));
        return none;
    }

    /**
     * True if every chunk section within reach of the cell's corner is loaded and its palette holds no magnet block of
     * this kind, and no Alex's Caves point of interest is within reach. A section whose palette is the global one (more
     * than 256 kinds of block) counts as possibly holding one.
     */
    private static boolean clear(ServerLevel level, int cx, int cy, int cz, int reach, boolean attract, long now) {
        Block[] magnets = magnets(attract);
        if (magnets == null) {
            return false;
        }
        int x = 2 * cx + 1, y = 2 * cy + 1, z = 2 * cz + 1;
        Long2LongOpenHashMap sections = SECTIONS.computeIfAbsent(level.dimension(), k -> new Long2LongOpenHashMap());
        long bit = attract ? 1L : 2L;
        int minSection = level.getMinSection(), maxSection = level.getMaxSection();
        for (int sx = (x - reach) >> 4; sx <= (x + reach) >> 4; sx++) {
            for (int sz = (z - reach) >> 4; sz <= (z + reach) >> 4; sz++) {
                LevelChunk chunk = null;
                for (int sy = Math.max((y - reach) >> 4, minSection); sy <= Math.min((y + reach) >> 4, maxSection - 1); sy++) {
                    long skey = SectionPos.asLong(sx, sy, sz);
                    long v = sections.get(skey);
                    if (v == 0 || (v >> 2) <= now) {
                        if (chunk == null) {
                            chunk = level.getChunkSource().getChunkNow(sx, sz);
                            if (chunk == null) {
                                return false;
                            }
                        }
                        LevelChunkSection section = chunk.getSection(sy - minSection);
                        long bits = 0;
                        if (!section.hasOnlyAir()) {
                            Block[] scarlet = magnets(true), azure = magnets(false);
                            if (section.maybeHas(state -> holds(state, scarlet))) {
                                bits |= 1L;
                            }
                            if (section.maybeHas(state -> holds(state, azure))) {
                                bits |= 2L;
                            }
                        }
                        if (sections.size() > 100000) {
                            sections.clear();
                        }
                        v = ((now + TTL) << 2) | bits;
                        sections.put(skey, v);
                    }
                    if ((v & bit) != 0) {
                        return false;
                    }
                }
            }
        }
        BlockPos corner = new BlockPos(x, y, z);
        return level.getPoiManager().getInRange(MagnetRegions::caves, corner, reach, PoiManager.Occupancy.ANY).findAny().isEmpty();
    }

    private static boolean caves(Holder<PoiType> type) {
        return type.unwrapKey().map(k -> "alexscaves".equals(k.location().getNamespace())).orElse(true);
    }

    private static boolean holds(BlockState state, Block[] blocks) {
        if (blocks == null) {
            return true;
        }
        for (Block b : blocks) {
            if (state.is(b)) {
                return true;
            }
        }
        return false;
    }

    private static Block[] magnets(boolean attract) {
        Block[] b = attract ? scarlet : azure;
        if (b == null && !noBlocks) {
            try {
                Class<?> reg = Class.forName("com.github.alexmodguy.alexscaves.server.block.ACBlockRegistry");
                String colour = attract ? "SCARLET" : "AZURE";
                String[] names = {colour + "_NEODYMIUM_NODE", colour + "_NEODYMIUM_PILLAR", "BLOCK_OF_" + colour + "_NEODYMIUM"};
                b = new Block[names.length];
                for (int i = 0; i < names.length; i++) {
                    b[i] = (Block) ((Supplier<?>) reg.getField(names[i]).get(null)).get();
                }
                if (attract) {
                    scarlet = b;
                } else {
                    azure = b;
                }
            } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
                noBlocks = true;
                return null;
            }
        }
        return b;
    }

    private static Method method(boolean attract) throws ReflectiveOperationException {
        Method m = attract ? attracting : repelling;
        if (m == null) {
            m = Class.forName(UTIL).getDeclaredMethod(attract ? "getNearbyAttractingMagnets" : "getNearbyRepellingMagnets", BlockPos.class,
                ServerLevel.class, int.class);
            m.setAccessible(true);
            if (attract) {
                attracting = m;
            } else {
                repelling = m;
            }
        }
        return m;
    }
}
