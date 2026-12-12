package jp.oror.reborn.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r95) AAA Particles' effect pass of a frame (it pastes the copied depth back first): left out while no effect is about,
 * as its copy is (perf.AaaIdle). */
@Pseudo
@Mixin(targets = "mod.chloeprime.aaaparticles.client.render.EffekRenderer", remap = false)
public abstract class AaaRenderIdleMixin {
    @Inject(method = "renderWorldEffeks(Lnet/minecraft/client/DeltaTracker;ZLnet/minecraft/client/renderer/ItemInHandRenderer;)V", at = @At("HEAD"),
        cancellable = true, remap = false, require = 0)
    private static void oror$noPass(net.minecraft.client.DeltaTracker t, boolean hand, net.minecraft.client.renderer.ItemInHandRenderer r, CallbackInfo ci) {
        if (jp.oror.reborn.perf.AaaIdle.idle()) {
            ci.cancel();
        }
    }
}
