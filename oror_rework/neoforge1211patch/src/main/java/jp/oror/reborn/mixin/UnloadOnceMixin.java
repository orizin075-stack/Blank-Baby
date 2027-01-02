package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.Queue;
import java.util.function.BooleanSupplier;
import net.minecraft.server.level.ChunkMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r119, found before the release: of four worlds left in the middle of new land two never closed; "Saving world" stood there for good) Land that is still being made cannot be put away yet, and the game lays it at the end of the same row it is just
 * working through: with all the time in the world, as when a world closes, it goes round with that one piece for ever, and the piece, whose last step is this very thread's work, is never finished. Now each that lies in the row has its turn once,
 * and what comes back waits for the next round, between which the land is finished.
 */
@Mixin(ChunkMap.class)
public abstract class UnloadOnceMixin {
    /** How many of this round are left; -1 before the first. */
    @Unique
    private int oror$left = -1;

    @WrapOperation(method = "processUnloads", at = @At(value = "INVOKE", target = "Ljava/util/Queue;poll()Ljava/lang/Object;", remap = false))
    private Object oror$eachOnce(Queue<?> row, Operation<Object> next) {
        if (this.oror$left < 0) {
            this.oror$left = row.size();
        }
        return this.oror$left-- > 0 ? next.call(row) : null;
    }

    @Inject(method = "processUnloads", at = @At("HEAD"))
    private void oror$round(BooleanSupplier time, CallbackInfo ci) {
        this.oror$left = -1;
    }
}
