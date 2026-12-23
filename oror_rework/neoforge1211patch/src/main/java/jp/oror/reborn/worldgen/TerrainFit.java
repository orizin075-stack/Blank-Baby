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
 * <p>
 * (r113, the user: "地形もおかしくない") Three things were wrong. A building with cellars was fitted by the bottom of its box,
 * not by its ground: the land round a fort was dug away eighteen blocks deep and it stood on a block of its own (GROUND).
 * The great ones (the kingdom, the illagers' city) reach further than eight chunks from their start and were not fitted at
 * all: where they stand is worked out from the world's seed, as the game itself does it (realm), the same for every chunk.
 * And the banks ran straight along the box: now a shelf of uneven breadth runs round it, the slopes swell and hollow, and a
 * bank goes on as far as it must (forty-eight blocks out, forty down).
 */
public final class TerrainFit {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    /** How far the cut above reaches out from a piece, and how steeply it rises. */
    static final int UP_REACH = 48, UP_FADE = 12;
    static final double UP_SLOPE = 1.05;
    /** How far the embankment below reaches out, how steeply it falls, and how deep under the floor it goes. */
    static final int DOWN_REACH = 48, DOWN_DEPTH = 40;
    static final double DOWN_SLOPE = 0.85;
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

    /** The ground of the templates that have cellars: how high over the bottom of their box one stands. */
    private static final java.util.Map<String, Integer> GROUND = java.util.Map.of("villager_fortress", 19, "illager_fortress", 19, "illager_city", 31,
        "villager_kingdom", 53, "sword_sanctum", 31, "forbidden_laboratory", 31, "tragedy_theatre", 31,
        "trader_exchange", 31);
    /** The structures of the set realm_settlements, found by the seed. */
    private static final java.util.Set<String> REALM = java.util.Set.of("villager_kingdom", "villager_fortress", "illager_fortress", "illager_city");
    private static final java.util.concurrent.ConcurrentHashMap<String, Cut[]> FAR = new java.util.concurrent.ConcurrentHashMap<>();
    public static final java.util.concurrent.atomic.AtomicLong REALMS = new java.util.concurrent.atomic.AtomicLong();

    private TerrainFit() {
    }

    /**
     * The great settlements near a chunk, however far their start: the set's own places (its random spread), which of its
     * structures is made there and where its pieces lie, all as ChunkGenerator.createStructures does it, kept once worked out.
     */
    private static void realm(LevelAccessor level, ChunkPos pos, List<Cut> out) {
        net.minecraft.server.level.ServerLevel sl = level instanceof net.minecraft.world.level.WorldGenLevel w ? w.getLevel() : null;
        if (sl == null) {
            return;
        }
        var source = sl.getChunkSource();
        var state = source.getGeneratorState();
        for (var holder : state.possibleStructureSets()) {
            if (!holder.unwrapKey().map(k -> k.location().toString().equals("oror_supreme_bosses:realm_settlements")).orElse(false)
                || !(holder.value().placement() instanceof net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement spread)) {
                continue;
            }
            for (int i = -1; i <= 1; i++) {
                for (int j = -1; j <= 1; j++) {
                    ChunkPos at = spread.getPotentialStructureChunk(state.getLevelSeed(), pos.x + i * spread.spacing(), pos.z + j * spread.spacing());
                    if (Math.max(Math.abs(at.x - pos.x), Math.abs(at.z - pos.z)) > 13) {
                        continue;
                    }
                    Cut[] cuts = FAR.computeIfAbsent(sl.dimension().location() + "/" + state.getLevelSeed() + "/" + at.toLong(),
                        k -> settlement(sl, state, holder.value(), at));
                    if (FAR.size() > 512) {
                        FAR.clear();
                    }
                    for (Cut c : cuts) {
                        if (c.maxX() + REACH >= pos.getMinBlockX() && c.minX() - REACH <= pos.getMaxBlockX()
                            && c.maxZ() + REACH >= pos.getMinBlockZ() && c.minZ() - REACH <= pos.getMaxBlockZ()) {
                            out.add(c);
                        }
                    }
                }
            }
        }
    }

    private static Cut[] settlement(net.minecraft.server.level.ServerLevel sl, net.minecraft.world.level.chunk.ChunkGeneratorStructureState state,
                                    net.minecraft.world.level.levelgen.structure.StructureSet set, ChunkPos at) {
        var generator = sl.getChunkSource().getGenerator();
        if (!set.placement().isStructureChunk(state, at.x, at.z) || jp.oror.reborn.citadel.CitadelSites.excludesStructures(generator, at)) {
            return new Cut[0];
        }
        var registry = sl.registryAccess().registryOrThrow(Registries.STRUCTURE);
        List<net.minecraft.world.level.levelgen.structure.StructureSet.StructureSelectionEntry> left = new ArrayList<>(set.structures());
        var random = new net.minecraft.world.level.levelgen.WorldgenRandom(new net.minecraft.world.level.levelgen.LegacyRandomSource(0L));
        random.setLargeFeatureSeed(state.getLevelSeed(), at.x, at.z);
        int total = left.stream().mapToInt(net.minecraft.world.level.levelgen.structure.StructureSet.StructureSelectionEntry::weight).sum();
        while (!left.isEmpty()) {
            int roll = random.nextInt(total), n = 0;
            for (var e : left) {
                roll -= e.weight();
                if (roll < 0) {
                    break;
                }
                n++;
            }
            var pick = left.get(n);
            Structure st = pick.structure().value();
            StructureStart start = st.generate(sl.registryAccess(), generator, generator.getBiomeSource(), sl.getChunkSource().randomState(),
                sl.getStructureManager(), state.getLevelSeed(), at, 0, sl, st.biomes()::contains);
            if (start.isValid()) {
                ResourceLocation id = registry.getKey(st);
                List<Cut> cuts = new ArrayList<>();
                for (StructurePiece p : start.getPieces()) {
                    BoundingBox b = p.getBoundingBox();
                    cuts.add(new Cut(b.minX(), b.maxX(), b.minZ(), b.maxZ(), b.minY() + GROUND.getOrDefault(id == null ? "" : id.getPath(), 1)));
                }
                REALMS.incrementAndGet();
                LOG.info("TERRAIN-REALM {} at {} ground {}", id, at, cuts.isEmpty() ? "-" : cuts.get(0).base());
                return cuts.toArray(new Cut[0]);
            }
            left.remove(n);
            total -= pick.weight();
        }
        return new Cut[0];
    }

    /** A slow, uneven swell over the land, -1 to 1: the same for everyone who asks. */
    private static double swell(double x, double z) {
        return (Math.sin(x * 0.071 + Math.sin(z * 0.043) * 1.7) + Math.sin(z * 0.083 - x * 0.029 + 1.3) + Math.sin((x + z) * 0.137 + 0.7) * 0.5) / 2.5;
    }

    /** One piece: its box and the y of its ground (the floor sits on it). */
    public record Cut(int minX, int maxX, int minZ, int maxZ, int base, int top) {
        public Cut(int minX, int maxX, int minZ, int maxZ, int base) {
            this(minX, maxX, minZ, maxZ, base, Integer.MAX_VALUE);
        }
    }

    /** (r113) The gods' holy grounds have their halls under them: one stands forty-five over the bottom of the box. */
    static final int SHRINE = 45;

    private static boolean shrine(String path) {
        return path.endsWith("_citadel");
    }

    private static int ground(String path, int otherwise) {
        return shrine(path) ? SHRINE : GROUND.getOrDefault(path, otherwise);
    }

    /** The pieces that shape this chunk's terrain (none: null). */
    public static Cut[] collect(StructureManager structures, LevelAccessor level, ChunkPos pos) {
        if (failed || level == null) {
            return null;
        }
        long t0 = System.nanoTime();
        CALLS.incrementAndGet();
        try {
            List<Cut> out = new ArrayList<>();
            realm(level, pos, out);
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
                            out.add(new Cut(b.minX(), b.maxX(), b.minZ(), b.maxZ(), b.minY() + ground(registry.getKey(st).getPath(), pe.getGroundLevelDelta()),
                                level.dimensionType().hasCeiling() ? 114 : Integer.MAX_VALUE));
                        }
                    }
                }
            }
            if (out.isEmpty()) {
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
        if (REALM.contains(id.getPath())) {
            return false;                          // realm() has them
        }
        TerrainAdjustment t = st.terrainAdaptation();
        if (GROUND.containsKey(id.getPath()) || shrine(id.getPath())) {
            return true;                           // the game's own beard would go by the bottom of the box: it is off for them
        }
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
        double cut = 0, fill = 0, n = 2, m = 0;
        for (Cut c : cuts) {
            int dx = Math.max(0, Math.max(c.minX() - x, x - c.maxX()));
            int dz = Math.max(0, Math.max(c.minZ() - z, z - c.maxZ()));
            if (dx > REACH || dz > REACH) {
                continue;
            }
            double d = Math.sqrt((double) dx * dx + (double) dz * dz);
            if (n > 1) {
                n = swell(x, z);
                m = swell(z * 1.9 + 311, x * 1.7 - 97);
            }
            // the shelf round the building, four to twelve broad; what lies beyond it, the slope
            double out = d <= 0 ? 0 : Math.max(0, d - (8 + 4 * n));
            if (y >= c.base()) {
                if (d < UP_REACH) {
                    // above the slope rising from the piece's ground, steeper here, gentler there
                    double over = y - (c.base() + out * UP_SLOPE * (1 + 0.35 * m) + (d > 0 ? Math.max(0, n) * 1.2 : 0));
                    double w = smooth((over + 2) / 3.0) * smooth((UP_REACH - d) / UP_FADE);
                    if (c.top() != Integer.MAX_VALUE) {
                        w *= smooth((c.top() - y) / 6.0);            // the Nether keeps its roof
                    }
                    cut = Math.max(cut, w);
                }
            } else if (d < DOWN_REACH) {
                double under = (c.base() - out * DOWN_SLOPE * (1 + 0.4 * m) - (d > 0 ? Math.max(0, -n) * 1.2 : 0)) - y;
                double w = smooth((under + 1) / 3.0) * smooth((DOWN_REACH - d) / 6.0)
                    * smooth((y - (c.base() - DOWN_DEPTH)) / 8.0);
                fill = Math.max(fill, w);
            }
        }
        // a floor's support before another piece's cut: where a piece needs the ground, it stays
        return fill >= cut ? STRENGTH * fill : -STRENGTH * cut;
    }
}
