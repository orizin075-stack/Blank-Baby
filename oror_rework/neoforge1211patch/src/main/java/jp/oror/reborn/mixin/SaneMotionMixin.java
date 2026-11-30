package jp.oror.reborn.mixin;

import jp.oror.reborn.safety.SaneMoves;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r80 debug) Who gives a living thing a motion of more than 64 blocks a tick is told (see {@link SaneMoves#motion}). */
@Mixin(Entity.class)
public abstract class SaneMotionMixin {
    @Inject(method = "setDeltaMovement(Lnet/minecraft/world/phys/Vec3;)V", at = @At("HEAD"), require = 0)
    private void oror$saneMotion(Vec3 v, CallbackInfo ci) {
        if (v.lengthSqr() > 4096.0) {
            SaneMoves.motion((Entity) (Object) this, v);
        }
    }
}
