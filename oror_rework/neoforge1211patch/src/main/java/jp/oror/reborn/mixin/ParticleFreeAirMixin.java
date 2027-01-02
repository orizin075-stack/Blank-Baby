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
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/** (r119) A puff of smoke in free air need not ask the blocks (FreeAir). */
@Mixin(Particle.class)
public abstract class ParticleFreeAirMixin {
    /** The cell this puff was last seen in, and what lay about it. */
    @Unique
    private long oror$cell = Long.MIN_VALUE, oror$about = -1L;

    @WrapOperation(method = "move", require = 0, at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/entity/Entity;collideBoundingBox(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/AABB;Lnet/minecraft/world/level/Level;Ljava/util/List;)Lnet/minecraft/world/phys/Vec3;"))
    private Vec3 oror$freeAir(Entity e, Vec3 by, AABB box, Level l, List<VoxelShape> more, Operation<Vec3> original) {
        if (e != null || !more.isEmpty() || !FreeAir.mine(l, box, by)) {
            return original.call(e, by, box, l, more);
        }
        long k = FreeAir.cell(box);
        if (k != this.oror$cell || !FreeAir.fresh(this.oror$about, l.getGameTime())) {
            this.oror$cell = k;
            this.oror$about = FreeAir.about(l, k);
        }
        return FreeAir.clear(this.oror$about, k, box, by) ? by : original.call(e, by, box, l, more);
    }
}
