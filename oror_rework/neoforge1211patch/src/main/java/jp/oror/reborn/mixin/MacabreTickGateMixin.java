package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Entity;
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
 * (r99) Macabre's animation handler only for Macabre's own creatures. It runs before every entity's tick, on the
 * server and the client, and asks of each entity whether it is each of Macabre's sixty creatures in turn (an
 * instanceof and a field read each): 1.2% of the server thread standing at night, for entities none of which were
 * Macabre's. Every branch of it is for one of Macabre's own entity classes, so for any other entity it does nothing;
 * here it is not called for them.
 */
@Pseudo
@Mixin(targets = "com.curseforge.macabre.init.EntityAnimationFactory", remap = false)
public abstract class MacabreTickGateMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static final ClassValue<Boolean> OROR$MACABRE = new ClassValue<>() {
        @Override
        protected Boolean computeValue(Class<?> type) {
            for (Class<?> c = type; c != null; c = c.getSuperclass()) {
                if (c.getName().startsWith("com.curseforge.macabre")) {
                    return Boolean.TRUE;
                }
            }
            return Boolean.FALSE;
        }
    };
    @Unique
    private static boolean oror$told;

    @Inject(method = "onEntityTick(Lnet/neoforged/neoforge/event/tick/EntityTickEvent$Pre;)V", at = @At("HEAD"), cancellable = true,
        remap = false, require = 0)
    private static void oror$onlyMacabre(EntityTickEvent.Pre event, CallbackInfo ci) {
        Entity entity = event == null ? null : event.getEntity();
        if (entity != null && !OROR$MACABRE.get(entity.getClass())) {
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("MACABRE-GATE Macabre's animation handler runs only for Macabre's creatures");
            }
            ci.cancel();
        }
    }
}
