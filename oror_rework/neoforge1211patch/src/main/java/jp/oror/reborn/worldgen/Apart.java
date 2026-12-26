package jp.oror.reborn.worldgen;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.WorldgenRandom;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.structures.StrongholdStructure;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the buildings' check: the palace of swords stood in Mels' citadel, and two citadels had been cut open by a
 * dungeon's clearing) A structure set names one other set it keeps off; the rebuilt dungeons, 81 blocks wide where the old
 * ones were 37, have to keep off the gods' citadels, the realms and one another. Of two that would meet the one named
 * first stays, so not both are lost; every chunk gives the same answer (the sets' own places, no chunk is looked at).
 */
public final class Apart {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    private static final Map<String, List<String>> YIELDS = Map.of(
        "sword_sanctum", List.of("god_citadels"),
        "forbidden_laboratory", List.of("god_citadels", "sword_sanctum"),
        "tragedy_theatre", List.of("god_citadels", "sword_sanctum", "forbidden_laboratory"),
        "trader_exchange", List.of("god_citadels", "sword_sanctum", "forbidden_laboratory", "tragedy_theatre"));
    private static final int NEAR = 7, REALM = 13;

    private Apart() {
    }

    public static boolean tooNear(StructureSet.StructureSelectionEntry entry, LevelAccessor level, ChunkPos pos) {
        ResourceLocation id = entry.structure().unwrapKey().map(ResourceKey::location).orElse(null);
        if (id == null || !id.getNamespace().equals("oror_supreme_bosses") || !(level instanceof WorldGenLevel w)) {
            return false;
        }
        ServerLevel sl = w.getLevel();
        var state = sl.getChunkSource().getGeneratorState();
        var sets = sl.registryAccess().registryOrThrow(Registries.STRUCTURE_SET);
        List<String> others = YIELDS.get(id.getPath());
        if (others == null) {
            return false;
        }
        for (String o : others) {
            Holder<StructureSet> h = sets.getHolder(ResourceKey.create(Registries.STRUCTURE_SET, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", o))).orElse(null);
            if (h != null && state.possibleStructureSets().contains(h) && state.hasStructureChunkInRange(h, pos.x, pos.z, NEAR)) {
                return true;
            }
        }
        Holder<StructureSet> realm = sets.getHolder(ResourceKey.create(Registries.STRUCTURE_SET, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "realm_settlements"))).orElse(null);
        return realm != null && state.possibleStructureSets().contains(realm) && state.hasStructureChunkInRange(realm, pos.x, pos.z, REALM);
    }

    /** Our sets, the ones another mod's building is kept out of, and how far round our walls (blocks). */
    private static final List<String> OURS = List.of("god_citadels", "realm_settlements", "sword_sanctum", "forbidden_laboratory", "tragedy_theatre", "trader_exchange");
    private static final int ROUND = 10;
    private static final java.util.concurrent.ConcurrentHashMap<String, BoundingBox[]> SITES = new java.util.concurrent.ConcurrentHashMap<>();
    /** Foreign buildings not begun since the server started (the tests read it). */
    public static final java.util.concurrent.atomic.AtomicLong REFUSED = new java.util.concurrent.atomic.AtomicLong();

    /**
     * (r113, the user: "ダンジョン精製バグってんじゃねーか") The pack's other dungeons and villages were laid out through ours: towers of
     * another mod stood in Hephaistos' ground, a hill raised for one buried another's stair, and the guard then cut them where they
     * crossed. A building of the surface with a piece inside one of ours, or within ten blocks of it, is not begun. Where ours will
     * stand is worked out from the seed as the game itself does it, so the order the chunks are made in does not matter. What lies
     * underground and the strongholds (their rings are counted) are left alone.
     */
    public static boolean crosses(StructureStart start, Structure kind, ResourceLocation id, LevelAccessor level, ChunkPos pos) {
        if (id == null || id.getNamespace().equals("oror_supreme_bosses") || !(level instanceof WorldGenLevel w) || start == null || !start.isValid()
            || kind.step() != GenerationStep.Decoration.SURFACE_STRUCTURES || kind instanceof StrongholdStructure) {
            return false;
        }
        ServerLevel sl = w.getLevel();
        ChunkGeneratorStructureState state = sl.getChunkSource().getGeneratorState();
        BoundingBox all = start.getBoundingBox().inflatedBy(ROUND);
        for (Holder<StructureSet> h : state.possibleStructureSets()) {
            ResourceLocation set = h.unwrapKey().map(ResourceKey::location).orElse(null);
            if (set == null || !set.getNamespace().equals("oror_supreme_bosses") || !OURS.contains(set.getPath())
                || !(h.value().placement() instanceof RandomSpreadStructurePlacement spread)) {
                continue;
            }
            for (int i = -1; i <= 1; i++) {
                for (int j = -1; j <= 1; j++) {
                    ChunkPos at = spread.getPotentialStructureChunk(state.getLevelSeed(), pos.x + i * spread.spacing(), pos.z + j * spread.spacing());
                    if (at.getMiddleBlockX() + 230 < all.minX() || at.getMiddleBlockX() - 230 > all.maxX() || at.getMiddleBlockZ() + 230 < all.minZ() || at.getMiddleBlockZ() - 230 > all.maxZ()) {
                        continue;
                    }
                    if (SITES.size() > 2048) {
                        SITES.clear();
                    }
                    for (BoundingBox b : SITES.computeIfAbsent(sl.dimension().location() + "/" + state.getLevelSeed() + "/" + set.getPath() + "/" + at.toLong(), k -> site(sl, state, h.value(), at))) {
                        if (!b.intersects(all)) {
                            continue;
                        }
                        BoundingBox wide = b.inflatedBy(ROUND);
                        for (StructurePiece p : start.getPieces()) {
                            if (wide.intersects(p.getBoundingBox())) {
                                if (REFUSED.incrementAndGet() <= 40) {
                                    LOG.info("STRUCT-APART {} at {} not begun: it would stand in {} at {}", id, pos, set.getPath(), at);
                                }
                                return true;
                            }
                        }
                    }
                }
            }
        }
        return false;
    }

    /** (r114) Whether one of ours stands, or will, within so many blocks of a place: the settlers put a village against the wall of an illagers' fortress. */
    public static boolean near(ServerLevel sl, int x, int z, int blocks) {
        return near(sl, x - blocks, z - blocks, x + blocks, z + blocks);
    }

    /** The same of a piece of ground: does one of ours reach into it. */
    public static boolean near(ServerLevel sl, int x0, int z0, int x1, int z1) {
        int x = (x0 + x1) / 2, z = (z0 + z1) / 2, blocks = Math.max(x1 - x0, z1 - z0) / 2 + 1;
        ChunkGeneratorStructureState state = sl.getChunkSource().getGeneratorState();
        ChunkPos pos = new ChunkPos(x >> 4, z >> 4);
        for (Holder<StructureSet> h : state.possibleStructureSets()) {
            ResourceLocation set = h.unwrapKey().map(ResourceKey::location).orElse(null);
            if (set == null || !set.getNamespace().equals("oror_supreme_bosses") || !OURS.contains(set.getPath()) || !(h.value().placement() instanceof RandomSpreadStructurePlacement spread)) {
                continue;
            }
            for (int i = -1; i <= 1; i++) {
                for (int j = -1; j <= 1; j++) {
                    ChunkPos at = spread.getPotentialStructureChunk(state.getLevelSeed(), pos.x + i * spread.spacing(), pos.z + j * spread.spacing());
                    if (Math.abs(at.getMiddleBlockX() - x) > 230 + blocks || Math.abs(at.getMiddleBlockZ() - z) > 230 + blocks) {
                        continue;
                    }
                    if (SITES.size() > 2048) {
                        SITES.clear();
                    }
                    for (BoundingBox b : SITES.computeIfAbsent(sl.dimension().location() + "/" + state.getLevelSeed() + "/" + set.getPath() + "/" + at.toLong(), k -> site(sl, state, h.value(), at))) {
                        if (x1 >= b.minX() && x0 <= b.maxX() && z1 >= b.minZ() && z0 <= b.maxZ()) {
                            return true;
                        }
                    }
                }
            }
        }
        return false;
    }

    /** The boxes of what a set of ours will build at one of its places: none if its ground or its neighbours forbid it. */
    private static BoundingBox[] site(ServerLevel sl, ChunkGeneratorStructureState state, StructureSet set, ChunkPos at) {
        var generator = sl.getChunkSource().getGenerator();
        if (!set.placement().isStructureChunk(state, at.x, at.z) || jp.oror.reborn.citadel.CitadelSites.excludesStructures(generator, at)) {
            return new BoundingBox[0];
        }
        List<StructureSet.StructureSelectionEntry> left = new ArrayList<>(set.structures());
        WorldgenRandom random = new WorldgenRandom(new LegacyRandomSource(0L));
        random.setLargeFeatureSeed(state.getLevelSeed(), at.x, at.z);
        int total = left.stream().mapToInt(StructureSet.StructureSelectionEntry::weight).sum();
        while (!left.isEmpty()) {
            int n = 0;
            if (left.size() > 1) {
                int roll = random.nextInt(total);
                for (var e : left) {
                    roll -= e.weight();
                    if (roll < 0) {
                        break;
                    }
                    n++;
                }
            }
            var pick = left.get(n);
            Structure st = pick.structure().value();
            if (!tooNear(pick, sl, at)) {
                StructureStart start = st.generate(sl.registryAccess(), generator, generator.getBiomeSource(), sl.getChunkSource().randomState(), sl.getStructureManager(), state.getLevelSeed(), at, 0, sl,
                    st.biomes()::contains);
                if (start.isValid()) {
                    return start.getPieces().stream().map(StructurePiece::getBoundingBox).toArray(BoundingBox[]::new);
                }
            }
            left.remove(n);
            total -= pick.weight();
        }
        return new BoundingBox[0];
    }
}
