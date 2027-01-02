package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.util.RenderUtil;

/** (r120) GeckoLib turned every cube of every model about its own middle in three steps, there and back, also the many that are not turned at all: guns, vehicles, a good part of the monsters. Those are left where they are; they stand as they stood. */
@Mixin(value = RenderUtil.class, remap = false)
public abstract class GeoCubeQuickMixin {
    @Unique
    private static boolean oror$straight(GeoCube cube) {
        Vec3 r = cube.rotation();
        return r.x == 0 && r.y == 0 && r.z == 0;
    }

    @WrapMethod(method = "translateToPivotPoint(Lcom/mojang/blaze3d/vertex/PoseStack;Lsoftware/bernie/geckolib/cache/object/GeoCube;)V", remap = false, require = 0)
    private static void oror$there(PoseStack at, GeoCube cube, Operation<Void> move) {
        if (!oror$straight(cube)) {
            move.call(at, cube);
        }
    }

    @WrapMethod(method = "rotateMatrixAroundCube(Lcom/mojang/blaze3d/vertex/PoseStack;Lsoftware/bernie/geckolib/cache/object/GeoCube;)V", remap = false, require = 0)
    private static void oror$turn(PoseStack at, GeoCube cube, Operation<Void> move) {
        if (!oror$straight(cube)) {
            move.call(at, cube);
        }
    }

    @WrapMethod(method = "translateAwayFromPivotPoint(Lcom/mojang/blaze3d/vertex/PoseStack;Lsoftware/bernie/geckolib/cache/object/GeoCube;)V", remap = false, require = 0)
    private static void oror$back(PoseStack at, GeoCube cube, Operation<Void> move) {
        if (!oror$straight(cube)) {
            move.call(at, cube);
        }
    }
}
