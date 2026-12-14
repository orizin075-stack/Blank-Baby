package jp.oror.reborn.mixin;

import java.util.List;
import jp.oror.reborn.perf.MovingBlocks;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r100) Alex's Caves' search for moving blocks round a moving entity answered "none" at once while there is no moving
 * block in any loaded level (MovingBlocks): that search is made on every move of every entity, on the server and the
 * client, and is otherwise exactly what it found.
 */
@Pseudo
@Mixin(targets = "com.github.alexmodguy.alexscaves.server.entity.util.MagnetUtil", remap = false)
public abstract class AcMovingBlocksMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Inject(method = "getMovingBlockCollisions(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/AABB;)Ljava/util/List;",
        at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$noneMoving(Entity entity, AABB box, CallbackInfoReturnable<List<VoxelShape>> cir) {
        if (MovingBlocks.none()) {
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("AC-MOVING-BLOCKS the search for moving blocks skipped while there are none");
            }
            cir.setReturnValue(List.of());
        }
    }
}
