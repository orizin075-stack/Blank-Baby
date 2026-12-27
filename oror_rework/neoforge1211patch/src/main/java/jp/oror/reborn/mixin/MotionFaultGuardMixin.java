package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import yesman.epicfight.api.animation.ServerAnimator;

/**
 * (r116) Seen: a motion of another mod asked, in the middle of itself, for a skill whoever played it did not have, and the whole server stopped ("Ticking entity", NullPointerException in the motion's own event).
 * What goes wrong inside one motion now costs that one step of it, not the world; it is logged once.
 */
@Mixin(value = ServerAnimator.class, remap = false)
public abstract class MotionFaultGuardMixin {
    @Unique
    private static boolean oror$said;

    @WrapMethod(method = "tick")
    private void oror$keepGoing(Operation<Void> step) {
        try {
            step.call();
        } catch (NullPointerException | IndexOutOfBoundsException | ClassCastException ex) {
            if (!oror$said) {
                oror$said = true;
                org.slf4j.LoggerFactory.getLogger("OROR").error("MOTION-FAULT an Epic Fight motion failed in the middle; that step is left out", ex);
            }
        }
    }
}
