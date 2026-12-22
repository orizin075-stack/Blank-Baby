package jp.oror.reborn.mixin;

import jp.oror.reborn.ci.FootWatch;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.ProtoChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r112) For the CI's server only (CompatibilityMixinPlugin leaves it out of a player's game): see FootWatch. */
@Mixin({LevelChunk.class, ProtoChunk.class})
public abstract class FootWatchMixin {
    @Inject(method = "setBlockState(Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;Z)Lnet/minecraft/world/level/block/state/BlockState;",
        at = @At("HEAD"), require = 0)
    private void oror$footWatch(BlockPos pos, BlockState state, boolean moving, CallbackInfoReturnable<BlockState> cir) {
        FootWatch.set(pos, state);
    }
}
