package jp.oror.reborn.mixin;

import jp.oror.reborn.safety.SaneMoves;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * (r80 debug) A living thing is never given a motion of more than 64 blocks a tick: it is stopped instead, and who gave it
 * is told (see {@link SaneMoves#motion}). In the r81 look a villager kept a motion of 64 blocks a tick toward -x, tick
 * after tick (vanilla's own load drops a saved motion over 10).
 */
@Mixin(Entity.class)
public abstract class SaneMotionMixin {
    @ModifyVariable(method = "setDeltaMovement(Lnet/minecraft/world/phys/Vec3;)V", at = @At("HEAD"), argsOnly = true, require = 0)
    private Vec3 oror$saneMotion(Vec3 v) {
        // (r108) 32 blocks a tick: a villager kept a motion of 63.9 (64 by 11 a tick, just under the old cap of 64), so
        // every tick its move swept 64 blocks of collisions and was never stopped; no real motion is near 32
        return v.lengthSqr() > SaneMoves.LIVING_MAX_SQR ? SaneMoves.motion((Entity) (Object) this, v) : v;
    }
}
