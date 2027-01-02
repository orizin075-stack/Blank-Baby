package jp.oror.reborn.metro;

import java.util.Arrays;

/**
 * (r118, the user: "ラスベガス参考にして作り直して") A city as it is seen from far off: past the last chunk that is loaded there was nothing but the night, and a city two and a half thousand blocks across is its skyline first of all. Every drawing is
 * looked at once from outside in cells of four blocks, the ground in fields of eight, and what is left is a hundred thousand or two flat pieces with one colour each, lamplight already in it. Reckoned beside the game when somebody
 * comes; nothing of the game's own is used here, so that tools/capitals/far can try it alone.
 */
public final class FarCity {
    public static final int FIELD = 8, TILE = 32, VOID = Short.MIN_VALUE;
    /** The way each side looks: west, east, down, up, north, south. */
    private static final float[] SHADE = {.78F, .78F, .5F, 1F, .9F, .9F};

    /** What the ground is at a place: o[0] its height (VOID: none), o[1] how deep it goes, o[2] the block on top, o[3] the light of what stands in it (0-15). */
    public interface Land {
        void at(int x, int z, int[] o);
    }

    private final int half;
    /** 1, or 2 for the city as it is drawn a long way off: every cell and every field of the ground twice as wide (a quarter of the pieces). */
    private final int scale, field;
    private final int[] rgb;
    private final byte[] light;
    private final boolean[] clear;
    private final float[] dusk, lamp;
    /** Low corner x, y, z, the way it looks, how long it is along its two edges; and its colour, with how much of it is light itself in the top byte. */
    public long[] at = new long[1 << 17];
    public int[] colour = new int[1 << 17];
    public int count;
    /** What lies wholly under this height is not to be seen. */
    public int floor = -4096;
    /** Drawings lower than this are left out (a machine that shall not work much). */
    public int low;

    public int half() {
        return this.half;
    }
    /** Where the pieces of each tile begin (after {@link #sort}), by the way they look; tiles by z, then x. */
    public int[] first;
    public final int tiles;
    private final int fields;
    private final float[] glow;

    /** rgb, light (0-15) and whether one sees through it, by the city's own list of blocks; the dusk's colour on what no lamp reaches; the lamps' colour. */
    public FarCity(int half, int[] rgb, byte[] light, boolean[] clear, float[] dusk, float[] lamp, int scale) {
        this.scale = scale;
        this.field = FIELD * scale;
        this.half = half;
        this.rgb = rgb;
        this.light = light;
        this.clear = clear;
        this.dusk = dusk;
        this.lamp = lamp;
        this.tiles = (2 * half + TILE - 1) / TILE;
        this.fields = (2 * half + this.field - 1) / this.field;
        this.glow = new float[this.fields * this.fields];
    }

    /** A drawing seen from outside, in its own places; and the lamps near its foot: x, z, how much, three numbers each. */
    public static final class Shape {
        final int w, d;
        long[] at = new long[64];
        int[] colour = new int[64];
        int n;
        float[] lamps = new float[24];
        int nl;

        Shape(int w, int d) {
            this.w = w;
            this.d = d;
        }

        void add(long a, int c) {
            if (this.n == this.at.length) {
                this.at = Arrays.copyOf(this.at, this.n * 2);
                this.colour = Arrays.copyOf(this.colour, this.n * 2);
            }
            this.at[this.n] = a;
            this.colour[this.n++] = c;
        }
    }

    public int pieces(Shape s) {
        return s.n;
    }

    static long pack(int x, int y, int z, int way, int u, int v) {
        return (long) (x + 4096) << 51 | (long) (y + 512) << 38 | (long) (z + 4096) << 25 | (long) way << 22 | (long) u << 11 | v;
    }

    public static int x(long q) {
        return (int) (q >>> 51) - 4096;
    }

    public static int y(long q) {
        return (int) (q >>> 38 & 8191) - 512;
    }

    public static int z(long q) {
        return (int) (q >>> 25 & 8191) - 4096;
    }

    public static int way(long q) {
        return (int) (q >>> 22 & 7);
    }

    /** Along z for the west and east sides, along x for all others. */
    public static int u(long q) {
        return (int) (q >>> 11 & 2047);
    }

    /** Along z for the top and the bottom, upward for all others. */
    public static int v(long q) {
        return (int) (q & 2047);
    }

    private static int part(float v) {
        return Math.min(255, Math.max(0, Math.round(v * 255 / 15) * 15));
    }

    private static int broad(float v) {
        return Math.min(255, Math.max(0, Math.round(v * 255 / 22) * 22));
    }

    /** cells: the block's number + 1 (0: nothing), by y, z, x. */
    public Shape shape(int w, int h, int d, char[] cells) {
        Shape o = new Shape(w, d);
        int cell = (h > 40 ? 4 : h > 11 ? 6 : 8) * this.scale, least = h > 40 ? this.scale == 1 ? 3 : 14 : cell * cell / 2;          // (what is low is seen over the roofs of others only)
        int nx = (w + cell - 1) / cell, ny = (h + cell - 1) / cell, nz = (d + cell - 1) / cell, n = nx * ny * nz;
        int[] many = new int[n];
        float[] lit = new float[n];
        float[] foot = new float[nx * nz];
        for (int y = 0, i = 0; y < h; y++) {
            for (int z = 0; z < d; z++) {
                int row = (y / cell * nz + z / cell) * nx;
                for (int x = 0; x < w; x++, i++) {
                    int s = cells[i];
                    if (s != 0) {
                        int c = row + x / cell;
                        many[c]++;
                        int e = this.light[s - 1];
                        if (e > 5) {
                            lit[c] += e / 15F;
                            if (y < 14) {
                                foot[z / cell * nx + x / cell] += e / 15F * (1 - y / 18F);
                            }
                        }
                    }
                }
            }
        }
        for (int i = 0; i < foot.length; i++) {
            if (foot[i] > 0) {
                if (o.nl + 3 > o.lamps.length) {
                    o.lamps = Arrays.copyOf(o.lamps, o.nl * 2);
                }
                o.lamps[o.nl++] = i % nx * cell + cell / 2;
                o.lamps[o.nl++] = i / nx * cell + cell / 2;
                o.lamps[o.nl++] = Math.min(6 * this.scale * this.scale, foot[i]);
            }
        }
        if (h < Math.max(4, this.low) || w <= 9 && d <= 9 && h <= 16) {                     // (a lamp, a palm, a car: from there it is its light only)
            return o;
        }
        // what of the air outside reaches it
        boolean[] out = new boolean[n];
        int[] stack = new int[n];
        int top = 0;
        for (int i = 0; i < n; i++) {
            int x = i % nx, z = i / nx % nz, y = i / nx / nz;
            if ((x == 0 || z == 0 || x == nx - 1 || z == nz - 1 || y == ny - 1) && many[i] < least) {
                out[i] = true;
                stack[top++] = i;
            }
        }
        int[] step = {-1, 1, -nx * nz, nx * nz, -nx, nx};
        while (top > 0) {
            int i = stack[--top];
            for (int k = 0; k < 6; k++) {
                if (inside(i, k, nx, ny, nz) && !out[i + step[k]] && many[i + step[k]] < least) {
                    out[i + step[k]] = true;
                    stack[top++] = i + step[k];
                }
            }
        }
        float[] near = new float[n];
        for (int i = 0; i < n; i++) {
            float v = lit[i];
            for (int k = 0; k < 6; k++) {
                v += inside(i, k, nx, ny, nz) ? lit[i + step[k]] * .45F : 0;
            }
            near[i] = Math.min(1, v * .17F / (this.scale * this.scale));
        }
        int[] sheet = new int[Math.max(nx, nz) * Math.max(ny, nz)];
        for (int k = 0; k < 6; k++) {
            int layers = k < 2 ? nx : k < 4 ? ny : nz, nu = k < 2 ? nz : nx, nv = k == 2 || k == 3 ? nz : ny;
            for (int l = 0; l < layers; l++) {
                boolean any = false;
                for (int v = 0; v < nv; v++) {
                    for (int u = 0; u < nu; u++) {
                        int cx = k < 2 ? l : u, cy = k == 2 || k == 3 ? l : v, cz = k < 2 ? u : k < 4 ? v : l, i = (cy * nz + cz) * nx + cx, c = 0;
                        if (many[i] >= least && (inside(i, k, nx, ny, nz) ? out[i + step[k]] : k != 2)) {
                            c = side(cells, cell, w, h, d, cx, cy, cz, k, near[inside(i, k, nx, ny, nz) ? i + step[k] : i] * .6F + near[i] * .6F);
                        }
                        sheet[v * nu + u] = c;
                        any |= c != 0;
                    }
                }
                if (!any) {
                    continue;
                }
                for (int v = 0; v < nv; v++) {
                    for (int u = 0; u < nu; u++) {
                        int c = sheet[v * nu + u];
                        if (c == 0) {
                            continue;
                        }
                        int eu = u + 1, ev = v + 1;
                        while (eu < nu && (eu - u) * cell < TILE && sheet[v * nu + eu] == c) {
                            eu++;
                        }
                        grow:
                        while (ev < nv && ev - v < 60) {
                            for (int q = u; q < eu; q++) {
                                if (sheet[ev * nu + q] != c) {
                                    break grow;
                                }
                            }
                            ev++;
                        }
                        for (int q = v; q < ev; q++) {
                            Arrays.fill(sheet, q * nu + u, q * nu + eu, 0);
                        }
                        int lu = Math.min(eu * cell, k < 2 ? d : w) - u * cell, lv = Math.min(ev * cell, k == 2 || k == 3 ? d : h) - v * cell, off = l * cell + ((k & 1) == 1 ? cell : 0);
                        off = Math.min(off, k < 2 ? w : k < 4 ? h : d);
                        o.add(pack(k < 2 ? off : u * cell, k == 2 || k == 3 ? off : v * cell, k < 2 ? u * cell : k < 4 ? v * cell : off, k, lu, lv), c);
                    }
                }
            }
        }
        return o;
    }

    private static boolean inside(int i, int k, int nx, int ny, int nz) {
        return switch (k) {
            case 0 -> i % nx > 0;
            case 1 -> i % nx < nx - 1;
            case 2 -> i / (nx * nz) > 0;
            case 3 -> i / (nx * nz) < ny - 1;
            case 4 -> i / nx % nz > 0;
            default -> i / nx % nz < nz - 1;
        };
    }

    /** One side of one cell: what is met going into it at each of its places, half through glass. */
    private int side(char[] cells, int cell, int w, int h, int d, int cx, int cy, int cz, int k, float near) {
        float r = 0, g = 0, b = 0, all = 0, shine = 0;
        for (int p = 0; p < cell * cell; p++) {
            int a = p % cell, c = p / cell;
            float left = 1;
            for (int q = 0; q < cell && left > .05F; q++) {
                int in = (k & 1) == 1 ? cell - 1 - q : q, x = cx * cell + (k < 2 ? in : a), y = cy * cell + (k == 2 || k == 3 ? in : c), z = cz * cell + (k < 2 ? a : k < 4 ? c : in);
                if (x >= w || y >= h || z >= d) {
                    continue;
                }
                int s = cells[(y * d + z) * w + x];
                if (s == 0) {
                    continue;
                }
                float m = this.clear[s - 1] ? left * .4F : left;
                left -= m;
                all += m;
                int v = this.rgb[s - 1];
                boolean own = this.light[s - 1] > 7;
                float fr = own ? 1.12F : this.dusk[0] * SHADE[k] + near * this.lamp[0], fg = own ? 1.08F : this.dusk[1] * SHADE[k] + near * this.lamp[1], fb = own ? 1F : this.dusk[2] * SHADE[k] + near * this.lamp[2];
                r += m * (v >> 16 & 255) / 255F * fr;
                g += m * (v >> 8 & 255) / 255F * fg;
                b += m * (v & 255) / 255F * fb;
                shine += own ? m : 0;
            }
        }
        if (all < .5F) {
            return 0;
        }
        return Math.max(1, Math.min(15, Math.round(shine / all * 15))) << 24 | part(r / all) << 16 | part(g / all) << 8 | part(b / all);
    }

    /** That drawing at a place, as MetroGenerator sets it there: turned so many quarters, and mirrored first if 4 is in it. */
    public void place(Shape s, int px, int py, int pz, int way) {
        int t = way & 3;
        boolean flip = way >= 4;
        for (int i = 0; i < s.n; i++) {
            long q = s.at[i];
            int k = way(q), a0 = x(q), z0 = z(q), y0 = y(q), a1 = a0 + (k < 2 ? 0 : u(q)), z1 = z0 + (k < 2 ? u(q) : k < 4 ? v(q) : 0), up = k == 2 || k == 3 ? 0 : v(q);
            if (flip) {
                int h = a0;
                a0 = s.w - a1;
                a1 = s.w - h;
                k = k < 2 ? 1 - k : k;
            }
            int x0, x1, w0, w1, way2 = k;
            switch (t) {
                case 0 -> {
                    x0 = a0;
                    x1 = a1;
                    w0 = z0;
                    w1 = z1;
                }
                case 1 -> {
                    x0 = s.d - z1;
                    x1 = s.d - z0;
                    w0 = a0;
                    w1 = a1;
                    way2 = k < 2 ? k + 4 : k < 4 ? k : k == 4 ? 1 : 0;
                }
                case 2 -> {
                    x0 = s.w - a1;
                    x1 = s.w - a0;
                    w0 = s.d - z1;
                    w1 = s.d - z0;
                    way2 = k == 2 || k == 3 ? k : k ^ 1;
                }
                default -> {
                    x0 = z0;
                    x1 = z1;
                    w0 = s.w - a1;
                    w1 = s.w - a0;
                    way2 = k < 2 ? 5 - k : k < 4 ? k : k - 4;
                }
            }
            if (py + y0 + up < this.floor) {
                continue;
            }
            boolean flat = way2 == 2 || way2 == 3;
            add(pack(px + x0, py + y0, pz + w0, way2, way2 < 2 ? w1 - w0 : x1 - x0, flat ? w1 - w0 : up), s.colour[i]);
        }
        for (int i = 0; i < s.nl; i += 3) {
            float a = flip ? s.w - s.lamps[i] : s.lamps[i], b = s.lamps[i + 1];
            float x = switch (t) {
                case 0 -> a;
                case 1 -> s.d - b;
                case 2 -> s.w - a;
                default -> b;
            }, z = switch (t) {
                case 0 -> b;
                case 1 -> a;
                case 2 -> s.d - b;
                default -> s.w - a;
            };
            shine(px + (int) x, pz + (int) z, s.lamps[i + 2]);
        }
    }

    private void shine(int x, int z, float much) {
        int i = Math.floorDiv(x + this.half, this.field), k = Math.floorDiv(z + this.half, this.field);
        if (i >= 0 && k >= 0 && i < this.fields && k < this.fields) {
            this.glow[k * this.fields + i] += much / (this.scale * this.scale);
        }
    }

    private void add(long a, int c) {
        if (this.count == this.at.length) {
            this.at = Arrays.copyOf(this.at, this.count * 2);
            this.colour = Arrays.copyOf(this.colour, this.count * 2);
        }
        this.at[this.count] = a;
        this.colour[this.count++] = c;
    }

    /** The ground, after all places have been set (their lamps shine on it). hollow: it has an underside to be seen. */
    public void ground(Land land, boolean hollow) {
        int n = this.fields, big = 32;
        short[] h = new short[n * n], b = new short[n * n];
        int[] c = new int[n * n];
        int[] o = new int[4];
        int[] four = new int[4];
        for (int tk = 0; tk < n; tk += big) {                           // (tile by tile: that is how the ground is kept)
            for (int ti = 0; ti < n; ti += big) {
                for (int k = tk; k < Math.min(n, tk + big); k++) {
                    for (int i = ti; i < Math.min(n, ti + big); i++) {
                        int none = 0, r = 0, g = 0, u = 0, deep = 0, m = 0;
                        float lit = 0;
                        for (int p = 0; p < 4; p++) {
                            int x = Math.min(this.half - 1, i * this.field - this.half + this.field / 4 + (p & 1) * this.field / 2), z = Math.min(this.half - 1, k * this.field - this.half + this.field / 4 + (p >> 1) * this.field / 2);
                            land.at(x, z, o);
                            if (o[0] == VOID) {
                                none++;
                                continue;
                            }
                            four[m++] = o[0];
                            int v = this.rgb[o[2]];
                            r += v >> 16 & 255;
                            g += v >> 8 & 255;
                            u += v & 255;
                            deep += o[1];
                            lit += o[3] / 15F;
                        }
                        int q = k * n + i;
                        if (none > 2 || m == 0) {
                            h[q] = VOID;
                            continue;
                        }
                        Arrays.sort(four, 0, m);
                        h[q] = (short) (four[m / 2] + 1);
                        b[q] = (short) (deep / m);
                        c[q] = r / m << 16 | g / m << 8 | u / m;
                        this.glow[q] += lit * 1.4F;
                    }
                }
            }
        }
        for (int q = 0; q < n * n; q++) {
            if (h[q] == VOID) {
                continue;
            }
            int i = q % n, k = q / n;
            float v = this.glow[q];
            for (int z = -1; z <= 1; z++) {
                for (int x = -1; x <= 1; x++) {
                    if ((x != 0 || z != 0) && i + x >= 0 && i + x < n && k + z >= 0 && k + z < n) {
                        v += this.glow[q + z * n + x] * (x == 0 || z == 0 ? .4F : .2F);
                    }
                }
            }
            v = Math.min(1.1F, v * .24F);
            c[q] = broad((c[q] >> 16 & 255) / 255F * (this.dusk[0] + v * this.lamp[0])) << 16 | broad((c[q] >> 8 & 255) / 255F * (this.dusk[1] + v * this.lamp[1])) << 8 | broad((c[q] & 255) / 255F * (this.dusk[2] + v * this.lamp[2])) | (int) (Math.min(1, v) * 5) + 1 << 24;
        }
        int per = TILE / this.field;
        boolean[] done = new boolean[n * n];
        for (int k = 0; k < n; k++) {
            for (int i = 0; i < n; i++) {
                int q = k * n + i;
                if (h[q] == VOID) {
                    continue;
                }
                int x = i * this.field - this.half, z = k * this.field - this.half;
                if (!done[q]) {
                    int ei = i + 1, ek = k + 1, li = Math.min(n, (i / per + 1) * per), lk = Math.min(n, (k / per + 1) * per);
                    while (ei < li && !done[k * n + ei] && h[k * n + ei] == h[q] && c[k * n + ei] == c[q]) {
                        ei++;
                    }
                    grow:
                    while (ek < lk) {
                        for (int p = i; p < ei; p++) {
                            if (done[ek * n + p] || h[ek * n + p] != h[q] || c[ek * n + p] != c[q]) {
                                break grow;
                            }
                        }
                        ek++;
                    }
                    for (int p = k; p < ek; p++) {
                        Arrays.fill(done, p * n + i, p * n + ei, true);
                    }
                    add(pack(x, h[q], z, 3, (ei - i) * this.field, (ek - k) * this.field), c[q]);
                }
                for (int w = 0; w < 6; w++) {
                    if (w == 2 || w == 3) {
                        continue;
                    }
                    int p = w == 0 ? i > 0 ? q - 1 : -1 : w == 1 ? i < n - 1 ? q + 1 : -1 : w == 4 ? k > 0 ? q - n : -1 : k < n - 1 ? q + n : -1;
                    if (p < 0) {
                        continue;
                    }
                    int to = Math.max(h[p] == VOID ? VOID : h[p], b[q]);
                    if (to < h[q] - (h[p] == VOID ? 0 : 2)) {         // (a kerb is not seen from there)
                        add(pack(w == 1 ? x + this.field : x, to, w == 5 ? z + this.field : z, w, this.field, Math.min(2000, h[q] - to)), dim(c[q], SHADE[w] * .85F));
                    }
                }
                if (hollow && b[q] > -100) {
                    add(pack(x, b[q], z, 2, this.field, this.field), dim(c[q], .4F));
                }
            }
        }
    }

    private static int dim(int c, float k) {
        return c & 0xff000000 | part((c >> 16 & 255) / 255F * k) << 16 | part((c >> 8 & 255) / 255F * k) << 8 | part((c & 255) / 255F * k);
    }

    /** Within a tile: the tops, the four sides in their round, the undersides; so that what may be seen from one place mostly lies together. */
    private static final int[] TURN = {1, 3, 5, 0, 2, 4};
    public static final int WAYS = 6;
    /** Of each tile: from where to where its pieces reach in x, y and z, and how high the highest underside is. */
    private short[] box;

    /** All pieces of a tile together, the tiles by z, then x; in each tile by the way they look ({@link #TURN}). */
    public void sort() {
        int m = this.tiles * this.tiles;
        this.first = new int[m * WAYS + 1];
        this.box = new short[m * 7];
        for (int t = 0; t < m; t++) {
            for (int k = 0; k < 7; k++) {
                this.box[t * 7 + k] = (k & 1) == 0 && k < 6 ? Short.MAX_VALUE : Short.MIN_VALUE;
            }
        }
        int[] of = new int[this.count];
        for (int i = 0; i < this.count; i++) {
            long q = this.at[i];
            int k = way(q), x0 = x(q), y0 = y(q), z0 = z(q), x1 = x0 + (k < 2 ? 0 : u(q)), y1 = y0 + (k == 2 || k == 3 ? 0 : v(q)), z1 = z0 + (k < 2 ? u(q) : k < 4 ? v(q) : 0);
            int x = Math.min(this.tiles - 1, Math.max(0, (x0 + (k < 2 ? 0 : u(q) / 2) + this.half) / TILE)), z = Math.min(this.tiles - 1, Math.max(0, (z0 + (k < 2 ? u(q) / 2 : k < 4 ? v(q) / 2 : 0) + this.half) / TILE));
            int t = z * this.tiles + x, b = t * 7;
            this.box[b] = (short) Math.min(this.box[b], x0);
            this.box[b + 1] = (short) Math.max(this.box[b + 1], x1);
            this.box[b + 2] = (short) Math.min(this.box[b + 2], y0);
            this.box[b + 3] = (short) Math.max(this.box[b + 3], y1);
            this.box[b + 4] = (short) Math.min(this.box[b + 4], z0);
            this.box[b + 5] = (short) Math.max(this.box[b + 5], z1);
            if (k == 2) {
                this.box[b + 6] = (short) Math.max(this.box[b + 6], y0);
            }
            of[i] = t * WAYS + TURN[k];
            this.first[of[i] + 1]++;
        }
        for (int i = 0; i < m * WAYS; i++) {
            this.first[i + 1] += this.first[i];
        }
        int[] next = Arrays.copyOf(this.first, m * WAYS);
        long[] a = new long[this.count];
        int[] c = new int[this.count];
        for (int i = 0; i < this.count; i++) {
            int p = next[of[i]]++;
            a[p] = this.at[i];
            c[p] = this.colour[i];
        }
        this.at = a;
        this.colour = c;
    }

    /** From, how many: what was found by {@link #seen}. */
    public int[] runs = new int[1024];
    /** A hole between two runs no longer than this is drawn with them. */
    private static final int GAP = 24;

    /**
     * (r118, measured: the far city took half the frames) What can be seen at all from that place: of the tiles not left out those that lie between the four planes (a, b, c, d each, as seen from the eye; what is inside is above 0),
     * and of each of those no side that looks away. Nothing that would be seen is missing. The number of runs; most is how long one may be.
     */
    public int seen(double ex, double ey, double ez, float[] planes, boolean[] out, int most) {
        return seen(ex, ey, ez, planes, out, most, 0, 0);
    }

    /** (r121) The same, good for a while: still whole when the eye has gone no farther than that, and looks no more than so much aside (the sine of it). */
    public int seen(double ex, double ey, double ez, float[] planes, boolean[] out, int most, float step, float turn) {
        int n = 0, from = -1, to = -1;
        for (int t = 0, m = this.tiles * this.tiles; t < m; t++) {
            int f = t * WAYS, b = t * 7;
            if (out[t] || this.first[f] == this.first[f + WAYS]) {
                continue;
            }
            float x0 = (float) (this.box[b] - ex), x1 = (float) (this.box[b + 1] - ex), y0 = (float) (this.box[b + 2] - ey), y1 = (float) (this.box[b + 3] - ey), z0 = (float) (this.box[b + 4] - ez), z1 = (float) (this.box[b + 5] - ez);
            boolean in = true;
            float more = step + turn * (Math.max(-x0, x1) + Math.max(-y0, y1) + Math.max(-z0, z1));
            for (int k = 0; k < planes.length && in; k += 4) {
                in = more + planes[k] * (planes[k] > 0 ? x1 : x0) + planes[k + 1] * (planes[k + 1] > 0 ? y1 : y0) + planes[k + 2] * (planes[k + 2] > 0 ? z1 : z0) + planes[k + 3] >= 0;
            }
            if (!in) {
                continue;
            }
            for (int w = 0; w < WAYS; w++) {
                int a = this.first[f + w], e = this.first[f + w + 1];
                if (a == e || !switch (w) {
                    case 0 -> y0 < step;
                    case 1 -> x1 > -step;
                    case 2 -> z1 > -step;
                    case 3 -> x0 < step;
                    case 4 -> z0 < step;
                    default -> this.box[b + 6] > ey - step;
                }) {
                    continue;
                }
                if (from >= 0 && a - to <= GAP && e - from <= most) {
                    to = e;
                    continue;
                }
                n = keep(n, from, to, most);
                from = a;
                to = e;
            }
        }
        return keep(n, from, to, most);
    }

    /** Beyond this the city of wide cells stands for the other. */
    public double reach = 560;
    /** What stands so near to the city's middle (its tower, its palace) is always drawn finely: it is the face of the city. */
    public int face;

    /** Which tiles that city (the fine one, or the wide one) leaves out as seen from there: those of the world itself, and those that are the other's. */
    public void leave(double ex, double ey, double ez, boolean[] near, boolean[] out) {
        double up = Math.max(0, Math.abs(ey - 110) - 40), most = this.reach * this.reach - up * up;
        for (int t = 0; t < out.length; t++) {
            double x = (t % this.tiles + .5) * TILE - this.half - ex, z = (t / this.tiles + .5) * TILE - this.half - ez;
            double cx = x + ex, cz = z + ez;
            out[t] = near[t] || (x * x + z * z > most && cx * cx + cz * cz > (double) this.face * this.face) == (this.scale == 1);
        }
    }

    private int keep(int n, int from, int to, int most) {
        for (int a = from; a >= 0 && a < to; a += most) {
            if (n * 2 + 2 > this.runs.length) {
                this.runs = Arrays.copyOf(this.runs, this.runs.length * 2);
            }
            this.runs[n * 2] = a;
            this.runs[n * 2 + 1] = Math.min(most, to - a);
            n++;
        }
        return n;
    }
}
