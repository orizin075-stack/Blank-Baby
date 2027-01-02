package jp.oror.look.mixin;

import jp.oror.look.DrawCount;
import net.minecraft.client.renderer.PostPass;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(PostPass.class)
public abstract class ScreenCountMixin {
    @Inject(method = "process", at = @At("HEAD"), require = 0)
    private void look$screen(float time, CallbackInfo ci) {
        DrawCount.screen();
    }
}
