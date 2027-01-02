package jp.oror.reborn.mixin;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import yesman.epicfight.api.animation.AnimationManager;
import yesman.epicfight.api.animation.types.StaticAnimation;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") At every start, and at every reload, Epic Fight read the whole file of every animation of every mod, wrote it out again as text and reckoned a check number of it, which nobody ever asks for:
 * a fifth of all that the drawing thread did from the start to the title. The animation itself is read when it is first played, as before. In the number's place stands the file's name, or nothing where there is no file.
 */
@Mixin(value = StaticAnimation.class, remap = false)
public abstract class EfAnimationHashMixin {
    @Inject(method = "getFileHash(Lnet/minecraft/resources/ResourceLocation;)Ljava/lang/String;", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$noNumber(ResourceLocation file, CallbackInfoReturnable<String> cir) {
        ResourceManager m = AnimationManager.getAnimationResourceManager();
        cir.setReturnValue(m != null && m.getResource(file).isPresent() ? file.toString() : "");
    }
}
