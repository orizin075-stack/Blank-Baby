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
 * nearest one of another kind, and goes through far more of the tree for the second; it only ever uses the second where some mod has asked for a kind of land inside another ("sub-biomes"). Here only the
 * nearest is looked for, once for each column of land (Tree); where the second is wanted, and on every thread but those that make land, Biolith looks as before. Before a tree is used, its answers are held against Biolith's own.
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
            int box = r.nextInt(t.leaf.length) * PARAMS * 2;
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

    /**
     * The boxes sorted by how deep they lie (nearly all of the overworld's lie at two depths only, the ground and the floor of the world), those of one depth in a tree of their own over the other five measures, the two halves of a branch side by side.
     * In a column of land only the depth changes: what is nearest in each of the few depths is found once for a column and kept, and the answer for each of its ninety-six points is the least of a few sums.
     */
    private static final class Tree {
        private static final int FIVE = 5, KEPT = 512;
        /** Which of the six measures the five are; the other one is the depth. */
        private static final int[] OF = {0, 1, 2, 3, 5};
        final WeakReference<Climate.ParameterList<?>> list;
        /** Of each leaf its six ranges; for the trial's points. */
        final long[] box;
        final Object[] leaf, key;
        /** Of each depth: its range, the square of what its boxes cost anywhere ("offset"), and where its tree begins. */
        final long[] low, high, cost;
        final int[] root;
        /** Of each branch: its five ranges; its first half (the second comes after it), or -1 - its leaf. */
        final long[] span;
        final int[] half;
        final ThreadLocal<Way> way = ThreadLocal.withInitial(() -> {
            Way w = new Way();
            this.ways.add(w);
            return w;
        });
        final java.util.Queue<Way> ways = new java.util.concurrent.ConcurrentLinkedQueue<>();
        volatile boolean off;
        private int made;

        Tree(Climate.ParameterList<?> from) throws ReflectiveOperationException {
            this.list = new WeakReference<>(from);
            List<Object> leaves = new ArrayList<>();
            gather(FlatClimate.root.get(index.get(from)), leaves);
            int n = leaves.size();
            this.leaf = leaves.toArray();
            this.key = new Object[n];
            this.box = new long[n * PARAMS * 2];
            long[] fixed = new long[n];
            java.util.Map<List<Long>, List<Integer>> depths = new java.util.LinkedHashMap<>();
            for (int i = 0; i < n; i++) {
                this.key[i] = value.get(this.leaf[i]) instanceof Holder<?> h ? h.unwrapKey().orElse(null) : null;
                Climate.Parameter[] p = (Climate.Parameter[]) space.get(this.leaf[i]);
                for (int k = 0; k < PARAMS; k++) {
                    this.box[(i * PARAMS + k) * 2] = p[k].min();
                    this.box[(i * PARAMS + k) * 2 + 1] = p[k].max();
                }
                long o = p[PARAMS].distance(0L);
                fixed[i] = o * o;
                depths.computeIfAbsent(List.of(p[4].min(), p[4].max(), fixed[i]), q -> new ArrayList<>()).add(i);
            }
            int d = depths.size(), at = 0;
            if (d > 64) {
                throw new IllegalStateException(d + " depths");
            }
            this.low = new long[d];
            this.high = new long[d];
            this.cost = new long[d];
            this.root = new int[d];
            this.span = new long[(2 * n + d) * FIVE * 2];
            this.half = new int[2 * n + d];
            for (java.util.Map.Entry<List<Long>, List<Integer>> e : depths.entrySet()) {
                this.low[at] = e.getKey().get(0);
                this.high[at] = e.getKey().get(1);
                this.cost[at] = e.getKey().get(2);
                this.root[at] = this.made++;
                this.grow(this.root[at], e.getValue().toArray(new Integer[0]), 0, e.getValue().size());
                at++;
            }
        }

        private static void gather(Object node, List<Object> leaves) throws ReflectiveOperationException {
            if (!children.getDeclaringClass().isInstance(node)) {
                leaves.add(node);
                return;
            }
            Object c = children.get(node);
            for (int k = 0, m = Array.getLength(c); k < m; k++) {
                gather(Array.get(c, k), leaves);
            }
        }

        private long edge(int leaf, int five, int side) {
            return this.box[(leaf * PARAMS + OF[five]) * 2 + side];
        }

        /** That branch over those leaves: cut in two where they lie widest apart. */
        private void grow(int at, Integer[] of, int from, int to) {
            long wide = -1;
            int cut = 0;
            for (int k = 0; k < FIVE; k++) {
                long lo = Long.MAX_VALUE, hi = Long.MIN_VALUE, first = Long.MAX_VALUE, last = Long.MIN_VALUE;
                for (int i = from; i < to; i++) {
                    long a = this.edge(of[i], k, 0), b = this.edge(of[i], k, 1);
                    lo = Math.min(lo, a);
                    hi = Math.max(hi, b);
                    first = Math.min(first, a + b);
                    last = Math.max(last, a + b);
                }
                this.span[(at * FIVE + k) * 2] = lo;
                this.span[(at * FIVE + k) * 2 + 1] = hi;
                if (last - first > wide) {
                    wide = last - first;
                    cut = k;
                }
            }
            if (to - from == 1) {
                this.half[at] = -1 - of[from];
                return;
            }
            int by = cut;
            java.util.Arrays.sort(of, from, to, java.util.Comparator.comparingLong(i -> this.edge(i, by, 0) + this.edge(i, by, 1)));
            int mid = (from + to) >>> 1, two = this.made;
            this.made += 2;
            this.half[at] = two;
            this.grow(two, of, from, mid);
            this.grow(two + 1, of, mid, to);
        }

        int kinds() {
            return new java.util.HashSet<>(java.util.Arrays.asList(this.key)).size();
        }

        /** One thread's search, with the columns it was in last. */
        final class Way {
            private final long[] span = Tree.this.span, low = Tree.this.low, high = Tree.this.high, cost = Tree.this.cost;
            private final int[] half = Tree.this.half, root = Tree.this.root;
            private final int depths = this.root.length;
            private final long[] column = new long[KEPT * FIVE], near = new long[KEPT * this.depths];
            private final int[] whose = new int[KEPT * this.depths];
            private final boolean[] known = new boolean[KEPT];
            private long a, b, c, d, e;
            private int found;
            private long least;
            long best, asked;

            int nearest(Climate.TargetPoint at) {
                long a = at.temperature(), b = at.humidity(), c = at.continentalness(), d = at.erosion(), e = at.weirdness(), y = at.depth();
                int slot = (int) (((((a * 31 + b) * 31 + c) * 31 + d) * 31 + e) * 0x9E3779B97F4A7C15L >>> 55), q = slot * FIVE, n = this.depths, r = slot * n;
                long[] x = this.column;
                if (!this.known[slot] || x[q] != a || x[q + 1] != b || x[q + 2] != c || x[q + 3] != d || x[q + 4] != e) {
                    x[q] = this.a = a;
                    x[q + 1] = this.b = b;
                    x[q + 2] = this.c = c;
                    x[q + 3] = this.d = d;
                    x[q + 4] = this.e = e;
                    this.known[slot] = true;
                    for (int i = 0; i < n; i++) {
                        this.least = Long.MAX_VALUE;
                        this.down(this.root[i]);
                        this.near[r + i] = this.least + this.cost[i];
                        this.whose[r + i] = this.found;
                    }
                }
                long best = Long.MAX_VALUE;
                int leaf = 0;
                for (int i = 0; i < n; i++) {
                    long far = this.near[r + i] + square(y, this.low[i], this.high[i]);
                    if (far < best) {
                        best = far;
                        leaf = this.whose[r + i];
                    }
                }
                this.best = best;
                return leaf;
            }

            private void down(int of) {
                int two = this.half[of];
                if (two < 0) {
                    long far = this.far(of);
                    if (far < this.least) {
                        this.least = far;
                        this.found = -1 - two;
                    }
                    return;
                }
                long one = this.far(two), other = this.far(two + 1);
                if (other < one) {
                    if (other < this.least) {
                        this.down(two + 1);
                    }
                    if (one < this.least) {
                        this.down(two);
                    }
                } else {
                    if (one < this.least) {
                        this.down(two);
                    }
                    if (other < this.least) {
                        this.down(two + 1);
                    }
                }
            }

            private long far(int i) {
                long[] x = this.span;
                int q = i * (FIVE * 2);
                return square(this.a, x[q], x[q + 1]) + square(this.b, x[q + 2], x[q + 3]) + square(this.c, x[q + 4], x[q + 5]) + square(this.d, x[q + 6], x[q + 7]) + square(this.e, x[q + 8], x[q + 9]);
            }

            private static long square(long v, long lo, long hi) {
                long o = v > hi ? v - hi : v < lo ? lo - v : 0L;
                return o * o;
            }
        }
    }
}
