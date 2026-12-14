package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.world.entity.LivingEntity;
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
    private static final int OROR$TTL = 4;
    @Unique
    private static final double OROR$WIDER = 4.0;
    @Unique
    private static final Int2ObjectOpenHashMap<Object[]> OROR$SEEN = new Int2ObjectOpenHashMap<>();
    @Unique
    private static long oror$sweep;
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
        if (level.isClientSide || !LivingEntity.class.isAssignableFrom(type) || level.getServer() == null
            || level.getServer().getRunningThread() != Thread.currentThread()) {
            return original.call(level, type, box, test);
        }
        long now = level.getGameTime();
        if (now - oror$sweep > 200 || OROR$SEEN.size() > 4096) {
            oror$sweep = now;
            OROR$SEEN.int2ObjectEntrySet().removeIf(e -> now - (Long) e.getValue()[0] >= OROR$TTL);
        }
        int id = this.mob.getId();
        Object[] seen = OROR$SEEN.get(id);
        if (seen == null || now - (Long) seen[0] >= OROR$TTL || seen[3] != level || !oror$contains((AABB) seen[1], box)) {
            AABB wide = box.inflate(OROR$WIDER);
            List<LivingEntity> all = original.call(level, LivingEntity.class, wide, (Predicate<LivingEntity>) e -> true);
            seen = new Object[] {now, wide, all, level};
            OROR$SEEN.put(id, seen);
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("TARGET-SHARE a mob's target goals share one search for entities for four ticks");
            }
        }
        List<LivingEntity> all = (List<LivingEntity>) seen[2];
        List out = new ArrayList<>();
        for (LivingEntity e : all) {
            if (type.isInstance(e) && !e.isRemoved() && e.getBoundingBox().intersects(box) && test.test(e)) {
                out.add(e);
            }
        }
        return out;
    }

    @Unique
    private static boolean oror$contains(AABB outer, AABB inner) {
        return inner.minX >= outer.minX && inner.minY >= outer.minY && inner.minZ >= outer.minZ
            && inner.maxX <= outer.maxX && inner.maxY <= outer.maxY && inner.maxZ <= outer.maxZ;
    }
}
