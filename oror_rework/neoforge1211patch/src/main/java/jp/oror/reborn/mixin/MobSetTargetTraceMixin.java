package jp.oror.reborn.mixin;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r80, CI trace) Who lets go of the master villager's target in his duel (ci.Trace.target). */
@Mixin(Mob.class)
public abstract class MobSetTargetTraceMixin {
    @Inject(method = "setTarget", at = @At("HEAD"), remap = false, require = 0)
    private void oror$traceTarget(LivingEntity to, CallbackInfo ci) {
        jp.oror.reborn.ci.Trace.target((Mob) (Object) this, to);
    }
}
