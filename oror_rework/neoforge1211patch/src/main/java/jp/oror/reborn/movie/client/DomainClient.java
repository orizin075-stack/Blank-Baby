package jp.oror.reborn.movie.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import jp.oror.reborn.movie.Cast;
import jp.oror.reborn.movie.MovieNet;
import jp.oror.reborn.waza.client.WazaVisuals;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Matrix4f;

/**
 * (r113) A domain as one sees it: from outside a black sphere that closes from the ground up; from within, the sky and the
 * floor of the one it belongs to all round (textures/domains, tools/domains_art.py), the four wedges that hold it, the
 * small rings of those the law passes over; two at odds share the sky; broken, it flies apart like glass. Not a block of the
 * world is changed.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class DomainClient {
    private static final int ROUND = 48, UP = 24, OUT = 28;

    private static final class Live {
        MovieNet.Domain d;
        int age, over = -1;
        boolean shown;
    }

    private static final Map<Integer, Live> LIVE = new HashMap<>();

    private DomainClient() {
    }

    public static void clear() {
        LIVE.clear();
    }

    public static void receive(MovieNet.Domain d) {
        Live l = LIVE.computeIfAbsent(d.id(), k -> new Live());
        int was = l.d == null ? 0 : l.d.state();
        l.d = d;
        l.age = d.age();
        if (d.state() >= 3 && l.over < 0) {
            l.over = 0;
            MovieClient.shake(d.state() == 4 ? 1F : 0.4F);
        }
        if (d.state() == 1 && was == 0) {
            MovieClient.shake(0.9F);
        }
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel l = mc.level;
        if (l == null) {
            LIVE.clear();
            return;
        }
        if (LIVE.isEmpty() || mc.isPaused()) {
            return;
        }
        for (Iterator<Live> it = LIVE.values().iterator(); it.hasNext();) {
            Live v = it.next();
            v.age++;
            if (v.over >= 0 && ++v.over > OUT || v.age > v.d.life() + 200) {
                it.remove();
                continue;
            }
            Cast.Role r = Cast.of(v.d.who());
            if (r == null || v.over >= 0 || v.d.state() == 0) {
                continue;
            }
            var rnd = l.random;
            for (int i = 0; i < 4; i++) {
                double a = rnd.nextDouble() * Math.PI * 2, q = Math.sqrt(rnd.nextDouble()) * (v.d.radius() - 3);
                WazaVisuals.put(l, WazaVisuals.mote(theme(r), rnd.nextInt(64)), v.d.x() + Math.cos(a) * q, v.d.y() + rnd.nextDouble() * 9, v.d.z() + Math.sin(a) * q, 0, 0.02, 0);
            }
            if (v.age % 8 == 0) {
                for (int id : v.d.shield()) {
                    Entity x = l.getEntity(id);
                    if (x != null) {
                        WazaVisuals.ring(l.getGameTime(), x.position().add(0, 0.06, 0), 1.5F, 1.9F, 12, 0x9FF0FF, 0xFFFFFF, 0.14F);
                    }
                }
            }
        }
    }

    static WazaVisuals.Theme theme(Cast.Role r) {
        return switch (r.law()) {
            case "slash" -> WazaVisuals.Theme.SLASH;
            case "burn", "shells" -> WazaVisuals.Theme.FIRE;
            case "drown" -> WazaVisuals.Theme.WATER;
            case "freeze" -> WazaVisuals.Theme.FROST;
            case "curse", "drain", "mind" -> WazaVisuals.Theme.DARK;
            case "bind", "charm" -> WazaVisuals.Theme.NATURE;
            case "judge", "erase", "mute", "meteor" -> WazaVisuals.Theme.HOLY;
            case "gravity" -> WazaVisuals.Theme.EARTH;
            default -> WazaVisuals.Theme.MAGIC;
        };
    }

    private static ResourceLocation tex(String name) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "textures/domains/" + name + ".png");
    }

    private static Live within(Vec3 p) {
        Live best = null;
        for (Live v : LIVE.values()) {
            if (v.over < 0 && v.d.state() > 0 && p.distanceToSqr(v.d.x(), v.d.y(), v.d.z()) < v.d.radius() * v.d.radius() && (best == null || v.d.id() > best.d.id())) {
                best = v;
            }
        }
        return best;
    }

    public static boolean inside(Vec3 p) {
        return !LIVE.isEmpty() && within(p) != null;
    }

    // ------------------------------------------------------------------------------------- the sky is the domain's
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void fog(ViewportEvent.RenderFog e) {
        if (!LIVE.isEmpty() && within(e.getCamera().getPosition()) != null) {
            e.setNearPlaneDistance(90);
            e.setFarPlaneDistance(160);
            e.setCanceled(true);
        }
    }

    // ------------------------------------------------------------------------------------- drawn
    @SubscribeEvent
    public static void render(RenderLevelStageEvent e) {
        if (LIVE.isEmpty() || e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) {
            return;
        }
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) {
            return;
        }
        Vec3 cam = e.getCamera().getPosition();
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        Matrix4f m = e.getPoseStack().last().pose();
        for (Live v : LIVE.values()) {
            Cast.Role r = Cast.of(v.d.who());
            if (r != null) {
                sphere(v, r, m, cam, partial);
                if (v.d.state() != 0) {
                    floor(v, r, m, cam, partial);
                }
                if (v.over < 0 && v.d.state() > 0) {
                    wedges(l, v, r, m, cam, partial);
                }
            }
        }
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.setShaderColor(1, 1, 1, 1);
    }

    private static Live rival(Live v) {
        for (Live o : LIVE.values()) {
            if (o != v && o.d.state() == 2 && o.over < 0) {
                return o;
            }
        }
        return null;
    }

    private static void sphere(Live v, Cast.Role r, Matrix4f m, Vec3 cam, float partial) {
        MovieNet.Domain d = v.d;
        Vec3 c = new Vec3(d.x(), d.y(), d.z());
        double R = d.radius();
        boolean in = cam.distanceToSqr(c) < (R - 0.3) * (R - 0.3);
        float age = v.age + partial, over = v.over < 0 ? 0 : (v.over + partial) / OUT;
        boolean closing = d.state() == 0;
        float shut = closing ? Mth.clamp(age / 44F, 0, 1) : 1;
        boolean sky = in && !closing;
        // for a moment after it has shut all is black; then its world comes up
        float lit = sky ? Mth.clamp((age - 46) / 14F, 0, 1) : 1;
        float alpha = d.state() == 3 ? 1 - over : d.state() == 4 ? 1 - over * over : 1;
        Live rival = d.state() == 2 ? rival(v) : null;
        Vec3 toward = rival == null ? Vec3.ZERO : new Vec3(rival.d.x() - d.x(), 0, rival.d.z() - d.z()).normalize();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        // (r117) its owner's own sky, alive (fx/client/Cosmos); the painted one only where the card did not take the program
        int live = sky ? jp.oror.reborn.fx.client.Cosmos.dome(d.who(), d.turn(), 0.35F + 0.6F * Mth.clamp((age - 46) / Math.max(60F, d.life() - 46F), 0, 1)) : -1;
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        if (live >= 0) {
            RenderSystem.setShaderTexture(0, live);
        } else {
            RenderSystem.setShaderTexture(0, tex(sky ? r.sky() : "shell"));
        }
        RenderSystem.enableDepthTest();
        RenderSystem.disableCull();
        if (alpha < 0.995F) {
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
        } else {
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
        }
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        double spin = sky ? age * 0.0006 : 0;
        int A = (int) (alpha * 255), L = (int) (lit * 255);
        for (int i = 0; i < ROUND; i++) {
            for (int j = 0; j < UP; j++) {
                // j from the top; while it closes the wall stands only so high
                double v0 = (double) j / UP, v1 = (double) (j + 1) / UP;
                if (1 - v0 > shut * 1.02 && closing) {
                    continue;
                }
                double u0 = (double) i / ROUND, u1 = (double) (i + 1) / ROUND;
                Vec3 mid = dir((u0 + u1) / 2, (v0 + v1) / 2);
                if (rival != null && mid.dot(toward) > 0.02) {
                    continue;
                }
                double s = R;
                Vec3 off = Vec3.ZERO;
                double shrink = 0;
                if (d.state() == 4) {
                    // it flies apart
                    double h = Math.abs(Math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1;
                    off = mid.scale(over * (3 + 9 * h)).add(0, -over * over * (5 + 9 * h), 0);
                    shrink = over * 0.5;
                }
                double uo = live >= 0 ? 0 : spin;
                quad(b, m, c, cam, off, s, u0 + (u1 - u0) * shrink / 2, u1 - (u1 - u0) * shrink / 2, v0 + (v1 - v0) * shrink / 2, v1 - (v1 - v0) * shrink / 2, uo, L, A);
            }
        }
        draw(b);
    }

    private static Vec3 dir(double u, double v) {
        double a = u * Math.PI * 2, t = v * Math.PI;
        return new Vec3(Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a));
    }

    private static void quad(BufferBuilder b, Matrix4f m, Vec3 c, Vec3 cam, Vec3 off, double s, double u0, double u1, double v0, double v1, double uo, int lit, int alpha) {
        double[][] q = {{u0, v0}, {u0, v1}, {u1, v1}, {u1, v0}};
        for (double[] p : q) {
            Vec3 w = c.add(dir(p[0], p[1]).scale(s)).add(off).subtract(cam);
            b.addVertex(m, (float) w.x, (float) w.y, (float) w.z).setUv((float) (p[0] + uo), (float) p[1]).setColor(lit, lit, lit, alpha);
        }
    }

    private static void draw(BufferBuilder b) {
        MeshData d = b.build();
        if (d != null) {
            BufferUploader.drawWithShader(d);
        }
    }

    private static void floor(Live v, Cast.Role r, Matrix4f m, Vec3 cam, float partial) {
        float fade = v.over < 0 ? Mth.clamp((v.age + partial - 44) / 16F, 0, 1) : 1 - (v.over + partial) / OUT;
        if (fade <= 0) {
            return;
        }
        MovieNet.Domain d = v.d;
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.enableBlend();
        RenderSystem.depthMask(false);
        RenderSystem.enablePolygonOffset();
        RenderSystem.polygonOffset(-2F, -4F);
        double R = d.radius() - 0.4, y = d.y() + 0.03 - cam.y, a = Math.toRadians((v.age + partial) * (r.floor().equals("circle") ? 0.35 : r.floor().equals("petals") ? 0.12 : 0));
        // the ground darkened first, the pattern in the domain's colours over it
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShaderTexture(0, tex("floor_" + r.floor()));
        for (int pass = 0; pass < 2; pass++) {
            int rgb = pass == 0 ? r.c0() : r.c1();
            float al = fade * (pass == 0 ? 0.75F : 0.4F * (0.6F + 0.4F * Mth.sin((v.age + partial) * 0.12F)));
            double k = pass == 0 ? R : R * 0.62, sp = pass == 0 ? a : -a * 1.6;
            BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
            for (int i = 0; i < 4; i++) {
                double qx = i == 0 || i == 1 ? -1 : 1, qz = i == 0 || i == 3 ? -1 : 1;
                double x = (qx * Math.cos(sp) - qz * Math.sin(sp)) * k, z = (qx * Math.sin(sp) + qz * Math.cos(sp)) * k;
                b.addVertex(m, (float) (d.x() + x - cam.x), (float) (y + pass * 0.01), (float) (d.z() + z - cam.z)).setUv(qx < 0 ? 0 : 1, qz < 0 ? 0 : 1)
                    .setColor(rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255, (int) (al * 255));
            }
            draw(b);
        }
        RenderSystem.polygonOffset(0F, 0F);
        RenderSystem.disablePolygonOffset();
    }

    /** The four wedges: spindles of the domain's light, a thread from each to the crown of the barrier. */
    private static void wedges(ClientLevel l, Live v, Cast.Role r, Matrix4f m, Vec3 cam, float partial) {
        MovieNet.Domain d = v.d;
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        RenderSystem.enableBlend();
        RenderSystem.blendFunc(com.mojang.blaze3d.platform.GlStateManager.SourceFactor.SRC_ALPHA, com.mojang.blaze3d.platform.GlStateManager.DestFactor.ONE);
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        float t = v.age + partial;
        for (int i = 0; i < Math.min(4, d.wedges().length); i++) {
            if (d.wedges()[i] <= 0) {
                continue;
            }
            double a = Math.toRadians(d.turn() + i * 90), x = d.x() + Math.cos(a) * (d.radius() - 5), z = d.z() + Math.sin(a) * (d.radius() - 5);
            int gy = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(x), Mth.floor(z));
            double y = Math.abs(gy - d.y()) > 7 ? d.y() : gy;
            Vec3 low = new Vec3(x, y + 0.2, z).subtract(cam), waist = new Vec3(x, y + 1.7 + Math.sin(t * 0.08 + i) * 0.15, z).subtract(cam), top = new Vec3(x, y + 3.5, z).subtract(cam);
            float str = 0.35F + 0.2F * d.wedges()[i];
            for (int k = 0; k < 4; k++) {
                double q0 = t * 0.05 + k * Math.PI / 2, q1 = q0 + Math.PI / 2;
                Vec3 p0 = waist.add(Math.cos(q0) * 0.55, 0, Math.sin(q0) * 0.55), p1 = waist.add(Math.cos(q1) * 0.55, 0, Math.sin(q1) * 0.55);
                tri(b, m, low, p0, p1, k % 2 == 0 ? r.c0() : r.c1(), str);
                tri(b, m, top, p0, p1, k % 2 == 0 ? r.c1() : r.c0(), str);
            }
            Vec3 crown = new Vec3(d.x(), d.y() + d.radius() - 1, d.z()).subtract(cam), side = new Vec3(-Math.sin(a), 0, Math.cos(a)).scale(0.05);
            quad(b, m, top.add(side), top.subtract(side), crown.subtract(side), crown.add(side), r.c1(), 0.35F * str);
        }
        MeshData md = b.build();
        if (md != null) {
            BufferUploader.drawWithShader(md);
        }
        RenderSystem.defaultBlendFunc();
    }

    private static void tri(BufferBuilder b, Matrix4f m, Vec3 a, Vec3 p, Vec3 q, int rgb, float alpha) {
        quad(b, m, a, p, q, a, rgb, alpha);
    }

    private static void quad(BufferBuilder b, Matrix4f m, Vec3 p0, Vec3 p1, Vec3 p2, Vec3 p3, int rgb, float alpha) {
        for (Vec3 p : new Vec3[] {p0, p1, p2, p3}) {
            b.addVertex(m, (float) p.x, (float) p.y, (float) p.z).setColor(rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255, (int) (Mth.clamp(alpha, 0, 1) * 255));
        }
    }
}
