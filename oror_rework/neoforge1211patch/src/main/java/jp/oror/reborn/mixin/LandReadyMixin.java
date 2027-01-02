package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import jp.oror.reborn.perf.LandReady;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ") "Is that land loaded?" the game answers with yes as soon as the land has been ordered, though it is still being made. Whoever asks first and looks afterwards, as every mod does (and the fluids,
 * the paths, our own village folk), then stood still with the whole server until it was there: one and a half to three seconds at a time where new land was made. Here it is loaded when it is there.
 */
@Mixin(ServerChunkCache.class)
public abstract class LandReadyMixin {
    @Shadow
    @Final
    Thread mainThread;

    @Shadow
    public abstract LevelChunk getChunkNow(int x, int z);

    @ModifyReturnValue(method = "hasChunk", at = @At("RETURN"))
    private boolean oror$there(boolean ordered, int x, int z) {
        if (!ordered || Thread.currentThread() != this.mainThread || this.getChunkNow(x, z) != null) {
            return ordered;
        }
        LandReady.notYet++;
        return false;
    }
}
