package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.List;
import java.util.function.Predicate;
import jp.oror.reborn.perf.NearbyLiving;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.goal.target.TargetGoal;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r99) A mob's searches for a target shared for four ticks. A pillager or skeleton of the pack carries up to six
 * "nearest attackable target" goals (one per kind of foe the mods give it), each looking round its follow range on its
 * own every half second or so: a sixth of every search for entities on the server standing at night. Here the first
 * search of a mob looks four blocks further round and keeps every living entity it found for four ticks; the mob's
 * other goals in that time take their kind of foe from that list, inside their own search box, as their own search
 * would have found them (an entity that came from beyond four blocks in those four ticks is seen at the next search).
 * Only on the server's thread, and only while the mob's box stays inside the box searched.
 */
@Mixin(NearestAttackableTargetGoal.class)
public abstract class TargetSearchShareMixin extends TargetGoal {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    private TargetSearchShareMixin(Mob mob, boolean mustSee) {
        super(mob, mustSee);
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    @WrapOperation(method = "findTarget()V", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/Level;getEntitiesOfClass(Ljava/lang/Class;Lnet/minecraft/world/phys/AABB;Ljava/util/function/Predicate;)Ljava/util/List;"),
        remap = false, require = 0)
    private List oror$shared(Level level, Class type, AABB box, Predicate test, Operation<List> original) {
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("TARGET-SHARE a mob's target goals share one search for entities for four ticks");
        }
        return NearbyLiving.search(this.mob, level, type, box, test, original);
    }
}
