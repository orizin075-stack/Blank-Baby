package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r116, the server stood still for five seconds in the middle of a battle; the watcher beside its thread found it here) Superb Warfare has a shell load the land it flies toward, and the whole server waits until that land is
 * read, and made if nobody was ever there. The land is asked for as before (the caller gives it its ticket when this says yes), but nobody waits for it: it comes in from the side, and the shell flies on as soon as it is there.
 */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.world.saveddata.ProjectileChunkSavedData", remap = false)
public abstract class ShellLandMixin {
    @Inject(method = "loadChunkNoGenerate", at = @At("HEAD"), cancellable = true, require = 0)
    private void oror$doNotWait(ServerLevel level, ChunkPos at, CallbackInfoReturnable<Boolean> back) {
        jp.oror.reborn.vehicle.StrayShells.ahead(level, at);
        back.setReturnValue(true);
    }
}
