package jp.oror.reborn.worldgen;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.ref.WeakReference;
import java.lang.reflect.Array;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.ForkJoinWorkerThread;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Climate;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r120; measured: a fifth of all the reckoning that makes land) Which kind of land lies at a point is found in a tree of some seven thousand boxes. Biolith (it comes inside Quark) looks there at every point for the nearest box AND for the
 * nearest one of another kind, and goes through far more of the tree for the second; it only ever uses the second where some mod has asked for a kind of land inside another ("sub-biomes"). Here the same tree lies flat in two arrays and only the
 * nearest is looked for, in the same order and with the same tie rule; where the second is wanted, and on every thread but those that make land, Biolith looks as before. Before a tree is used, its answers are held against Biolith's own.
 */
public final class FlatClimate {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static final Object LOCK = new Object();
    private static final int PARAMS = 6, PROBES = 400;
    private static volatile Tree[] trees = {};
    private static volatile boolean broken;
    private static MethodHandle asBefore, pair, distanceOf, leafOf;
    private static Field index, root, space, children, value;
    private static Map<?, ?>[] second;
    /** How often the second nearest was wanted after all, for the trials (many threads count without waiting for each other). */
    public static long full;

    private FlatClimate() {
    }

    /** In place of Biolith's VanillaCompat.getBiome, for the overworld and the nether (CompatibilityMixinPlugin puts the call here). The pair it gives back is Biolith's own. */
    public static Object biome(Climate.TargetPoint at, Climate.ParameterList<?> list) throws Throwable {
        if (broken) {
            return before(at, list);
        }
        if (!(Thread.currentThread() instanceof ForkJoinWorkerThread)) {
            return before(at, list);
        }
        Tree t = of(list);
        if (t == null || t.off) {
            return before(at, list);
        }
        Tree.Way w = t.way.get();
        int leaf = w.nearest(at);
        for (Map<?, ?> m : second) {
            if (!m.isEmpty() && m.containsKey(t.key[leaf])) {
                full++;
                return before(at, list);
            }
        }
        w.asked++;
        return pair.invokeExact(t.leaf[leaf], w.best);
    }

    private static Object before(Climate.TargetPoint at, Climate.ParameterList<?> list) throws Throwable {
        MethodHandle m = asBefore;
        if (m == null) {
            synchronized (LOCK) {
                if (asBefore == null) {
                    reach();
                }
                m = asBefore;
            }
        }
        return m.invokeExact(at, list);
    }

    private static Tree of(Climate.ParameterList<?> list) {
        for (Tree t : trees) {
            if (t.list.get() == list) {
                return t;
            }
        }
        synchronized (LOCK) {
            for (Tree t : trees) {
                if (t.list.get() == list) {
                    return t;
                }
            }
            Tree t;
            try {
                if (asBefore == null) {
                    reach();
                }
                long from = System.nanoTime();
                t = new Tree(list);
                int[] held = held(t, list, PROBES, 7L);
                t.off = held[0] > 0;
                LOG.info("BIOME-FLAT a tree of {} boxes, {} kinds of land laid flat in {} ms; of {} points {} farther or nearer than Biolith's, {} equally near but another kind{}", t.leaf.length, t.kinds(), (System.nanoTime() - from) / 1000000, PROBES, held[0], held[1],
                    t.off ? ": left alone" : "");
            } catch (Throwable e) {
                broken = true;
                LOG.warn("BIOME-FLAT off: {}", e.toString());
                if (asBefore == null) {
                    throw new IllegalStateException("Biolith's own search is not to be found", e);
                }
                return null;
            }
            List<Tree> all = new ArrayList<>();
            for (Tree o : trees) {
                if (o.list.get() != null) {
                    all.add(o);
                }
            }
            all.add(t);
            trees = all.toArray(new Tree[0]);
            return t;
        }
    }

    @SuppressWarnings("unchecked")
    private static void reach() {
        try {
            MethodHandles.Lookup l = MethodHandles.lookup();
            Class<?> nodes = Class.forName("com.terraformersmc.biolith.api.biome.BiolithFittestNodes"), leaf = Class.forName("net.minecraft.world.level.biome.Climate$RTree$Leaf"), tree = Class.forName("net.minecraft.world.level.biome.Climate$RTree");
            asBefore = l.unreflect(open(Class.forName("com.terraformersmc.biolith.impl.compat.VanillaCompat").getMethod("getBiome", Climate.TargetPoint.class, Climate.ParameterList.class)))
                .asType(MethodType.methodType(Object.class, Climate.TargetPoint.class, Climate.ParameterList.class));
            pair = l.unreflectConstructor(open(nodes.getConstructor(leaf, long.class))).asType(MethodType.methodType(Object.class, Object.class, long.class));
            distanceOf = l.unreflect(open(nodes.getMethod("ultimateDistance"))).asType(MethodType.methodType(long.class, Object.class));
            leafOf = l.unreflect(open(nodes.getMethod("ultimate"))).asType(MethodType.methodType(Object.class, Object.class));
            index = field(Climate.ParameterList.class, "index");
            root = field(tree, "root");
            space = field(Class.forName("net.minecraft.world.level.biome.Climate$RTree$Node"), "parameterSpace");
            children = field(Class.forName("net.minecraft.world.level.biome.Climate$RTree$SubTree"), "children");
            value = field(leaf, "value");
            Class<?> all = Class.forName("com.terraformersmc.biolith.impl.biome.BiomeCoordinator");
            Field sub = field(Class.forName("com.terraformersmc.biolith.impl.biome.DimensionBiomePlacement"), "subBiomeRequests");
            second = new Map[] {(Map<?, ?>) sub.get(field(all, "OVERWORLD").get(null)), (Map<?, ?>) sub.get(field(all, "NETHER").get(null))};
        } catch (ReflectiveOperationException | RuntimeException e) {
            broken = true;
            LOG.warn("BIOME-FLAT off: {}", e.toString());
            if (asBefore == null) {
                throw new IllegalStateException("Biolith's own search is not to be found", e);
            }
        }
    }

    private static <T extends java.lang.reflect.AccessibleObject> T open(T x) {
        x.setAccessible(true);
        return x;
    }

    private static Field field(Class<?> of, String name) throws ReflectiveOperationException {
        return open(of.getDeclaredField(name));
    }

    /** Points all over the range, and points that lie near a box's edges: {how many are not equally near, how many are equally near but of another kind}. */
    private static int[] held(Tree t, Climate.ParameterList<?> list, int points, long seed) throws Throwable {
        Random r = new Random(seed);
        Tree.Way w = t.new Way();
        int far = 0, other = 0;
        for (int i = 0; i < points; i++) {
            long[] p = new long[PARAMS];
            int box = t.leafAt[r.nextInt(t.leafAt.length)] * PARAMS * 2;
            for (int k = 0; k < PARAMS; k++) {
                long lo = t.box[box + k * 2], hi = t.box[box + k * 2 + 1];
                p[k] = i % 2 == 0 ? r.nextInt(30001) - 15000 : lo + (long) (r.nextDouble() * (hi - lo)) + r.nextInt(401) - 200;
            }
            Climate.TargetPoint at = new Climate.TargetPoint(p[0], p[1], p[2], p[3], p[4], p[5]);
            Object theirs = (Object) asBefore.invokeExact(at, list);
            int mine = w.nearest(at);
            if ((long) distanceOf.invokeExact(theirs) != w.best) {
                far++;
            } else if (value.get((Object) leafOf.invokeExact(theirs)) != value.get(t.leaf[mine])) {
                other++;
            }
        }
        return new int[] {far, other};
    }

    /** For the trial: what {@link #held} found over many points, and how long a look took before and takes now (nanoseconds); points follow each other as in a column of land. */
    public static long[] audit(Climate.ParameterList<?> list, int points) {
        try {
            Tree t = of(list);
            if (t == null) {
                return null;
            }
            int[] held = held(t, list, points, 11L);
            Random r = new Random(5);
            Climate.TargetPoint[] at = new Climate.TargetPoint[96 * 200];
            for (int c = 0; c < 200; c++) {
                long[] p = new long[PARAMS];
                for (int k = 0; k < PARAMS; k++) {
                    p[k] = r.nextInt(20001) - 10000;
                }
                for (int y = 0; y < 96; y++) {
                    at[c * 96 + y] = new Climate.TargetPoint(p[0], p[1], p[2], p[3], 15000 - y * 330L, p[5]);
                }
            }
            Tree.Way w = t.new Way();
            long x = 0, before = 0, now = 0;
            for (int round = 0; round < 4; round++) {
                long a = System.nanoTime();
                for (Climate.TargetPoint q : at) {
                    x += (long) distanceOf.invokeExact((Object) asBefore.invokeExact(q, list));
                }
                long b = System.nanoTime();
                for (Climate.TargetPoint q : at) {
                    w.nearest(q);
                    x -= w.best;
                }
                before = b - a;
                now = System.nanoTime() - b;
            }
            return new long[] {held[0], held[1], before / at.length, now / at.length, t.off ? 1 : 0, x, t.leaf.length, t.ways.stream().mapToLong(q -> q.asked).sum()};
        } catch (Throwable e) {
            LOG.error("BIOME-FLAT audit", e);
            return null;
        }
    }

    /** The boxes, the children of one always side by side: two numbers for each of the six, and the square of the seventh ("offset"), which is the same wherever one stands. */
    private static final class Tree {
        final WeakReference<Climate.ParameterList<?>> list;
        final long[] box, offset;
        final int[] first, last, leafOf, leafAt;
        final Object[] leaf, key;
        final ThreadLocal<Way> way = ThreadLocal.withInitial(() -> {
            Way w = new Way();
            this.ways.add(w);
            return w;
        });
        final java.util.Queue<Way> ways = new java.util.concurrent.ConcurrentLinkedQueue<>();
        volatile boolean off;

        Tree(Climate.ParameterList<?> from) throws ReflectiveOperationException {
            this.list = new WeakReference<>(from);
            List<Object> nodes = new ArrayList<>(), leaves = new ArrayList<>();
            List<int[]> kids = new ArrayList<>();
            List<Integer> at = new ArrayList<>();
            nodes.add(root.get(index.get(from)));
            for (int i = 0; i < nodes.size(); i++) {
                Object n = nodes.get(i);
                if (children.getDeclaringClass().isInstance(n)) {
                    Object c = children.get(n);
                    int m = Array.getLength(c), a = nodes.size();
                    for (int k = 0; k < m; k++) {
                        nodes.add(Array.get(c, k));
                    }
                    kids.add(new int[] {a, a + m, -1});
                } else {
                    kids.add(new int[] {0, 0, leaves.size()});
                    leaves.add(n);
                    at.add(i);
                }
            }
            int n = nodes.size();
            this.box = new long[n * PARAMS * 2];
            this.offset = new long[n];
            this.first = new int[n];
            this.last = new int[n];
            this.leafOf = new int[n];
            for (int i = 0; i < n; i++) {
                Climate.Parameter[] p = (Climate.Parameter[]) space.get(nodes.get(i));
                for (int k = 0; k < PARAMS; k++) {
                    this.box[(i * PARAMS + k) * 2] = p[k].min();
                    this.box[(i * PARAMS + k) * 2 + 1] = p[k].max();
                }
                long o = p[PARAMS].distance(0L);
                this.offset[i] = o * o;
                this.first[i] = kids.get(i)[0];
                this.last[i] = kids.get(i)[1];
                this.leafOf[i] = kids.get(i)[2];
            }
            this.leaf = leaves.toArray();
            this.leafAt = at.stream().mapToInt(Integer::intValue).toArray();
            this.key = new Object[this.leaf.length];
            for (int i = 0; i < this.key.length; i++) {
                this.key[i] = value.get(this.leaf[i]) instanceof Holder<?> h ? h.unwrapKey().orElse(null) : null;
            }
        }

        int kinds() {
            return new java.util.HashSet<>(java.util.Arrays.asList(this.key)).size();
        }

        /** One thread's search; it begins with what it found last, which is nearly always next to what it looks for. */
        final class Way {
            private final long[] box = Tree.this.box, offset = Tree.this.offset;
            private final int[] first = Tree.this.first, last = Tree.this.last;
            private long a, b, c, d, e, f;
            private int node = Tree.this.leafAt[0];
            long best, asked;

            int nearest(Climate.TargetPoint at) {
                this.a = at.temperature();
                this.b = at.humidity();
                this.c = at.continentalness();
                this.d = at.erosion();
                this.e = at.depth();
                this.f = at.weirdness();
                this.best = Long.MAX_VALUE;
                this.best = this.far(this.node);
                if (Tree.this.leafOf[0] < 0) {
                    this.down(0);
                }
                return Tree.this.leafOf[this.node];
            }

            private void down(int of) {
                for (int i = this.first[of], n = this.last[of]; i < n; i++) {
                    long far = this.far(i);
                    if (far < this.best) {
                        if (this.last[i] == 0) {
                            this.best = far;
                            this.node = i;
                        } else {
                            this.down(i);
                        }
                    }
                }
            }

            private long far(int i) {
                long[] x = this.box;
                int q = i * (PARAMS * 2);
                long sum = this.offset[i] + square(this.a, x[q], x[q + 1]) + square(this.b, x[q + 2], x[q + 3]) + square(this.c, x[q + 4], x[q + 5]);
                return sum >= this.best ? sum : sum + square(this.d, x[q + 6], x[q + 7]) + square(this.e, x[q + 8], x[q + 9]) + square(this.f, x[q + 10], x[q + 11]);
            }

            private static long square(long v, long lo, long hi) {
                long o = v > hi ? v - hi : v < lo ? lo - v : 0L;
                return o * o;
            }
        }
    }
}
