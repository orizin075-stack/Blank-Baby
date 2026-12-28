package jp.oror.reborn.movie.client.stage;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.io.InputStream;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderGetter;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix4f;

/**
 * (r117) The films' sets: places of real blocks, gone through once beside the game (not in its way) and laid into the graphics card's memory: the faces nobody sees left out, corners darkened, the lamps' light spread, and
 * that place's own daylight and lamplight put into the colours, so that it is evening there whatever hour it is in the world. (tools/fx/stage/blocks.py does the same for the previewer.)
 */
final class Place {
    /** How a set is cut into slices, each of which goes its own way (tools/fx/stage/kit.py: slices). */
    record Cut(String by, int n, float[] mid) {
        int squares() {
            return this.by.charAt(0) == 'c' ? Integer.parseInt(this.by.substring(1)) : 0;
        }

        int many(Place p) {
            int s = this.squares();
            return s == 0 ? this.n : Mth.positiveCeilDiv(p.w, s) * Mth.positiveCeilDiv(p.d, s);
        }

        int of(Place p, int x, int y, int z) {
            int s = this.squares();
            if (s > 0) {
                return z / s * Mth.positiveCeilDiv(p.w, s) + x / s;
            }
            double v = switch (this.by) {
                case "y" -> (y + .5) / p.h;
                case "z" -> (z + .5) / p.d;
                case "x" -> (x + .5) / p.w;
                default -> Math.hypot(x + .5 - this.mid[0], z + .5 - this.mid[2]) / (Math.hypot(Math.max(this.mid[0], p.w - this.mid[0]), Math.max(this.mid[2], p.d - this.mid[2])) + .01);
            };
            return Math.min((int) (v * this.n), this.n - 1);
        }

        float[] middle(Place p, int i) {
            int s = this.squares();
            if (s > 0) {
                int nx = Mth.positiveCeilDiv(p.w, s);
                return new float[] {(i % nx + .5F) * s, 0, (i / nx + .5F) * s};
            }
            return new float[] {this.mid[0], this.by.equals("y") ? (i + .5F) / this.n * p.h : 0, this.mid[2]};
        }
    }

    /** What of it is in the card's memory: a buffer for each slice (or one for all). */
    static final class Mesh {
        VertexBuffer[] solid, clear;
        float[][] mids;
        int faces;

        void close() {
            for (VertexBuffer[] a : new VertexBuffer[][] {this.solid, this.clear}) {
                for (int i = 0; i < a.length; i++) {
                    if (a[i] != null) {
                        a[i].close();
                        a[i] = null;
                    }
                }
            }
        }

        /** ways: where each slice stands beside its place (null: it is not there), or null for all of it as it is. */
        void draw(Matrix4f at, Matrix4f lens, Matrix4f[] ways) {
            draw(this.solid, RenderType.cutoutMipped(), at, lens, ways, .5F);
            draw(this.clear, RenderType.translucentMovingBlock(), at, lens, ways, .01F);
        }

        private static void draw(VertexBuffer[] of, RenderType rt, Matrix4f at, Matrix4f lens, Matrix4f[] ways, float cutAt) {
            boolean any = false;
            for (VertexBuffer v : of) {
                any |= v != null;
            }
            if (!any) {
                return;
            }
            rt.setupRenderState();
            ShaderInstance sh = Film.blocks(cutAt);
            if (sh != null) {
                if (sh.CHUNK_OFFSET != null) {
                    sh.CHUNK_OFFSET.set(0F, 0F, 0F);
                }
                for (int i = 0; i < of.length; i++) {
                    if (of[i] != null && (ways == null || ways[i] != null)) {
                        of[i].bind();
                        of[i].drawWithShader(ways == null ? at : new Matrix4f(at).mul(ways[i]), lens, sh);
                    }
                }
                VertexBuffer.unbind();
            }
            rt.clearRenderState();
        }
    }

    /** What was reckoned beside the game, until it is handed to the card. */
    record Laid(MeshData[] solid, MeshData[] clear, List<ByteBufferBuilder> hold, float[][] mids, int faces) {
        Mesh up() {
            Mesh m = new Mesh();
            m.faces = this.faces;
            m.mids = this.mids;
            m.solid = up(this.solid);
            m.clear = up(this.clear);
            this.drop();
            return m;
        }

        void drop() {
            this.hold.forEach(ByteBufferBuilder::close);
        }

        private static VertexBuffer[] up(MeshData[] of) {
            VertexBuffer[] o = new VertexBuffer[of.length];
            for (int i = 0; i < o.length; i++) {
                if (of[i] != null) {
                    o[i] = new VertexBuffer(VertexBuffer.Usage.STATIC);
                    o[i].bind();
                    o[i].upload(of[i]);
                }
            }
            VertexBuffer.unbind();
            return o;
        }
    }

    /** How large the place itself is copied, and how deep he stands in it. */
    static final int LAND = 72, UNDER = 17;

    /** The place itself, out of the world as it is there now (the axes are the world's). roof: nothing above him but the sky. */
    static Place land(net.minecraft.client.multiplayer.ClientLevel l, BlockPos o, boolean roof, List<float[]> clear) {
        Place p = new Place(LAND, 60, LAND);
        java.util.BitSet air = new java.util.BitSet(p.at.length);           // where the eye goes, and what is between it and what it looks at: there no leaf hangs, and no hill stands
        for (float[] c : clear) {
            for (int y = Math.max(UNDER, (int) (c[1] - c[3])); y <= Math.min(p.h - 1, c[1] + c[3]); y++) {
                for (int z = Math.max(0, (int) (c[2] - c[3])); z <= Math.min(p.d - 1, c[2] + c[3]); z++) {
                    for (int x = Math.max(0, (int) (c[0] - c[3])); x <= Math.min(p.w - 1, c[0] + c[3]); x++) {
                        double dx = x + .5 - c[0], dy = y + .5 - c[1], dz = z + .5 - c[2];
                        if (dx * dx + dy * dy + dz * dz < c[3] * c[3]) {
                            air.set((y * p.d + z) * p.w + x);
                        }
                    }
                }
            }
        }
        java.util.Map<BlockState, Short> seen = new java.util.IdentityHashMap<>();
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int z = 0; z < p.d; z++) {
            for (int x = 0; x < p.w; x++) {
                for (int y = 0; y < p.h; y++) {
                    if (roof && y > UNDER + 9 && Math.hypot(x - LAND / 2, z - LAND / 2) < 30) {
                        break;                                          // (under a roof: it is taken off)
                    }
                    BlockState s = l.getBlockState(q.set(o.getX() + x - LAND / 2, o.getY() + y - UNDER, o.getZ() + z - LAND / 2));
                    if (!s.isAir() && !air.get((y * p.d + z) * p.w + x)) {
                        p.at[(y * p.d + z) * p.w + x] = seen.computeIfAbsent(s, k -> {
                            p.pal.add(k);
                            return (short) (p.pal.size() - 1);
                        });
                    }
                }
            }
        }
        return p;
    }

    final int w, h, d;
    private final short[] at;
    private final List<BlockState> pal = new ArrayList<>();

    Place(int w, int h, int d) {
        this.w = w;
        this.h = h;
        this.d = d;
        this.at = new short[w * h * d];
        this.pal.add(null);
    }

    /** The same, all of one stuff; what is no whole block is not there. */
    Place of(BlockState s) {
        Place p = new Place(this.w, this.h, this.d);
        System.arraycopy(this.at, 0, p.at, 0, this.at.length);
        for (int k = 1; k < this.pal.size(); k++) {
            BlockState x = this.pal.get(k);
            p.pal.add(x != null && (x.is(net.minecraft.tags.BlockTags.LEAVES) || x.isSolidRender(EmptyBlockGetter.INSTANCE, BlockPos.ZERO)) ? s : null);
        }
        return p;
    }

    void put(int x, int y, int z, BlockState s) {
        int k = this.pal.indexOf(s);
        if (k < 0) {
            k = this.pal.size();
            this.pal.add(s);
        }
        this.at[(y * this.d + z) * this.w + x] = (short) k;
    }

    /** "films/x", "growth/folk/keep" or "fleet/folk". */
    static Place read(String src) throws java.io.IOException {
        int i = src.indexOf('/');
        String k = src.substring(0, i), n = src.substring(i + 1), p = (k.equals("growth") ? "/data/oror_supreme_bosses/structure/growth/" : "/assets/oror_supreme_bosses/" + k + "/") + n + ".nbt";
        try (InputStream in = Place.class.getResourceAsStream(p)) {
            if (in == null && !k.equals("growth")) {
                throw new java.io.FileNotFoundException(p);
            }
            CompoundTag t = in == null ? jp.oror.reborn.realm.Towns.read(n) : NbtIo.readCompressed(in, NbtAccounter.unlimitedHeap());
            ListTag size = t.getList("size", Tag.TAG_INT), pal = t.getList("palette", Tag.TAG_COMPOUND);
            Place o = new Place(size.getInt(0), size.getInt(1), size.getInt(2));
            HolderGetter<Block> from = BuiltInRegistries.BLOCK.asLookup();
            for (int j = 0; j < pal.size(); j++) {
                BlockState s = NbtUtils.readBlockState(from, pal.getCompound(j));
                o.pal.add(s.isAir() || s.is(Blocks.STRUCTURE_VOID) ? null : s);
            }
            int at = 0;
            for (int v : t.getIntArray("cells")) {
                Arrays.fill(o.at, at, Math.min(o.at.length, at + (v >>> 12)), (short) (v & 4095));
                at += v >>> 12;
            }
            return o;
        }
    }

    private int i(int x, int y, int z) {
        return x < 0 || y < 0 || z < 0 || x >= this.w || y >= this.h || z >= this.d ? -1 : (y * this.d + z) * this.w + x;
    }

    // ------------------------------------------------------------------------------------- one block's faces
    static final class Look {
        final BlockState s;
        final BakedQuad[][] faces = new BakedQuad[7][];
        final boolean full, clear, water, leaves, shut;
        final int lamp;

        Look(BlockState s) {
            this.s = s;
            boolean fluid = !s.getFluidState().isEmpty() && s.getRenderShape() == RenderShape.INVISIBLE;
            this.water = fluid;
            this.leaves = s.is(net.minecraft.tags.BlockTags.LEAVES);
            this.full = !fluid && (s.is(Blocks.BARRIER) || s.isSolidRender(EmptyBlockGetter.INSTANCE, BlockPos.ZERO));
            this.lamp = s.getLightEmission();
            String n = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
            this.shut = this.full || n.contains("glass") || n.endsWith("_door") || n.endsWith("_trapdoor") || n.endsWith("_banner") || n.equals("iron_bars");
            RandomSource rnd = RandomSource.create(42);
            boolean see = false;
            for (int k = 0; k < 7; k++) {
                this.faces[k] = NOTHING;
            }
            if (s.getRenderShape() == RenderShape.MODEL) {
                BakedModel m = Minecraft.getInstance().getBlockRenderer().getBlockModel(s);
                rnd.setSeed(42);
                see = m.getRenderTypes(s, rnd, ModelData.EMPTY).contains(RenderType.translucent());
                for (int k = 0; k < 7; k++) {
                    rnd.setSeed(42);
                    this.faces[k] = m.getQuads(s, k == 6 ? null : Direction.from3DDataValue(k), rnd, ModelData.EMPTY, null).toArray(NOTHING);
                }
            }
            this.clear = see || fluid && s.is(Blocks.WATER);
        }

        /** The colour of a tinted face, where no world is asked. */
        int tint(BakedQuad q) {
            if (!q.isTinted()) {
                return -1;
            }
            try {
                return Minecraft.getInstance().getBlockColors().getColor(this.s, null, null, q.getTintIndex());
            } catch (RuntimeException ex) {
                return -1;
            }
        }
    }

    private static final BakedQuad[] NOTHING = new BakedQuad[0];

    static float shade(Direction f) {
        return f == Direction.UP ? 1F : f == Direction.DOWN ? 0.5F : f.getAxis() == Direction.Axis.Z ? 0.8F : 0.6F;
    }

    /** amb, lamp: the colour of its day and of its lamps; out: only what is seen from without; eyes: the places from which it is ever seen (x y z, ...), or none said: a face that looks away from all of them is not laid. */
    Laid lay(float[] amb, float[] lampC, boolean out, float[] eyes, Cut cut) {
        float[] lo = {1e9F, 1e9F, 1e9F}, hi = {-1e9F, -1e9F, -1e9F};
        for (int k = 0; k < eyes.length; k++) {
            lo[k % 3] = Math.min(lo[k % 3], eyes[k]);
            hi[k % 3] = Math.max(hi[k % 3], eyes[k]);
        }
        Look[] look = new Look[this.pal.size()];
        for (int k = 1; k < look.length; k++) {
            look[k] = this.pal.get(k) == null ? null : new Look(this.pal.get(k));
        }
        int n = this.at.length;
        byte[] light = new byte[n];
        ArrayDeque<Integer> todo = new ArrayDeque<>();
        for (int j = 0; j < n; j++) {
            Look l = look[this.at[j] & 0xFFFF];
            if (l != null && l.lamp > 0) {
                light[j] = (byte) l.lamp;
                todo.add(j);
            }
        }
        while (!todo.isEmpty()) {
            int j = todo.poll(), x = j % this.w, y = j / (this.w * this.d), z = j / this.w % this.d, v = light[j] - 1;
            if (v <= 0) {
                continue;
            }
            for (Direction f : Direction.values()) {
                int q = this.i(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ());
                if (q >= 0 && light[q] < v && (look[this.at[q] & 0xFFFF] == null || !look[this.at[q] & 0xFFFF].full)) {
                    light[q] = (byte) v;
                    todo.add(q);
                }
            }
        }
        boolean[] open = null;
        if (out) {                                                      // the air that hangs together with the open sky
            open = new boolean[n];
            for (int j = 0; j < n; j++) {
                int x = j % this.w, y = j / (this.w * this.d), z = j / this.w % this.d;
                if ((x == 0 || z == 0 || y == 0 || x == this.w - 1 || y == this.h - 1 || z == this.d - 1) && (look[this.at[j] & 0xFFFF] == null || !look[this.at[j] & 0xFFFF].shut)) {
                    open[j] = true;
                    todo.add(j);
                }
            }
            while (!todo.isEmpty()) {
                int j = todo.poll(), x = j % this.w, y = j / (this.w * this.d), z = j / this.w % this.d;
                for (Direction f : Direction.values()) {
                    int q = this.i(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ());
                    if (q >= 0 && !open[q] && (look[this.at[q] & 0xFFFF] == null || !look[this.at[q] & 0xFFFF].shut)) {
                        open[q] = true;
                        todo.add(q);
                    }
                }
            }
        }
        int many = cut == null ? 1 : cut.many(this), faces = 0;
        List<ByteBufferBuilder> hold = new ArrayList<>();
        BufferBuilder[] solids = new BufferBuilder[many], clears = new BufferBuilder[many];
        for (int k = 0; k < many; k++) {
            ByteBufferBuilder a = new ByteBufferBuilder(many == 1 ? 1 << 20 : 1 << 16), b = new ByteBufferBuilder(many == 1 ? 1 << 16 : 1 << 12);
            hold.add(a);
            hold.add(b);
            solids[k] = new BufferBuilder(a, VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
            clears[k] = new BufferBuilder(b, VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        }
        float[] c = new float[3];
        for (int j = 0; j < n; j++) {
            Look l = look[this.at[j] & 0xFFFF];
            if (l == null) {
                continue;
            }
            int x = j % this.w, y = j / (this.w * this.d), z = j / this.w % this.d, sl = cut == null ? 0 : cut.of(this, x, y, z);
            BufferBuilder solid = solids[sl], clear = clears[sl];
            if (l.water) {
                int q = this.i(x, y + 1, z);
                Look up = q < 0 ? null : look[this.at[q] & 0xFFFF];
                if (up == null || !up.water && !up.full) {
                    this.pool(l.clear ? clear : solid, x, y, z, l, amb, lampC, light[j]);
                    faces++;
                }
                continue;
            }
            for (int k = 0; k <= 6; k++) {
                if (l.faces[k].length == 0) {
                    continue;
                }
                Direction f = k == 6 ? null : Direction.from3DDataValue(k);
                if (f != null && eyes.length > 0) {
                    int ax = f.getAxis().ordinal(), c0 = ax == 0 ? x : ax == 1 ? y : z;
                    if (f.getAxisDirection() == Direction.AxisDirection.POSITIVE ? hi[ax] < c0 + .9F : lo[ax] > c0 + .1F) {
                        continue;
                    }
                }
                int q = f == null ? j : this.i(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ());
                if (f != null && q >= 0) {
                    Look near = look[this.at[q] & 0xFFFF];
                    if (near != null && (near.full || l.s.skipRendering(near.s, f))) {
                        continue;
                    }
                }
                if (open != null && !open[j] && q >= 0 && !open[q]) {
                    boolean seen = false;
                    if (f == null) {
                        for (Direction g : Direction.values()) {
                            int r = this.i(x + g.getStepX(), y + g.getStepY(), z + g.getStepZ());
                            seen |= r < 0 || open[r];
                        }
                    }
                    if (!seen) {
                        continue;
                    }
                }
                for (BakedQuad qd : l.faces[k]) {
                    this.face(l.clear ? clear : solid, x, y, z, l, qd, look, light, amb, lampC, c);
                    faces++;
                }
            }
        }
        MeshData[] so = new MeshData[many], cl = new MeshData[many];
        float[][] mids = new float[many][];
        for (int k = 0; k < many; k++) {
            so[k] = solids[k].build();
            cl[k] = clears[k].build();
            mids[k] = cut == null ? new float[3] : cut.middle(this, k);
        }
        return new Laid(so, cl, hold, mids, faces);
    }

    private void pool(VertexConsumer to, int x, int y, int z, Look l, float[] amb, float[] lampC, int light) {
        boolean water = l.clear;
        TextureAtlasSprite s = Minecraft.getInstance().getModelManager().getAtlas(InventoryMenu.BLOCK_ATLAS).getSprite(ResourceLocation.withDefaultNamespace(water ? "block/water_still" : "block/lava_still"));
        float g = water ? glow(light) : 1, r = water ? 0.25F : 1, gr = water ? 0.46F : 1, bl = water ? 0.89F : 1;
        for (int k = 0; k < 4; k++) {
            int u = k == 0 || k == 1 ? 0 : 1, v = k == 0 || k == 3 ? 0 : 1;
            to.addVertex(x + u, y + 0.875F, z + v).setColor(cl(r * (amb[0] + g * lampC[0])), cl(gr * (amb[1] + g * lampC[1])), cl(bl * (amb[2] + g * lampC[2])), water ? 0.82F : 1F).setUv(s.getU(u), s.getV(v)).setLight(0xF000F0).setNormal(0, 1, 0);
        }
    }

    private static float cl(float v) {
        return Mth.clamp(v, 0, 1);
    }

    static float glow(float light) {
        return (float) Math.pow(light / 15F, 1.6);
    }

    /** A face with the light at its four corners (the world's own rule: the three neighbours of a corner). */
    private void face(VertexConsumer to, int x, int y, int z, Look l, BakedQuad q, Look[] look, byte[] light, float[] amb, float[] lampC, float[] c) {
        int[] v = q.getVertices();
        int size = v.length / 4, col = l.tint(q);
        Direction f = q.getDirection();
        float sh = q.isShade() ? shade(f) : 1, tr = col == -1 ? 1 : (col >> 16 & 255) / 255F, tg = col == -1 ? 1 : (col >> 8 & 255) / 255F, tb = col == -1 ? 1 : (col & 255) / 255F;
        int ox = x + f.getStepX(), oy = y + f.getStepY(), oz = z + f.getStepZ(), me = this.i(x, y, z);
        boolean whole = l.full || l.leaves || l.clear;
        for (int k = 0; k < 4; k++) {
            float px = Float.intBitsToFloat(v[k * size]), py = Float.intBitsToFloat(v[k * size + 1]), pz = Float.intBitsToFloat(v[k * size + 2]);
            int sx = f.getAxis() == Direction.Axis.X ? 0 : px > .5F ? 1 : -1, sy = f.getAxis() == Direction.Axis.Y ? 0 : py > .5F ? 1 : -1, sz = f.getAxis() == Direction.Axis.Z ? 0 : pz > .5F ? 1 : -1;
            float lit = this.lit(light, look, ox, oy, oz), sum = Math.max(lit, 0), cnt = 1;
            int dark = 0;
            boolean fa, fb;
            int[][] by = sx == 0 ? new int[][] {{0, sy, 0}, {0, 0, sz}} : sy == 0 ? new int[][] {{sx, 0, 0}, {0, 0, sz}} : new int[][] {{sx, 0, 0}, {0, sy, 0}};
            fa = this.full(look, ox + by[0][0], oy + by[0][1], oz + by[0][2]);
            fb = this.full(look, ox + by[1][0], oy + by[1][1], oz + by[1][2]);
            boolean fc = this.full(look, ox + sx, oy + sy, oz + sz);
            if (!fa) {
                sum += this.lit(light, look, ox + by[0][0], oy + by[0][1], oz + by[0][2]);
                cnt++;
            }
            if (!fb) {
                sum += this.lit(light, look, ox + by[1][0], oy + by[1][1], oz + by[1][2]);
                cnt++;
            }
            if (!fc) {
                sum += this.lit(light, look, ox + sx, oy + sy, oz + sz);
                cnt++;
            }
            if (whole) {
                dark = fa && fb ? 3 : (fa ? 1 : 0) + (fb ? 1 : 0) + (fc ? 1 : 0);
            }
            float g = glow(Math.max(l.lamp, Math.max(Math.max(sum / cnt, lit * 0.8F), l.full ? 0 : light[me]))) * (0.55F + 0.45F * sh), day = sh * (1 - 0.17F * dark);
            c[0] = cl(tr * (day * amb[0] + g * lampC[0]));
            c[1] = cl(tg * (day * amb[1] + g * lampC[1]));
            c[2] = cl(tb * (day * amb[2] + g * lampC[2]));
            to.addVertex(x + px, y + py, z + pz).setColor(c[0], c[1], c[2], 1F).setUv(Float.intBitsToFloat(v[k * size + 4]), Float.intBitsToFloat(v[k * size + 5])).setLight(0xF000F0).setNormal(f.getStepX(), f.getStepY(), f.getStepZ());
        }
    }

    private boolean full(Look[] look, int x, int y, int z) {
        int i = this.i(x, y, z);
        return i >= 0 && look[this.at[i] & 0xFFFF] != null && look[this.at[i] & 0xFFFF].full;
    }

    private float lit(byte[] light, Look[] look, int x, int y, int z) {
        int i = this.i(x, y, z);
        return i < 0 ? 0 : light[i];
    }
}
