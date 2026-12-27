package jp.oror.reborn.fx.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.io.IOException;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import org.joml.Matrix4f;

/**
 * (r117, the user: "武器のモーションやエフェクトや動画は以下のMOD参考にしてみて SlashBlade: Finale Blade Sanctum") The light of the weapons, drawn anew. What was a row of eighteen flat plates is a cut with an edge: every shape here is
 * a mesh with a program of our own on it (shaders/core/oror_strike), laid down twice - first its darkness over the world, so that it stands out against a bright sky, then its light. From that mod comes the way of
 * showing, nothing else: no line of it, no picture. All shapes of a frame go to the card in two draws.
 */
public final class Strike {
    public static final int CUT = 0, CRESCENT = 1, BEAM = 2, SHOCK = 3, GLASS = 4, STAR = 5, TEAR = 6, CIRCLE = 7;
    private static final int FLOATS = 13, MOST = 60000;
    static ShaderInstance body, light, screen;

    private float[] at = new float[FLOATS * 4096];
    private int n;
    /** The eye, in the same measure as the shapes (always the origin: they are told from the camera). */
    private int kind, seed;
    private float age, power, r, g, b, a;

    /** One for a frame's shapes. */
    private static final Strike ONE = new Strike();

    private Strike() {
    }

    public static Strike begin() {
        ONE.n = 0;
        return ONE;
    }

    /** Whether the card took the programs; if not the old plates are drawn. */
    public static boolean ready() {
        return body != null && light != null;
    }

    /** What the next shape is: which, how far through its life (0..1), its own seed, its colour, how much of it, how strong its light. */
    public Strike of(int kind, float age, long seed, int rgb, float alpha, float power) {
        this.kind = kind;
        this.age = Mth.clamp(age, 0F, 1F);
        this.seed = (int) Math.floorMod(seed, 97L);
        this.r = (rgb >> 16 & 255) / 255F;
        this.g = (rgb >> 8 & 255) / 255F;
        this.b = (rgb & 255) / 255F;
        // (a colour of the character's that is nearly black would give no light at all)
        float most = Math.max(this.r, Math.max(this.g, this.b));
        if (most < 0.55F) {
            float up = 0.55F / Math.max(0.05F, most);
            this.r = Math.min(1F, this.r * up + 0.04F);
            this.g = Math.min(1F, this.g * up + 0.04F);
            this.b = Math.min(1F, this.b * up + 0.04F);
        }
        this.a = Mth.clamp(alpha, 0F, 1F);
        this.power = power;
        return this;
    }

    private void v(Vec3 p, float u, float w) {
        if (this.n >= MOST * FLOATS) {
            return;
        }
        if (this.n + FLOATS > this.at.length) {
            this.at = java.util.Arrays.copyOf(this.at, this.at.length * 2);
        }
        float[] t = this.at;
        int i = this.n;
        t[i] = (float) p.x;
        t[i + 1] = (float) p.y;
        t[i + 2] = (float) p.z;
        t[i + 3] = this.r;
        t[i + 4] = this.g;
        t[i + 5] = this.b;
        t[i + 6] = this.a;
        t[i + 7] = u;
        t[i + 8] = w;
        t[i + 9] = this.age;
        t[i + 10] = this.seed;
        t[i + 11] = this.kind;
        t[i + 12] = this.power;
        this.n += FLOATS;
    }

    public void quad(Vec3 a, float ua, float va, Vec3 b, float ub, float vb, Vec3 c, float uc, float vc, Vec3 d, float ud, float vd) {
        v(a, ua, va);
        v(b, ub, vb);
        v(c, uc, vc);
        v(d, ud, vd);
    }

    // ------------------------------------------------------------------------------------------------------- the meshes
    /** A cut round c: its middle toward f, its way along s; a cone's band, so that he who strikes sees its face too. */
    public void cut(Vec3 c, Vec3 f, Vec3 s, double radius, double width, double from, double to, double lift) {
        Vec3 n = f.cross(s).normalize();
        if (n.dot(c) > 0) {                                             // (toward the eye, which is the origin)
            n = n.scale(-1);
        }
        int parts = 40;
        double in = Math.sqrt(Math.max(0, 1 - lift * lift));
        Vec3 pi = null, po = null;
        for (int i = 0; i <= parts; i++) {
            double t = i / (double) parts, a = from + (to - from) * t, w = width * (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(Math.min(1, t * 1.15) * Math.PI)));
            Vec3 d = f.scale(Math.cos(a)).add(s.scale(Math.sin(a)));
            Vec3 o = c.add(d.scale(radius)), q = c.add(d.scale(radius - w * in)).add(n.scale(w * lift));
            if (pi != null) {
                float u0 = (float) ((i - 1) / (double) parts), u1 = (float) t;
                quad(pi, u0, 0, po, u0, 1, o, u1, 1, q, u1, 0);
            }
            pi = q;
            po = o;
        }
    }

    /**
     * Time taken back (there was a clock face with hands here; no clocks): the cuts that were made come again out of the air the wrong way round, wind themselves in, each on its own slant, and close to a point.
     * c: relative to the eye; age: 0 to 1.
     */
    public void rewind(Vec3 c, double r, float age, long seed, int rgb, float alpha) {
        double in = 1 - Math.pow(age, 1.7);
        for (int i = 0; i < 5; i++) {
            double way = seed % 7 + i * 1.257, slant = 0.25 + 0.32 * (i % 3);
            Vec3 f = new Vec3(Math.cos(way) * Math.cos(slant), Math.sin(slant), Math.sin(way) * Math.cos(slant)), s = new Vec3(-Math.sin(way), 0, Math.cos(way));
            double turn = -5.2 * age - i * 0.9, q = r * (0.25 + in * (0.75 + 0.16 * i));
            of(CUT, Math.max(0.12F, 0.9F - age * 0.8F), seed + i, rgb, alpha, 1F).cut(c, f, s, q, q * 0.5, turn + 1.5, turn - 1.5, 0.35);
        }
        if (age > 0.72F) {
            of(STAR, (age - 0.72F) / 0.28F, seed, rgb, alpha, 1.1F).facing(c, r * 0.9);
        }
    }

    /** Along a way already known: its inner line and its outer. */
    public void strip(Vec3[] in, Vec3[] out, Vec3 less) {
        int parts = in.length - 1;
        for (int i = 0; i < parts; i++) {
            float u0 = i / (float) parts, u1 = (i + 1F) / parts;
            quad(in[i].subtract(less), u0, 0, out[i].subtract(less), u0, 1, out[i + 1].subtract(less), u1, 1, in[i + 1].subtract(less), u1, 0);
        }
    }

    /** From a to b, its breadth to the eye; u in blocks. */
    public void beam(Vec3 a, Vec3 b, double width) {
        Vec3 d = b.subtract(a);
        double len = d.length();
        if (len < 1.0E-3) {
            return;
        }
        d = d.scale(1 / len);
        int parts = Mth.clamp((int) (len / 4), 1, 24);
        Vec3 p0 = null, q0 = null;
        for (int i = 0; i <= parts; i++) {
            Vec3 m = a.add(d.scale(len * i / parts)), s = d.cross(m);
            s = s.lengthSqr() < 1.0E-6 ? new Vec3(0, 1, 0) : s.normalize();
            Vec3 p = m.add(s.scale(width * 0.5)), q = m.subtract(s.scale(width * 0.5));
            if (p0 != null) {
                float u0 = (float) (len * (i - 1) / parts), u1 = (float) (len * i / parts);
                quad(p0, u0, 0, q0, u0, 1, q, u1, 1, p, u1, 0);
            }
            p0 = p;
            q0 = q;
        }
    }

    /** A ring in the plane of u and v, its outer edge at the radius. */
    public void ring(Vec3 c, Vec3 u, Vec3 v, double radius, double width) {
        int parts = Mth.clamp((int) (radius * 9), 28, 96);
        Vec3 n = u.cross(v).scale(0.04);
        Vec3 pi = null, po = null;
        for (int i = 0; i <= parts; i++) {
            double a = Math.PI * 2 * i / parts;
            Vec3 d = u.scale(Math.cos(a)).add(v.scale(Math.sin(a)));
            Vec3 q = c.add(d.scale(Math.max(0, radius - width))), o = c.add(d.scale(radius)).add(n);
            if (pi != null) {
                quad(pi, (i - 1F) / parts, 0, po, (i - 1F) / parts, 1, o, (float) i / parts, 1, q, (float) i / parts, 0);
            }
            pi = q;
            po = o;
        }
    }

    /** A plate in the plane of u and v, r blocks to each side. */
    public void plate(Vec3 c, Vec3 u, Vec3 v, double r) {
        Vec3 x = u.scale(r), y = v.scale(r);
        quad(c.subtract(x).subtract(y), 0, 0, c.add(x).subtract(y), 1, 0, c.add(x).add(y), 1, 1, c.subtract(x).add(y), 0, 1);
    }

    /** The same turned to the eye. */
    public void facing(Vec3 c, double r) {
        Vec3 d = c.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : c.normalize(), s = d.cross(new Vec3(0, 1, 0));
        s = s.lengthSqr() < 1.0E-4 ? new Vec3(1, 0, 0) : s.normalize();
        plate(c, s, s.cross(d).normalize(), r);
    }

    /** A tear from a to b, so wide. */
    public void tear(Vec3 a, Vec3 b, double width) {
        Vec3 d = b.subtract(a), s = d.cross(a.add(b).scale(0.5));
        s = s.lengthSqr() < 1.0E-6 ? new Vec3(0, 1, 0) : s.normalize();
        Vec3 w = s.scale(width * 0.5);
        int parts = 24;
        for (int i = 0; i < parts; i++) {
            float u0 = i / (float) parts, u1 = (i + 1F) / parts;
            Vec3 p = a.add(d.scale(u0)), q = a.add(d.scale(u1));
            quad(p.subtract(w), u0, 0, p.add(w), u0, 1, q.add(w), u1, 1, q.subtract(w), u1, 0);
        }
    }

    /** Splinters that fly from there. */
    public void shards(Vec3 c, double reach, int many, float age, long seed, int rgb, float alpha) {
        java.util.Random q = new java.util.Random(seed);
        double go = 1 - Math.pow(1 - Math.min(1, age * 1.1), 2.5);
        for (int i = 0; i < many; i++) {
            Vec3 d = new Vec3(q.nextGaussian(), q.nextGaussian() * 0.8, q.nextGaussian()).normalize();
            double far = reach * (0.35 + 0.65 * q.nextDouble()) * go, turn = q.nextDouble() * 6 + age * (4 + 6 * q.nextDouble()), size = reach * (0.025 + 0.055 * q.nextDouble());
            Vec3 p = c.add(d.scale(far)).add(0, -1.6 * age * age * reach * 0.2, 0);
            Vec3 x = new Vec3(Math.cos(turn), Math.sin(turn * 0.7), Math.sin(turn)).normalize(), y = x.cross(d);
            y = y.lengthSqr() < 1.0E-4 ? new Vec3(0, 1, 0) : y.normalize();
            of(GLASS, age, seed + i, rgb, alpha, 1F);
            Vec3 a = x.scale(size), b = y.scale(size * (1.3 + q.nextDouble()));
            quad(p.subtract(b), 0, 0, p.add(a), 1, 0, p.add(b), 1, 1, p.subtract(a.scale(0.6)), 0, 1);
        }
    }

    // ------------------------------------------------------------------------------------------------------- to the card
    public void end(Matrix4f m, float clock) {
        if (this.n == 0 || !ready()) {
            this.n = 0;
            return;
        }
        RenderSystem.enableBlend();
        RenderSystem.disableCull();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        for (int pass = 0; pass < 2; pass++) {
            ShaderInstance s = pass == 0 ? body : light;
            if (pass == 0) {
                RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA, GlStateManager.SourceFactor.ZERO, GlStateManager.DestFactor.ONE);
            } else {
                RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE, GlStateManager.SourceFactor.ZERO, GlStateManager.DestFactor.ONE);
            }
            BufferBuilder bb = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
            float[] t = this.at;
            for (int i = 0; i < this.n; i += FLOATS) {
                bb.addVertex(m, t[i], t[i + 1], t[i + 2]).setColor(t[i + 3], t[i + 4], t[i + 5], t[i + 6]).setUv(t[i + 7], t[i + 8]).setUv1((int) (t[i + 9] * 1000), (int) t[i + 10])
                    .setUv2((int) t[i + 11], (int) (t[i + 12] * 100)).setNormal(0, 1, 0);
            }
            MeshData d = bb.build();
            if (d == null) {
                break;
            }
            final ShaderInstance use = s;
            RenderSystem.setShader(() -> use);
            if (s.getUniform("Pass") != null) {
                s.getUniform("Pass").set((float) pass);
            }
            if (s.getUniform("Clock") != null) {
                s.getUniform("Clock").set(clock);
            }
            BufferUploader.drawWithShader(d);
        }
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        this.n = 0;
    }

    /** Seconds for the programs to move by; it starts over before it is too large to be exact. */
    public static float clock(float partial) {
        var l = Minecraft.getInstance().level;
        return l == null ? 0 : ((l.getGameTime() % 24000) + partial) / 20F;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_strike_body"), DefaultVertexFormat.NEW_ENTITY), s -> body = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_strike_light"), DefaultVertexFormat.NEW_ENTITY), s -> light = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_screen"), DefaultVertexFormat.POSITION_TEX), s -> screen = s);
            } catch (IOException | RuntimeException ex) {
                org.slf4j.LoggerFactory.getLogger("OROR Fx").error("the weapons' light", ex);
            }
        }

        private static ResourceLocation rl(String n) {
            return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", n);
        }
    }
}
