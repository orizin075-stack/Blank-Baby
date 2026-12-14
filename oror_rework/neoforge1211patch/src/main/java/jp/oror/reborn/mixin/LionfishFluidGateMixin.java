package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;

/**
 * (r100) Carries nothing: it is here so that the config's plugin is told when the mixins on Entity have been applied,
 * and then points Lionfish API's fluid handler at {@code FluidGate} (see CompatibilityMixinPlugin).
 */
@Mixin(value = Entity.class, priority = 2000)
public abstract class LionfishFluidGateMixin {
}
