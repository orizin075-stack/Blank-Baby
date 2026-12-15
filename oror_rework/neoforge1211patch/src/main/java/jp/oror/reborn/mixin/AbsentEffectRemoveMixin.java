package jp.oror.reborn.mixin;

import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.LivingEntity;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r101, the user: "バグで重い部分とか極端な部分") Taking off an effect an entity does not have is nothing, as before, but
 * without telling every mod first. Superb Warfare takes its burn off every living entity in water every tick, burning or
 * not (the fish, squid, axolotls and dolphins of a river), and each time the game first asked every listener of the
 * "effect removed" event whether it might: a hundred and fiftieth of the server's tick, for nothing removed.
 */
@Mixin(LivingEntity.class)
public abstract class AbsentEffectRemoveMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Inject(method = "removeEffect(Lnet/minecraft/core/Holder;)Z", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$nothingToRemove(Holder<MobEffect> effect, CallbackInfoReturnable<Boolean> cir) {
        LivingEntity self = (LivingEntity) (Object) this;
        if (effect != null && !self.hasEffect(effect)) {
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("ABSENT-EFFECT taking off an effect an entity does not have no longer asks every mod first");
            }
            cir.setReturnValue(false);
        }
    }
}
