package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import jp.oror.reborn.perf.FarSync;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;

/** (r120; measured in the capital: a fifth of what the drawing thread reckons for each picture) The client read each word about a far machine as if it were a new one, down to copying all its data by way of text. The same letter twice is read once (FarSync). */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.client.ClientSyncedEntityHandler", remap = false)
public abstract class FarReadMixin {
    @WrapOperation(method = "syncWorldRender", remap = false, require = 0, at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;load(Lnet/minecraft/nbt/CompoundTag;)V", remap = false))
    private static void oror$once(Entity e, CompoundTag letter, Operation<Void> read) {
        if (!(e instanceof FarSync.News n) || !n.oror$read(letter)) {
            read.call(e, letter);
        }
    }
}
