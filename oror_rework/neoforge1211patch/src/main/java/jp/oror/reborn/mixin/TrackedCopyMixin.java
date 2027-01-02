package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import it.unimi.dsi.fastutil.objects.ObjectCollection;
import jp.oror.reborn.safety.TrackedList;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r119, seen once in the pictures before the release: the world went down with "this.wrapped is null") At every tick the server goes through the list of all creatures somebody sees; a mod that is told of one of them and lets another appear or
 * vanish there and then changes that list under its hands, and the game breaks off. It goes through a copy now; who changes the list meanwhile is told in the log (TrackedList).
 */
@Mixin(ChunkMap.class)
public abstract class TrackedCopyMixin {
    @Unique
    private boolean oror$goingThrough;

    @WrapOperation(method = "tick()V", at = @At(value = "INVOKE", target = "Lit/unimi/dsi/fastutil/ints/Int2ObjectMap;values()Lit/unimi/dsi/fastutil/objects/ObjectCollection;", remap = false))
    private ObjectCollection<?> oror$copy(Int2ObjectMap<?> all, Operation<ObjectCollection<?>> values) {
        return new ObjectArrayList<>(values.call(all));
    }

    @Inject(method = "tick()V", at = @At("HEAD"))
    private void oror$begin(CallbackInfo ci) {
        this.oror$goingThrough = true;
    }

    @Inject(method = "tick()V", at = @At("RETURN"))
    private void oror$end(CallbackInfo ci) {
        this.oror$goingThrough = false;
    }

    @Inject(method = "addEntity", at = @At("HEAD"))
    private void oror$comes(Entity e, CallbackInfo ci) {
        TrackedList.changed(this.oror$goingThrough, e, true);
    }

    @Inject(method = "removeEntity", at = @At("HEAD"))
    private void oror$goes(Entity e, CallbackInfo ci) {
        TrackedList.changed(this.oror$goingThrough, e, false);
    }
}
