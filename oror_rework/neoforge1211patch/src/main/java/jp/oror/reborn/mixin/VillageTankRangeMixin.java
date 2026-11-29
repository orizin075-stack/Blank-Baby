package jp.oror.reborn.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * (r80) A village tank in a fight backs off from an enemy nearer than 16 blocks, not 8: the tank held where it stood from 8
 * to 18 blocks (now 16 to 18), and an enemy 8 blocks from its middle stands at the mouth of a long gun (the M1A2's), where its shells pass
 * it by and the tank's hull is in the way of the village's own guns (CI: a ravager 8.2 blocks off, not one hit in 80
 * seconds; 19 blocks and more, three hits each time).
 */
@Mixin(targets = "jp.oror.reborn.VillageVehicles", remap = false)
public abstract class VillageTankRangeMixin {
    @ModifyConstant(method = "drive(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/Vec3;DZ)V", constant = @Constant(doubleValue = 8.0), remap = false)
    private static double oror$tooClose(double close) {
        return 16.0;
    }
}
