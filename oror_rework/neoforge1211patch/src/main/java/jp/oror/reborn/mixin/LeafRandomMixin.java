package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.util.RandomSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** (r119; measured: four of a hundred of what the client reckons) The eight thousand lots drawn every tick for where a leaf falls or a torch glimmers are drawn by one who shares them with nobody: the same chances, without the lock. */
@Mixin(ClientLevel.class)
public abstract class LeafRandomMixin {
    @WrapOperation(method = "animateTick", at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;create()Lnet/minecraft/util/RandomSource;"), require = 0)
    private RandomSource oror$alone(Operation<RandomSource> shared) {
        return RandomSource.createNewThreadLocalInstance();
    }
}
