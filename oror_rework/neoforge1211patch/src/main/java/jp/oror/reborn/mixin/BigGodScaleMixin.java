package jp.oror.reborn.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.client.CharacterRenderer;
import jp.oror.reborn.client.GodScale;
import net.minecraft.core.registries.BuiltInRegistries;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r94) The great beasts drawn at their texts' sizes (GodScale): the whole figure scaled in the renderer's scale step, as
 * vanilla scales its young, so the body, what it holds and its glow grow together about its feet.
 */
@Mixin(CharacterRenderer.class)
public abstract class BigGodScaleMixin {
    @Inject(method = "scale(Ljp/oror/reborn/SupremeEntity;Lcom/mojang/blaze3d/vertex/PoseStack;F)V", at = @At("TAIL"), remap = false)
    private void oror$bigGod(SupremeEntity e, PoseStack pose, float partial, CallbackInfo ci) {
        float f = GodScale.of(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath());
        if (f != 1F) {
            pose.scale(f, f, f);
        }
    }
}
