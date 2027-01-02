package jp.oror.reborn.worldgen;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.reflect.Field;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.LongAdder;
import jp.oror.reborn.mixin.BiomeListAccess;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r120; measured: an eighth of all the reckoning that makes land) Before a ruined portal, a mineshaft, a village or a wreck may stand, Alex's Caves asks for every kind of land within fifty blocks of it, some seventeen thousand points, each with its whole
 * climate, only to see whether one of its own caves is among them. Where its caves may lie is told by the column alone (ACBiomeRarity, which its own answer at a point begins with): here the columns are gone through first, and only where a cave may be the
 * points are asked. Its caves among the answer are the same as before, and it looks at nothing else there; the first answers are held against the long way, and one that differs turns this off.
 */
public final class NearCaves {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static final TagKey<Biome> CAVES = TagKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath("alexscaves", "has_no_vanilla_structures_in"));
    private static final int TRIED = 24;
    private static final Map<BiomeSource, Boolean> ONLY_ITS_OWN = new WeakHashMap<>();
    private static final MethodHandle RARE, SEED;
    private static final AtomicInteger held = new AtomicInteger();
    private static volatile boolean broken;
    /** For the trials: asked, of them none near by the columns alone, and the points asked in all. */
    public static final LongAdder asked = new LongAdder(), none = new LongAdder(), points = new LongAdder();

    static {
        MethodHandle rare = null, seed = null;
        try {
            MethodHandles.Lookup l = MethodHandles.lookup();
            var m = Class.forName("com.github.alexmodguy.alexscaves.server.level.biome.ACBiomeRarity").getMethod("getRareBiomeInfoForQuad", long.class, int.class, int.class);
            rare = l.unreflect(m).asType(MethodType.methodType(Object.class, long.class, int.class, int.class));
            for (Field f : MultiNoiseBiomeSource.class.getDeclaredFields()) {
                if (f.getName().endsWith("lastSampledWorldSeed") && f.getType() == long.class) {
                    f.setAccessible(true);
                    seed = l.unreflectGetter(f).asType(MethodType.methodType(long.class, MultiNoiseBiomeSource.class));
                }
            }
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            LOG.warn("NEAR-CAVES off: {}", e.toString());
        }
        RARE = rare;
        SEED = seed;
        broken = rare == null || seed == null;
        LOG.info("NEAR-CAVES {}", broken ? "left as it was" : "Alex's Caves' question for its own caves near a building goes by the columns first");
    }

    private NearCaves() {
    }

    /** In place of BiomeSource.getBiomesWithin, in Alex's Caves' own handlers only (CompatibilityMixinPlugin puts the call here): of the kinds of land around, its caves. */
    public static Set<Holder<Biome>> within(BiomeSource source, int x, int y, int z, int far, Climate.Sampler sampler) {
        if (broken || !(source instanceof MultiNoiseBiomeSource m)) {
            return source.getBiomesWithin(x, y, z, far, sampler);
        }
        Set<Holder<Biome>> found;
        try {
            long seed = (long) SEED.invokeExact(m);
            if (seed == 0 || !itsOwn(m)) {                              // (it has not been told the world's seed yet, or some other mod puts its caves into the world too)
                return source.getBiomesWithin(x, y, z, far, sampler);
            }
            found = caves(m, seed, x, y, z, far, sampler);
        } catch (Throwable e) {
            broken = true;
            LOG.warn("NEAR-CAVES off: {}", e.toString());
            return source.getBiomesWithin(x, y, z, far, sampler);
        }
        asked.increment();
        if (held.get() < TRIED && held.getAndIncrement() < TRIED) {
            Set<Holder<Biome>> all = source.getBiomesWithin(x, y, z, far, sampler);
            Set<Holder<Biome>> caves = new HashSet<>(all);
            caves.removeIf(h -> !h.is(CAVES));
            if (!caves.equals(found)) {
                broken = true;
                LOG.warn("NEAR-CAVES off: at {} {} {} the short way says {} and the long way {}", x, y, z, found, caves);
            }
            return all;
        }
        return found;
    }

    private static Set<Holder<Biome>> caves(MultiNoiseBiomeSource source, long seed, int x, int y, int z, int far, Climate.Sampler sampler) throws Throwable {
        int x0 = QuartPos.fromBlock(x - far), x1 = QuartPos.fromBlock(x + far), y0 = QuartPos.fromBlock(y - far), y1 = QuartPos.fromBlock(y + far), z0 = QuartPos.fromBlock(z - far), z1 = QuartPos.fromBlock(z + far);
        Set<Holder<Biome>> found = new HashSet<>();
        boolean may = false;
        for (int a = x0; a <= x1; a++) {
            for (int b = z0; b <= z1; b++) {
                if ((Object) RARE.invokeExact(seed, a, b) == null) {
                    continue;
                }
                may = true;
                for (int c = y0; c <= y1; c++) {
                    points.increment();
                    Holder<Biome> h = source.getNoiseBiome(a, c, b, sampler);
                    if (h.is(CAVES)) {
                        found.add(h);
                    }
                }
            }
        }
        if (!may) {
            none.increment();
        }
        return found;
    }

    /** Whether nobody but Alex's Caves itself puts its caves into this world: none of them stands in the world's own list. */
    private static boolean itsOwn(MultiNoiseBiomeSource source) {
        synchronized (ONLY_ITS_OWN) {
            return ONLY_ITS_OWN.computeIfAbsent(source, s -> ((BiomeListAccess) s).oror$parameters().values().stream().noneMatch(p -> p.getSecond().is(CAVES)));
        }
    }
}
