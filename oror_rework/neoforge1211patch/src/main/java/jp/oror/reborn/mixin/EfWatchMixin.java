package jp.oror.reborn.mixin;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r80) A mob whose Epic Fight fighting has stalled is OROR's to fight for (combat.EfWatch). */
@Mixin(targets = "jp.oror.reborn.AdaptiveCombat", remap = false)
public abstract class EfWatchMixin {
    @Inject(method = "drivenElsewhere(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/nbt/CompoundTag;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$stalled(Mob m, CompoundTag d, CallbackInfoReturnable<Boolean> cir) {
        if (jp.oror.reborn.combat.EfWatch.stalled(m)) {
            cir.setReturnValue(false);
        }
    }
}
