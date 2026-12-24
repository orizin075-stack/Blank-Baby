package jp.oror.reborn.mixin;

import jp.oror.reborn.combat.Sides;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r113, the pilots' check: the kingdom's AH-6 shot down over its enemy by a cannon shell of its own side, a block off) A
 * vehicle with its crew aboard takes no harm from a shot or a shell of one who is on its crew's side. The enemy's shells,
 * a player's and a crash are as they were.
 */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.entity.vehicle.base.VehicleEntity", remap = false)
public abstract class OwnShellsMixin {
    @org.spongepowered.asm.mixin.injection.ModifyVariable(method = "hurt(Lnet/minecraft/world/damagesource/DamageSource;F)Z", at = @At("HEAD"), argsOnly = true, remap = false, require = 0)
    private float oror$plates(float amount, DamageSource source) {
        return jp.oror.reborn.raid.AllOut.plates((Entity) (Object) this, source, amount);
    }

    @Inject(method = "hurt(Lnet/minecraft/world/damagesource/DamageSource;F)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$ownShells(DamageSource source, float amount, CallbackInfoReturnable<Boolean> cir) {
        Entity me = (Entity) (Object) this;
        jp.oror.reborn.vehicle.VehicleWatch.struck(me, source, amount);
        if (!(source.getEntity() instanceof Mob by) || !me.getTags().contains("oror_crewed")) {
            return;
        }
        if (me.getFirstPassenger() instanceof LivingEntity crew && by.getTarget() != crew && (crew == by || Sides.friends(crew, by))) {
            cir.setReturnValue(false);
        }
    }
}
