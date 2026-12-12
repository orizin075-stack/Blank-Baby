package jp.oror.reborn.mixin;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r80) A mob whose Epic Fight fighting has stalled is OROR's to fight for (combat.EfWatch); (r95) so is a monster with a gun of no
 * gun mod's own AI (combat.GunHolders.orors: Superb Warfare's). */
@Mixin(targets = "jp.oror.reborn.AdaptiveCombat", remap = false)
public abstract class EfWatchMixin {
    @Inject(method = "drivenElsewhere(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/nbt/CompoundTag;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$stalled(Mob m, CompoundTag d, CallbackInfoReturnable<Boolean> cir) {
        if (jp.oror.reborn.combat.EfWatch.stalled(m) || jp.oror.reborn.combat.GunHolders.orors(m)) {
            cir.setReturnValue(false);
        }
    }

    /** (r95) AdaptiveCombat leaves a monster with a gun to its gun mod (nativeGunner): Superb Warfare has no AI for one, so OROR's
     * own combat keeps such a mob and fires its gun (MobEquipmentUse). */
    @Inject(method = "nativeGunner(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/nbt/CompoundTag;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$noGunMod(Mob m, CompoundTag d, CallbackInfoReturnable<Boolean> cir) {
        if (jp.oror.reborn.combat.GunHolders.orors(m)) {
            cir.setReturnValue(false);
        }
    }
}
