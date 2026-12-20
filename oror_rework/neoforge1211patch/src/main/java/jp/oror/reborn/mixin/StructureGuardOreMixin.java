package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Function;
import jp.oror.reborn.worldgen.StructureGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.OreFeature;
import net.minecraft.world.level.levelgen.feature.configurations.OreConfiguration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r107) Ore veins and the blobs of granite, diorite, andesite, dirt and gravel kept out of OROR's buildings. The ore
 * feature writes straight into the chunk's sections (not through the region's setBlock, where {@link StructureGuard}
 * stands), and the ores come after the surface structures: the structure audit found the trader exchange's stone floor
 * patched with granite, dirt, gravel and coal ore (4.5% of its blocks), and stone in Kurma's, the fallen saviour's and
 * Eomaia's citadels gone to ore. A place inside an OROR piece is no longer taken by an ore.
 */
@Mixin(OreFeature.class)
public abstract class StructureGuardOreMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Structures");
    @Unique
    private static final AtomicLong OROR$KEPT = new AtomicLong();

    @WrapOperation(method = "doPlace", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/levelgen/feature/OreFeature;canPlaceOre(Lnet/minecraft/world/level/block/state/BlockState;Ljava/util/function/Function;Lnet/minecraft/util/RandomSource;Lnet/minecraft/world/level/levelgen/feature/configurations/OreConfiguration;Lnet/minecraft/world/level/levelgen/feature/configurations/OreConfiguration$TargetBlockState;Lnet/minecraft/core/BlockPos$MutableBlockPos;)Z"),
        remap = false, require = 0)
    private boolean oror$keepBuildings(BlockState state, Function<BlockPos, BlockState> adjacent, RandomSource random,
                                       OreConfiguration config, OreConfiguration.TargetBlockState target,
                                       BlockPos.MutableBlockPos pos, Operation<Boolean> original,
                                       @Local(argsOnly = true) WorldGenLevel level) {
        if (StructureGuard.inside(level.getLevel(), pos)) {
            long n = OROR$KEPT.incrementAndGet();
            if (n == 1 || n % 200000 == 0) {
                OROR$LOG.info("ORE-GUARD {} ore placements kept out of OROR's buildings", n);
            }
            return false;
        }
        return original.call(state, adjacent, random, config, target, pos);
    }
}
