package jp.oror.reborn.mixin;

import java.lang.reflect.Field;

import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r95) Alex's Caves' hook on every chunk lookup of the server (ServerChunkCache.getChunk) tells the biome source its
 * level's seed and dimension again (setLastSampledSeed / setLastSampledDimension, added to MultiNoiseBiomeSource by its
 * own mixin), and each of those calls a synchronized static of ACWorldSeedHolder, shared with the chunk workers: in the
 * r95 tour's profile 3% of the server thread, inside that lock (AcDimensionMixin only skips the work once it is held).
 * Here the call is let through only when it would change something: this source was last told another value, or (the
 * dimension) the thread's own value is not that one yet. Applied after Alex's Caves' mixin, onto its methods; when
 * they are not there, nothing is done.
 */
@Mixin(value = MultiNoiseBiomeSource.class, priority = 1500)
public abstract class AcSampledSeedMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");

    @Unique
    private static volatile ThreadLocal<?> oror$threadDim;

    @Unique
    private static volatile boolean oror$broken, oror$told;

    @Unique
    private volatile long oror$seed;

    @Unique
    private volatile boolean oror$seedSet;

    @Unique
    private volatile Object oror$dim;

    /** AcSeedGen.gen when the values above were told: a reset of Alex's Caves' holder since makes them stale. */
    @Unique
    private volatile int oror$gen = -1;

    @Inject(method = "setLastSampledSeed(J)V", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$sameSeed(long seed, CallbackInfo ci) {
        if (oror$seedSet && oror$seed == seed && !oror$broken && oror$gen == jp.oror.reborn.perf.AcSeedGen.gen) {
            oror$skipped("seed");
            ci.cancel();
        }
    }

    @Inject(method = "setLastSampledSeed(J)V", at = @At("RETURN"), remap = false, require = 0)
    private void oror$seedTold(long seed, CallbackInfo ci) {
        oror$seed = seed;
        oror$seedSet = true;
        oror$gen = jp.oror.reborn.perf.AcSeedGen.gen;
    }

    @Inject(method = "setLastSampledDimension(Lnet/minecraft/resources/ResourceKey;)V", at = @At("HEAD"), cancellable = true, remap = false,
        require = 0)
    private void oror$sameDim(ResourceKey<Level> key, CallbackInfo ci) {
        if (key != null && oror$dim == key && !oror$broken && oror$gen == jp.oror.reborn.perf.AcSeedGen.gen) {
            ThreadLocal<?> tl = oror$threadDim();
            if (tl != null && tl.get() == key) {
                oror$skipped("dimension");
                ci.cancel();
            }
        }
    }

    @Inject(method = "setLastSampledDimension(Lnet/minecraft/resources/ResourceKey;)V", at = @At("RETURN"), remap = false, require = 0)
    private void oror$dimTold(ResourceKey<Level> key, CallbackInfo ci) {
        oror$dim = key;
        if (!oror$seedSet) {
            oror$gen = jp.oror.reborn.perf.AcSeedGen.gen;
        }
    }

    @Unique
    private static ThreadLocal<?> oror$threadDim() {
        ThreadLocal<?> tl = oror$threadDim;
        if (tl != null || oror$broken) {
            return tl;
        }
        try {
            Field f = Class.forName("com.github.alexmodguy.alexscaves.server.level.biome.ACWorldSeedHolder").getDeclaredField("threadDimension");
            f.setAccessible(true);
            tl = (ThreadLocal<?>) f.get(null);
            oror$threadDim = tl;
            return tl;
        } catch (ReflectiveOperationException | RuntimeException e) {
            oror$broken = true;
            OROR$LOG.warn("AC-SEED-SKIP off: {}", e.toString());
            return null;
        }
    }

    @Unique
    private static void oror$skipped(String what) {
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("AC-SEED-SKIP first repeated {} left out (Alex's Caves' biome source, its lock not taken)", what);
        }
    }
}
