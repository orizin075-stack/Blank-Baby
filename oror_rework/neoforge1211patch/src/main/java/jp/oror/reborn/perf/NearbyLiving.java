package jp.oror.reborn.perf;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * (r99, shared from r100) One search for the living entities round a mob, kept four ticks for all its goals: the
 * "nearest attackable target" goals (r99) and the "avoid entity" goals (r100: a skeleton's fear of wolves, a creeper's of
 * cats, the raiders' and Mowzie's creatures' of their foes, each looking round the mob every other tick on its own). The
 * first search of a mob looks four blocks further round and keeps every living entity it found; the mob's other
 * searches in those four ticks take their kind of entity from that list, inside their own search box, as their own
 * search would have found them. Only on the server's thread, and only while the box asked for lies inside the box kept.
 */
public final class NearbyLiving {
    private static final int TTL = 4;
    private static final double WIDER = 4.0;
    private static final Int2ObjectOpenHashMap<Object[]> SEEN = new Int2ObjectOpenHashMap<>();
    private static long sweep;

    private NearbyLiving() {
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static List search(Mob mob, Level level, Class type, AABB box, Predicate test, Operation<List> original) {
        if (level.isClientSide || !LivingEntity.class.isAssignableFrom(type) || level.getServer() == null
            || level.getServer().getRunningThread() != Thread.currentThread()) {
            return original.call(level, type, box, test);
        }
        long now = level.getGameTime();
        if (now - sweep > 200 || SEEN.size() > 4096) {
            sweep = now;
            SEEN.int2ObjectEntrySet().removeIf(e -> now - (Long) e.getValue()[0] >= TTL);
        }
        int id = mob.getId();
        Object[] seen = SEEN.get(id);
        if (seen == null || now - (Long) seen[0] >= TTL || seen[3] != level || !contains((AABB) seen[1], box)) {
            AABB wide = box.inflate(WIDER);
            List<LivingEntity> all = original.call(level, LivingEntity.class, wide, (Predicate<LivingEntity>) e -> true);
            seen = new Object[] {now, wide, all, level};
            SEEN.put(id, seen);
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

    private static boolean contains(AABB outer, AABB inner) {
        return inner.minX >= outer.minX && inner.minY >= outer.minY && inner.minZ >= outer.minZ
            && inner.maxX <= outer.maxX && inner.maxY <= outer.maxY && inner.maxZ <= outer.maxZ;
    }
}
