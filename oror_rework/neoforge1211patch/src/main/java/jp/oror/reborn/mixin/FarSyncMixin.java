package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import java.util.Collection;
import java.util.concurrent.ConcurrentHashMap;
import jp.oror.reborn.perf.FarSync;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;

/** (r120) Of a machine about which there is nothing new, less is written and less is told (FarSync). */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.tools.ServerSyncedEntityHandler", remap = false)
public abstract class FarSyncMixin {
    @WrapMethod(method = "register(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/Vec3;)V", remap = false, require = 0)
    private static void oror$write(Entity e, Vec3 target, Operation<Void> write) {
        if (target == null && e instanceof FarSync.News n && !e.level().isClientSide && n.oror$nothingNew()) {
            FarSync.spared++;
            return;
        }
        write.call(e, target);
    }

    @WrapOperation(method = "broadcastWorldRender", remap = false, require = 0, at = @At(value = "INVOKE", target = "Ljava/util/concurrent/ConcurrentHashMap;values()Ljava/util/Collection;", remap = false))
    private Collection<?> oror$tell(ConcurrentHashMap<?, ?> all, Operation<Collection<?>> values, @Local(argsOnly = true) MinecraftServer server, @Local ServerLevel level) {
        return FarSync.toTell(values.call(all), level, server.getTickCount());
    }
}
