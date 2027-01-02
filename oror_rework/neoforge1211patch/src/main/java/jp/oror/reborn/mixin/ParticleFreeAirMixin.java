package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.List;
import jp.oror.reborn.client.FreeAir;
import net.minecraft.client.particle.Particle;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/** (r119) A puff of smoke in free air need not ask the blocks (FreeAir). */
@Mixin(Particle.class)
public abstract class ParticleFreeAirMixin {
    @WrapOperation(method = "move", require = 0, at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/entity/Entity;collideBoundingBox(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/AABB;Lnet/minecraft/world/level/Level;Ljava/util/List;)Lnet/minecraft/world/phys/Vec3;"))
    private Vec3 oror$freeAir(Entity e, Vec3 by, AABB box, Level l, List<VoxelShape> more, Operation<Vec3> original) {
        return e == null && more.isEmpty() && FreeAir.clear(l, box, by) ? by : original.call(e, by, box, l, more);
    }
}
