package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.BlockSearch;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.MoveToBlockGoal;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ"; measured) Every zombie looks through sixteen thousand blocks about itself for a turtle's eggs every ten to twenty seconds, block by block; and where the land about it was just being made, the whole server
 * waited for that land. Now the search begins only where all of the land is there, and for eggs only where there are any: a piece of land knows which kinds of blocks it holds.
 */
@Mixin(MoveToBlockGoal.class)
public abstract class BlockSearchMixin {
    @Shadow
    @Final
    protected PathfinderMob mob;
    @Shadow
    @Final
    private int searchRange;
    @Shadow
    @Final
    private int verticalSearchRange;

    @Inject(method = "findNearestBlock", at = @At("HEAD"), cancellable = true)
    private void oror$whereItIs(CallbackInfoReturnable<Boolean> cir) {
        if (this.mob.level() instanceof ServerLevel l) {
            BlockPos at = this.mob.blockPosition();
            if (!BlockSearch.worth(l, at, this.searchRange, this.verticalSearchRange + 1, this instanceof RemoveBlockAccess r ? r.oror$block() : null)) {
                cir.setReturnValue(false);
            }
        }
    }
}
