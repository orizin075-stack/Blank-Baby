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
import jp.oror.reborn.movie.client.MovieClient;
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
        /** Where he was last, and which way he looked: there it breaks, if he falls. */
        Vec3 at = Vec3.ZERO;
        float yaw, big = 1, t;
        List<Piece> page = List.of();
    }

    /** One that has fallen: his sign goes to pieces, and the pieces fly, and fall. */
    private record Broken(Open o, long since) {
    }

    private static final List<Broken> BROKEN = new ArrayList<>();
    /** Mine, while his art is mine. */
    private static final Open MINE = new Open();
    private static final float LAST = 66;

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
            BROKEN.clear();
            MINE.k = 0;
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
            if (x instanceof SupremeEntity s && s.isAlive() && s.distanceToSqr(c) < far * far) {
                all.add(s);
            }
        }
        long now = System.nanoTime();
        mine(mc, e, c, partial, now);
        for (var it = BROKEN.iterator(); it.hasNext();) {
            Broken b = it.next();
            float f = (now - b.since) / 5.0E7F;
            if (f > LAST) {
                it.remove();
            } else {
                show(b.o.at, b.o.yaw, b.o.big, b.o.t, b.o.page, b.o.k, f, e, c);
            }
        }
        OPEN.entrySet().removeIf(x -> {                                 // (he is gone, or dead: with him his sign)
            Entity s = mc.level.getEntity(x.getKey());
            if (s != null && s.isAlive()) {
                return false;
            }
            if (x.getValue().k > .25F && (s != null || now - x.getValue().seen < 500000000L) && !Film.hides(x.getKey())) {
                BROKEN.add(new Broken(x.getValue(), now));
            }
            return true;
        });
        if (all.isEmpty()) {
            return;
        }
        all.sort(Comparator.comparingDouble(s -> s.distanceToSqr(c)));
        int n = 0;
        for (SupremeEntity s : all) {
            List<Piece> page = PAGES.computeIfAbsent(Movies.who(s), Emblem::page);
            if (page.isEmpty()) {
                continue;
            }
            Open o = OPEN.computeIfAbsent(s.getId(), i -> new Open());
            float dt = o.seen == 0 ? 0 : Math.min(5, (now - o.seen) / 5.0E7F);
            o.seen = now;
            if (s.isAggressive() || s.swinging || s.hurtTime > 0 || s.action() != 0 || s.motion() != 0) {
                o.fought = s.tickCount;
            }
            o.page = page;
            o.at = s.getPosition(partial);
            o.yaw = Mth.rotLerp(partial, s.yBodyRotO, s.yBodyRot);
            o.big = s.getBbHeight() / 1.95F;
            o.t = s.tickCount + partial;
            boolean out = !s.isInvisible() && s.tickCount - o.fought < 80;
            o.k = Mth.clamp(o.k + (out ? dt / 18F : -dt / 26F), 0, 1);
            if (o.k <= 0 || n >= MOST || Film.hides(s.getId()) || !e.getFrustum().isVisible(s.getBoundingBox().inflate(3 * s.getBbHeight() / 1.95))) {
                continue;
            }
            n++;
            show(o.at, o.yaw, o.big, o.t, page, o.k, 0, e, c);
        }
    }

    /** The crowning art of a legend's weapon: for so long as it lasts, that one's sign stands behind him who does it. */
    private static void mine(Minecraft mc, RenderLevelStageEvent e, Vec3 c, float partial, long now) {
        String who = MovieClient.art();
        if (mc.player == null || who == null && MINE.k <= 0) {
            return;
        }
        if (who != null) {
            MINE.page = PAGES.computeIfAbsent(who, Emblem::page);
        }
        float dt = MINE.seen == 0 ? 0 : Math.min(5, (now - MINE.seen) / 5.0E7F);
        MINE.seen = now;
        MINE.k = Mth.clamp(MINE.k + (who != null ? dt / 26F : -dt / 26F), 0, 1);
        if (MINE.k > 0 && !(mc.options.getCameraType().isFirstPerson() && !e.getCamera().isDetached())) {
            show(mc.player.getPosition(partial), Mth.rotLerp(partial, mc.player.yBodyRotO, mc.player.yBodyRot), mc.player.getBbHeight() / 1.95F, mc.player.tickCount + partial, MINE.page, MINE.k, 0, e, c);
        }
    }

    private static void show(Vec3 p, float yaw, float big, float t, List<Piece> page, float k, float fell, RenderLevelStageEvent e, Vec3 c) {
        Matrix4f at = new Matrix4f(e.getModelViewMatrix()).translate((float) (p.x - c.x), (float) (p.y - c.y), (float) (p.z - c.z)).rotateY((float) -Math.toRadians(yaw)).scale(big);
        RenderSystem.setShaderColor(1, 1, 1, 1);
        int i = 0;
        for (Piece x : page) {
            i++;
            Place.Mesh m = mesh(x);
            if (m != null) {
                m.draw(fell > 0 ? new Matrix4f(at).mul(flung(i, fell)).mul(stand(x, t, k)) : new Matrix4f(at).mul(stand(x, t, k)), e.getProjectionMatrix(), null);
            }
        }
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(true);
    }

    /** How far a piece of a broken one has flown after f ticks: a shudder first, then out and up, and down. */
    private static Matrix4f flung(int i, float f) {
        double h = Film.hash(i, 3), q = Film.hash(i, 7), a = h * Math.PI * 2;
        if (f < 7) {
            return new Matrix4f().translate((float) (Math.sin(f * 5 + i) * .03), (float) (Math.cos(f * 6 + i) * .03), 0);
        }
        float g = f - 7, w = g / (1 + g * .02F), s = 1 - Mth.clamp((f - 46) / (LAST - 46), 0, 1);
        return new Matrix4f().translate((float) (Math.cos(a) * (.4 + q) * w * .055), Math.max(-1.2F, (float) ((.4 + .5 * q) * w * .085 - g * g * .0021)), (float) (Math.sin(a) * (.4 + q) * w * .055 - w * .01)).translate(0, 1.2F, 0)
            .rotateY((float) ((h - .5) * g * .09)).rotateX((float) ((q - .5) * g * .11)).scale(Math.max(.001F, s)).translate(0, -1.2F, 0);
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
