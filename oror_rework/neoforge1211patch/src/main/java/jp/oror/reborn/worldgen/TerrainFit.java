package jp.oror.reborn.worldgen;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.TerrainAdjustment;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r85, the user: "地形生成のアルゴリズムもどうにかして きちんと周りの地形に適応した形で生成して 途中で山が空洞になってたり変なんよ")
 * OROR's buildings on the land fitted into it as the terrain is made (the noise stage), not dug out of it afterwards.
 * <p>
 * They are made with the game's "beard_box": the terrain inside each piece's box is taken away and some is put under it.
 * Only inside the box: where a building stood against a mountain, the mountain was cut out to the box's height and the
 * rock above it stayed, a box-shaped cave with the mountain hanging over the roof; StructureFooting then cleared what
 * rock was left inside the building's walls. Now, for each piece of OROR's surface structures (the start put on the
 * world's surface, beard_box or beard_thin), the terrain is shaped round it:
 * <ul>
 * <li>above the piece's ground the land is opened to the sky over the whole piece, and round it the cut rises outward as
 * a slope (one and a quarter up for one out), fading out forty blocks away, so a building at a mountain's foot stands
 * in a notch of the slope, not in a cave under it;</li>
 * <li>under the piece's ground the land is made solid under the whole piece (caves and the drop of a slope or a lake
 * shore filled), and round it an embankment falls away one down for one out, sixteen blocks out and no deeper than
 * twenty-four under the floor (what is deep under it, an ancient city or a cave system, stays).</li>
 * </ul>
 * Pieces are taken from structure starts within eight chunks of the chunk being made (the ones world generation has
 * ready then), and a piece only if every chunk its shaping reaches has its start within those eight chunks, so each
 * chunk sees the same pieces as its neighbours and the land has no seams.
 */
public final class TerrainFit {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    /** How far the cut above reaches out from a piece, and how steeply it rises. */
    static final int UP_REACH = 40, UP_FADE = 10;
    static final double UP_SLOPE = 1.25;
    /** How far the embankment below reaches out, how steeply it falls, and how deep under the floor it goes. */
    static final int DOWN_REACH = 16, DOWN_DEPTH = 24;
    static final double DOWN_SLOPE = 1.0;
    /** The density a cut or a fill adds at full strength (the terrain's own is at most about 0.46). */
    static final double STRENGTH = 1.2;
    private static final int REACH = Math.max(UP_REACH, DOWN_REACH);
    private static final int RANGE = 8;
    private static Field projection;
    private static volatile boolean failed, said;
    /** For CI: chunks shaped, chunks looked at, the time spent gathering (ns), neighbours the region did not have. */
    public static final java.util.concurrent.atomic.AtomicLong CHUNKS = new java.util.concurrent.atomic.AtomicLong(),
        CALLS = new java.util.concurrent.atomic.AtomicLong(), NANOS = new java.util.concurrent.atomic.AtomicLong(),
        MISSED = new java.util.concurrent.atomic.AtomicLong();

    private TerrainFit() {
    }

    /** One piece: its box and the y of its ground (the floor sits on it). */
    public record Cut(int minX, int maxX, int minZ, int maxZ, int base) {
    }

    /** The pieces that shape this chunk's terrain (none: null). */
    public static Cut[] collect(StructureManager structures, LevelAccessor level, ChunkPos pos) {
        if (failed || level == null) {
            return null;
        }
        long t0 = System.nanoTime();
        CALLS.incrementAndGet();
        try {
            List<Cut> out = null;
            var registry = structures.registryAccess().registryOrThrow(Registries.STRUCTURE);
            for (int cx = pos.x - RANGE; cx <= pos.x + RANGE; cx++) {
                for (int cz = pos.z - RANGE; cz <= pos.z + RANGE; cz++) {
                    ChunkAccess chunk;
                    try {
                        chunk = level.getChunk(cx, cz, ChunkStatus.STRUCTURE_STARTS, false);
                    } catch (RuntimeException e) {
                        chunk = null;
                        MISSED.incrementAndGet();
                    }
                    if (chunk == null) {
                        continue;
                    }
                    for (var entry : chunk.getAllStarts().entrySet()) {
                        StructureStart start = entry.getValue();
                        Structure st = entry.getKey();
                        if (start == null || !start.isValid() || !surface(st, registry.getKey(st))) {
                            continue;
                        }
                        ChunkPos home = start.getChunkPos();
                        for (StructurePiece piece : start.getPieces()) {
                            if (!(piece instanceof PoolElementStructurePiece pe)
                                || pe.getElement().getProjection() != StructureTemplatePool.Projection.RIGID) {
                                continue;
                            }
                            BoundingBox b = piece.getBoundingBox();
                            // every chunk this piece shapes has the start within RANGE: the same answer from each of them
                            if (Math.max(Math.abs(((b.minX() - REACH) >> 4) - home.x), Math.abs(((b.maxX() + REACH) >> 4) - home.x)) > RANGE
                                || Math.max(Math.abs(((b.minZ() - REACH) >> 4) - home.z), Math.abs(((b.maxZ() + REACH) >> 4) - home.z)) > RANGE) {
                                continue;
                            }
                            if (b.maxX() + REACH < pos.getMinBlockX() || b.minX() - REACH > pos.getMaxBlockX()
                                || b.maxZ() + REACH < pos.getMinBlockZ() || b.minZ() - REACH > pos.getMaxBlockZ()) {
                                continue;
                            }
                            if (out == null) {
                                out = new ArrayList<>();
                            }
                            out.add(new Cut(b.minX(), b.maxX(), b.minZ(), b.maxZ(), b.minY() + pe.getGroundLevelDelta()));
                        }
                    }
                }
            }
            if (out == null) {
                return null;
            }
            CHUNKS.incrementAndGet();
            if (!said) {
                said = true;
                LOG.info("TERRAIN-FIT on (first chunk {}, {} pieces)", pos, out.size());
            }
            return out.toArray(new Cut[0]);
        } catch (RuntimeException e) {
            failed = true;
            LOG.error("TERRAIN-FIT off", e);
            return null;
        } finally {
            NANOS.addAndGet(System.nanoTime() - t0);
        }
    }

    /** One of OROR's structures put on the world's surface, the land round it shaped by beard_box or beard_thin. */
    private static boolean surface(Structure st, ResourceLocation id) {
        if (id == null || !id.getNamespace().equals("oror_supreme_bosses") || !(st instanceof JigsawStructure)) {
            return false;
        }
        TerrainAdjustment t = st.terrainAdaptation();
        if (t != TerrainAdjustment.BEARD_BOX && t != TerrainAdjustment.BEARD_THIN) {
            return false;
        }
        try {
            if (projection == null) {
                Field f = JigsawStructure.class.getDeclaredField("projectStartToHeightmap");
                f.setAccessible(true);
                projection = f;
            }
            @SuppressWarnings("unchecked")
            Optional<Heightmap.Types> p = (Optional<Heightmap.Types>) projection.get(st);
            return p.isPresent() && p.get() == Heightmap.Types.WORLD_SURFACE_WG;
        } catch (ReflectiveOperationException e) {
            failed = true;
            LOG.error("TERRAIN-FIT off: {}", e.toString());
            return false;
        }
    }

    private static double smooth(double t) {
        t = t < 0 ? 0 : t > 1 ? 1 : t;
        return t * t * (3 - 2 * t);
    }

    /** What the cuts add to the terrain's density at a block (negative: opened, positive: filled). */
    public static double density(Cut[] cuts, int x, int y, int z) {
        double cut = 0, fill = 0;
        for (Cut c : cuts) {
            int dx = Math.max(0, Math.max(c.minX() - x, x - c.maxX()));
            int dz = Math.max(0, Math.max(c.minZ() - z, z - c.maxZ()));
            if (dx > REACH || dz > REACH) {
                continue;
            }
            double d = Math.sqrt((double) dx * dx + (double) dz * dz);
            if (y >= c.base()) {
                if (d < UP_REACH) {
                    // above the slope rising from the piece's ground
                    double over = y - (c.base() + d * UP_SLOPE);
                    double w = smooth((over + 2) / 3.0) * smooth((UP_REACH - d) / UP_FADE);
                    cut = Math.max(cut, w);
                }
            } else if (d < DOWN_REACH) {
                double under = (c.base() - d * DOWN_SLOPE) - y;
                double w = smooth((under + 1) / 3.0) * smooth((DOWN_REACH - d) / 4.0)
                    * smooth((y - (c.base() - DOWN_DEPTH)) / 6.0);
                fill = Math.max(fill, w);
            }
        }
        // a floor's support before another piece's cut: where a piece needs the ground, it stays
        return fill >= cut ? STRENGTH * fill : -STRENGTH * cut;
    }
}
