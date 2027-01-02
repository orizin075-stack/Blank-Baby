package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.InLevel;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r120) From the beginning of the world's drawing to its end (InLevel). */
@Mixin(GameRenderer.class)
public abstract class InLevelMixin {
    @Inject(method = "renderLevel", at = @At("HEAD"))
    private void oror$begins(DeltaTracker time, CallbackInfo ci) {
        InLevel.now = true;
    }

    @Inject(method = "renderLevel", at = @At("RETURN"))
    private void oror$ends(DeltaTracker time, CallbackInfo ci) {
        InLevel.now = false;
    }
}
