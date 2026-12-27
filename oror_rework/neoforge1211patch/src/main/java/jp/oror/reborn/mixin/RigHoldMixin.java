package jp.oror.reborn.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import jp.oror.reborn.client.Hold;
import jp.oror.reborn.client.RigModel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r117) The wrist's own turn, at the fist (client/Hold). */
@Mixin(value = RigModel.class)
public abstract class RigHoldMixin {
    @Inject(method = "translateToHand", at = @At("RETURN"), remap = false)
    private void oror$wrist(PoseStack ps, boolean left, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValueZ()) {
            Hold.apply(this, ps, left);
        }
    }
}
