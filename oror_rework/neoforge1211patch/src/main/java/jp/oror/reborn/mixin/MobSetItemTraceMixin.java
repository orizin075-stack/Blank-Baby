package jp.oror.reborn.mixin;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r80, CI trace) Who takes a gun out of a villager's hand (ci.Trace). */
@Mixin(Mob.class)
public abstract class MobSetItemTraceMixin {
    @Inject(method = "setItemSlot", at = @At("HEAD"), remap = false, require = 0)
    private void oror$traceGun(EquipmentSlot slot, ItemStack stack, CallbackInfo ci) {
        jp.oror.reborn.ci.Trace.slot((Mob) (Object) this, slot, stack);
    }
}
