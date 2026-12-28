package jp.oror.reborn.mixin;

import jp.oror.reborn.metro.MetroLife;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r118) The watch of the great cities is of the make of the kingdom's guards, but not of its mind: whom the kingdom holds for a friend may be sought here (METRO-WATCH: the End's soldiers let go of their mark at once). */
@Mixin(targets = "jp.oror.reborn.royal.RoyalMob", remap = false)
public abstract class MetroGuardMixin {
    @Inject(method = "canAttack(Lnet/minecraft/world/entity/LivingEntity;)Z", at = @At("HEAD"), cancellable = true, remap = false)
    private void oror$itsOwnLaw(LivingEntity t, CallbackInfoReturnable<Boolean> ci) {
        if ((Object) this instanceof Mob m && m.getTags().contains(MetroLife.TAG)) {
            ci.setReturnValue(MetroLife.foe(m, t));
        }
    }

    @Inject(method = "isAlliedTo(Lnet/minecraft/world/entity/Entity;)Z", at = @At("HEAD"), cancellable = true, remap = false)
    private void oror$itsOwnPeople(Entity t, CallbackInfoReturnable<Boolean> ci) {
        if ((Object) this instanceof Mob m && m.getTags().contains(MetroLife.TAG)) {
            ci.setReturnValue(t.getTags().contains(MetroLife.TAG));
        }
    }
}
