package jp.oror.reborn.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import org.spongepowered.asm.mixin.Mixin;

/**
 * (r120) Nothing of its own. FancyMenu keeps, for the parts it draws on screens, a second account of every turn, shift and scaling of every model: three lists and two new things at each joint of each creature and each cube of each gun, while the world is
 * drawn, where nobody reads them. CompatibilityMixinPlugin lets those of its handlers return at once while {@link jp.oror.reborn.perf.InLevel#now}.
 */
@Mixin(value = PoseStack.class, priority = 2000)
public abstract class PoseQuietMixin {
}
