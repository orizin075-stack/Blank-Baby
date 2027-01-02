package jp.oror.reborn.metro.client;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.ByteBuffer;
import java.nio.IntBuffer;
import java.nio.charset.StandardCharsets;
import jp.oror.reborn.metro.FarCity;
import jp.oror.reborn.metro.Metro;
import jp.oror.reborn.metro.MetroPlan;
import net.minecraft.client.GraphicsStatus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Matrix4f;
import org.joml.Vector4f;
import org.lwjgl.PointerBuffer;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL20;
import org.lwjgl.opengl.GL32;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r118, the user: "ラスベガス参考にして作り直して") The great cities past the last loaded chunk: {@link FarCity} drawn behind the world, with its lamps and the haze between, wherever the real blocks are not there (yet); and the glow of the city on the
 * lower sky. Reckoned beside the game when one comes there (a second or two), thirty megabytes of the card's memory while one stays, a few dozen calls to draw.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class MetroFar {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    /** Pieces to one call: their corners' numbers fit in two bytes. */
    private static final int RUN = 16383, WIDE = 12;
    static ShaderInstance shader;
    /** (the measuring of frames: without it, and with it) */
    public static boolean on = true;

    /** The haze: how much of it to a thousand blocks; the glow at the foot of the sky, and above it. */
    private record Air(float thick, int low, int high) {
    }

    private static Air air(Metro m) {
        return switch (m) {
            case JACKPOT -> new Air(.42F, 0x6A3A5C, 0x1C1238);
            case PURGATORY -> new Air(.62F, 0x7A2410, 0x1C0503);
            case TERMINUS -> new Air(.36F, 0x45307A, 0x100A24);
        };
    }

    /** What was reckoned stands for so many blocks of the eye's way, and for so much (a sine) of its turning. */
    private static final float STEP = 4, TURN = .03F;
    /** (the measures) How often it was reckoned anew. */
    public static int reckoned;

    private static final class City {
        final Metro of;
        volatile FarCity far, wide;
        volatile ByteBuffer ready;
        volatile boolean dead;
        int vao, vbo, ibo, tiles, half;
        boolean[] near, left;
        /** For how many looks a tile has been drawn above its ground only. */
        byte[] wait;
        /** What is drawn in one call: how many corners, from which piece on. */
        IntBuffer much, from;
        PointerBuffer none;
        long looked = -100;
        /** As it was when what is drawn was last reckoned: how the eye looked and where it was, whether the world's own ground has changed since; and what came of it. */
        final float[] planes = new float[16];
        Vec3 from0 = Vec3.ZERO;
        boolean anew = true;
        int runs, quads;

        boolean stale(Vec3 eye) {
            if (this.anew || this.much == null && this.runs > 0 || eye.distanceToSqr(this.from0) > STEP * STEP * .5F) {
                return true;
            }
            for (int i = 0; i < 16; i++) {
                if (Math.abs(this.planes[i] - PLANES[i]) > (i % 4 == 3 ? STEP * .3F : TURN * .55F)) {
                    return true;
                }
            }
            return false;
        }

        City(Metro of) {
            this.of = of;
        }

        void close() {
            this.dead = true;
            if (this.vao != 0) {
                GlStateManager._glDeleteVertexArrays(this.vao);
                GlStateManager._glDeleteBuffers(this.vbo);
                GlStateManager._glDeleteBuffers(this.ibo);
                this.vao = 0;
            }
            room(0);
            ByteBuffer b = this.ready;
            this.ready = null;
            if (b != null) {
                MemoryUtil.memFree(b);
            }
        }

        void room(int n) {
            if (this.much != null && (n == 0 || this.much.capacity() < n)) {
                MemoryUtil.memFree(this.much);
                MemoryUtil.memFree(this.from);
                MemoryUtil.memFree(this.none);
                this.much = null;
            }
            if (n > 0 && this.much == null) {
                int m = n + n / 2;
                this.much = MemoryUtil.memAllocInt(m);
                this.from = MemoryUtil.memAllocInt(m);
                this.none = MemoryUtil.memCallocPointer(m);
            }
        }
    }

    private static City city;
    /** (the checks) Pieces and runs of the last picture. */
    public static int drawn, calls;
    private static final float[] PLANES = new float[16];

    private MetroFar() {
    }

    // ------------------------------------------------------------------------------------- reckoned beside the game
    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        ClientLevel l = Minecraft.getInstance().level;
        Metro m = l == null ? null : of(l);
        if (city != null && city.of != m) {
            City c = city;
            city = null;
            c.close();
        }
        if (m == null || shader == null) {
            return;
        }
        if (city == null) {
            City c = city = new City(m);
            boolean plain = Minecraft.getInstance().options.graphicsMode().get() == GraphicsStatus.FAST;
            Thread t = new Thread(() -> reckon(c, plain), "OROR far city");
            t.setDaemon(true);
            t.setPriority(Thread.MIN_PRIORITY + 1);
            t.start();
        }
        if (city.vao != 0 && l.getGameTime() - city.looked >= 10) {
            look(city, l);
        }
    }

    private static Metro of(ClientLevel l) {
        ResourceLocation at = l.dimension().location();
        if (at.getNamespace().equals("oror_supreme_bosses")) {
            for (Metro m : Metro.values()) {
                if (m.id.equals(at.getPath())) {
                    return m;
                }
            }
        }
        return null;
    }

    private static void reckon(City c, boolean plain) {
        long t0 = System.nanoTime();
        try {
            MetroPlan p = MetroPlan.of(c.of.id);
            JsonObject table;
            try (InputStream in = MetroFar.class.getResourceAsStream("/assets/oror_supreme_bosses/metro_far.json")) {
                table = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            }
            int n = p.blocks();
            int[] rgb = new int[n];
            byte[] light = new byte[n];
            boolean[] clear = new boolean[n];
            for (int i = 0; i < n; i++) {
                BlockState s = p.state(0, i);
                String name = BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
                rgb[i] = table.has(name) ? Integer.parseInt(table.get(name).getAsString(), 16) : 0x808080;
                light[i] = (byte) s.getLightEmission();
                clear[i] = name.contains("glass") || name.equals("water") || name.endsWith("ice");
            }
            float[] dusk = switch (c.of) {
                case JACKPOT -> new float[] {.17F, .15F, .25F};
                case PURGATORY -> new float[] {.46F, .28F, .23F};
                case TERMINUS -> new float[] {.38F, .33F, .47F};
            }, lamp = switch (c.of) {
                case JACKPOT -> new float[] {1F, .88F, .70F};
                case PURGATORY -> new float[] {1F, .62F, .34F};
                case TERMINUS -> new float[] {.86F, .74F, 1F};
            };
            FarCity f = new FarCity(p.half, rgb, light, clear, dusk, lamp, 1), g = new FarCity(p.half, rgb, light, clear, dusk, lamp, 2);
            f.floor = g.floor = c.of == Metro.JACKPOT ? 90 : -4096;
            f.low = g.low = plain ? 16 : 0;
            f.reach = g.reach = plain ? 300 : 560;
            f.face = g.face = c.of == Metro.JACKPOT ? 100 : c.of == Metro.PURGATORY ? 150 : 170;
            int[] places = p.placed();
            int was = -1;
            FarCity.Shape shape = null, rough = null;
            for (int i = 0; i < places.length && !c.dead; i += 5) {     // (they lie in the order of their drawings)
                if (places[i] != was) {
                    MetroPlan.Drawing d = p.read(was = places[i]);
                    shape = f.shape(d.w(), d.h(), d.d(), d.cells());
                    rough = g.shape(d.w(), d.h(), d.d(), d.cells());
                }
                f.place(shape, places[i + 1], places[i + 2], places[i + 3], places[i + 4]);
                g.place(rough, places[i + 1], places[i + 2], places[i + 3], places[i + 4]);
            }
            int[][] tops = p.tops(light, clear);
            FarCity.Land land = (x, z, o) -> {
                MetroPlan.Tile t = p.tile(x, z);
                int i = p.index(x, z);
                o[0] = t.h()[i];
                if (o[0] != MetroPlan.VOID) {
                    int[] top = tops[t.c()[i] & 0xffff];
                    o[0] += top[1];
                    o[1] = t.b()[i];
                    o[2] = top[0];
                    o[3] = top[2];
                }
            };
            ByteBuffer b = null;
            for (FarCity h : new FarCity[] {f, g}) {                    // (one after the other on the card)
                h.ground(land, c.of == Metro.TERMINUS);
                h.sort();
                int had = b == null ? 0 : b.capacity();
                b = MemoryUtil.memRealloc(b, had + h.count * 4 * WIDE);
                b.limit(b.capacity()).position(had);
                for (int i = 0; i < h.count; i++) {
                    corners(b, h.at[i], h.colour[i]);
                }
                h.at = null;
                h.colour = null;
            }
            b.flip();
            int count = f.count + g.count;
            c.wide = g;
            c.far = f;
            c.ready = b;
            if (c.dead) {
                c.close();
            }
            LOG.info("METRO-FAR {\"city\":\"{}\",\"pieces\":{},\"megabytes\":{},\"ms\":{}}", c.of.id, count, b.capacity() >> 20, (System.nanoTime() - t0) / 1000000);
        } catch (IOException | RuntimeException ex) {
            LOG.error("METRO-FAR {} cannot be seen from afar", c.of.id, ex);
        }
    }

    /** Four corners, so that it is seen from the side it looks to. */
    private static void corners(ByteBuffer b, long q, int c) {
        int k = FarCity.way(q), x = FarCity.x(q), y = FarCity.y(q), z = FarCity.z(q), u = FarCity.u(q), v = FarCity.v(q);
        boolean back = k == 1 || k == 3 || k == 4;
        for (int i = 0; i < 4; i++) {
            int n = back ? 3 - i : i, a = n == 1 || n == 2 ? u : 0, d = n >= 2 ? v : 0;
            b.putShort((short) (x + (k < 2 ? 0 : a))).putShort((short) (y + (k == 2 || k == 3 ? 0 : d))).putShort((short) (z + (k < 2 ? a : k < 4 ? d : 0))).putShort((short) 0);
            b.put((byte) (c >> 16)).put((byte) (c >> 8)).put((byte) c).put((byte) ((c >>> 24) * 17));
        }
    }

    // ------------------------------------------------------------------------------------- on the card
    private static void up(City c) {
        ByteBuffer b = c.ready;
        FarCity f = c.far;
        c.ready = null;
        c.half = f.half();
        c.tiles = f.tiles;
        c.near = new boolean[f.tiles * f.tiles];
        c.left = new boolean[c.near.length];
        c.wait = new byte[f.tiles * f.tiles];
        BufferUploader.invalidate();
        c.vao = GlStateManager._glGenVertexArrays();
        c.vbo = GlStateManager._glGenBuffers();
        c.ibo = GlStateManager._glGenBuffers();
        GlStateManager._glBindVertexArray(c.vao);
        GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, c.vbo);
        GlStateManager._glBufferData(GL15.GL_ARRAY_BUFFER, b, GL15.GL_STATIC_DRAW);
        GL20.glEnableVertexAttribArray(0);
        GL20.glVertexAttribPointer(0, 3, GL11.GL_SHORT, false, WIDE, 0L);
        GL20.glEnableVertexAttribArray(1);
        GL20.glVertexAttribPointer(1, 4, GL11.GL_UNSIGNED_BYTE, true, WIDE, 8L);
        ByteBuffer n = MemoryUtil.memAlloc(RUN * 12);
        for (int i = 0; i < RUN; i++) {
            int q = i * 4;
            n.putShort((short) q).putShort((short) (q + 1)).putShort((short) (q + 2)).putShort((short) (q + 2)).putShort((short) (q + 3)).putShort((short) q);
        }
        n.flip();
        GlStateManager._glBindBuffer(GL15.GL_ELEMENT_ARRAY_BUFFER, c.ibo);
        GlStateManager._glBufferData(GL15.GL_ELEMENT_ARRAY_BUFFER, n, GL15.GL_STATIC_DRAW);
        VertexBuffer.unbind();
        MemoryUtil.memFree(n);
        MemoryUtil.memFree(b);
    }

    /** Which tiles stand there in real blocks (all of their chunks are loaded, and near enough to be drawn). */
    private static void look(City c, ClientLevel l) {
        c.looked = l.getGameTime();
        Minecraft mc = Minecraft.getInstance();
        Vec3 eye = mc.gameRenderer.getMainCamera().getPosition();
        int far = mc.options.getEffectiveRenderDistance(), ex = (int) Math.floor(eye.x) >> 4, ez = (int) Math.floor(eye.z) >> 4;
        boolean[] was = c.near.clone();
        java.util.Arrays.fill(c.near, false);
        for (int t = 0; t < c.near.length; t++) {
            int x = t % c.tiles * FarCity.TILE - c.half, z = t / c.tiles * FarCity.TILE - c.half;
            if (Math.abs((x >> 4) - ex) > far + 1 || Math.abs((z >> 4) - ez) > far + 1) {
                continue;
            }
            boolean all = true;
            for (int cz = z >> 4; cz <= z + FarCity.TILE - 1 >> 4 && all; cz++) {
                for (int cx = x >> 4; cx <= x + FarCity.TILE - 1 >> 4 && all; cx++) {
                    int dx = Math.max(0, Math.abs(cx - ex) - 1), dz = Math.max(0, Math.abs(cz - ez) - 1);
                    all = dx * dx + dz * dz < far * far && l.getChunkSource().hasChunk(cx, cz);
                }
            }
            int off = Math.max(Math.abs((x + 16 >> 4) - ex), Math.abs((z + 16 >> 4) - ez));
            if (all && off > 1) {                                       // (there, and already drawn: till its ground is, the far city stands for it; r118, seen in pictures: a strip of nothing between the two)
                boolean ground = true, over = false;
                for (int k = 0; k < 4; k++) {
                    int bx = x + 8 + (k & 1) * 16, bz = z + 8 + (k >> 1) * 16;
                    ground &= drawn(mc, bx, c.of == Metro.PURGATORY ? 172 : 98, bz) || c.of == Metro.PURGATORY && (drawn(mc, bx, 198, bz) || drawn(mc, bx, 226, bz));
                    over |= drawn(mc, bx, c.of == Metro.PURGATORY ? 198 : 122, bz) || drawn(mc, bx, (int) eye.y, bz);
                }
                // (what lies hidden behind a house is never drawn at all: then, after a while, what stands over it is enough)
                c.wait[t] = (byte) (ground || !over ? 0 : Math.min(100, c.wait[t] + 1));
                all = ground || c.wait[t] > (off > 3 ? 12 : 4);
            }
            c.near[t] = all;
        }
        c.anew |= !java.util.Arrays.equals(was, c.near);
    }

    private static boolean drawn(Minecraft mc, int x, int y, int z) {
        return mc.levelRenderer.isSectionCompiled(new net.minecraft.core.BlockPos(x, y, z));
    }

    private static boolean shown() {
        return on && city != null && city.vao != 0;
    }

    /** Once all that hides the sky is drawn, the card is asked whether any of it is left (SkySeen). */
    @SubscribeEvent
    public static void ask(RenderLevelStageEvent e) {
        if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS && shown()) {
            SkySeen.ask();
        }
    }

    @SubscribeEvent
    public static void draw(RenderLevelStageEvent e) {
        City c = city;
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_SKY || c == null || shader == null) {
            return;
        }
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null || of(l) != c.of || e.getCamera().getFluidInCamera() != FogType.NONE) {
            return;
        }
        if (c.vao == 0 && c.ready != null) {
            up(c);
            look(c, l);
        }
        Vec3 eye = e.getCamera().getPosition();
        if (c.of == Metro.JACKPOT && eye.y < 84) {                      // (in the floors below the street nothing of the city is to be seen)
            return;
        }
        if (SkySeen.hidden()) {                                         // (r120: within walls, and not a speck of the sky in sight)
            calls = drawn = 0;
            return;
        }
        Air air = air(c.of);
        glow(e, air);
        if (!shown()) {
            return;
        }
        Matrix4f all = new Matrix4f(e.getProjectionMatrix()).mul(e.getModelViewMatrix());
        for (int i = 0; i < 4; i++) {
            Vector4f q = all.frustumPlane(i, new Vector4f());
            PLANES[i * 4] = q.x;
            PLANES[i * 4 + 1] = q.y;
            PLANES[i * 4 + 2] = q.z;
            PLANES[i * 4 + 3] = q.w + 1;
        }
        int n = c.runs;
        if (c.stale(eye)) {                                             // (r121, measured: this was a fourteenth of the picture's reckoning, each time anew; now it is done when one has looked aside or gone on, and a little more than is seen is kept)
            System.arraycopy(PLANES, 0, c.planes, 0, 16);
            c.from0 = eye;
            c.anew = false;
            c.far.leave(eye.x, eye.y, eye.z, c.near, c.left);
            int fine = c.far.seen(eye.x, eye.y, eye.z, PLANES, c.left, RUN, STEP, TURN);
            c.wide.leave(eye.x, eye.y, eye.z, c.near, c.left);
            n = fine + c.wide.seen(eye.x, eye.y, eye.z, PLANES, c.left, RUN, STEP, TURN);
            c.runs = n;
            c.quads = 0;
            c.room(n);
            for (int i = 0; i < n; i++) {
                FarCity f = i < fine ? c.far : c.wide;
                int k = i < fine ? i : i - fine;
                c.much.put(i, f.runs[k * 2 + 1] * 6);
                c.from.put(i, (f.runs[k * 2] + (i < fine ? 0 : c.far.count)) * 4);
                c.quads += f.runs[k * 2 + 1];
            }
            reckoned++;
        }
        calls = n;
        drawn = c.quads;
        if (n == 0) {
            return;
        }
        float[] fog = RenderSystem.getShaderFogColor();
        ShaderInstance s = shader;
        s.safeGetUniform("ModelViewMat").set(new Matrix4f(e.getModelViewMatrix()).translate((float) -eye.x, (float) -eye.y, (float) -eye.z));
        s.safeGetUniform("ProjMat").set(e.getProjectionMatrix());
        s.safeGetUniform("Haze").set(fog[0], fog[1], fog[2], air.thick / 1000F);
        s.safeGetUniform("Clock").set((l.getGameTime() % 24000 + e.getPartialTick().getGameTimeDeltaPartialTick(false)) / 20F);
        BufferUploader.invalidate();
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
        s.apply();
        GlStateManager._glBindVertexArray(c.vao);
        GL32.nglMultiDrawElementsBaseVertex(GL11.GL_TRIANGLES, MemoryUtil.memAddress(c.much), GL11.GL_UNSIGNED_SHORT, MemoryUtil.memAddress(c.none), n, MemoryUtil.memAddress(c.from));
        VertexBuffer.unbind();
        s.clear();
        RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);          // (all of it is behind the world)
    }

    /** The city's light on the lower sky (added to it: the stars stay). */
    private static void glow(RenderLevelStageEvent e, Air air) {
        Matrix4f m = new Matrix4f(e.getModelViewMatrix());
        var st = RenderSystem.getModelViewStack();
        st.pushMatrix();
        st.identity();
        RenderSystem.applyModelViewMatrix();
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.enableBlend();
        RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
        RenderSystem.setShaderColor(1, 1, 1, 1);
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        double[] at = {-.30, -.02, .05, .16, .36, .72};
        float[] much = {0F, .85F, .75F, .42F, .16F, 0F};
        for (int i = 0; i < 24; i++) {
            for (int k = 0; k + 1 < at.length; k++) {
                for (int q = 0; q < 4; q++) {
                    int r = q == 1 || q == 2 ? k + 1 : k;
                    double a = (i + (q >> 1)) * Math.PI / 12, h = Math.cos(at[r]) * 90;
                    float mix = Math.min(1, r / 3.5F);
                    int c = 0;
                    for (int w = 16; w >= 0; w -= 8) {
                        c |= Math.round((air.low >> w & 255) * (1 - mix) + (air.high >> w & 255) * mix) << w;
                    }
                    b.addVertex(m, (float) (Math.cos(a) * h), (float) (Math.sin(at[r]) * 90), (float) (Math.sin(a) * h)).setColor(c >> 16 & 255, c >> 8 & 255, c & 255, Math.round(much[r] * 255));
                }
            }
        }
        BufferUploader.drawWithShader(b.buildOrThrow());
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
        st.popMatrix();
        RenderSystem.applyModelViewMatrix();
    }

    /** With the city behind it, the last loaded chunk needs no fog before it: only as much as lies between. */
    @SubscribeEvent
    public static void fog(ViewportEvent.RenderFog e) {
        if (e.getMode() == FogRenderer.FogMode.FOG_TERRAIN && e.getType() == FogType.NONE && shown() && !e.isCanceled()) {
            e.setNearPlaneDistance(150);
            e.setFarPlaneDistance(150 + 2600 / air(city.of).thick * .42F);
            e.setCanceled(true);
        }
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
    public static final class Kept {
        private Kept() {
        }

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "oror_far"), DefaultVertexFormat.POSITION_COLOR), s -> shader = s);
            } catch (IOException | RuntimeException ex) {
                LOG.error("the far view of the great cities", ex);
            }
        }
    }
}
