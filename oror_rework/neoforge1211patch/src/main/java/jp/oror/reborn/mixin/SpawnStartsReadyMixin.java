package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import jp.oror.reborn.perf.StartsReady;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.random.WeightedRandomList;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.chunk.ChunkGenerator;
import org.spongepowered.asm.mixin.Mixin;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ"; measured: the whole server stood still for three to ten seconds at a time) Which creatures may appear at a place depends on the building it belongs to, and that is written where the building begins,
 * up to eight chunks away. Was that land not read yet, the game waited for it, behind all the land that was just being made for the traveller. Now it is ordered, and nothing appears at that place until it is there.
 */
@Mixin(NaturalSpawner.class)
public abstract class SpawnStartsReadyMixin {
    @WrapMethod(method = "mobsAt")
    private static WeightedRandomList<MobSpawnSettings.SpawnerData> oror$whenKnown(ServerLevel level, StructureManager buildings, ChunkGenerator generator, MobCategory category, BlockPos at, Holder<Biome> biome,
                                                                                    Operation<WeightedRandomList<MobSpawnSettings.SpawnerData>> all) {
        return StartsReady.known(level, buildings, category, at) ? all.call(level, buildings, generator, category, at, biome) : WeightedRandomList.create();
    }
}
