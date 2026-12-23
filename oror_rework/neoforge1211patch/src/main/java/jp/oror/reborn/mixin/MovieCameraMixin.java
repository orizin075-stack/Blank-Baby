package jp.oror.reborn.mixin;

import jp.oror.reborn.movie.client.MovieClient;
import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r113) While a film plays the camera is where the film has it (MovieClient), and the player is seen like anyone. */
@Mixin(value = Camera.class, priority = 2000)
public abstract class MovieCameraMixin {
    @Shadow
    private boolean detached;

    @Shadow
    protected abstract void setPosition(double x, double y, double z);

    @Shadow
    protected abstract void setRotation(float yRot, float xRot);

    @Inject(method = "setup", at = @At("TAIL"))
    private void oror$film(BlockGetter level, Entity entity, boolean detachedView, boolean mirrored, float partial, CallbackInfo ci) {
        MovieClient.Pose p = MovieClient.pose(partial);
        if (p != null) {
            this.detached = true;
            this.setRotation(p.yaw(), p.pitch());
            this.setPosition(p.at().x, p.at().y, p.at().z);
        }
    }
}
