package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.List;
import java.util.function.Predicate;
import jp.oror.reborn.perf.NearbyLiving;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r100) A mob's "avoid entity" goals take the living entities round it from the search its goals share for four ticks
 * ({@link NearbyLiving}): a skeleton's fear of wolves, a creeper's of cats, the raiders' and Mowzie's creatures' fears
 * each looked round the mob every other tick on their own, near a fiftieth of the server's tick standing at night.
 */
@Mixin(AvoidEntityGoal.class)
public abstract class AvoidSearchShareMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Shadow
    @Final
    protected PathfinderMob mob;

    @SuppressWarnings({"unchecked", "rawtypes"})
    @WrapOperation(method = "canUse()Z", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/Level;getEntitiesOfClass(Ljava/lang/Class;Lnet/minecraft/world/phys/AABB;Ljava/util/function/Predicate;)Ljava/util/List;"),
        remap = false, require = 0)
    private List oror$shared(Level level, Class type, AABB box, Predicate test, Operation<List> original) {
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("AVOID-SHARE a mob's avoid goals take their search from the one its goals share");
        }
        return NearbyLiving.search(this.mob, level, type, box, test, original);
    }
}
