package jp.oror.reborn.mixin;

import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import jp.oror.reborn.metro.MetroRenew;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r121) A piece of one of the great cities that was laid by an older plan is as if it had never been written: it is laid anew (MetroRenew). */
@Mixin(ChunkMap.class)
public abstract class OldCityMixin {
    @Shadow
    @Final
    ServerLevel level;

    @Inject(method = "readChunk", at = @At("RETURN"), cancellable = true)
    private void oror$ofAnOlderPlan(ChunkPos pos, CallbackInfoReturnable<CompletableFuture<Optional<CompoundTag>>> cir) {
        if (jp.oror.reborn.metro.Metro.at(this.level) != null) {
            cir.setReturnValue(cir.getReturnValue().thenApply(t -> t.filter(q -> !MetroRenew.old(this.level, q))));
        }
    }
}
