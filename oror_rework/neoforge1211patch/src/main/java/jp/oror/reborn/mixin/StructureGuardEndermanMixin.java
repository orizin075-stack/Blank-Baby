package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import jp.oror.reborn.worldgen.StructureGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r111, the structure audit: Elseria's citadel, in each full run, two to six columns of its edge with one block of air
 * under the floor and the ground right under that, never at generation) An enderman takes a grass or dirt block
 * within two blocks of it and up to three above its feet: one walking beside a building took the ground its footing
 * stood on. The blocks inside OROR's buildings and the four under their floors are not taken (to the enderman they
 * look like air, so it takes nothing there and goes on looking elsewhere); every other block as before.
 */
@Mixin(targets = "net.minecraft.world.entity.monster.EnderMan$EndermanTakeBlockGoal", remap = false)
public abstract class StructureGuardEndermanMixin {
    @WrapOperation(method = "tick", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/Level;getBlockState(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/level/block/state/BlockState;"),
        remap = false, require = 0)
    private BlockState oror$notFromBuildings(Level level, BlockPos pos, Operation<BlockState> original) {
        if (StructureGuard.insideOrUnder(level, pos)) {
            if (StructureGuard.ENDER_KEPT.getAndIncrement() == 0) {
                LoggerFactory.getLogger("OROR Structures").info("ENDER-GUARD an enderman did not take a block of an OROR building at {}", pos);
            }
            return Blocks.AIR.defaultBlockState();
        }
        return original.call(level, pos);
    }
}
