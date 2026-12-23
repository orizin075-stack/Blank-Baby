package jp.oror.reborn.worldgen;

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
import net.minecraft.world.level.levelgen.structure.StructureSet;

/**
 * (r113, the buildings' check: the palace of swords stood in Mels' citadel, and two citadels had been cut open by a
 * dungeon's clearing) A structure set names one other set it keeps off; the rebuilt dungeons, 81 blocks wide where the old
 * ones were 37, have to keep off the gods' citadels, the realms and one another. Of two that would meet the one named
 * first stays, so not both are lost; every chunk gives the same answer (the sets' own places, no chunk is looked at).
 */
public final class Apart {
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
        List<String> others = id == null || !id.getNamespace().equals("oror_supreme_bosses") ? null : YIELDS.get(id.getPath());
        if (others == null || !(level instanceof WorldGenLevel w)) {
            return false;
        }
        ServerLevel sl = w.getLevel();
        var state = sl.getChunkSource().getGeneratorState();
        var sets = sl.registryAccess().registryOrThrow(Registries.STRUCTURE_SET);
        for (String o : others) {
            Holder<StructureSet> h = sets.getHolder(ResourceKey.create(Registries.STRUCTURE_SET, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", o))).orElse(null);
            if (h != null && state.hasStructureChunkInRange(h, pos.x, pos.z, NEAR)) {
                return true;
            }
        }
        Holder<StructureSet> realm = sets.getHolder(ResourceKey.create(Registries.STRUCTURE_SET, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "realm_settlements"))).orElse(null);
        return realm != null && state.hasStructureChunkInRange(realm, pos.x, pos.z, REALM);
    }
}
