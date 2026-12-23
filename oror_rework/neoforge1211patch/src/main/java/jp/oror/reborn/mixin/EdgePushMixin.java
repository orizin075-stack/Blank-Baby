package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import net.minecraft.world.phys.Vec3;

/**
 * (r113 debug) One who stands at the edge of what the server ticks, in a chunk that is at rest, is pushed every tick by the
 * neighbour in the chunk beside it that is not. He takes no step, so nothing wears the motion off: a villager at 767, 2797
 * and one at -608, 1108 (both on a chunk's last block) were up to 32 blocks a tick every ten seconds, and the moment a
 * player came near he would have been shot off with it. Past half a block a tick a body at rest takes no more.
 */
@Mixin(Entity.class)
public abstract class EdgePushMixin {
    @Shadow
    public abstract Vec3 getDeltaMovement();

    @Inject(method = "push(DDD)V", at = @At("HEAD"), cancellable = true, require = 0)
    private void oror$atRest(double x, double y, double z, CallbackInfo ci) {
        if (getDeltaMovement().lengthSqr() > 0.25) {
            Entity me = (Entity) (Object) this;
            if (me.level() instanceof ServerLevel level && !level.isPositionEntityTicking(me.blockPosition())) {
                ci.cancel();
            }
        }
    }
}
