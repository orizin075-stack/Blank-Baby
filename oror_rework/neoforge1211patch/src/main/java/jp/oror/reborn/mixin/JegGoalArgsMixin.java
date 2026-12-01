package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r83, the user: "モブの挙動が変"; BEHAVE: a zombie, husk, skeleton, wither skeleton, piglin or pillager holding a JEG gun
 * crossed its lane wall to wall, 7 to 11 blocks a tick, 200 to 750 blocks in fifteen seconds) JEG's GunAttackGoal is made
 * (mob, attack range, walking speed, tactic, level): JEG's own spawners give it a speed of 1.2. OROR made it with
 * (1.25, 32): a range of a block and a quarter and 32 times its walking speed. Now a range of 24 blocks and JEG's 1.2,
 * and the goal's own fields set right after it is made (JegGoals.tune), whatever its constructor does with them.
 */
@Mixin(targets = "jp.oror.reborn.MobEquipmentUse", remap = false)
public abstract class JegGoalArgsMixin {
    @ModifyConstant(method = "nativeGoal", constant = @Constant(doubleValue = 1.25), remap = false, require = 0)
    private static double oror$range(double was) {
        return jp.oror.reborn.combat.JegGoals.RANGE;
    }

    @ModifyConstant(method = "nativeGoal", constant = @Constant(floatValue = 32.0F), remap = false, require = 0)
    private static float oror$speed(float was) {
        return (float) jp.oror.reborn.combat.JegGoals.SPEED;
    }

    @Inject(method = "nativeGoal", at = @At("RETURN"), remap = false, require = 0)
    private static void oror$tune(Mob mob, CallbackInfoReturnable<Boolean> cir) {
        if (Boolean.TRUE.equals(cir.getReturnValue())) {
            jp.oror.reborn.combat.JegGoals.tune(mob);
        }
    }
}
