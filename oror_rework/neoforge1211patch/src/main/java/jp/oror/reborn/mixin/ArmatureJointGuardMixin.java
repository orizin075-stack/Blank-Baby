package jp.oror.reborn.mixin;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import yesman.epicfight.api.animation.Joint;
import yesman.epicfight.api.animation.Pose;
import yesman.epicfight.api.model.Armature;
import yesman.epicfight.api.utils.math.OpenMatrix4f;

/**
 * (r97) The game ended ("Ticking entity", "Failed to get joint path index for Claw_R") when a zombie in a cave struck
 * with one of Epic Fight Avalon's attack motions: its hit box is tied to a claw joint the zombie's humanoid skeleton does
 * not have, and Epic Fight throws when asked where that joint is. A joint the skeleton does not have is now taken as the
 * body's own origin (the hit box is placed at the mob itself, so the blow can still land) instead of ending the game;
 * it is logged once.
 */
@Mixin(value = Armature.class, remap = false)
public abstract class ArmatureJointGuardMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Guard");

    @Unique
    private static volatile boolean oror$told;

    @Inject(method = "getBoundTransformFor", at = @At("HEAD"), cancellable = true, require = 0)
    private void oror$missingJoint(Pose pose, Joint joint, CallbackInfoReturnable<OpenMatrix4f> cir) {
        String name = joint == null ? null : joint.getName();
        if (name == null || !((Armature) (Object) this).hasJoint(name)) {
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("JOINT-GUARD a motion's hit box asked for joint {} that this skeleton ({}) does not have: placed at the body",
                    name, this);
            }
            cir.setReturnValue(new OpenMatrix4f());
        }
    }
}
