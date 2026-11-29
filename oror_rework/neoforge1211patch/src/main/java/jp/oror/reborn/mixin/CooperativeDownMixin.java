package jp.oror.reborn.mixin;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r80, the r78 audit) The kingdom's group tactics (CooperativeTactics): a royal that is down takes no part (it kneels
 * where it fell), and a player the kingdom holds for its enemy is no one its people escort ("護衛対象が敵対しても護衛を続ける").
 */
@Mixin(targets = "jp.oror.reborn.ai.CooperativeTactics", remap = false)
public abstract class CooperativeDownMixin {
    @Inject(method = "tickRoyal", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$down(@Coerce net.minecraft.world.entity.LivingEntity royal, CallbackInfo ci) {
        if (jp.oror.reborn.combat.MobDown.isDown(royal)) {
            ci.cancel();
        }
    }

    @Inject(method = "escortOwner", at = @At("RETURN"), cancellable = true, remap = false, require = 0)
    private static void oror$foe(ServerLevel level, @Coerce net.minecraft.world.entity.LivingEntity royal, CompoundTag d, CallbackInfoReturnable<ServerPlayer> cir) {
        ServerPlayer p = cir.getReturnValue();
        if (p != null && jp.oror.reborn.royal.RoyalThreats.hostilePlayer(p)) {
            cir.setReturnValue(null);
        }
    }
}
