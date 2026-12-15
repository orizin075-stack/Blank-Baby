package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.CollisionGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r101) A dropped item lying still on the ground looks whether it is stuck inside a block or a boat one tick in four
 * instead of every tick. The look searched the blocks and the entities round every item each tick, a quarter of an
 * item's cost; an item that moves, floats, falls or was stuck last tick still looks every tick, so an item a piston or a
 * falling block buries is pushed out at most three ticks later.
 */
@Mixin(ItemEntity.class)
public abstract class RestingItemCheckMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Unique
    private boolean oror$resting() {
        ItemEntity self = (ItemEntity) (Object) this;
        if (self.noPhysics || !self.onGround() || self.getDeltaMovement().lengthSqr() > 1.0E-5) return false;
        if (((self.tickCount + self.getId()) & 3) == 0) return false;
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("RESTING-ITEMS an item lying still looks whether it is stuck in a block one tick in four");
        }
        return true;
    }

    @WrapOperation(method = "tick()V", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/Level;noCollision(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/AABB;)Z"),
        remap = false, require = 0)
    private boolean oror$restLevel(Level level, Entity entity, AABB box, Operation<Boolean> original) {
        return oror$resting() || original.call(level, entity, box);
    }

    @WrapOperation(method = "tick()V", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/CollisionGetter;noCollision(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/AABB;)Z"),
        remap = false, require = 0)
    private boolean oror$restGetter(CollisionGetter level, Entity entity, AABB box, Operation<Boolean> original) {
        return oror$resting() || original.call(level, entity, box);
    }
}
