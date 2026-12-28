package jp.oror.reborn.metro;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.io.IOException;
import java.io.InputStream;
import java.lang.ref.SoftReference;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import jp.oror.reborn.citadel.Lzma;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r118, the user's "三大都市") One of the three great cities as it lies in the jar (metro/&lt;name&gt;.omt, written by tools/capitals/metro.py). Two and a half thousand blocks across, it is not kept block by block: the wild
 * land comes from a rule (MetroLand); the terraces, walls, roads and rivers from their lines and their patterns ({@link Op}); a little is painted by hand (tiles); and then the drawings, each kept once, and which stands where.
 * The ground is worked out in tiles of 256 blocks when somebody comes near.
 */
public final class MetroPlan {
    public static final short VOID = Short.MIN_VALUE;
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    private static final Map<String, MetroPlan> ALL = new ConcurrentHashMap<>();
    private static final int TILE = 256;

    /** The ground's height, how deep the rock goes, the column on it, and what kind of ground it is (see Op), by z then x. */
    public record Tile(short[] h, short[] b, short[] c, byte[] k) {
    }

    /** What a band lays on one kind of ground: a column for each distance from its edge and each step along it, how high (VOID: as it was), how deep (-1: all the way). */
    private record Tab(int[] m, int wide, int high, int deep) {
        static Tab[] read(JsonObject j) {
            Tab[] t = new Tab[8];
            for (Map.Entry<String, JsonElement> e : j.entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                t[Integer.parseInt(e.getKey())] = new Tab(ints(o.get("m")), o.get("w").getAsInt(), o.has("h") ? o.get("h").getAsInt() : VOID, o.has("d") ? o.get("d").getAsInt() : -1);
            }
            return t;
        }
    }

    /**
     * Something drawn by a rule (the same as City.poly, stroke and band in tools/capitals/metro.py). Each place has a kind: 0 the wild land, 1 the city's ground, 2 water or fire in it, 3 a wall, 4 a great road, 5 a square; a later rule may be for some of
     * them only. An entry of a table is a column, or -1: left as it is.
     */
    private record Op(char what, int[] p, int h, boolean high, int kind, int a, int b, int every, boolean closed, boolean signed, int v0, int wide, int[] table, int[] on, int start, boolean alongX, int half, Tab[] tabs, int deep, int[] rise) {
        static Op read(JsonObject j, List<Tab[]> tabs) {
            char t = j.get("t").getAsString().charAt(0);
            JsonElement h = j.get("h"), on = j.get("on");
            boolean high = h != null && !h.isJsonNull();
            int k = j.get("k").getAsInt();
            if (t == 'p') {
                return new Op(t, ints(j.get("p")), h.getAsInt(), true, k, j.get("a").getAsInt(), j.get("b").getAsInt(), j.get("e").getAsInt(), true, false, 0, 0, null, null, 0, false, 0, null, -1, null);
            }
            if (t == 'l') {
                return new Op(t, ints(j.get("p")), high ? h.getAsInt() : 0, high, k, 0, 0, 0, j.get("c").getAsInt() == 1, j.get("s").getAsInt() == 1, j.get("v").getAsInt(), j.get("w").getAsInt(), ints(j.get("m")),
                    on == null || on.isJsonNull() ? null : ints(on), j.get("o").getAsInt(), false, 0, null, j.has("d") && !j.get("d").isJsonNull() ? j.get("d").getAsInt() : -1, null);
            }
            return new Op(t, new int[] {j.get("at").getAsInt(), j.get("lo").getAsInt(), j.get("hi").getAsInt()}, 0, false, k, 0, 0, 0, false, false, 0, 0, null, null, 0, j.get("x").getAsInt() == 1, j.get("half").getAsInt(), tabs.get(j.get("tabs").getAsInt()), -1,
                j.has("r") && !j.get("r").isJsonNull() ? ints(j.get("r")) : null);
        }

        void draw(Tile t, byte[] kinds, int x0, int z0) {
            switch (this.what) {
                case 'p' -> {
                    for (int q = 0; q < TILE; q++) {
                        double[] cut = crossings(z0 + q);
                        for (int n = 0; n + 1 < cut.length; n += 2) {
                            for (int x = Math.max(x0, (int) Math.ceil(cut[n] - .5)), e = Math.min(x0 + TILE, (int) Math.ceil(cut[n + 1] - .5)); x < e; x++) {
                                int i = q * TILE + x - x0;
                                t.h[i] = (short) this.h;
                                t.c[i] = (short) (this.every > 0 && (Math.floorMod(x, this.every) == 0 || Math.floorMod(z0 + q, this.every) == 0) ? this.b : this.a);
                                kinds[i] = (byte) this.kind;
                            }
                        }
                    }
                }
                case 'l' -> line(t, kinds, x0, z0);
                default -> {
                    int at = this.p[0], lo = this.p[1], hi = this.p[2], xa = this.alongX ? lo : at - this.half, xb = this.alongX ? hi : at + this.half, za = this.alongX ? at - this.half : lo, zb = this.alongX ? at + this.half : hi;
                    for (int z = Math.max(z0, za); z <= Math.min(z0 + TILE - 1, zb); z++) {
                        for (int x = Math.max(x0, xa); x <= Math.min(x0 + TILE - 1, xb); x++) {
                            int q = (z - z0) * TILE + x - x0, d = (this.alongX ? z : x) - at + this.half, s = this.alongX ? x : z;
                            Tab b = this.tabs[kinds[q]];
                            if (b == null) {
                                continue;
                            }
                            t.c[q] = (short) b.m[d * b.wide + Math.floorMod(s, b.wide)];
                            if (this.rise != null) {
                                t.h[q] = (short) (this.rise[0] + (this.rise[2] > 0 ? s - lo : hi - s) / this.rise[1]);
                            }
                            if (b.high != VOID) {
                                t.h[q] = (short) b.high;
                            }
                            if (b.deep >= 0) {
                                t.b[q] = (short) (t.h[q] - b.deep);
                            }
                            kinds[q] = (byte) this.kind;
                        }
                    }
                }
            }
        }

        /** Where the row z (its middle) is crossed by the closed line, from the west. */
        private double[] crossings(int z) {
            int n = this.p.length / 2, k = 0;
            double y = z + .5;
            double[] o = new double[n + 1];
            for (int i = 0; i < n; i++) {
                int a = i * 2, b = (i + 1) % n * 2;
                double az = this.p[a + 1], bz = this.p[b + 1];
                if (az > y != bz > y) {
                    o[k++] = this.p[a] + (y - az) * (this.p[b] - this.p[a]) / (bz - az);
                }
            }
            o = java.util.Arrays.copyOf(o, k);
            java.util.Arrays.sort(o);
            return o;
        }

        private void line(Tile t, byte[] kinds, int x0, int z0) {
            int rows = this.table.length / this.wide, reach = Math.max(Math.abs(this.v0), this.v0 + rows - 1) + 1, n = this.p.length / 2, m = this.closed ? n : n - 1;
            float[] best = new float[TILE * TILE], way = new float[TILE * TILE];
            java.util.Arrays.fill(best, 1.0E9F);
            double s = this.start;
            boolean any = false;
            for (int i = 0; i < m; i++) {
                int a = i * 2, b = (i + 1) % n * 2;
                double ax = this.p[a], az = this.p[a + 1], bx = this.p[b], bz = this.p[b + 1], l = Math.hypot(bx - ax, bz - az);
                if (l < 1.0E-6) {
                    continue;
                }
                int xa = Math.max(x0, (int) Math.min(ax, bx) - reach - 2), xb = Math.min(x0 + TILE - 1, (int) Math.max(ax, bx) + reach + 2), za = Math.max(z0, (int) Math.min(az, bz) - reach - 2), zb = Math.min(z0 + TILE - 1, (int) Math.max(az, bz) + reach + 2);
                double ux = (bx - ax) / l, uz = (bz - az) / l;
                for (int z = za; z <= zb; z++) {
                    for (int x = xa; x <= xb; x++) {
                        double px = x - ax, pz = z - az, along = Math.clamp(px * ux + pz * uz, 0.0, l);
                        float far = (float) Math.hypot(px - along * ux, pz - along * uz);
                        int q = (z - z0) * TILE + x - x0;
                        if (far < best[q] && far <= reach) {
                            best[q] = far;
                            way[q] = (float) (s + along);
                            any = true;
                        }
                    }
                }
                s += l;
            }
            if (!any) {
                return;
            }
            for (int q = 0; q < TILE; q++) {
                double[] cut = null;
                for (int i = 0; i < TILE; i++) {
                    int k = q * TILE + i;
                    if (best[k] >= reach) {
                        continue;
                    }
                    if (this.on != null) {
                        boolean mine = false;
                        for (int w : this.on) {
                            mine |= w == kinds[k];
                        }
                        if (!mine) {
                            continue;
                        }
                    }
                    double d = best[k];
                    if (this.signed) {
                        cut = cut == null ? crossings(z0 + q) : cut;
                        int less = 0;
                        for (double c : cut) {
                            less += c <= x0 + i + .5 ? 1 : 0;
                        }
                        d = (less & 1) == 1 ? -d : d;
                    }
                    int v = (int) Math.floor(d + .5) - this.v0;
                    int c = v < 0 || v >= rows ? -1 : this.table[v * this.wide + (int) way[k] % this.wide];
                    if (c >= 0) {
                        t.c[k] = (short) c;
                        kinds[k] = (byte) this.kind;
                        if (this.high) {
                            t.h[k] = (short) this.h;
                        }
                        if (this.deep >= 0) {
                            t.b[k] = (short) (t.h[k] - this.deep);
                        }
                    }
                }
            }
        }
    }

    /** A drawing: which state of the palette + 1 (0: leave what is there), by y, z, x. */
    public record Drawing(String name, int w, int h, int d, int[] low, char[] cells, Map<Integer, CompoundTag> held) {
    }

    public final String name;
    public final int half, low, high;
    public final BlockState rock;
    /** Each state in its eight turnings: [turn + 4 if mirrored][state]. */
    private final BlockState[][] states;
    /** Runs from, to, state; three numbers each. */
    private final int[][] columns;
    private final JsonArray drawn;
    private final int[] landCols;
    private final MetroLand.Rule land;
    private final List<Op> ops = new ArrayList<>();
    /** (for the checks) What the tools that drew the city say of some places: x, z, height, depth, column. */
    public final int[] check;
    public final long[] crc;
    private final JsonObject marks;
    private final int[] tileAt, blobs, places;
    private final byte[] file;
    private final int base;
    private final Map<Long, List<Integer>> near = new HashMap<>();
    private final Map<Integer, SoftReference<Drawing>> drawings = new ConcurrentHashMap<>();
    private final Map<Integer, byte[]> bags = new LinkedHashMap<>(8, .75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Integer, byte[]> e) {
            return size() > 3;
        }
    };
    private final Map<Integer, Tile> tiles = java.util.Collections.synchronizedMap(new LinkedHashMap<>(32, .75F, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Integer, Tile> e) {
            return size() > 14;
        }
    });

    public static MetroPlan of(String name) {
        return ALL.computeIfAbsent(name, n -> {
            try {
                return new MetroPlan(n);
            } catch (IOException | CommandSyntaxException ex) {
                throw new IllegalStateException("the city " + n + " cannot be read", ex);
            }
        });
    }

    /** Is it in the jar at all? */
    public static boolean present(String name) {
        return MetroPlan.class.getResource("/data/oror_supreme_bosses/metro/" + name + ".omt") != null;
    }

    private MetroPlan(String name) throws IOException, CommandSyntaxException {
        long t0 = System.nanoTime();
        try (InputStream in = MetroPlan.class.getResourceAsStream("/data/oror_supreme_bosses/metro/" + name + ".omt")) {
            if (in == null) {
                throw new IOException("no such city: " + name);
            }
            this.file = in.readAllBytes();
        }
        int hz = ByteBuffer.wrap(this.file, 4, 4).getInt();
        this.base = 8 + hz;
        JsonObject j = JsonParser.parseString(new String(Lzma.unpack(this.file, 8, 1 << 24), StandardCharsets.UTF_8)).getAsJsonObject();
        this.name = j.get("name").getAsString();
        this.half = j.get("half").getAsInt();
        this.low = j.get("low").getAsInt();
        this.high = j.get("high").getAsInt();
        JsonArray pal = j.getAsJsonArray("palette");
        this.states = new BlockState[8][pal.size()];
        for (int i = 0; i < pal.size(); i++) {
            BlockState s;
            try {
                s = BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK.asLookup(), "minecraft:" + pal.get(i).getAsString(), false).blockState();
            } catch (CommandSyntaxException ex) {
                LOG.error("METRO {} a block that is none: {}", name, pal.get(i).getAsString());
                s = Blocks.AIR.defaultBlockState();
            }
            for (int t = 0; t < 8; t++) {
                this.states[t][i] = (t >= 4 ? s.mirror(Mirror.FRONT_BACK) : s).rotate(Rotation.values()[t & 3]);
            }
        }
        this.rock = state(pal, j.get("rock").getAsString());
        JsonArray cols = j.getAsJsonArray("columns");
        this.columns = new int[cols.size()][];
        for (int i = 0; i < this.columns.length; i++) {
            this.columns[i] = ints(cols.get(i));
        }
        this.drawn = j.getAsJsonArray("templates");
        this.landCols = ints(j.get("land"));
        this.land = MetroLand.of(name, this.low);
        List<Tab[]> tabs = new ArrayList<>();                          // (streets of one kind share their pattern)
        for (JsonElement e : j.getAsJsonArray("tabs")) {
            tabs.add(Tab.read(e.getAsJsonObject()));
        }
        this.check = ints(j.get("check"));
        this.marks = j.getAsJsonObject("marks");
        JsonArray sums = j.getAsJsonArray("crc");
        this.crc = new long[sums.size()];
        for (int i = 0; i < this.crc.length; i++) {
            this.crc[i] = sums.get(i).getAsLong();
        }
        for (JsonElement e : j.getAsJsonArray("ops")) {
            this.ops.add(Op.read(e.getAsJsonObject(), tabs));
        }
        this.tileAt = ints(j.get("tiles"));
        this.blobs = ints(j.get("blobs"));
        int n = j.get("count").getAsInt();
        byte[] pl = blob(j.get("places").getAsInt(), n * 10);
        this.places = new int[n * 5];
        for (int i = 0, d = 0, x = 0; i < n; i++) {                     // (drawing and x as steps from the one before)
            int[] v = new int[5];
            for (int q = 0; q < 5; q++) {
                v[q] = (short) (pl[2 * q * n + i] & 255 | pl[(2 * q + 1) * n + i] << 8);
            }
            this.places[i * 5] = d += v[0];
            this.places[i * 5 + 1] = x = (short) (x + v[1]);
            this.places[i * 5 + 2] = v[2];
            this.places[i * 5 + 3] = v[3];
            this.places[i * 5 + 4] = v[4];
        }
        for (int i = 0; i < this.places.length; i += 5) {
            JsonArray s = this.drawn.get(this.places[i]).getAsJsonObject().getAsJsonArray("s");
            boolean side = (this.places[i + 4] & 1) == 1;
            int w = s.get(side ? 2 : 0).getAsInt(), d = s.get(side ? 0 : 2).getAsInt();
            for (int cx = this.places[i + 1] >> 4; cx <= this.places[i + 1] + w - 1 >> 4; cx++) {
                for (int cz = this.places[i + 3] >> 4; cz <= this.places[i + 3] + d - 1 >> 4; cz++) {
                    this.near.computeIfAbsent(ChunkPos.asLong(cx, cz), k -> new ArrayList<>(4)).add(i);
                }
            }
        }
        LOG.info("METRO {\"city\":\"{}\",\"half\":{},\"blocks\":{},\"columns\":{},\"drawings\":{},\"places\":{},\"bytes\":{},\"ms\":{}}", name, this.half, pal.size(), this.columns.length, this.drawn.size(), this.places.length / 5,
            this.file.length, (System.nanoTime() - t0) / 1000000);
    }

    private BlockState state(JsonArray pal, String s) {
        for (int i = 0; i < pal.size(); i++) {
            if (pal.get(i).getAsString().equals(s)) {
                return this.states[0][i];
            }
        }
        return Blocks.STONE.defaultBlockState();
    }

    private static int[] ints(JsonElement e) {
        JsonArray a = e.getAsJsonArray();
        int[] o = new int[a.size()];
        for (int i = 0; i < o.length; i++) {
            o[i] = a.get(i).getAsInt();
        }
        return o;
    }

    private byte[] blob(int i, int size) throws IOException {
        return Lzma.unpack(this.file, this.base + this.blobs[i], size);
    }

    /** Drawings that stand together lie in one blob; the last few are kept while they are being read. */
    private byte[] bag(int i) throws IOException {
        synchronized (this.bags) {
            byte[] b = this.bags.get(i);
            if (b == null) {
                this.bags.put(i, b = blob(i, 1 << 20));
            }
            return b;
        }
    }

    /** A place the tools have given a name (arrive, leave, mage, general, king, floors ...); null: none of that name here. */
    public int[] mark(String name) {
        return this.marks.has(name) && this.marks.get(name).isJsonArray() ? ints(this.marks.get(name)) : null;
    }

    public int mark(String name, int none) {
        return this.marks.has(name) ? this.marks.get(name).getAsInt() : none;
    }

    /** What the quarter there is called; "" outside of all. */
    public String quarter(int x, int z) {
        for (JsonElement e : this.marks.getAsJsonArray("quarters")) {
            JsonArray q = e.getAsJsonArray();
            if (x >= q.get(1).getAsInt() && z >= q.get(2).getAsInt() && x <= q.get(3).getAsInt() && z <= q.get(4).getAsInt()) {
                return q.get(0).getAsString();
            }
        }
        return "";
    }

    /** What kind of ground: 0 wild, 1 the city's, 2 water, fire or the void, 3 a wall, 4 a great road, 5 a lane or a square, 6 a lawn. */
    public int kind(int x, int z) {
        Tile t = tile(x, z);
        return t == null ? 0 : t.k[index(x, z)];
    }

    /** The drawing of that name; null: none. */
    public Drawing drawing(String name) {
        for (int i = 0; i < this.drawn.size(); i++) {
            if (this.drawn.get(i).getAsJsonObject().get("n").getAsString().equals(name)) {
                return drawing(i);
            }
        }
        return null;
    }

    /** The tile a place lies in; null where the map does not reach. */
    public Tile tile(int x, int z) {
        int i = x + this.half, k = z + this.half, wide = 2 * this.half;
        if (i < 0 || k < 0 || i >= wide || k >= wide) {
            return null;
        }
        int row = (wide + TILE - 1) / TILE, at = (k / TILE) * row + i / TILE;
        Tile t = this.tiles.get(at);
        if (t == null) {
            t = new Tile(new short[TILE * TILE], new short[TILE * TILE], new short[TILE * TILE], new byte[TILE * TILE]);
            int x0 = i / TILE * TILE - this.half, z0 = k / TILE * TILE - this.half;
            int[] o = new int[3];
            for (int q = 0; q < TILE * TILE; q++) {
                this.land.at(x0 + q % TILE, z0 + q / TILE, o);
                t.h[q] = (short) o[0];
                t.b[q] = (short) Math.max(this.low, o[1]);
                t.c[q] = (short) this.landCols[o[2]];
            }
            byte[] kind = t.k;
            for (Op op : this.ops) {
                op.draw(t, kind, x0, z0);
            }
            if (this.tileAt[at] >= 0) {                                 // what was painted by hand
                int w = Math.min(TILE, wide - i / TILE * TILE), d = Math.min(TILE, wide - k / TILE * TILE), n = w * d;
                try {
                    byte[] raw = blob(this.tileAt[at], n * 4);
                    for (int v = 0; v < n; v++) {
                        int q = v / w * TILE + v % w;
                        short h = (short) (raw[v] & 255 | raw[n + v] << 8), c = (short) (raw[2 * n + v] & 255 | raw[3 * n + v] << 8);
                        if (h != VOID) {
                            t.h[q] = h;
                        }
                        if (c != 0) {
                            t.c[q] = c;
                        }
                    }
                } catch (IOException ex) {
                    throw new IllegalStateException("the city " + this.name + ": a tile is damaged", ex);
                }
            }
            this.tiles.put(at, t);
        }
        return t;
    }

    /** (for the checks) Which of the tiles are not, place for place, what the tools drew. */
    public List<String> unlike() {
        List<String> bad = new ArrayList<>();
        int wide = 2 * this.half, row = (wide + TILE - 1) / TILE;
        for (int at = 0; at < this.crc.length; at++) {
            int i = at % row * TILE, k = at / row * TILE, w = Math.min(TILE, wide - i), d = Math.min(TILE, wide - k);
            Tile t = tile(i - this.half, k - this.half);
            byte[] b = new byte[w * d * 6];
            for (int v = 0; v < w * d; v++) {
                int q = v / w * TILE + v % w;
                boolean none = t.h[q] == VOID;
                short[] s = {t.h[q], none ? 0 : t.b[q], none ? 0 : t.c[q]};
                for (int p = 0; p < 3; p++) {
                    b[(p * w * d + v) * 2] = (byte) (s[p] >> 8);
                    b[(p * w * d + v) * 2 + 1] = (byte) s[p];
                }
            }
            java.util.zip.CRC32 c = new java.util.zip.CRC32();
            c.update(b);
            if (c.getValue() != this.crc[at]) {
                bad.add((i - this.half) + " " + (k - this.half));
            }
        }
        return bad;
    }

    public int index(int x, int z) {
        return (z + this.half) % TILE * TILE + (x + this.half) % TILE;
    }

    public int[] column(int c) {
        return this.columns[c & 0xffff];
    }

    public BlockState state(int turn, int i) {
        return this.states[turn][i];
    }

    /** The places whose drawings reach into that chunk: at what number each begins in {@link #place}. */
    public List<Integer> about(int cx, int cz) {
        return this.near.getOrDefault(ChunkPos.asLong(cx, cz), List.of());
    }

    /** What ground a place's drawing covers: from x, z to x, z. */
    public int[] span(int i) {
        JsonArray s = this.drawn.get(this.places[i]).getAsJsonObject().getAsJsonArray("s");
        boolean side = (this.places[i + 4] & 1) == 1;
        int w = s.get(side ? 2 : 0).getAsInt(), d = s.get(side ? 0 : 2).getAsInt();
        return new int[] {this.places[i + 1], this.places[i + 3], this.places[i + 1] + w - 1, this.places[i + 3] + d - 1};
    }

    public int place(int i) {
        return this.places[i];
    }

    public int count() {
        return this.places.length / 5;
    }

    public Drawing drawing(int i) {
        SoftReference<Drawing> r = this.drawings.get(i);
        Drawing d = r == null ? null : r.get();
        if (d == null) {
            d = read(i);
            this.drawings.put(i, new SoftReference<>(d));
        }
        return d;
    }

    /** The same, and not kept (for one who goes through all of them once: client/MetroFar). */
    public Drawing read(int i) {
        JsonObject j = this.drawn.get(i).getAsJsonObject();
        int[] s = ints(j.get("s")), u = ints(j.get("u"));
        int n = s[0] * s[1] * s[2];
        boolean wide = u.length > 256;
        char[] cells = new char[n];
        try {
            byte[] raw = bag(j.get("b").getAsInt());
            int at = j.get("a").getAsInt();
            for (int k = 0; k < n; k++) {
                cells[k] = (char) u[wide ? raw[at + 2 * k] & 255 | (raw[at + 2 * k + 1] & 255) << 8 : raw[at + k] & 255];
            }
        } catch (IOException ex) {
            throw new IllegalStateException("the city " + this.name + ": a drawing is damaged", ex);
        }
        Map<Integer, CompoundTag> held = new HashMap<>();
        for (JsonElement e : j.getAsJsonArray("be")) {
            JsonArray a = e.getAsJsonArray();
            CompoundTag t = new CompoundTag();
            for (Map.Entry<String, JsonElement> v : a.get(3).getAsJsonObject().entrySet()) {
                t.putString(v.getKey(), v.getValue().getAsString());
            }
            held.put((a.get(1).getAsInt() * s[2] + a.get(2).getAsInt()) * s[0] + a.get(0).getAsInt(), t);
        }
        return new Drawing(j.get("n").getAsString(), s[0], s[1], s[2], ints(j.get("o")), cells, held);
    }

    /** How many blocks its list has (0 is the air). */
    public int blocks() {
        return this.states[0].length;
    }

    /** Every place: its drawing, x, y, z, and how it is turned; in the order of the drawings. */
    public int[] placed() {
        return this.places;
    }

    /** For every column: the block one sees on it from afar, how much higher that is than the ground, and the light in it. */
    public int[][] tops(byte[] light, boolean[] clear) {
        int[][] o = new int[this.columns.length][];
        for (int i = 0; i < o.length; i++) {
            int[] r = this.columns[i];
            int top = 0, up = 0, lit = 0, best = Integer.MIN_VALUE;
            for (int k = 0; k + 2 < r.length; k += 3) {
                int s = r[k + 2];
                if (this.states[0][s].isAir()) {
                    continue;
                }
                if (r[k] <= 0 && r[k + 1] >= best) {
                    best = r[k + 1];
                    top = s;
                }
                lit = Math.max(lit, light[s]);
                if (r[k] >= 6 && !clear[s]) {                           // (a road on pillars)
                    up = Math.max(up, r[k + 1]);
                    top = s;
                }
            }
            o[i] = new int[] {top, up, lit};
        }
        return o;
    }
}
