package jp.oror.reborn.mixin;

import jp.oror.reborn.VillageParkingHooks;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r86, the user: "陸上にも置いてねきちんと") A village's machines stand on its land between fights (VillageParking): its motor
 * pool chosen on the land itself, the machine standing there taken away as the crewed one comes out, and put back after.
 */
@Mixin(targets = "jp.oror.reborn.VillageVehicles", remap = false)
public abstract class VillageParkingMixin {
    @Inject(method = "pool", at = @At("HEAD"), cancellable = true, remap = false)
    private static void oror$pool(ServerLevel sl, @Coerce Object s, CallbackInfoReturnable<BlockPos> cir) {
        cir.setReturnValue(VillageParkingHooks.pool(sl, s));
    }

    @Inject(method = "sortie", at = @At("HEAD"), remap = false)
    private static void oror$leaving(ServerLevel sl, @Coerce Object s, @Coerce Object r, String kind, LivingEntity t, long now, CallbackInfo ci) {
        VillageParkingHooks.leaving(sl, s, kind);
    }

    // at every return: the review leaves early (a tank just built, no threat, a sortie under way), and TAIL is only its last
    @Inject(method = "review", at = @At("RETURN"), remap = false)
    private static void oror$review(ServerLevel sl, @Coerce Object s, @Coerce Object r, CallbackInfo ci) {
        VillageParkingHooks.review(sl, s, r);
    }
}
