package jp.oror.reborn.mixin;

import jp.oror.reborn.combat.MobDown;
import jp.oror.reborn.combat.Sides;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.neoforged.neoforge.event.tick.EntityTickEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r80, the r78 audit) OROR's fighting AI (AdaptiveCombat) on the one answer to "same side" (Sides):
 * <ul>
 * <li>allied (whom it spares, whose blows on it are turned away): also every pair Sides holds for one side (an owner and
 * what it owns, a caster and its summons, the kingdom and the village, the rebels' allies; the audit's "索敵とダメージ発生時の
 * 味方判定が一致しない");</li>
 * <li>enemy: never one in another dimension ("ディメンション");</li>
 * <li>its tick: nothing while the mob is down (it kneels where it fell; "ダウン中にも回復・後退処理が発生").</li>
 * </ul>
 */
@Mixin(targets = "jp.oror.reborn.AdaptiveCombat", remap = false)
public abstract class AdaptiveSidesMixin {
    @Inject(method = "allied(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/world/entity/LivingEntity;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$sides(Mob m, LivingEntity t, CallbackInfoReturnable<Boolean> cir) {
        if (m != null && t != null && Sides.friends(m, t)) {
            cir.setReturnValue(true);
        }
    }

    @Inject(method = "enemy(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/world/entity/LivingEntity;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$here(Mob m, LivingEntity t, CallbackInfoReturnable<Boolean> cir) {
        if (m == null || t == null || m.level() != t.level()) {
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "tick(Lnet/neoforged/neoforge/event/tick/EntityTickEvent$Post;)V", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$down(EntityTickEvent.Post e, CallbackInfo ci) {
        if (e.getEntity() instanceof Mob m && !m.level().isClientSide && MobDown.isDown(m)) {
            ci.cancel();
        }
    }
}
