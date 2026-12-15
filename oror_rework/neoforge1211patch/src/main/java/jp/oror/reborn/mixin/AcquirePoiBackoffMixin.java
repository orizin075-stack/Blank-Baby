package jp.oror.reborn.mixin;

import com.mojang.datafixers.util.Pair;
import it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.behavior.AcquirePoi;
import net.minecraft.world.entity.ai.village.poi.PoiType;
import net.minecraft.world.level.pathfinder.Path;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r101, the user: "バグで重い部分とか極端な部分") A villager that found no way to the beds, workstations or bells round it
 * waits eight seconds before it looks for a way again, for that kind of place. Without it a villager that cannot reach
 * any free bed or workstation (behind the walls of a ruin, up in a tree house, across water) looks for a way to five
 * of them every second or two, each look wandering through every node its forty-eight blocks of range allow: nine such
 * villagers about the stand spent near a twentieth of the server's tick so, a hundredth each. A way found is taken as
 * before; the vanilla marks on the places it could not reach still count.
 */
@Mixin(AcquirePoi.class)
public abstract class AcquirePoiBackoffMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static final long OROR$WAIT = 160L;
    @Unique
    private static final Long2LongOpenHashMap OROR$UNTIL = new Long2LongOpenHashMap();
    @Unique
    private static long oror$sweep;
    @Unique
    private static boolean oror$told;

    @Unique
    private static long oror$key(Mob mob, Set<Pair<Holder<PoiType>, BlockPos>> pois) {
        int kind = 0;
        for (Pair<Holder<PoiType>, BlockPos> p : pois) {
            kind = System.identityHashCode(p.getFirst().value());
            break;
        }
        return ((long) mob.getId() << 32) | (kind & 0xFFFFFFFFL);
    }

    @Unique
    private static boolean oror$server(Mob mob) {
        return !mob.level().isClientSide && mob.level().getServer() != null
            && mob.level().getServer().getRunningThread() == Thread.currentThread();
    }

    @Inject(method = "findPathToPois", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$wait(Mob mob, Set<Pair<Holder<PoiType>, BlockPos>> pois, CallbackInfoReturnable<Path> cir) {
        if (pois == null || pois.isEmpty() || !oror$server(mob)) {
            return;
        }
        long now = mob.level().getGameTime();
        if (now - oror$sweep > 400 || OROR$UNTIL.size() > 8192) {
            oror$sweep = now;
            OROR$UNTIL.long2LongEntrySet().removeIf(e -> e.getLongValue() <= now);
        }
        long until = OROR$UNTIL.get(oror$key(mob, pois));
        if (until > now) {
            cir.setReturnValue(null);
        }
    }

    @Inject(method = "findPathToPois", at = @At("RETURN"), remap = false, require = 0)
    private static void oror$failed(Mob mob, Set<Pair<Holder<PoiType>, BlockPos>> pois, CallbackInfoReturnable<Path> cir) {
        if (pois == null || pois.isEmpty() || !oror$server(mob)) {
            return;
        }
        Path path = cir.getReturnValue();
        long key = oror$key(mob, pois);
        long now = mob.level().getGameTime();
        if (path != null && path.canReach()) {
            OROR$UNTIL.remove(key);
        } else if (OROR$UNTIL.get(key) <= now) {
            OROR$UNTIL.put(key, now + OROR$WAIT);
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("POI-BACKOFF a villager that found no way to a bed or workstation waits eight seconds to look again");
            }
        }
    }
}
