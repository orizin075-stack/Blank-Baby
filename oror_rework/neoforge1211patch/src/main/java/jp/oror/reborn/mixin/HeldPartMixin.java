package jp.oror.reborn.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import jp.oror.reborn.client.Hold;
import jp.oror.reborn.client.MindHeldItems;
import jp.oror.reborn.client.RigModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r117) A sword in its scabbard, or half out of it (client/Hold). */
@SuppressWarnings({"rawtypes", "unchecked"})
@Mixin(MindHeldItems.class)
public abstract class HeldPartMixin extends RenderLayer {
    private HeldPartMixin(RenderLayerParent p) {
        super(p);
    }

    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/world/entity/LivingEntity;FFFFFF)V", at = @At("HEAD"), cancellable = true, remap = false)
    private void oror$part(PoseStack ps, MultiBufferSource buf, int light, LivingEntity e, float a, float b, float c, float d, float f, float g, CallbackInfo ci) {
        if (this.getParentModel() instanceof RigModel<?> m && Hold.bare(m) < 1 && Hold.instead(m, e, ps, buf, light)) {
            ci.cancel();
        }
    }
}
