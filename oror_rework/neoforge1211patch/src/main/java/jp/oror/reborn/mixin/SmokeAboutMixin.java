package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.Smoke;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r119) A cloud of smoke of the gun mod is there (SmokeSightMixin). */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.entity.projectile.SmokeDecoyEntity", remap = false)
public abstract class SmokeAboutMixin {
    @Inject(method = "tick", at = @At("HEAD"), remap = false, require = 0)
    private void oror$here(CallbackInfo ci) {
        Smoke.seen = System.nanoTime();
        Smoke.ever = true;
    }
}
