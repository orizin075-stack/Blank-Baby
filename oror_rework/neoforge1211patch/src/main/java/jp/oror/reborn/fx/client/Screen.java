package jp.oror.reborn.fx.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Matrix4f;
import org.joml.Vector4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * (r117) What a great blow does to the picture and to the eye that sees it. Many blows may ask at once: of each kind the strongest counts, they are never added up. While nobody asks, nothing is drawn at all. How much of
 * it there is follows the game's own setting for distortion (歪みエフェクト).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class Screen {
    /** One thing asked of the picture: from when, for how many ticks, how much; where the blow is. */
    private record Ask(char what, double from, float life, float much, int rgb, Vec3 at) {
    }

    private static final List<Ask> ASKED = new ArrayList<>();
    private static RenderTarget copy;
    private static Matrix4f sight = new Matrix4f();

    private Screen() {
    }

    private static double now(float partial) {
        var l = Minecraft.getInstance().level;
        return l == null ? 0 : l.getGameTime() + partial;
    }

    private static void ask(char what, float delay, float life, float much, int rgb, Vec3 at) {
        if (much > 0.01F && ASKED.size() < 64) {
            ASKED.add(new Ask(what, now(0) + delay, Math.max(1F, life), much, rgb, at));
        }
    }

    /** How near it is: 1 at arm's length, nothing beyond so many blocks. */
    public static float near(Vec3 at, double reach) {
        var c = Minecraft.getInstance().gameRenderer.getMainCamera();
        return at == null || !c.isInitialized() ? 1F : (float) Mth.clamp(1.15 - c.getPosition().distanceTo(at) / reach, 0, 1);
    }

    public static void flash(int rgb, float much, float life, float delay) {
        ask('f', delay, life, much, rgb, null);
    }

    public static void split(float much, float life, float delay, Vec3 at) {
        ask('s', delay, life, much, 0, at);
    }

    public static void lines(float much, float life, float delay, Vec3 at) {
        ask('l', delay, life, much, 0, at);
    }

    public static void drain(float much, float life, float delay) {
        ask('g', delay, life, much, 0, null);
    }

    public static void veil(int rgb, float much, float life, float delay) {
        ask('v', delay, life, much, rgb, null);
    }

    /** One or two frames in black and white, and then the same turned about. */
    public static void ink(float much, float life, float delay, Vec3 at) {
        ask('i', delay, life, much, 0, at);
    }

    public static void shake(float much, float life, float delay) {
        ask('q', delay, life, much, 0, null);
    }

    /** The view drawn in (below nought) or thrown open. */
    public static void kick(float much, float life, float delay) {
        ask(much < 0 ? 'n' : 'w', delay, life, Math.abs(much), 0, null);
    }

    private static float scale() {
        return (float) Mth.clamp(Minecraft.getInstance().options.screenEffectScale().get(), 0.0, 1.0);
    }

    /** The strongest of that kind now: how much of it is left (it dies away), and which. */
    private static float most(char what, double t, Ask[] which) {
        float best = 0;
        for (Ask a : ASKED) {
            if (a.what != what || t < a.from || t > a.from + a.life) {
                continue;
            }
            float p = (float) ((t - a.from) / a.life), k;
            if (what == 'g' || what == 'v') {
                k = Math.min(1, Math.min(p * 6, (1 - p) * 4));          // it comes, stays, goes
            } else if (what == 'i') {
                k = 1;
            } else {
                k = (1 - p) * (1 - p);
            }
            if (a.much * k > best) {
                best = a.much * k;
                if (which != null) {
                    which[0] = a;
                }
            }
        }
        return best;
    }

    @SubscribeEvent
    public static void see(RenderLevelStageEvent e) {
        if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_ENTITIES) {
            sight = new Matrix4f(e.getProjectionMatrix()).mul(e.getModelViewMatrix());
            return;
        }
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_LEVEL || ASKED.isEmpty()) {
            return;
        }
        double t = now(e.getPartialTick().getGameTimeDeltaPartialTick(false));
        ASKED.removeIf(a -> t > a.from + a.life || t < a.from - 400);
        ShaderInstance s = Strike.screen;
        float k = scale();
        if (s == null || k <= 0.01F) {
            return;
        }
        Ask[] f = new Ask[1], v = new Ask[1], at = new Ask[1], ink = new Ask[1];
        float flash = most('f', t, f) * k, veil = most('v', t, v), split = most('s', t, at) * k, lines = most('l', t, at) * k, drain = most('g', t, null), black = most('i', t, ink) * k;
        if (flash < 0.004F && veil < 0.004F && split < 0.004F && lines < 0.004F && drain < 0.004F && black < 0.004F) {
            return;
        }
        if (ink[0] != null) {
            at[0] = ink[0];
            black = (t - ink[0].from) > ink[0].life * 0.5 ? -black : black;
        }
        float cx = 0.5F, cy = 0.5F;
        if (at[0] != null && at[0].at != null) {
            Vec3 p = at[0].at.subtract(e.getCamera().getPosition());
            Vector4f q = sight.transform(new Vector4f((float) p.x, (float) p.y, (float) p.z, 1F));
            if (q.w > 0.1F) {
                cx = Mth.clamp(q.x / q.w * 0.5F + 0.5F, -0.2F, 1.2F);
                cy = Mth.clamp(q.y / q.w * 0.5F + 0.5F, -0.2F, 1.2F);
            }
        }
        RenderTarget main = Minecraft.getInstance().getMainRenderTarget();
        if (copy == null || copy.width != main.width || copy.height != main.height) {
            if (copy != null) {
                copy.destroyBuffers();
            }
            copy = new TextureTarget(main.width, main.height, false, Minecraft.ON_OSX);
        }
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, main.frameBufferId);
        GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER, copy.frameBufferId);
        GlStateManager._glBlitFrameBuffer(0, 0, main.width, main.height, 0, 0, main.width, main.height, GL11.GL_COLOR_BUFFER_BIT, GL11.GL_NEAREST);
        main.bindWrite(true);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableBlend();
        RenderSystem.setShader(() -> s);
        s.setSampler("Scene", copy.getColorTextureId());
        colour(s, "Flash", f[0] == null ? 0xFFFFFF : f[0].rgb, flash);
        colour(s, "Veil", v[0] == null ? 0 : v[0].rgb, veil);
        if (s.getUniform("Mix") != null) {
            s.getUniform("Mix").set(split, lines, drain, black);
        }
        if (s.getUniform("Eye") != null) {
            s.getUniform("Eye").set(cx, cy, main.width / (float) main.height, (float) (t % 2400) / 20F);
        }
        BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        b.addVertex(-1, -1, 0).setUv(0, 0);
        b.addVertex(1, -1, 0).setUv(1, 0);
        b.addVertex(1, 1, 0).setUv(1, 1);
        b.addVertex(-1, 1, 0).setUv(0, 1);
        BufferUploader.drawWithShader(b.buildOrThrow());
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
    }

    private static void colour(ShaderInstance s, String name, int rgb, float a) {
        if (s.getUniform(name) != null) {
            s.getUniform(name).set((rgb >> 16 & 255) / 255F, (rgb >> 8 & 255) / 255F, (rgb & 255) / 255F, a);
        }
    }

    @SubscribeEvent
    public static void eye(ViewportEvent.ComputeCameraAngles e) {
        if (ASKED.isEmpty() || Minecraft.getInstance().isPaused()) {
            return;
        }
        double t = now((float) e.getPartialTick());
        float q = Math.min(3.2F, most('q', t, null) * scale());
        if (q > 0.01F) {
            e.setYaw(e.getYaw() + q * (float) (Math.sin(t * 4.1) * 0.6 + Math.sin(t * 7.7 + 1) * 0.4));
            e.setPitch(e.getPitch() + q * (float) (Math.sin(t * 5.3 + 2) * 0.6 + Math.sin(t * 8.9) * 0.4));
            e.setRoll(e.getRoll() + q * 0.7F * (float) Math.sin(t * 6.1 + 0.5));
        }
    }

    @SubscribeEvent
    public static void open(ViewportEvent.ComputeFov e) {
        if (ASKED.isEmpty() || !e.usedConfiguredFov()) {
            return;
        }
        double t = now((float) e.getPartialTick());
        float w = (most('w', t, null) - most('n', t, null)) * scale();
        if (Math.abs(w) > 0.003F) {
            e.setFOV(e.getFOV() * (1 + Mth.clamp(w, -0.25F, 0.25F)));
        }
    }
}
