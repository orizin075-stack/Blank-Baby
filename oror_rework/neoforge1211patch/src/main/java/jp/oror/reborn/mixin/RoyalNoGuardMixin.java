package jp.oror.reborn.mixin;

import jp.oror.reborn.royal.RoyalMob;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r95, the user: "パリイは抜く") The royals' own guard (RoyalMob.defend): no block and no parry while the guard is out of play (Trim). */
@Mixin(value = RoyalMob.class, remap = false)
public abstract class RoyalNoGuardMixin {
    @Inject(method = "defend", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$noGuard(LivingIncomingDamageEvent e, CallbackInfoReturnable<Boolean> cir) {
        if (!jp.oror.reborn.Trim.GUARD) {
            cir.setReturnValue(false);
        }
    }
}
