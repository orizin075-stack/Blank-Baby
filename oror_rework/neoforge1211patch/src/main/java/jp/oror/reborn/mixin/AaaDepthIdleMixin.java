package jp.oror.reborn.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r95) AAA Particles' copies of the screen's depth, made every frame for its effects: left out while none is about
 * (perf.AaaIdle). */
@Pseudo
@Mixin(targets = "mod.chloeprime.aaaparticles.client.render.RenderUtil", remap = false)
public abstract class AaaDepthIdleMixin {
    @Inject(method = "copyCurrentDepthTo(Lcom/mojang/blaze3d/pipeline/RenderTarget;)V", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$noDepthCopy(com.mojang.blaze3d.pipeline.RenderTarget to, CallbackInfo ci) {
        if (jp.oror.reborn.perf.AaaIdle.idle()) {
            ci.cancel();
        }
    }

    @Inject(method = "copyCurrentTo(Lcom/mojang/blaze3d/pipeline/RenderTarget;)V", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$noCopy(com.mojang.blaze3d.pipeline.RenderTarget to, CallbackInfo ci) {
        if (jp.oror.reborn.perf.AaaIdle.idle()) {
            ci.cancel();
        }
    }
}
