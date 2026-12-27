package jp.oror.reborn.movie.client.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.systems.RenderSystem;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.movie.Movies;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

/**
 * (r117, the user: "世界各地のモブの見た目を調べて比べて") What the best of the world's bosses have and ours had not: one sees from afar who it is (docs/mobs_of_the_world_ja.md).
 * Each of our gods in the shape of men has one large sign of his own, out of blocks, that opens about him when he fights and closes when he is at rest; what it is made of and how it goes round is written by tools/fx/stage/emblems.py (stand() there and here are the same).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class Emblem {
    private record Piece(String src, float[] at, float[] rot, float[] size, float[] mid, float[] ring, char plane, float[] bob, float[] spin, float[] flap, float[] from, float late, float[] amb, boolean face, boolean along, boolean roll, boolean whole) {
        String key() {
            return this.src + java.util.Arrays.toString(this.amb);
        }
    }

    /** How far his is open, and since when it has been going round. */
    private static final class Open {
        float k;
        long seen;
        int fought = -1000;
    }

    private static final float[] LAMP = {.5F, .5F, .5F}, NONE = {};
    private static final int FAR = 80, MOST = 8;
    private static final Map<String, List<Piece>> PAGES = new HashMap<>();
    private static final Map<String, CompletableFuture<Place.Laid>> MAKING = new HashMap<>();
    private static final Map<String, Place.Mesh> MADE = new HashMap<>();
    private static final Map<Integer, Open> OPEN = new HashMap<>();
    private static ClientLevel world;
    private static final ExecutorService HAND = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "OROR emblems");
        t.setDaemon(true);
        t.setPriority(Thread.MIN_PRIORITY + 1);
        return t;
    });

    private Emblem() {
    }

    @SubscribeEvent
    public static void draw(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_BLOCK_ENTITIES) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != world) {
            world = mc.level;
            OPEN.clear();
            MADE.values().forEach(Place.Mesh::close);
            MADE.clear();
        }
        if (mc.level == null) {
            return;
        }
        Vec3 c = e.getCamera().getPosition();
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        List<SupremeEntity> all = new ArrayList<>();
        double far = mc.options.particles().get() == ParticleStatus.MINIMAL ? 28 : FAR;
        for (Entity x : mc.level.entitiesForRendering()) {
            if (x instanceof SupremeEntity s && s.distanceToSqr(c) < far * far) {
                all.add(s);
            }
        }
        if (all.isEmpty()) {
            OPEN.clear();
            return;
        }
        all.sort(Comparator.comparingDouble(s -> s.distanceToSqr(c)));
        long now = System.nanoTime();
        int n = 0;
        for (SupremeEntity s : all) {
            List<Piece> page = PAGES.computeIfAbsent(Movies.who(s), Emblem::page);
            if (page.isEmpty()) {
                continue;
            }
            Open o = OPEN.computeIfAbsent(s.getId(), i -> new Open());
            float dt = o.seen == 0 ? 0 : Math.min(5, (now - o.seen) / 5.0E7F);
            o.seen = now;
            if (s.isAggressive() || s.hurtTime > 0 || s.action() != 0 || s.motion() != 0) {
                o.fought = s.tickCount;
            }
            boolean out = s.isAlive() && !s.isInvisible() && s.tickCount - o.fought < 80;
            o.k = Mth.clamp(o.k + (out ? dt / 18F : -dt / 26F), 0, 1);
            if (o.k <= 0 || n >= MOST || Film.hides(s) || !e.getFrustum().isVisible(s.getBoundingBox().inflate(3 * s.getBbHeight() / 1.95))) {
                continue;
            }
            n++;
            show(s, page, o.k, e, c, partial);
        }
        if (OPEN.size() > 64) {
            OPEN.keySet().removeIf(i -> mc.level.getEntity(i) == null);
        }
    }

    private static void show(SupremeEntity s, List<Piece> page, float k, RenderLevelStageEvent e, Vec3 c, float partial) {
        Vec3 p = s.getPosition(partial);
        float yaw = Mth.rotLerp(partial, s.yBodyRotO, s.yBodyRot), big = s.getBbHeight() / 1.95F, t = s.tickCount + partial;
        Matrix4f at = new Matrix4f(e.getModelViewMatrix()).translate((float) (p.x - c.x), (float) (p.y - c.y), (float) (p.z - c.z)).rotateY((float) -Math.toRadians(yaw)).scale(big);
        RenderSystem.setShaderColor(1, 1, 1, 1);
        for (Piece x : page) {
            Place.Mesh m = mesh(x);
            if (m != null) {
                m.draw(new Matrix4f(at).mul(stand(x, t, k)), e.getProjectionMatrix(), null);
            }
        }
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(true);
    }

    /** Where a piece is at t ticks, k of it open. */
    private static Matrix4f stand(Piece p, float t, float k) {
        float u = Mth.clamp(k * (1 + p.late * .8F) - p.late * .8F, 0, 1), e = Math.max(.001F, (float) Track.ease('b', u)), m = u * u * (3 - 2 * u);
        float x = p.at[0], y = p.at[1], z = p.at[2], ry = p.rot[0], rx = p.rot[1], rz = p.rot[2];
        if (p.ring != null) {
            double a = Math.toRadians(p.ring[2] + p.ring[1] * t);
            float s = (float) Math.sin(a) * p.ring[0], c = (float) Math.cos(a) * p.ring[0], d = (float) Math.toDegrees(a);
            x += s;
            if (p.plane == 'h') {
                z += c;
                ry += p.face ? d : p.along ? d + 90 : 0;
            } else {
                y += c;
                rz -= p.roll ? d : 0;
            }
        }
        if (p.bob != null) {
            y += p.bob[0] * Mth.sin(t * p.bob[1] + p.bob[2]);
        }
        if (p.spin != null) {
            ry += p.spin[0] * t;
            rx += p.spin[1] * t;
            rz += p.spin[2] * t;
        }
        if (p.flap != null) {
            float q = t % p.flap[2] / p.flap[2];
            ry += p.flap[0] + (p.flap[1] - p.flap[0]) * q * q * (3 - 2 * q);
        }
        float g = p.whole ? 1 : e;
        return new Matrix4f().translate(Mth.lerp(m, p.from[0], x), Mth.lerp(m, p.from[1], y), Mth.lerp(m, p.from[2], z)).rotateY((float) Math.toRadians(ry)).rotateX((float) Math.toRadians(rx)).rotateZ((float) Math.toRadians(rz))
            .scale(p.size[0] * g, p.size[1] * g, p.size[2] * g).translate(-p.mid[0], -p.mid[1], -p.mid[2]);
    }

    private static Place.Mesh mesh(Piece x) {
        String key = x.key();
        Place.Mesh m = MADE.get(key);
        if (m != null) {
            return m;
        }
        CompletableFuture<Place.Laid> f = MAKING.computeIfAbsent(key, i -> CompletableFuture.supplyAsync(() -> {
            try {
                return Place.read(x.src).lay(x.amb, LAMP, false, NONE, null);
            } catch (IOException | RuntimeException ex) {
                org.slf4j.LoggerFactory.getLogger("OROR Emblem").error("{}", x.src, ex);
                return null;
            }
        }, HAND));
        if (f.isDone()) {
            Place.Laid l = f.join();
            if (l != null) {
                MAKING.remove(key);
                MADE.put(key, m = l.up());
            }
        }
        return m;
    }

    private static List<Piece> page(String who) {
        List<Piece> o = new ArrayList<>();
        try (InputStream in = Emblem.class.getResourceAsStream("/assets/oror_supreme_bosses/emblems/" + who + ".json")) {
            if (in != null) {
                for (JsonElement q : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                    JsonObject j = q.getAsJsonObject();
                    JsonElement z = j.get("size");
                    float[] size = z.isJsonArray() ? floats(z, 3) : new float[] {z.getAsFloat(), z.getAsFloat(), z.getAsFloat()}, amb = floats(j.get("amb"), 3), from = floats(j.get("frm"), 3);
                    char plane = j.has("ring") && j.getAsJsonArray("ring").get(3).getAsString().equals("v") ? 'v' : 'h';
                    o.add(new Piece(j.get("s").getAsString(), floats(j.get("at"), 3), floats(j.get("rot"), 3), size, floats(j.get("mid"), 3), floats(j.get("ring"), 3), plane, floats(j.get("bob"), 3), floats(j.get("spin"), 3), floats(j.get("flap"), 3),
                        from == null ? new float[] {0, 1.1F, -.4F} : from, j.has("late") ? j.get("late").getAsFloat() : 0, amb == null ? new float[] {1.08F, 1.08F, 1.08F} : amb, j.has("face"), j.has("along"), j.has("roll"), j.has("whole")));
                }
            }
        } catch (IOException | RuntimeException ex) {
            org.slf4j.LoggerFactory.getLogger("OROR Emblem").error("{}", who, ex);
        }
        return o;
    }

    private static float[] floats(JsonElement e, int n) {
        if (e == null) {
            return null;
        }
        JsonArray a = e.getAsJsonArray();
        float[] o = new float[n];
        for (int i = 0; i < n; i++) {
            o[i] = a.get(i).getAsFloat();
        }
        return o;
    }
}
