package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r97, the user: "まだかなり重い", "モブの動きが遅れる") Alex's Caves' hook on every chunk lookup of the server asks the
 * level its seed (ServerLevel.getSeed), and its hook on that (WorldOptions.seed) writes the seed into ACWorldSeedHolder
 * through a synchronized static every time, shared with the chunk workers: in the r97 standing profile 3% of the server
 * thread sat in that lock alone. The level's seed never changes: it is asked of the world's options once in a while
 * (Alex's Caves' holder told again then) and kept here in between.
 */
@Mixin(ServerLevel.class)
public abstract class ServerSeedCacheMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");

    @Unique
    private static volatile boolean oror$told;

    @Unique
    private volatile long oror$seed;

    @Unique
    private volatile boolean oror$known;

    @Unique
    private int oror$asked;

    @Inject(method = "getSeed", at = @At("HEAD"), cancellable = true)
    private void oror$cachedSeed(CallbackInfoReturnable<Long> cir) {
        if (oror$known && (++oror$asked & 4095) != 0) {
            cir.setReturnValue(oror$seed);
        }
    }

    @Inject(method = "getSeed", at = @At("RETURN"))
    private void oror$keepSeed(CallbackInfoReturnable<Long> cir) {
        oror$seed = cir.getReturnValueJ();
        oror$known = true;
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("SEED-CACHE the level's seed kept: Alex's Caves' seed lock no longer taken on every chunk lookup");
        }
    }
}
