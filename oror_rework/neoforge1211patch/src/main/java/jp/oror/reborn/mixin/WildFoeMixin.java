package jp.oror.reborn.mixin;

import jp.oror.reborn.raid.WildFoe;
import jp.oror.reborn.royal.RoyalSovereign;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r113) Whom the kingdom takes for its foe: a wild dragon come upon its people too (WildFoe). */
@Mixin(value = RoyalSovereign.class, remap = false)
public abstract class WildFoeMixin {
    @Inject(method = "hostile", at = @At("RETURN"), cancellable = true, remap = false)
    private static void oror$dragon(LivingEntity e, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValue() && e.getTags().contains(jp.oror.reborn.raid.AllOut.CHAMPION)) {
            cir.setReturnValue(false);
            return;
        }
        if (!cir.getReturnValue() && (WildFoe.foe(e) || jp.oror.reborn.raid.GodInvasion.foe(e))) {
            cir.setReturnValue(true);
        }
    }
}
