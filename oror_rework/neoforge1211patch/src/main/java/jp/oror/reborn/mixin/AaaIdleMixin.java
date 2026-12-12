package jp.oror.reborn.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r95) Each AAA Particles emitter made: an effect is about for a while (perf.AaaIdle). */
@Pseudo
@Mixin(targets = "mod.chloeprime.aaaparticles.api.client.effekseer.ParticleEmitter", remap = false)
public abstract class AaaIdleMixin {
    @Inject(method = "<init>*", at = @At("RETURN"), remap = false, require = 0)
    private void oror$made(CallbackInfo ci) {
        jp.oror.reborn.perf.AaaIdle.emitted();
    }
}
