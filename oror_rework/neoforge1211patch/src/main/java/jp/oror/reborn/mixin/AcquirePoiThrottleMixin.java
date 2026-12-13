package jp.oror.reborn.mixin;

import com.mojang.datafixers.util.Pair;
import it.unimi.dsi.fastutil.ints.Int2LongOpenHashMap;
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
 * (r97, the user: "まだかなり重い", "モブが多い所で重い") a villager without a bed, a workplace or a meeting point looks for
 * one every one to two seconds for each of the three (vanilla AcquirePoi), and each look runs a path search to the five
 * nearest within 48 blocks. Where none can be reached (a village bigger than its beds, a bed behind a wall) every such
 * villager searches in vain, over and over: 10% of the server thread in r97's standing profile, near a village.
 * Here a villager whose search found no way does not search again for five seconds (any kind of place); the places it
 * tried are marked tried, as vanilla marks them after a failed search. A villager that finds its place keeps it as
 * before; one with a reachable bed may take it up to five seconds later. Only on the server's thread.
 */
@Mixin(AcquirePoi.class)
public abstract class AcquirePoiThrottleMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");

    @Unique
    private static final Int2LongOpenHashMap OROR$NO_WAY_UNTIL = new Int2LongOpenHashMap();

    @Unique
    private static volatile boolean oror$told;

    @Unique
    private static boolean oror$serverThread(Mob mob) {
        return !mob.level().isClientSide() && mob.getServer() != null && mob.getServer().isSameThread();
    }

    @Inject(method = "findPathToPois", at = @At("HEAD"), cancellable = true, require = 0)
    private static void oror$notAgainYet(Mob mob, Set<Pair<Holder<PoiType>, BlockPos>> pois, CallbackInfoReturnable<Path> cir) {
        if (mob == null || !oror$serverThread(mob)) {
            return;
        }
        long until = OROR$NO_WAY_UNTIL.get(mob.getId());
        if (until != 0L && mob.level().getGameTime() < until) {
            cir.setReturnValue(null);
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("POI-THROTTLE a villager whose search for a bed or workplace found no way waits five seconds before the next");
            }
        }
    }

    @Inject(method = "findPathToPois", at = @At("RETURN"), require = 0)
    private static void oror$remember(Mob mob, Set<Pair<Holder<PoiType>, BlockPos>> pois, CallbackInfoReturnable<Path> cir) {
        if (mob == null || pois == null || pois.isEmpty() || !oror$serverThread(mob)) {
            return;
        }
        Path path = cir.getReturnValue();
        if (path != null && path.canReach()) {
            OROR$NO_WAY_UNTIL.remove(mob.getId());
            return;
        }
        if (OROR$NO_WAY_UNTIL.size() > 8192) {
            OROR$NO_WAY_UNTIL.clear();
        }
        // five seconds and a little, spread so that a village's villagers do not all search on the same tick
        OROR$NO_WAY_UNTIL.put(mob.getId(), mob.level().getGameTime() + 100L + (mob.getId() & 31));
    }
}
