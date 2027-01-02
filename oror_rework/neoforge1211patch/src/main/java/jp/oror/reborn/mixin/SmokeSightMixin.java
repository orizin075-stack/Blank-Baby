package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.Smoke;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r119; measured: up to eight of a hundred of what the client reckons in a town) Of every creature along the player's line of sight the gun mod asked twice a tick whether it stands in a cloud of smoke, and for each of them went through all that is
 * within eight blocks of it. While there is no smoke anywhere the answer is known.
 */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.tools.SeekTool", remap = false)
public abstract class SmokeSightMixin {
    @Inject(method = "NOT_IN_SMOKE$lambda$9", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$clear(Entity one, CallbackInfoReturnable<Boolean> cir) {
        if (one != null && Smoke.none()) {
            cir.setReturnValue(true);
        }
    }
}
