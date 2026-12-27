package jp.oror.reborn.fx.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.io.IOException;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import jp.oror.reborn.movie.Cast;
import jp.oror.reborn.movie.client.MovieClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;

/**
 * (r117, the user: "最新のMODのエフェクトやムービーとかも調べてみて　桁違いだから") What the newest mods do that ours did not: the stage of a great art is as large as the heavens, and it is reckoned on the spot, not painted. Fourteen
 * skies of our own (shaders/core/oror_cosmos_a, _b; made from tools/fx/cosmos), and to each god and hero one of them in its colours. Shown in two ways: as a shot of a film (the whole picture, one movement of the camera, at a part of the
 * window's size), and laid on a dome round the world or round a domain (a picture of the whole sky, of which a sixth is drawn in each frame: so it costs little for as long as it stands).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class Cosmos {
    private static final int HOLE = 0, WORLD = 1, ECLIPSE = 2, WHEEL = 3, STAR = 4, MOON = 5, HALL = 10, CRADLE = 11, STORM = 12, LIGHTS = 13, TREE = 14, DEEP = 15, MIRRORS = 16, ROAD = 17;
    private static final int WIDE = 1536, HIGH = 768, PARTS = 6;
    static ShaderInstance bodies, places, lay;

    /** Which sky is whose. */
    private record Of(int scene, float seed) {
    }

    private static final Map<String, Of> WHOSE = new HashMap<>();

    private static void a(int scene, String... who) {
        float n = 1;
        for (String w : who) {
            WHOSE.put(w, new Of(scene, n));
            n += 1.7F;
        }
    }

    static {
        a(HOLE, "ouroboros", "forbidden_arcana");
        a(WORLD, "kokuhaku", "hakyoku", "kurma");
        a(ECLIPSE, "taika", "brutality", "fallen_savior");
        a(WHEEL, "elseria", "savior", "arcana");
        a(STAR, "tenki", "ferdinand", "hephaistos");
        a(MOON, "lucifara", "angra_mainyu", "cursed_love");
        a(HALL, "riha", "villager_king", "mary_sue", "innocence");
        a(CRADLE, "magna_mater", "chaos", "demiurgos");
        a(STORM, "mels", "huang_linghua", "azazel");
        a(LIGHTS, "nun", "miyohime", "shinra");
        a(TREE, "yggdrasil", "gokuka", "eomaia", "sweet_pact");
        a(DEEP, "enkou", "bahamut");
        a(MIRRORS, "berit", "merlinus", "nortia", "ain_sof_aur");
        a(ROAD, "teia", "valeria", "relentless_research");
    }

    private Cosmos() {
    }

    /** (the user: "ムービーはオリジナルで", "なんか違くね", "マイクラらしさが無い") These skies are not shown any more: the films are played with real blocks (movie/client/stage). */
    private static final boolean SHOWN = false;

    public static boolean ready() {
        return SHOWN && bodies != null && places != null && lay != null && Minecraft.getInstance().options.screenEffectScale().get() > 0.01;
    }

    public static boolean has(String who) {
        return SHOWN && WHOSE.containsKey(who);
    }

    // ------------------------------------------------------------------------------------- one drawing of one sky
    private static float f(double x) {
        return (float) x;
    }

    private static void three(ShaderInstance s, String n, Vec3 v) {
        s.safeGetUniform(n).set(f(v.x), f(v.y), f(v.z));
    }

    private static void colour(ShaderInstance s, String n, int rgb, float w) {
        // (what is nearly black gives no light)
        float r = (rgb >> 16 & 255) / 255F, g = (rgb >> 8 & 255) / 255F, b = (rgb & 255) / 255F, most = Math.max(r, Math.max(g, b)), up = most < 0.5F ? 0.5F / Math.max(0.05F, most) : 1;
        s.safeGetUniform(n).set(Math.min(1, r * up), Math.min(1, g * up), Math.min(1, b * up), w);
    }

    private static ShaderInstance set(String who, float age, Vec3 at, Vec3 x, Vec3 y, Vec3 z, float lens, float shape) {
        Of o = WHOSE.getOrDefault(who, new Of(WHEEL, 1));
        Cast.Role r = Cast.of(who);
        ShaderInstance s = o.scene < 10 ? bodies : places;
        s.safeGetUniform("Kind").set((float) (o.scene % 10));
        s.safeGetUniform("Clock").set(Strike.clock(Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(false)) % 600F);
        s.safeGetUniform("Age").set(Mth.clamp(age, 0, 1));
        s.safeGetUniform("Seed").set(o.seed);
        colour(s, "Tint", r == null ? 0xFFE0A0 : r.c0(), 1);
        colour(s, "Other", r == null ? 0x8AA0FF : r.c1(), 0);
        three(s, "CamP", at);
        three(s, "CamX", x);
        three(s, "CamY", y);
        three(s, "CamZ", z);
        s.safeGetUniform("Lens").set(lens, shape);
        return s;
    }

    private static void sheet(ShaderInstance s) {
        RenderSystem.setShader(() -> s);
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        b.addVertex(-1, -1, 0).setUv(0, 0);
        b.addVertex(1, -1, 0).setUv(1, 0);
        b.addVertex(1, 1, 0).setUv(1, 1);
        b.addVertex(-1, 1, 0).setUv(0, 1);
        BufferUploader.drawWithShader(b.buildOrThrow());
    }

    // ------------------------------------------------------------------------------------- a shot of a film
    /** u: how far the shot is (0..1); come, broken: how it opens and how it breaks; white; much: how much of it covers the picture. */
    public record Shot(String who, float u, float come, float broken, float white, float much) {
    }

    /** Where the eye is, whither it looks, how it leans, how wide it sees: one movement without a cut, that is quick at both ends. */
    private static double[] eye(int scene, double u) {
        double k = u * u * (3 - 2 * u), in = Math.pow(1 - u, 3), rush = Math.pow(Math.max(0, (u - 0.82) / 0.18), 2.4), s = Math.sin(u * 2.2);
        return switch (scene) {
            case HOLE -> new double[] {-9 + 6.2 * k + 2.4 * rush, 0.5 + 1.5 * Math.sin(k * 2.4) * (1 - rush), -19 * in - 12.5 + 4.6 * k + 5 * rush, 0, 0.1, 0, -14 + 20 * k, 46 + 34 * rush};
            case WORLD -> new double[] {1.5 - 0.6 * k, 0.15 + 0.35 * k, -1.35 - 2.5 * k + 0.6 * in, 0.5 * in, 0.2 * in, 0, 12 - 16 * k, 50 + 26 * rush};
            case ECLIPSE -> new double[] {0, 0, 0, 0.10 * in, 0.03 * s, 1, 5 - 9 * k, 40 + 26 * k - 22 * rush};
            case WHEEL -> new double[] {-2 - 5 * in - 3 * (1 - k), 1.5 + 5 * in + 1.6 * (1 - k) - 0.9 * rush, -6.5 - 11 * in - 5 * (1 - k) + 4 * rush, 0, -0.3 + 0.3 * k, 0, 18 - 26 * k, 48 + 40 * rush};
            case STAR -> new double[] {-1.8 + 2.4 * k, 0.9 - 0.8 * k, -2.7 - 2.6 * in - 1.2 * (1 - k) + 1.0 * rush, 0.35 * (1 - rush), 0, 0, -8 + 14 * k, 48 + 26 * rush};
            case MOON -> new double[] {0, 7.5 * in + 0.7 + 0.5 * k, -26 * in - 5 + 4 * k, 0, 7.5 * in + 2.0 + 1.9 * k, 7 - 26 * in, 9 * in, 64 - 20 * k};
            case HALL -> new double[] {0.25 * s, 1.1 + 1.5 * k, -24 + 26 * k + 9 * rush, 0.2 * s, 2.4 + 1.6 * Math.sin(k * 3.1), 12 + 26 * k + 9 * rush, -7 + 10 * k, 66 + 26 * rush};
            case CRADLE -> new double[] {-0.9 + 1.3 * k, 0.25 - 0.3 * k, -3.6 + 5.2 * k + 1.6 * rush, -0.5 + 0.6 * k, 0.1, 9, -9 + 14 * k, 62 + 26 * rush};
            case STORM -> new double[] {-1.4 + 1.8 * k, 0.5 + 2.4 * k, -3 + 4 * k, 0.5, 1.4 + 1.9 * k, 14, 9 - 11 * k, 70 - 8 * k};
            case LIGHTS -> new double[] {-1 + 2 * k, 0.6 + 0.8 * k, -7 + 9 * k, 0.5 * s, 2.2 + 2.6 * k, 12, -8 + 11 * k, 78};
            case TREE -> new double[] {Math.sin(-0.7 + 1.0 * k) * (13 - 4.4 * k), 0.4 + 2.6 * k, -Math.cos(-0.7 + 1.0 * k) * (13 - 4.4 * k), 0, 2.2 + 2.6 * k, 0, 5 - 8 * k, 58 + 20 * rush};
            case DEEP -> new double[] {0, -0.4 - 1.2 * k, 0, 0.6 * s, 2.4, 1.6 + 0.8 * k, 30 * k - 12, 84 - 14 * k};
            case MIRRORS -> new double[] {0.6 * s, 0, 0, 0, 0, 1, -40 + 75 * k, 74 + 26 * rush};
            default -> new double[] {0, 0, 0, 0.05 * s, 0.02, 1, -30 + 60 * k, 78 + 26 * rush};
        };
    }

    private static RenderTarget small;
    private static int held;
    private static float part = 0.5F;

    @SubscribeEvent
    public static void see(RenderLevelStageEvent e) {
        if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_SKY) {
            heavens(e);
            return;
        }
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_LEVEL) {
            return;
        }
        Shot k = MovieClient.shot(e.getPartialTick().getGameTimeDeltaPartialTick(false));
        if (k == null || !ready()) {
            held = 0;
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        RenderTarget main = mc.getMainRenderTarget();
        if (held++ == 0) {                                              // (as large as this machine draws with ease)
            int fps = mc.getFps();
            part = fps >= 100 ? 0.75F : fps >= 45 ? 0.55F : 0.38F;
        }
        int w = Math.max(64, (int) (main.width * part)), h = Math.max(36, (int) (main.height * part));
        if (small == null || small.width != w || small.height != h) {
            if (small != null) {
                small.destroyBuffers();
            }
            small = new TextureTarget(w, h, false, Minecraft.ON_OSX);
            small.setFilterMode(GL11.GL_LINEAR);
        }
        Of o = WHOSE.getOrDefault(k.who, new Of(WHEEL, 1));
        double[] q = eye(o.scene, Mth.clamp(k.u, 0, 1));
        Vec3 at = new Vec3(q[0], q[1], q[2]), z = new Vec3(q[3], q[4], q[5]).subtract(at).normalize(), x = z.cross(new Vec3(0, 1, 0)).normalize(), y = x.cross(z);
        double a = Math.toRadians(q[6]);
        Vec3 x2 = x.scale(Math.cos(a)).add(y.scale(Math.sin(a))), y2 = y.scale(Math.cos(a)).subtract(x.scale(Math.sin(a)));
        float shape = main.width / (float) main.height;
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableBlend();
        RenderSystem.disableCull();
        small.bindWrite(true);
        sheet(set(k.who, k.u, at, x2, y2, z, f(Math.tan(Math.toRadians(q[7]) / 2)), shape));
        main.bindWrite(true);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        lay.setSampler("Sky", small.getColorTextureId());
        lay.safeGetUniform("Come").set(k.come, k.broken, k.white, k.much);
        lay.safeGetUniform("Eye").set(0.5F, 0.5F, shape, o.seed);
        Cast.Role r = Cast.of(k.who);
        colour(lay, "Tint", r == null ? 0xFFFFFF : r.c0(), 1);
        sheet(lay);
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
    }

    // ------------------------------------------------------------------------------------- the whole sky, for a dome
    private static final class Dome {
        RenderTarget shown, made;
        int at;
        boolean whole;
        long used;

        void free() {
            if (this.shown != null) {
                this.shown.destroyBuffers();
                this.made.destroyBuffers();
            }
        }
    }

    private static final Map<String, Dome> DOMES = new LinkedHashMap<>();

    /** Where the thing itself stands in the sky: how high (degrees), from where it is seen, whither that eye looks. */
    private static double[] stand(int scene) {
        return switch (scene) {
            case HOLE -> new double[] {36, -2.4, 1.5, -9, 0, 0, 0};
            case WORLD -> new double[] {36, 0.7, 0.3, -2.3, 0, 0, 0};
            case ECLIPSE -> new double[] {38, 0, 0, 0, 0, 0, 1};
            case WHEEL -> new double[] {44, -3, 4.4, -10, 0, -0.3, 0};
            case STAR -> new double[] {34, 0, 0.3, -3.0, 0, 0, 0};
            case MOON -> new double[] {0, 0, 1.1, -2, 0, 1.1, 10};
            case CRADLE -> new double[] {24, 0, 0, 0, 0, 0, 1};
            case STORM -> new double[] {0, 0, 2.3, 0, 0, 2.3, 10};
            case TREE -> new double[] {0, 0, 1.4, -8.5, 0, 1.4, 0};
            case DEEP -> new double[] {0, 0, -1, 0, 0, -1, 10};
            case MIRRORS, ROAD -> new double[] {40, 0, 0, 0, 0, 0, 1};
            default -> new double[] {0, 0, 2.0, 0, 0, 2.0, 10};
        };
    }

    /** The picture of that one's whole sky as it is now (drawn on by a sixth), or -1 while there is none. Called once in a frame for each that is to be seen. yaw: the way in which the thing itself stands. */
    public static int dome(String who, float yaw, float age) {
        if (!ready()) {
            return -1;
        }
        Minecraft mc = Minecraft.getInstance();
        long now = mc.level == null ? 0 : mc.level.getGameTime();
        Dome d = DOMES.computeIfAbsent(who, k -> new Dome());
        d.used = now;
        DOMES.entrySet().removeIf(x -> {
            boolean old = Math.abs(now - x.getValue().used) > 60;
            if (old) {
                x.getValue().free();
            }
            return old;
        });
        if (d.shown == null) {
            d.shown = new TextureTarget(WIDE, HIGH, false, Minecraft.ON_OSX);
            d.made = new TextureTarget(WIDE, HIGH, false, Minecraft.ON_OSX);
            d.shown.setFilterMode(GL11.GL_LINEAR);
            d.made.setFilterMode(GL11.GL_LINEAR);
        }
        Of o = WHOSE.getOrDefault(who, new Of(WHEEL, 1));
        double[] q = stand(o.scene);
        double h = Math.toRadians(q[0]), w = Math.toRadians(yaw);
        Vec3 up = new Vec3(0, 1, 0), way = new Vec3(-Math.sin(w), 0, Math.cos(w)), fz = way.scale(Math.cos(h)).add(up.scale(Math.sin(h))), fy = up.scale(Math.cos(h)).subtract(way.scale(Math.sin(h))), fx = way.cross(up);
        Vec3 at = new Vec3(q[1], q[2], q[3]), cz = new Vec3(q[4], q[5], q[6]).subtract(at).normalize(), cx = cz.cross(up).normalize(), cy = cx.cross(cz);
        // what the world's own axes are in the scene
        Vec3 ix = cx.scale(fx.x).add(cy.scale(fy.x)).add(cz.scale(fz.x)), iy = cx.scale(fx.y).add(cy.scale(fy.y)).add(cz.scale(fz.y)), iz = cx.scale(fx.z).add(cy.scale(fy.z)).add(cz.scale(fz.z));
        RenderTarget main = mc.getMainRenderTarget();
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableBlend();
        RenderSystem.disableCull();
        d.made.bindWrite(true);
        int parts = d.whole ? 1 : 3;                                    // (the first one quickly)
        for (int i = 0; i < parts && d.at < PARTS; i++, d.at++) {
            RenderSystem.enableScissor(0, d.at * HIGH / PARTS, WIDE, HIGH / PARTS);
            sheet(set(who, age, at, ix, iy, iz, -1, 1));
        }
        RenderSystem.disableScissor();
        main.bindWrite(true);
        if (d.at >= PARTS) {
            RenderTarget t = d.shown;
            d.shown = d.made;
            d.made = t;
            d.at = 0;
            d.whole = true;
        }
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
        return d.whole ? d.shown.getColorTextureId() : -1;
    }

    // ------------------------------------------------------------------------------------- over the world
    private static final class Over {
        String who;
        double from, till;
        float yaw;
    }

    /** The skies that stand over the world now, the newest last: it comes over the one before it, and that one goes. */
    private static final java.util.List<Over> OVER = new java.util.ArrayList<>();
    private static float seen;
    private static String top = "";

    /** For so many ticks the sky over the world is that one's: it comes in a second and goes in two. */
    public static void heaven(String who, float delay, int ticks, float yaw) {
        var l = Minecraft.getInstance().level;
        if (l == null || !has(who)) {
            return;
        }
        double now = l.getGameTime() + delay;
        for (Over o : OVER) {
            if (o.who.equals(who) && o == OVER.get(OVER.size() - 1) && now < o.till) {
                o.till = Math.max(o.till, now + ticks);
                return;
            }
            o.till = Math.min(o.till, now + 46);
        }
        Over n = new Over();
        n.who = who;
        n.from = now;
        n.till = now + ticks;
        n.yaw = yaw;
        OVER.removeIf(o -> o.who.equals(who));
        OVER.add(n);
        while (OVER.size() > 2) {
            OVER.remove(0);
        }
    }

    private static void heavens(RenderLevelStageEvent e) {
        seen = 0;
        var l = Minecraft.getInstance().level;
        if (l == null || OVER.isEmpty()) {
            return;
        }
        double t = l.getGameTime() + e.getPartialTick().getGameTimeDeltaPartialTick(false);
        OVER.removeIf(o -> t > o.till + 2 || t < o.from - 600);
        if (jp.oror.reborn.movie.client.DomainClient.inside(e.getCamera().getPosition())) {
            return;
        }
        for (Over o : OVER) {
            float a = (float) Mth.clamp(Math.min((t - o.from) / 16, (o.till - t) / 40), 0, 1);
            int tex = t < o.from - 4 ? -1 : dome(o.who, o.yaw, f(0.30 + 0.62 * Mth.clamp((t - o.from) / Math.max(1, o.till - o.from), 0, 1)));
            if (a > 0.003F && tex >= 0) {
                dome(e, tex, a);
                seen = Math.max(seen, a);
                top = o.who;
            }
        }
    }

    private static void dome(RenderLevelStageEvent e, int tex, float alpha) {
        var st = RenderSystem.getModelViewStack();
        st.pushMatrix();
        st.identity();
        RenderSystem.applyModelViewMatrix();
        Matrix4f m = new Matrix4f(e.getModelViewMatrix());
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableCull();
        RenderSystem.setShaderColor(1, 1, 1, 1);
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, tex);
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        int A = (int) (alpha * 255), R = 40, U = 20;
        for (int i = 0; i < R; i++) {
            for (int j = 0; j < U; j++) {
                for (int c = 0; c < 4; c++) {
                    double u = (i + (c >> 1)) / (double) R, v = (j + ((c + 1 >> 1) & 1)) / (double) U, a = u * Math.PI * 2, t = v * Math.PI;
                    b.addVertex(m, f(Math.sin(t) * Math.cos(a) * 90), f(Math.cos(t) * 90), f(Math.sin(t) * Math.sin(a) * 90)).setUv(f(u), f(v)).setColor(255, 255, 255, A);
                }
            }
        }
        BufferUploader.drawWithShader(b.buildOrThrow());
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
        st.popMatrix();
        RenderSystem.applyModelViewMatrix();
    }

    /** What is far off goes into that sky's own dark. */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void far(ViewportEvent.ComputeFogColor e) {
        Cast.Role r = seen <= 0.003F ? null : Cast.of(top);
        if (r != null) {
            float k = seen * 0.9F;
            e.setRed(Mth.lerp(k, e.getRed(), 0.015F + (r.c0() >> 16 & 255) / 255F * 0.10F));
            e.setGreen(Mth.lerp(k, e.getGreen(), 0.015F + (r.c0() >> 8 & 255) / 255F * 0.10F));
            e.setBlue(Mth.lerp(k, e.getBlue(), 0.025F + (r.c0() & 255) / 255F * 0.10F));
        }
    }

    public static void clear() {
        OVER.clear();
        seen = 0;
        DOMES.values().forEach(Dome::free);
        DOMES.clear();
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_cosmos_a"), DefaultVertexFormat.POSITION_TEX), s -> bodies = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_cosmos_b"), DefaultVertexFormat.POSITION_TEX), s -> places = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_lay"), DefaultVertexFormat.POSITION_TEX), s -> lay = s);
            } catch (IOException | RuntimeException ex) {
                org.slf4j.LoggerFactory.getLogger("OROR Fx").error("the skies of the great arts", ex);
            }
        }

        private static ResourceLocation rl(String n) {
            return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", n);
        }
    }
}
