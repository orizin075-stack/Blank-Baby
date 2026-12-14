package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.event.tick.EntityTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r99) Curios' tick of a mob's accessory slots every fourth tick (each mob on its own tick of the four). After every
 * living entity's tick Curios clears the slots' cached modifiers, checks every slot for invalid stacks, ticks each
 * accessory and compares each slot with its last stack to send changes: 1.3% of the server thread standing at night,
 * almost all of it for mobs wearing nothing. A player's slots are ticked every tick as before; a mob's change of
 * accessory is seen within four ticks, and an accessory a mob wears ticks a quarter as often.
 */
@Pseudo
@Mixin(targets = "top.theillusivec4.curios.common.event.CuriosEventHandler", remap = false)
public abstract class CuriosMobTickMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Inject(method = "tick(Lnet/neoforged/neoforge/event/tick/EntityTickEvent$Post;)V", at = @At("HEAD"), cancellable = true,
        remap = false, require = 0)
    private void oror$mobsQuarter(EntityTickEvent.Post event, CallbackInfo ci) {
        Entity entity = event == null ? null : event.getEntity();
        if (!(entity instanceof LivingEntity) || entity instanceof Player || entity.level().isClientSide) {
            return;
        }
        if (((entity.level().getGameTime() + entity.getId()) & 3L) != 0) {
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("CURIOS-MOBS a mob's accessory slots ticked every fourth tick");
            }
            ci.cancel();
        }
    }
}
