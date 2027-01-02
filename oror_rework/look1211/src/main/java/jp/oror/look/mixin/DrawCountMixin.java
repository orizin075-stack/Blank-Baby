package jp.oror.look.mixin;

import com.mojang.blaze3d.platform.GlStateManager;
import jp.oror.look.DrawCount;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = GlStateManager.class, remap = false)
public abstract class DrawCountMixin {
    @Inject(method = "_drawElements", at = @At("HEAD"), require = 0)
    private static void look$drawn(int mode, int count, int type, long at, CallbackInfo ci) {
        DrawCount.drawn(count);
    }

    @Inject(method = "_drawArrays", at = @At("HEAD"), require = 0)
    private static void look$arrays(int mode, int first, int count, CallbackInfo ci) {
        DrawCount.drawn(count);
    }

    @Inject(method = "_glBindFramebuffer", at = @At("HEAD"), require = 0)
    private static void look$bound(int target, int buffer, CallbackInfo ci) {
        DrawCount.bound();
    }
}
