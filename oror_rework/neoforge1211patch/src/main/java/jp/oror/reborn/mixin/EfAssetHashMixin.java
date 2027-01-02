package jp.oror.reborn.mixin;

import com.google.gson.JsonObject;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import yesman.epicfight.api.asset.JsonAssetLoader;

/** (r119) The same check number, when an animation is played for the first time in the middle of a fight: half of that standstill was the file written out again as text (EfAnimationHashMixin). */
@Mixin(value = JsonAssetLoader.class, remap = false)
public abstract class EfAssetHashMixin {
    @WrapOperation(method = "<init>(Lnet/minecraft/server/packs/resources/ResourceManager;Lnet/minecraft/resources/ResourceLocation;)V", remap = false, require = 0,
        at = @At(value = "INVOKE", target = "Lcom/google/gson/JsonObject;toString()Ljava/lang/String;", remap = false))
    private String oror$notWrittenOut(JsonObject file, Operation<String> original) {
        return "";
    }
}
