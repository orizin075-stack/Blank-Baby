package jp.oror.reborn.movie.client.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.blaze3d.vertex.VertexSorting;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import jp.oror.reborn.client.Hold;
import jp.oror.reborn.movie.MovieNet;
import jp.oror.reborn.movie.Reels;
import jp.oror.reborn.movie.client.MovieClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * (r117, the user: "本人が動く3Dにする", "もっと迫力がほしい", "マイクラらしさが無い") A film played with real things: the world as it stands there, sets of real blocks, the one himself moved by the film's own poses, blocks thrown about, light in
 * dots, openings through which other places are seen, and what is done to the whole picture (cut in two, broken into cubes, drawn into a point). What happens and when is written in films/&lt;kind&gt;_&lt;who&gt;.json; tools/fx/stage/player.js
 * reads the same page before the game does, and the two are kept alike number for number. The film's own room: he stands at (0, 0, 0) and looks along +z, +y is up, a tick is a twentieth. Room 0 is the world itself.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class Film {
    private static final Map<String, Integer> SHAPES = new HashMap<>();

    static {
        String[] n = {"arc", "ring", "beam", "star", "sigil", "glow", "rays", "crack", "gate", "line", "dust", "petal"};
        for (int i = 0; i < n.length; i++) {
            SHAPES.put(n[i], i);
        }
    }

    static ShaderInstance pix, pane, post, set;

    /** What blocks are drawn with (the game's own, if ours is not there). */
    static ShaderInstance blocks(float cutAt) {
        ShaderInstance s = set == null ? RenderSystem.getShader() : set;
        if (s != null) {
            s.safeGetUniform("Cut").set(cutAt);
        }
        return s;
    }
    private static final ExecutorService HANDS = Executors.newFixedThreadPool(2, r -> {
        Thread t = new Thread(r, "OROR film sets");
        t.setDaemon(true);
        t.setPriority(Thread.NORM_PRIORITY - 2);
        return t;
    });

    // ------------------------------------------------------------------------------------- the page
    private static final class Sky {
        Track top, low, under, stars;
        final List<Light> lights = new ArrayList<>();
    }

    private record Light(boolean moon, Track at, Track size, Track tint) {
    }

    private static final class Room {
        Sky sky;
        Track fog, shift;
        boolean clear;
    }

    private static final class Thing {
        String k, src, shape, how, who;
        int room, into, into2 = -1, n, dots, seed, stepped = -1, sides;
        double on0 = -1e9, on1 = 1e9;
        Track at, rot, size, tint, light, alpha, go, mix, bare, wind, walk;
        float[] mid, amb, lamp, other, dir, box, edge, eyes;
        Place.Cut cut;
        String moves;
        Track move;
        double amp, over_;
        boolean out, face, over, solid, nofog, both;
        double r, r0, speed, high, dur, spread, big, fall, drag, delay, close, tall, rise, spin;
        String key;
        List<String> blocks;
        double[] poseT;
        String[] poseN;
        char[] poseW;

        boolean on(double t) {
            return t >= this.on0 && t < this.on1;
        }
    }

    private static final class Post {
        String op;
        double on0, on1, a, c, nx, span, lag, g;
        int behind = -1, front = -1;
        Track v, hot, at, tint;
        float edge;
        float[] from;
        boolean in;
    }

    public final int ticks;
    public final double name;
    public final double[] say;
    private final Track cam, base;
    private final Map<Integer, Room> rooms = new HashMap<>();
    private final List<Thing> things = new ArrayList<>();
    private final List<Post> posts = new ArrayList<>();
    private final List<double[]> shakes = new ArrayList<>();
    private final List<Object[]> sounds = new ArrayList<>();
    private final Map<String, Map<String, float[]>> poses = new HashMap<>();

    private static float[] fs(JsonObject o, String k, float... d) {
        if (!o.has(k)) {
            return d;
        }
        JsonElement e = o.get(k);
        if (e.isJsonPrimitive()) {
            return new float[] {e.getAsFloat()};
        }
        JsonArray a = e.getAsJsonArray();
        float[] v = new float[a.size()];
        for (int i = 0; i < v.length; i++) {
            v[i] = a.get(i).getAsFloat();
        }
        return v;
    }

    private static double d(JsonObject o, String k, double d) {
        return o.has(k) ? o.get(k).getAsDouble() : d;
    }

    private static boolean b(JsonObject o, String k) {
        return o.has(k) && o.get(k).getAsBoolean();
    }

    private static String s(JsonObject o, String k) {
        return o.has(k) ? o.get(k).getAsString() : null;
    }

    private Film(JsonObject j) {
        this.ticks = j.get("ticks").getAsInt();
        this.name = d(j, "name", this.ticks - 46);
        float[] w = fs(j, "say", 8, 44);
        this.say = new double[] {w[0], w[1]};
        this.cam = Track.of(j.get("cam"));
        this.base = Track.of(j.get("base"));
        for (Map.Entry<String, JsonElement> e : j.getAsJsonObject("rooms").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            Room r = new Room();
            r.fog = Track.of(o.get("fog"));
            r.clear = !o.has("fog");
            r.shift = Track.of(o.get("shift"));
            if (o.has("sky")) {
                JsonObject q = o.getAsJsonObject("sky");
                r.sky = new Sky();
                r.sky.top = Track.of(q.get("top"));
                r.sky.low = Track.of(q.get("low"));
                r.sky.under = Track.of(q.get("under"));
                r.sky.stars = Track.of(q.get("stars"));
                if (q.has("lights")) {
                    for (JsonElement l : q.getAsJsonArray("lights")) {
                        JsonObject x = l.getAsJsonObject();
                        r.sky.lights.add(new Light("moon".equals(s(x, "what")), Track.of(x.get("at")), Track.of(x.get("size")), Track.of(x.get("tint"))));
                    }
                }
            }
            this.rooms.put(Integer.parseInt(e.getKey()), r);
        }
        for (JsonElement e : j.getAsJsonArray("things")) {
            JsonObject o = e.getAsJsonObject();
            Thing t = new Thing();
            t.k = s(o, "k");
            t.src = s(o, "src");
            t.shape = s(o, "shape");
            t.how = s(o, "how");
            t.who = s(o, "who");
            t.room = (int) d(o, "room", 0);
            t.into = (int) d(o, "into", 0);
            t.into2 = (int) d(o, "into2", -1);
            t.n = (int) d(o, "n", 40);
            t.dots = (int) d(o, "dots", 48);
            t.seed = (int) d(o, "seed", 1);
            t.sides = (int) d(o, "sides", 48);
            if (o.has("on")) {
                float[] v = fs(o, "on");
                t.on0 = v[0];
                t.on1 = v[1];
            }
            t.at = Track.of(o.get("at"));
            t.rot = Track.of(o.get("rot"));
            t.size = Track.of(o.get("size"));
            t.tint = Track.of(o.get("tint"));
            t.light = Track.of(o.get("light"));
            t.alpha = Track.of(o.get("alpha"));
            t.go = Track.of(o.get("go"));
            t.mix = Track.of(o.get("mix"));
            t.bare = Track.of(o.get("bare"));
            t.wind = Track.of(o.get("wind"));
            t.walk = Track.of(o.get("walk"));
            t.mid = fs(o, "mid", 0, 0, 0);
            t.amb = fs(o, "amb", 1, 1, 1);
            t.lamp = fs(o, "lamp", 1, .72F, .38F);
            t.other = fs(o, "other", 1, 1, 1);
            t.dir = fs(o, "dir", 0, 1, 0);
            t.box = fs(o, "box");
            t.eyes = fs(o, "eyes");
            t.edge = fs(o, "edge", 1, .9F, .6F);
            t.out = b(o, "out");
            t.face = b(o, "face");
            t.over = b(o, "over");
            t.solid = b(o, "solid");
            t.nofog = b(o, "nofog");
            t.r = d(o, "r", "wave".equals(t.how) ? 9 : 6);
            t.r0 = d(o, "r0", 0);
            t.speed = d(o, "speed", "wave".equals(t.how) ? .6 : .5);
            t.high = d(o, "high", 1.6);
            t.dur = d(o, "dur", 14);
            t.spread = d(o, "spread", 1);
            t.big = d(o, "big", .5);
            t.fall = d(o, "fall", .035);
            t.drag = d(o, "drag", 0);
            t.delay = d(o, "delay", 0);
            t.close = d(o, "close", 0);
            t.tall = d(o, "tall", 1);
            t.rise = d(o, "rise", "orbit".equals(t.how) ? 0 : -.2);
            t.spin = d(o, "spin", .16);
            if (o.has("blocks")) {
                t.blocks = new ArrayList<>();
                o.getAsJsonArray("blocks").forEach(x -> t.blocks.add(x.getAsString()));
            }
            if (o.has("move")) {
                JsonObject m = o.getAsJsonObject("move");
                t.cut = new Place.Cut(s(m, "by"), (int) d(m, "n", 16), t.mid);
                t.moves = s(m, "how");
                t.move = Track.of(m.get("v"));
                t.amp = d(m, "amp", 6);
                t.over_ = d(m, "span", .25);
            }
            if ("set".equals(t.k)) {
                t.key = (t.cut == null ? "" : t.cut.by() + t.cut.n()) + t.src + Arrays.toString(t.amb) + Arrays.toString(t.lamp) + t.out + Arrays.hashCode(t.eyes);
            }
            if (o.has("pose")) {
                JsonArray a = o.getAsJsonArray("pose");
                int n = a.size();
                t.poseT = new double[n];
                t.poseN = new String[n];
                t.poseW = new char[n];
                for (int i = 0; i < n; i++) {
                    JsonArray k = a.get(i).getAsJsonArray();
                    t.poseT[i] = k.get(0).getAsDouble();
                    t.poseN[i] = k.get(1).getAsString();
                    t.poseW[i] = k.size() > 2 ? k.get(2).getAsString().charAt(0) : 's';
                }
            }
            this.things.add(t);
        }
        for (JsonElement e : j.getAsJsonArray("post")) {
            JsonObject o = e.getAsJsonObject();
            Post p = new Post();
            p.op = s(o, "op");
            float[] on = fs(o, "on");
            p.on0 = on[0];
            p.on1 = on[1];
            p.a = d(o, "a", 0);
            p.c = d(o, "c", 0);
            p.nx = d(o, "nx", 24);
            p.span = d(o, "span", 60);
            p.lag = d(o, "lag", 22);
            p.g = d(o, "g", .0032);
            p.behind = (int) d(o, "behind", -1);
            p.front = (int) d(o, "front", -1);
            p.v = Track.of(o.get("v"));
            p.hot = Track.of(o.get("hot"));
            p.at = Track.of(o.get("at"));
            p.tint = Track.of(o.get("tint"));
            p.edge = (float) d(o, "edge", .012);
            p.from = fs(o, "from", .5F, .5F);
            p.in = "in".equals(s(o, "way"));
            this.posts.add(p);
        }
        for (JsonElement e : j.getAsJsonArray("shake")) {
            JsonArray a = e.getAsJsonArray();
            this.shakes.add(new double[] {a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.size() > 2 ? a.get(2).getAsDouble() : 5});
        }
        for (JsonElement e : j.getAsJsonArray("sounds")) {
            JsonArray a = e.getAsJsonArray();
            this.sounds.add(new Object[] {a.get(0).getAsDouble(), a.get(1).getAsString(), a.get(2).getAsFloat(), a.get(3).getAsFloat()});
        }
        for (Map.Entry<String, JsonElement> e : j.getAsJsonObject("poses").entrySet()) {
            Map<String, float[]> p = new HashMap<>();
            for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) {
                JsonArray a = x.getValue().getAsJsonArray();
                float[] v = new float[a.size()];
                for (int i = 0; i < v.length; i++) {
                    v[i] = a.get(i).getAsFloat();
                }
                p.put(x.getKey(), v);
            }
            this.poses.put(e.getKey(), p);
        }
    }

    // ------------------------------------------------------------------------------------- one showing of it
    private static Film now;
    private static int entity;
    private static Vec3 from = Vec3.ZERO;
    private static float turn;
    private static boolean sky;
    private static final Map<String, CompletableFuture<Place.Laid>> MAKING = new LinkedHashMap<>();
    private static final Map<String, Place.Mesh> MADE = new HashMap<>();
    private static final Map<Integer, RenderTarget> SEEN = new HashMap<>();
    private static final Map<Long, BlockState> GROUND = new HashMap<>();
    private static final Map<Long, Integer> HIGH = new HashMap<>();
    private static final Map<BlockState, Place.Look> LOOKS = new HashMap<>();
    private static float[] parked;
    private static long worst;
    private static int frames;
    private static long began;

    /** The film of this kind and of this one, if it has one: it begins now. */
    public static Film open(MovieNet.Play p) {
        close();
        JsonObject j = Reels.page(p.kind(), p.who());
        Minecraft mc = Minecraft.getInstance();
        if (j == null || mc.level == null || pix == null || pane == null || post == null) {
            return null;
        }
        try {
            now = new Film(j);
        } catch (RuntimeException ex) {
            org.slf4j.LoggerFactory.getLogger("OROR Film").error("{} {}", p.kind(), p.who(), ex);
            return null;
        }
        entity = p.entity();
        from = new Vec3(p.x(), p.y(), p.z());
        turn = p.yaw();
        parked = null;
        worst = 0;
        frames = 0;
        began = System.nanoTime();
        sky = mc.level.canSeeSky(BlockPos.containing(from).above(2));
        ground();
        List<Thing> sets = new ArrayList<>(now.things.stream().filter(t -> "set".equals(t.k)).toList());
        sets.sort(java.util.Comparator.comparingDouble(t -> now.first(t)));
        Place land = sets.stream().anyMatch(t -> t.src.startsWith("land")) ? Place.land(mc.level, BlockPos.containing(from), !sky, now.way()) : null;
        for (Thing t : sets) {
            MAKING.computeIfAbsent(t.key, k -> CompletableFuture.supplyAsync(() -> {
                try {
                    return ("land".equals(t.src) ? land : t.src.startsWith("land@") ? land.of(block(t.src.substring(5))) : Place.read(t.src)).lay(t.amb, t.lamp, t.out, t.eyes, t.cut);
                } catch (java.io.IOException | RuntimeException ex) {
                    org.slf4j.LoggerFactory.getLogger("OROR Film").error("set {}", t.src, ex);
                    return null;
                }
            }, HANDS));
        }
        return now;
    }

    /** Where the eye is while it sees a copy of the place (in the copy's own blocks: x y z and how much is to be clear about it), and from there to what it looks at. */
    private List<float[]> way() {
        List<float[]> o = new ArrayList<>();
        double y = Math.toRadians(turn), cs = Math.cos(y), sn = Math.sin(y);
        for (double t = 0; t < this.ticks; t += 3) {
            int b = this.base(t);
            double at = t;
            if (b == 0 || this.things.stream().noneMatch(k -> "set".equals(k.k) && k.src.startsWith("land") && k.room == b && k.on(at))) {
                continue;
            }
            float[] c = this.cam.at(t);
            double dx = c[3] - c[0], dy = c[4] - c[1], dz = c[5] - c[2], l = Math.sqrt(dx * dx + dy * dy + dz * dz), far = Math.min(l, 26);
            for (double d = 0; d <= far; d += 1.5) {
                double x = c[0] + dx / l * d, h = c[1] + dy / l * d, z = c[2] + dz / l * d;
                if (Math.hypot(x, z) < LANDS) {
                    o.add(new float[] {(float) (fr(from.x) + x * cs - z * sn + Place.LAND / 2), (float) (fr(from.y) + h + Place.UNDER), (float) (fr(from.z) + x * sn + z * cs + Place.LAND / 2), d < 2 ? 2.4F : 1.3F});
                }
            }
        }
        return o;
    }

    private static final double LANDS = Place.LAND / 2D - 2;

    /** When it is first wanted: from the time its room is seen. */
    private double first(Thing t) {
        double at = t.on0;
        if (t.room != 0) {
            double seen = 1e9;
            for (Thing p : this.things) {
                if ("pane".equals(p.k) && (p.into == t.room || p.into2 == t.room)) {
                    seen = Math.min(seen, p.on0 + p.into);
                }
            }
            for (Post p : this.posts) {
                if (p.behind == t.room || p.front == t.room) {
                    seen = Math.min(seen, p.on0);
                }
            }
            at = Math.max(at, seen);
        }
        return at;
    }

    public static void close() {
        if (now != null && frames > 0) {
            org.slf4j.LoggerFactory.getLogger("OROR Film").info("FILM-SHOWN {\"ticks\":{},\"frames\":{},\"fps\":{},\"worstMs\":{},\"sets\":{},\"faces\":{},\"late\":{}}", now.ticks, frames,
                Math.round(frames / Math.max(.05, (System.nanoTime() - began) / 1e9)), worst / 1000000, MADE.size(), MADE.values().stream().mapToInt(m -> m.faces).sum(), MAKING.size());
        }
        now = null;
        MAKING.values().forEach(f -> f.thenAccept(l -> {
            if (l != null) {
                l.drop();
            }
        }));
        MAKING.clear();
        MADE.values().forEach(Place.Mesh::close);
        MADE.clear();
        SEEN.values().forEach(RenderTarget::destroyBuffers);
        SEEN.clear();
        GROUND.clear();
        HIGH.clear();
        LOOKS.clear();
        OTHERS.clear();
    }

    /** The world's own blocks round about: they are what leaps and flies. */
    private static void ground() {
        var l = Minecraft.getInstance().level;
        BlockPos o = BlockPos.containing(from);
        for (int x = -16; x <= 16; x++) {
            for (int z = -16; z <= 16; z++) {
                BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(o.getX() + x, o.getY() + 4, o.getZ() + z);
                for (int k = 0; k < 10; k++, p.move(Direction.DOWN)) {
                    BlockState s = l.getBlockState(p);
                    if (s.getRenderShape() == RenderShape.MODEL && s.isSolidRender(l, p)) {
                        GROUND.put(key(x, z), s);
                        HIGH.put(key(x, z), p.getY() + 1 - o.getY());
                        break;
                    }
                }
            }
        }
    }

    private static long key(int x, int z) {
        return (long) x << 32 | z & 0xFFFFFFFFL;
    }

    public static boolean shows() {
        return now != null;
    }

    /** What is heard at this tick. */
    public void sound(int t) {
        for (Object[] s : this.sounds) {
            if ((int) Math.round((Double) s[0]) == t) {
                ResourceLocation r = ResourceLocation.tryParse((String) s[1]);
                if (r != null) {
                    Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvent.createVariableRangeEvent(r), (Float) s[3], (Float) s[2]));
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------- the eye
    private int base(double t) {
        return Math.round(this.base.raw(this.base.key(t))[0]);
    }

    private float[] shift(int room, double t) {
        Room r = this.rooms.get(room);
        return r == null || r.shift == null ? null : r.shift.at(t);
    }

    /** Whether the world itself is seen now: as the place we are in, or through an opening of it. */
    private boolean world(double t) {
        int b = this.base(t);
        if (b == 0) {
            return true;
        }
        for (Thing p : this.things) {
            if ("pane".equals(p.k) && p.room == b && p.into == 0 && p.on(t)) {
                return true;
            }
        }
        return false;
    }

    private double tremble(double t) {
        double s = 0;
        for (double[] k : this.shakes) {
            if (t >= k[0]) {
                s = Math.max(s, k[1] * Math.exp(-(t - k[0]) / k[2]));
            }
        }
        return s;
    }

    /** yaw, pitch, roll (degrees), as they are in the film's room. */
    private double[] look(float[] c, double t) {
        double dx = c[3] - c[0], dy = c[4] - c[1], dz = c[5] - c[2], s = this.tremble(t) * .02;
        return new double[] {Math.toDegrees(Math.atan2(-dx, dz) + Math.sin(t * 2.9) * s), Math.toDegrees(-Math.atan2(dy, Math.hypot(dx, dz)) + Math.cos(t * 3.7) * s), (c.length > 7 ? c[7] : 0) + Math.toDegrees(Math.sin(t * 2.1) * s)};
    }

    /** Where the game's own eye is for it. */
    public MovieClient.Pose pose(double t) {
        float[] c = this.cam.at(t);
        double[] l = this.look(c, t);
        if (this.world(t) || parked == null) {
            float[] s = this.shift(0, t);
            parked = new float[] {c[0] - (s == null ? 0 : s[0]), c[1] - (s == null ? 0 : s[1]), c[2] - (s == null ? 0 : s[2])};
        }
        double y = Math.toRadians(turn), cs = Math.cos(y), sn = Math.sin(y);
        Vec3 at = from.add(parked[0] * cs - parked[2] * sn, parked[1], parked[0] * sn + parked[2] * cs);
        var mc = Minecraft.getInstance();
        if (this.base(t) == 0 && mc.level != null && mc.player != null) {                   // (in the same open place as he is, not within a wall)
            Vec3 o = from.add(0, 1.7, 0);
            var hit = mc.level.clip(new net.minecraft.world.level.ClipContext(o, at, net.minecraft.world.level.ClipContext.Block.VISUAL, net.minecraft.world.level.ClipContext.Fluid.NONE, mc.player));
            if (hit.getType() != net.minecraft.world.phys.HitResult.Type.MISS && hit.getLocation().distanceToSqr(o) > 2) {
                at = hit.getLocation().add(o.subtract(at).normalize().scale(.4));
            }
        }
        return new MovieClient.Pose(at, (float) (l[0] + turn), (float) Mth.clamp(l[1], -89.9, 89.9), (float) l[2], c.length > 6 ? c[6] : 60);
    }

    // ------------------------------------------------------------------------------------- the one himself, posed
    private static Thing drawn;
    private static double when;

    /** While a film draws him: its pose, whither his blade points, how his clothes are blown (client/GodMotion asks). */
    public static boolean posed(Object model, LivingEntity e, Map<String, ModelPart> p) {
        Film f = now;
        Thing o = drawn;
        if (f == null || o == null || p == null) {
            return false;
        }
        float wind = Track.at(o.wind, when, 0)[0];
        for (Map.Entry<String, ModelPart> x : p.entrySet()) {
            String n = x.getKey();
            if (n.endsWith("~")) {
                continue;
            }
            ModelPart m = x.getValue();
            if (n.startsWith("pod_")) {                                   // what the ball can put forth: only what the film asks for, and as large
                m.xScale = m.yScale = m.zScale = 0;
                continue;
            }
            if (n.contains("_p") && (n.startsWith("skirt") || n.startsWith("robe") || n.startsWith("hakama") || n.startsWith("coat")) || n.startsWith("cape")) {
                m.xRot += wind * .5F + .06F * Mth.sin((float) when * .35F + m.x * 3 + m.z) * (1 + 2 * Math.abs(wind));
            } else if (n.startsWith("hair") || n.startsWith("tail")) {
                m.xRot += wind * .35F;
            }
        }
        if (o.poseT != null) {
            int n = o.poseT.length, i = 0;
            while (i < n - 1 && when >= o.poseT[i + 1]) {
                i++;
            }
            Map<String, float[]> a = f.poses.getOrDefault(o.poseN[i], Map.of()), b = i < n - 1 ? f.poses.getOrDefault(o.poseN[i + 1], Map.of()) : a;
            float u = i < n - 1 ? (float) Track.ease(o.poseW[i], (when - o.poseT[i]) / (o.poseT[i + 1] - o.poseT[i])) : 0;
            java.util.Set<String> all = new java.util.HashSet<>(a.keySet());
            all.addAll(b.keySet());
            for (String k : all) {
                ModelPart m = p.get(k);
                if (m == null || k.startsWith("aim")) {
                    continue;
                }
                float[] x = a.get(k), y = b.get(k);
                m.xRot += mix(x, y, 0, u);
                m.yRot += mix(x, y, 1, u);
                m.zRot += mix(x, y, 2, u);
                m.x += mix(x, y, 3, u);
                m.y += mix(x, y, 4, u);
                m.z += mix(x, y, 5, u);
                if (k.startsWith("pod_")) {
                    m.xScale = m.yScale = m.zScale = mix(x, y, 6, u);
                } else if (!k.equals("saya")) {
                    m.yScale += mix(x, y, 6, u);
                }
            }
            for (int side = 0; side < 2; side++) {
                String k = side == 0 ? "aim_r" : "aim_l";
                if ((a.containsKey(k) || b.containsKey(k)) && !(side == 0 ? e.getMainHandItem() : e.getOffhandItem()).isEmpty()) {
                    Hold.turn(model, side == 1, Hold.aim(e, p, side == 1, a.get(k), b.get(k), u));
                }
            }
        }
        Hold.bare(model, Track.at(o.bare, when, -1)[0]);              // (empty hands, unless the film says otherwise)
        return true;
    }

    private static float mix(float[] a, float[] b, int i, float u) {
        float x = a == null || a.length <= i ? 0 : a[i], y = b == null || b.length <= i ? 0 : b[i];
        return x + (y - x) * u;
    }

    /** He himself is not where he stands in the world while the film has him. */
    /** He is in the film just now, and what is about him with him. */
    static boolean hides(int id) {
        return now != null && id == entity;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void hide(RenderLivingEvent.Pre<?, ?> e) {
        if (now != null && drawn == null && (e.getEntity().getId() == entity || e.getEntity() == Minecraft.getInstance().player)) {      // (nor does he who watches stand in the picture)
            e.setCanceled(true);
        }
    }

    // ------------------------------------------------------------------------------------- how it is drawn
    /** What stands about a drawing: the eye's turn, the lens, the haze. */
    private static final class Eye {
        Matrix4f view, lens, back;
        float[] fog = {.6F, .7F, .9F};
        float near = 1e6F, far = 2e6F;
        int light = 0xF000F0;
        int w, h;
    }

    private static float[] rgb(Track t, double at, float... d) {
        return Track.at(t, at, d);
    }

    private static Matrix4f stand(Track at, Track rot, Track size, float[] mid, double t) {
        float[] a = Track.at(at, t, 0, 0, 0), r = Track.at(rot, t, 0, 0, 0), s = Track.at(size, t, 1);
        Matrix4f m = new Matrix4f().translate(a[0], a[1], a[2]).rotateY((float) Math.toRadians(r[0]));
        if (r.length > 1) {
            m.rotateX((float) Math.toRadians(r[1]));
        }
        if (r.length > 2) {
            m.rotateZ((float) Math.toRadians(r[2]));
        }
        m.scale(s[0], s.length > 1 ? s[1] : s[0], s.length > 2 ? s[2] : s[0]);
        return mid == null ? m : m.translate(-mid[0], -mid[1], -mid[2]);
    }

    private static double fr(double x) {
        return x - Math.floor(x);
    }

    static double hash(double i, double k) {
        return fr(Math.sin(i * 127.1 + k * 311.7) * 43758.5453);
    }

    private static void lay(BufferBuilder b, ShaderInstance s, Matrix4f view, Matrix4f lens) {
        MeshData d = b.build();
        if (d == null) {
            return;
        }
        VertexBuffer v = d.drawState().format().getImmediateDrawVertexBuffer();
        v.bind();
        v.upload(d);
        v.drawWithShader(view, lens, s);
        VertexBuffer.unbind();
    }

    private static BufferBuilder quads(VertexFormat f) {
        return Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, f);
    }

    private static final float[][] CORNERS = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};

    /** A square of the plane z = 0 about its middle. */
    private static void square(BufferBuilder b, Matrix4f m, float r, float g, float bl, float a) {
        for (float[] c : CORNERS) {
            b.addVertex(m, c[0] - .5F, c[1] - .5F, 0).setUv(c[0], c[1]).setColor(r, g, bl, a);
        }
    }

    private static void additive() {
        RenderSystem.enableBlend();
        RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
    }

    private static final Matrix4f SAME = new Matrix4f();

    private static void sheet(ShaderInstance s) {
        BufferBuilder b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
        b.addVertex(-1, -1, 0).setUv(0, 0).setColor(-1);
        b.addVertex(1, -1, 0).setUv(1, 0).setColor(-1);
        b.addVertex(1, 1, 0).setUv(1, 1).setColor(-1);
        b.addVertex(-1, 1, 0).setUv(0, 1).setColor(-1);
        lay(b, s, SAME, SAME);
    }

    /** The picture as it is. */
    private static void show(int tex) {
        sheet(plain(tex));
    }

    /** A picture as it is, whole (the game's own shader leaves out every dot without an alpha, such as the void under the world's edge). */
    private static ShaderInstance plain(int tex) {
        RenderSystem.setShaderColor(1, 1, 1, 1);
        hang(0, tex);
        post.safeGetUniform("Op").set(8F);
        return post;
    }

    /** That picture, on that nail, whatever the game believes to hang there: others hang theirs past its books, and then it thinks ours is there already (seen: the sheet of all blocks over the whole picture, for a tick or two). */
    private static void hang(int nail, int tex) {
        GlStateManager._activeTexture(33984 + (nail == 0 ? 1 : 0));
        GlStateManager._activeTexture(33984 + nail);
        GlStateManager._bindTexture(0);
        GlStateManager._bindTexture(tex);
        GlStateManager._activeTexture(33984);
        RenderSystem.setShaderTexture(nail, tex);
    }

    private RenderTarget target(int n, int w, int h) {
        RenderTarget t = SEEN.get(n);
        if (t == null || t.width != w || t.height != h) {
            if (t != null) {
                t.destroyBuffers();
            }
            t = new TextureTarget(w, h, true, Minecraft.ON_OSX);
            t.setFilterMode(GL11.GL_LINEAR);
            SEEN.put(n, t);
        }
        return t;
    }

    private void want(int n, double t, int deep, List<Integer> need) {
        if (need.contains(n) || deep < 0) {
            return;
        }
        need.add(n);                                                    // (so that no ring of rooms asks for itself)
        for (Thing o : this.things) {
            if ("pane".equals(o.k) && o.room == n && o.on(t)) {
                this.want(o.into, t, deep - 1, need);
                if (o.into2 >= 0) {
                    this.want(o.into2, t, deep - 1, need);
                }
            }
        }
        need.remove((Integer) n);
        need.add(n);                                                    // (what is seen through it is drawn before it)
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void see(RenderLevelStageEvent e) {
        if (now == null || e.getStage() != RenderLevelStageEvent.Stage.AFTER_LEVEL) {
            return;
        }
        double t = MovieClient.time(e.getPartialTick().getGameTimeDeltaPartialTick(false));
        if (t < 0) {
            return;
        }
        float[] fogC = RenderSystem.getShaderFogColor().clone();
        float f0 = RenderSystem.getShaderFogStart(), f1 = RenderSystem.getShaderFogEnd();
        long a = System.nanoTime();
        try {
            now.frame(e, t);
        } catch (RuntimeException ex) {
            org.slf4j.LoggerFactory.getLogger("OROR Film").error("the film stops", ex);
            close();
        } finally {
            RenderSystem.setShaderFogColor(fogC[0], fogC[1], fogC[2], fogC[3]);
            RenderSystem.setShaderFogStart(f0);
            RenderSystem.setShaderFogEnd(f1);
            RenderSystem.setShaderColor(1, 1, 1, 1);
            RenderSystem.disableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.enableCull();
            RenderSystem.enableDepthTest();
            RenderSystem.depthMask(true);
            Minecraft.getInstance().getMainRenderTarget().bindWrite(true);
        }
        worst = Math.max(worst, System.nanoTime() - a);
        frames++;
    }

    private void frame(RenderLevelStageEvent e, double t) {
        Minecraft mc = Minecraft.getInstance();
        RenderTarget main = mc.getMainRenderTarget();
        int up = 0;
        for (var it = MAKING.entrySet().iterator(); it.hasNext() && up < 2;) {
            var m = it.next();
            if (m.getValue().isDone()) {
                Place.Laid l = m.getValue().join();
                if (l != null) {
                    MADE.put(m.getKey(), l.up());
                }
                it.remove();
                up++;
            }
        }
        float[] c = this.cam.at(t);
        int b = this.base(t);
        Eye own = new Eye();
        double[] l = this.look(c, t);
        own.view = new Matrix4f().rotateZ((float) Math.toRadians(l[2])).rotateX((float) Math.toRadians(l[1])).rotateY((float) (Math.PI + Math.toRadians(l[0]))).translate(-c[0], -c[1], -c[2]);
        float shape = main.width / (float) main.height;
        own.lens = new Matrix4f().perspective((float) Math.toRadians(c.length > 6 ? c[6] : 60), shape, .05F, 700);
        // the world's own eye: what is drawn in the world must lie where the world lies
        Eye real = new Eye();
        Vec3 cp = e.getCamera().getPosition();
        real.view = new Matrix4f(e.getModelViewMatrix()).translate((float) (from.x - cp.x), (float) (from.y - cp.y), (float) (from.z - cp.z)).rotateY((float) -Math.toRadians(turn));
        real.lens = new Matrix4f(e.getProjectionMatrix());
        real.light = mc.level == null ? 0xF000F0 : LevelRenderer.getLightColor(mc.level, BlockPos.containing(from.x, from.y + .5, from.z));
        real.fog = RenderSystem.getShaderFogColor().clone();
        real.near = RenderSystem.getShaderFogStart();
        real.far = RenderSystem.getShaderFogEnd();
        if (this.world(t)) {                                            // (and what is seen through openings hangs together with it)
            float[] s = this.shift(0, t);
            own.view = new Matrix4f(real.view);
            if (s != null) {
                own.view.translate(-s[0], -s[1], -s[2]);
            }
        }
        for (Eye y : new Eye[] {own, real}) {
            Matrix4f q = new Matrix4f(y.view).setTranslation(0, 0, 0);
            y.back = q.transpose();
        }
        int fps = mc.getFps(), deep = fps >= 50 ? 8 : fps >= 25 ? 4 : 2;
        float part = fps >= 70 ? 1 : fps >= 35 ? .75F : .5F;
        int w = Math.max(64, (int) (main.width * part)), h = Math.max(36, (int) (main.height * part));
        List<Integer> need = new ArrayList<>();
        List<Post> done = this.posts.stream().filter(p -> t >= p.on0 && t < p.on1).toList();
        for (Post p : done) {
            if (p.behind >= 0) {
                this.want(p.behind, t, deep, need);
            }
        }
        this.want(b, t, deep, need);
        // the world first, as it lies there already
        if (this.world(t)) {
            real.w = main.width;
            real.h = main.height;
            main.bindWrite(true);
            if (!sky) {
                RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
            }
            this.things(0, t, real, need, true, false);
        }
        for (int n : need) {
            if (n == 0) {
                if (b != 0 || !done.isEmpty() || need.size() > 1) {     // a picture of it, for the openings and for what is done to it
                    copy(main, this.target(0, main.width, main.height));
                }
                continue;
            }
            RenderTarget r = this.target(n, w, h);
            r.setClearColor(0, 0, 0, 1);
            r.clear(Minecraft.ON_OSX);
            r.bindWrite(true);
            Eye y = new Eye();
            y.view = new Matrix4f(own.view);
            y.back = own.back;
            y.lens = own.lens;
            y.w = w;
            y.h = h;
            float[] s = this.shift(n, t);
            if (s != null) {
                y.view.translate(s[0], s[1], s[2]);
            }
            this.room(n, t, y, need);
        }
        if (this.world(t) && b == 0 && need.stream().anyMatch(n -> n != 0)) {      // the world's openings, now that what is in them is there
            main.bindWrite(true);
            this.things(0, t, real, need, false, true);
            if (!done.isEmpty()) {
                copy(main, this.target(0, main.width, main.height));
            }
        }
        if (b == 0 && done.isEmpty()) {
            return;
        }
        // what is done to the picture
        int src = this.target(b, b == 0 ? main.width : w, b == 0 ? main.height : h).getColorTextureId(), k = 0;
        for (Post p : done) {
            RenderTarget o = this.target(1000 + k % 2, main.width, main.height);
            k++;
            o.bindWrite(true);
            RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
            RenderSystem.disableDepthTest();
            RenderSystem.disableBlend();
            RenderSystem.disableCull();
            own.w = main.width;
            own.h = main.height;
            this.act(p, t, src, own, shape, need);
            src = o.getColorTextureId();
        }
        main.bindWrite(true);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableBlend();
        RenderSystem.disableCull();
        show(src);
    }

    private static void copy(RenderTarget a, RenderTarget b) {
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, a.frameBufferId);
        GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER, b.frameBufferId);
        GlStateManager._glBlitFrameBuffer(0, 0, a.width, a.height, 0, 0, b.width, b.height, GL11.GL_COLOR_BUFFER_BIT, GL11.GL_NEAREST);
        GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, 0);
    }

    private static void haze(Eye y, boolean none) {
        RenderSystem.setShaderFogColor(y.fog[0], y.fog[1], y.fog[2], 1);
        RenderSystem.setShaderFogStart(none ? 1e6F : y.near);
        RenderSystem.setShaderFogEnd(none ? 2e6F : y.far);
    }

    private void room(int n, double t, Eye y, List<Integer> need) {
        Room r = this.rooms.getOrDefault(n, new Room());
        if (r.sky != null) {
            y.fog = r.sky.low.at(t).clone();
        }
        if (!r.clear && r.fog != null) {
            float[] f = r.fog.at(t);
            y.near = f[0];
            y.far = f[1];
        }
        if (r.sky != null) {
            this.heaven(r.sky, t, y);
        }
        this.things(n, t, y, need, true, true);
    }

    private void heaven(Sky s, double t, Eye y) {
        Matrix4f v = new Matrix4f(y.view).setTranslation(0, 0, 0);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.disableBlend();
        float[] up = s.top.at(t), lo = s.low.at(t), un = Track.at(s.under, t, lo);
        BufferBuilder b = quads(DefaultVertexFormat.POSITION_COLOR);
        for (int i = 0; i < 24; i++) {
            for (int j = -12; j < 12; j++) {
                double a0 = i / 24D * Math.PI * 2, a1 = (i + 1) / 24D * Math.PI * 2, b0 = j / 12D * Math.PI / 2, b1 = (j + 1) / 12D * Math.PI / 2;
                double[][] p = {{a0, b0}, {a1, b0}, {a1, b1}, {a0, b1}};
                for (double[] q : p) {
                    float k = (float) Mth.clamp(Math.sin(q[1]) * 1.6, -1, 1);
                    float[] o = k < 0 ? un : up;
                    float m = Math.abs(k);
                    b.addVertex((float) (Math.cos(q[0]) * Math.cos(q[1]) * 90), (float) (Math.sin(q[1]) * 90), (float) (Math.sin(q[0]) * Math.cos(q[1]) * 90)).setColor(lo[0] + (o[0] - lo[0]) * m, lo[1] + (o[1] - lo[1]) * m, lo[2] + (o[2] - lo[2]) * m, 1F);
                }
            }
        }
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        lay(b, RenderSystem.getShader(), v, y.lens);
        additive();
        float st = Track.at(s.stars, t, 0)[0];
        if (st > .01F) {
            b = quads(DefaultVertexFormat.POSITION_COLOR);
            for (int i = 0; i < 700; i++) {
                double a = hash(i, 21) * 6.2832, h = hash(i, 22) * 2 - 1, z = .12 + .22 * hash(i, 23);
                Matrix4f m = new Matrix4f().rotateY((float) a).rotateX((float) -Math.asin(h)).translate(0, 0, 80);
                float al = (float) (st * (.4 + .6 * hash(i, 24)));
                for (float[] c : CORNERS) {
                    b.addVertex(m, (float) ((c[0] * 2 - 1) * z), (float) ((c[1] * 2 - 1) * z), 0).setColor(1F, 1F, 1F, al);
                }
            }
            lay(b, RenderSystem.getShader(), v, y.lens);
        }
        for (Light l : s.lights) {                                      // the world's own sun and moon
            float[] r = Track.at(l.at, t, 0, 45), c = Track.at(l.tint, t, 1, 1, 1);
            float z = Track.at(l.size, t, 20)[0] * (l.moon ? 2F : 2.4F);       // (of the picture's square only the middle is the thing)
            Matrix4f m = new Matrix4f().rotateY((float) Math.toRadians(r[0])).rotateX((float) -Math.toRadians(r[1])).translate(0, 0, 85).rotateZ((float) Math.toRadians(r.length > 2 ? r[2] : 0)).scale(z, z, 1);
            b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
            for (float[] q : CORNERS) {
                b.addVertex(m, q[0] - .5F, q[1] - .5F, 0).setUv(l.moon ? q[0] * .25F : q[0], l.moon ? q[1] * .5F : q[1]).setColor(Math.min(1, c[0]), Math.min(1, c[1]), Math.min(1, c[2]), 1F);
            }
            RenderSystem.setShaderTexture(0, ResourceLocation.withDefaultNamespace(l.moon ? "textures/environment/moon_phases.png" : "textures/environment/sun.png"));
            RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
            ShaderInstance sh = RenderSystem.getShader();
            lay(b, sh, v, y.lens);
            RenderSystem.setShader(GameRenderer::getPositionColorShader);
        }
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
        RenderSystem.enableCull();
    }

    private void things(int n, double t, Eye y, List<Integer> need, boolean solid, boolean open) {
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.depthMask(true);
        if (solid) {
            for (Thing o : this.things) {
                if (o.room != n || !o.on(t)) {
                    continue;
                }
                switch (o.k) {
                    case "set" -> {
                        Place.Mesh m = MADE.get(o.key);
                        if (m != null) {
                            float[] c = Track.at(o.tint, t, 1, 1, 1);
                            haze(y, o.nofog);
                            RenderSystem.setShaderColor(c[0], c[1], c[2], 1);
                            Matrix4f w = stand(o.at, o.rot, o.size, null, t);
                            if (o.src.startsWith("land")) {                 // (it lies along the world's axes, and he stands somewhere on his block)
                                w.rotateY((float) Math.toRadians(turn)).translate((float) (.5 - fr(from.x)), (float) -fr(from.y), (float) (.5 - fr(from.z)));
                            }
                            w.translate(-o.mid[0], -o.mid[1], -o.mid[2]);
                            m.draw(new Matrix4f(y.view).mul(w), y.lens, o.cut == null ? null : ways(o, m, t));
                            RenderSystem.setShaderColor(1, 1, 1, 1);
                        }
                    }
                    case "actor" -> this.actor(o, t, y);
                    case "lumps" -> this.lumps(o, t, y);
                    default -> {
                    }
                }
            }
        }
        if (open) {
            for (Thing o : this.things) {
                if (o.room == n && o.on(t) && "pane".equals(o.k)) {
                    this.pane(o, t, y, need);
                }
            }
        }
        if (solid && n != 0 || open && n == 0 || solid && !need.stream().anyMatch(k -> k != 0)) {
            for (Thing o : this.things) {
                if (o.room == n && o.on(t) && "pix".equals(o.k)) {
                    this.pix(o, t, y);
                }
            }
        }
    }

    /** Where each slice of a set stands beside its place just now (player.js: sliceAt). */
    private static Matrix4f[] ways(Thing o, Place.Mesh m, double t) {
        Matrix4f[] out = new Matrix4f[m.solid.length];
        double v = Track.at(o.move, t, 1)[0], A = o.amp, a0 = o.src.startsWith("land") ? Math.toRadians(turn) : 0, cs = Math.cos(a0), sn = Math.sin(a0);
        for (int i = 0; i < out.length; i++) {
            float[] q = m.mids[i];
            double h = hash(i, 31), h2 = hash(i, 32), h3 = hash(i, 33), ex = q[0] - o.mid[0], ez = q[2] - o.mid[2], dx = ex * cs + ez * sn, dz = ez * cs - ex * sn;      // (the place itself lies along the world's axes: its sides are reckoned by the film's)
            switch (o.moves) {
                case "fall" -> {
                    double a = Mth.clamp((v * (1 + o.over_) - i / (double) out.length) / o.over_, 0, 1);
                    out[i] = a <= 0 ? null : new Matrix4f().translate(0, (float) (A * (1 - Track.ease('o', a))), 0);
                }
                case "gone" -> out[i] = v * (1 + o.over_) > i / (double) out.length + o.over_ ? null : new Matrix4f();
                case "lift" -> {
                    double e = dz > 5 ? 0 : Track.ease('s', Mth.clamp(v * 1.35 - h * .35, 0, 1));
                    out[i] = new Matrix4f().translate(0, (float) (A * e * (.35 + .9 * h2)), 0).translate(q[0], q[1], q[2]).rotateY((float) ((h3 - .5) * e * .5)).rotateX((float) ((h2 - .5) * e * .35)).rotateZ((float) ((h - .5) * e * .35)).translate(-q[0], -q[1], -q[2]);
                }
                case "part" -> {
                    double u = Track.ease('s', Mth.clamp(v * 1.6 - Math.abs(dz) / 36 * .6, 0, 1)), far = (dx < 0 ? -1 : 1) * A * u;
                    out[i] = new Matrix4f().translate((float) (far * cs), (float) (A * .22 * u * Math.exp(-Math.abs(dx) / 14)), (float) (far * sn));
                }
                case "out" -> {
                    double l = Math.hypot(ex, ez) + .01;
                    out[i] = new Matrix4f().translate((float) (ex / l * A * v), (float) (A * v * (h - .5) * .5), (float) (ez / l * A * v));
                }
                case "glitch" -> {
                    int k = (int) Math.floor(t / 2.5);
                    out[i] = dz < 5 && hash(i * 7 + k, 41) < v ? new Matrix4f().translate(Math.round((hash(i + k * 13, 42) - .5) * A * 2), Math.round((hash(i + k * 17, 43) - .35) * A), Math.round((hash(i + k * 19, 44) - .5) * A * 2)) : new Matrix4f();
                }
                default -> out[i] = new Matrix4f();
            }
        }
        return out;
    }

    private void pane(Thing o, double t, Eye y, List<Integer> need) {
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.depthMask(true);
        RenderTarget a = need.contains(o.into) ? SEEN.get(o.into) : null, b = o.into2 >= 0 && need.contains(o.into2) ? SEEN.get(o.into2) : null;
        Matrix4f m = stand(o.at, o.rot, o.size, null, t);
        RenderSystem.disableCull();
        BufferBuilder q = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
        int n = o.sides;
        float tw = n == 4 ? Mth.HALF_PI / 2 : 0;
        for (int i = 0; i < n; i++) {
            float a0 = tw + i / (float) n * Mth.TWO_PI, a1 = tw + (i + 1) / (float) n * Mth.TWO_PI;
            q.addVertex(m, 0, 0, 0).setUv(0, 0).setColor(-1);
            q.addVertex(m, Mth.cos(a0), Mth.sin(a0), 0).setUv(1, 0).setColor(-1);
            q.addVertex(m, Mth.cos(a1), Mth.sin(a1), 0).setUv(1, 0).setColor(-1);
            q.addVertex(m, 0, 0, 0).setUv(0, 0).setColor(-1);
        }
        if (a == null) {                                                // (too deep to be drawn on this machine: that place's own haze)
            Room r = this.rooms.get(o.into);
            float[] c = r != null && r.sky != null ? r.sky.low.at(t) : new float[] {.70F, .80F, .95F};
            RenderSystem.setShaderColor(c[0], c[1], c[2], 1);
            RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
            ShaderInstance s = RenderSystem.getShader();
            hang(0, white());
            lay(q, s, y.view, y.lens);
            RenderSystem.setShaderColor(1, 1, 1, 1);
        } else {
            hang(0, a.getColorTextureId());     // (a draw takes its samplers from here, whatever the shader was told)
            hang(1, (b == null ? a : b).getColorTextureId());
            pane.safeGetUniform("Size").set((float) y.w, (float) y.h);
            pane.safeGetUniform("Life").set((float) t);
            pane.safeGetUniform("Mix").set(b == null ? 0F : Track.at(o.mix, t, 0)[0]);
            pane.safeGetUniform("Edge").set(o.edge[0], o.edge[1], o.edge[2], 1F);
            lay(q, pane, y.view, y.lens);
        }
        RenderSystem.enableCull();
    }

    private static int white() {
        return Minecraft.getInstance().getTextureManager().getTexture(ResourceLocation.withDefaultNamespace("textures/misc/white.png")).getId();
    }

    private void pix(Thing o, double t, Eye y) {
        float u = (float) ((t - o.on0) / (o.on1 - o.on0)), al = Track.at(o.alpha, t, 1)[0];
        if (al < .01F) {
            return;
        }
        float[] s = Track.at(o.size, t, 1), c = Track.at(o.tint, t, 1, 1, 1);
        float sy = s.length > 1 ? s[1] : s[0];
        Matrix4f m;
        if (o.face) {
            float[] a = Track.at(o.at, t, 0, 0, 0), r = Track.at(o.rot, t, 0, 0, 0);
            m = new Matrix4f().translate(a[0], a[1], a[2]).mul(y.back).rotateZ((float) Math.toRadians(r.length > 2 ? r[2] : 0)).scale(s[0], sy, 1);
        } else {
            m = stand(o.at, o.rot, null, null, t).scale(s[0], sy, 1);
        }
        BufferBuilder b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
        square(b, m, Math.min(1, c[0]), Math.min(1, c[1]), Math.min(1, c[2]), 1);
        RenderSystem.enableBlend();
        if (o.solid) {
            RenderSystem.defaultBlendFunc();
        } else {
            additive();
        }
        RenderSystem.disableCull();
        RenderSystem.depthMask(false);
        RenderSystem.enableDepthTest();                                 // (whoever was drawn before has put the test off behind him)
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        if (o.over) {
            RenderSystem.disableDepthTest();
        }
        pix.safeGetUniform("Kind").set((float) SHAPES.getOrDefault(o.shape, 5));
        pix.safeGetUniform("Life").set(Track.at(o.go, t, u)[0]);
        pix.safeGetUniform("Clock").set((float) (t / 20));
        pix.safeGetUniform("Seed").set((float) o.seed);
        pix.safeGetUniform("Dots").set((float) o.dots, o.dots * sy / s[0]);
        pix.safeGetUniform("Other").set(o.other[0], o.other[1], o.other[2], al);
        lay(b, pix, y.view, y.lens);
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        RenderSystem.defaultBlendFunc();
    }

    // ------------------------------------------------------------------------------------- him
    private void actor(Thing o, double t, Eye y) {
        Minecraft mc = Minecraft.getInstance();
        LivingEntity who = o.who != null && o.who.indexOf(':') >= 0 ? other(o) : mc.level != null && mc.level.getEntity(entity) instanceof LivingEntity l ? l : null;
        if (who == null) {
            return;
        }
        if (o.walk != null && o.stepped != (int) t) {
            o.stepped = (int) t;
            who.walkAnimation.update(o.walk.at(t)[0], .4F);
            who.tickCount++;
        }
        PoseStack ps = new PoseStack();
        ps.mulPose(stand(o.at, o.rot, o.size, null, t));
        float[] keep = {who.yBodyRot, who.yBodyRotO, who.yHeadRot, who.yHeadRotO, who.getYRot(), who.yRotO, who.getXRot(), who.xRotO};
        who.yBodyRot = who.yBodyRotO = who.yHeadRot = who.yHeadRotO = who.yRotO = who.xRotO = 0;
        who.setYRot(0);
        who.setXRot(0);
        float[] c = Track.at(o.light, t, 1, 1, 1);
        var st = RenderSystem.getModelViewStack();
        Matrix4f was = new Matrix4f(RenderSystem.getProjectionMatrix());
        VertexSorting sort = RenderSystem.getVertexSorting();
        st.pushMatrix();
        st.set(y.view);
        RenderSystem.applyModelViewMatrix();
        RenderSystem.setProjectionMatrix(y.lens, VertexSorting.DISTANCE_TO_ORIGIN);
        haze(y, false);
        RenderSystem.setShaderColor(c[0], c[1], c[2], 1);
        drawn = o;
        when = t;
        var buf = mc.renderBuffers().bufferSource();
        var d = mc.getEntityRenderDispatcher();
        try {
            buf.endBatch();
            d.setRenderShadow(false);
            d.getRenderer(who).render(who, 0, (float) fr(t), ps, buf, y.light);
            buf.endBatch();
        } finally {
            drawn = null;
            d.setRenderShadow(true);
            RenderSystem.setShaderColor(1, 1, 1, 1);
            RenderSystem.setProjectionMatrix(was, sort);
            st.popMatrix();
            RenderSystem.applyModelViewMatrix();
            who.yBodyRot = keep[0];
            who.yBodyRotO = keep[1];
            who.yHeadRot = keep[2];
            who.yHeadRotO = keep[3];
            who.setYRot(keep[4]);
            who.yRotO = keep[5];
            who.setXRot(keep[6]);
            who.xRotO = keep[7];
        }
    }

    private static final Map<Thing, LivingEntity> OTHERS = new java.util.IdentityHashMap<>();

    /** One of the world's own, for the film only: it is in no world. */
    private static LivingEntity other(Thing o) {
        return OTHERS.computeIfAbsent(o, k -> {
            var l = Minecraft.getInstance().level;
            ResourceLocation r = ResourceLocation.tryParse(o.who);
            net.minecraft.world.entity.Entity e = l == null || r == null || !BuiltInRegistries.ENTITY_TYPE.containsKey(r) ? null : BuiltInRegistries.ENTITY_TYPE.get(r).create(l);
            return e instanceof LivingEntity v ? v : null;
        });
    }

    // ------------------------------------------------------------------------------------- blocks thrown, gathered, leaping
    private static BlockState block(String n) {
        ResourceLocation r = ResourceLocation.tryParse(n);
        return r == null ? Blocks.STONE.defaultBlockState() : BuiltInRegistries.BLOCK.get(r).defaultBlockState();
    }

    private static final Vector3f V = new Vector3f(), N = new Vector3f();

    /** One block, its middle at the middle of m. */
    private void one(BufferBuilder b, Matrix4f m, BlockState s, float[] c, int light) {
        Place.Look l = LOOKS.computeIfAbsent(s, Place.Look::new);
        for (BakedQuad[] f : l.faces) {
            for (BakedQuad q : f) {
                int[] v = q.getVertices();
                int size = v.length / 4, col = l.tint(q);
                Direction d = q.getDirection();
                m.transformDirection(N.set(d.getStepX(), d.getStepY(), d.getStepZ())).normalize();
                float sh = N.y > 0 ? .7F + .3F * N.y - .1F * Math.abs(N.x) : .7F + .2F * N.y - .1F * Math.abs(N.x);
                float r = sh * c[0] * (col == -1 ? 1 : (col >> 16 & 255) / 255F), g = sh * c[1] * (col == -1 ? 1 : (col >> 8 & 255) / 255F), bl = sh * c[2] * (col == -1 ? 1 : (col & 255) / 255F);
                for (int k = 0; k < 4; k++) {
                    m.transformPosition(V.set(Float.intBitsToFloat(v[k * size]) - .5F, Float.intBitsToFloat(v[k * size + 1]) - .5F, Float.intBitsToFloat(v[k * size + 2]) - .5F));
                    b.addVertex(V.x, V.y, V.z).setColor(Mth.clamp(r, 0, 1), Mth.clamp(g, 0, 1), Mth.clamp(bl, 0, 1), 1F).setUv(Float.intBitsToFloat(v[k * size + 4]), Float.intBitsToFloat(v[k * size + 5])).setLight(light).setNormal(N.x, N.y, N.z);
                }
            }
        }
    }

    private void lumps(Thing o, double t, Eye y) {
        double T = t - o.on0, life = o.on1 - o.on0;
        float[] c = Track.at(o.tint, t, 1, 1, 1), p0 = Track.at(o.at, o.on0, 0, 0, 0);
        List<BlockState> of = o.blocks == null ? null : o.blocks.stream().map(Film::block).toList();
        BlockState[] land = GROUND.values().toArray(new BlockState[0]);
        BufferBuilder b = quads(DefaultVertexFormat.BLOCK);
        if ("wave".equals(o.how)) {
            int R = (int) Math.ceil(o.r);
            double cs = Math.cos(Math.toRadians(turn)), sn = Math.sin(Math.toRadians(turn));
            for (int x = -R; x <= R; x++) {
                for (int z = -R; z <= R; z++) {
                    double r = Math.hypot(x, z), h = hash(x * 57 + z, 1);
                    if (r > o.r || r < o.r0) {
                        continue;
                    }
                    double u = (T - r / o.speed - h * 1.5) / o.dur;
                    if (u <= 0 || u >= 1) {
                        continue;
                    }
                    double up = Math.sin(u * Math.PI) * o.high * (1 - .75 * r / o.r) * (.6 + .8 * h);
                    // (the ground there: the world's blocks lie along the world's axes, not the film's)
                    int wx = (int) Math.round(x * cs - z * sn), wz = (int) Math.round(x * sn + z * cs);
                    BlockState s = of != null ? of.get((int) (h * 97) % of.size()) : GROUND.get(key(wx, wz));
                    Integer hi = o.room == 0 ? HIGH.get(key(wx, wz)) : Integer.valueOf(0);
                    if (s == null || hi == null) {
                        continue;
                    }
                    Matrix4f m = new Matrix4f().translate((float) (p0[0] + x), (float) (p0[1] - .5 + up + hi + .02), (float) (p0[2] + z)).rotateY((float) (h * .6 * u) - (float) Math.toRadians(0)).rotateX((float) (z / (r + .01) * up * .22)).rotateZ((float) (-(x / (r + .01)) * up * .22));
                    this.one(b, m, s, c, y.light);
                }
            }
        } else {
            for (int i = 0; i < o.n; i++) {
                double h1 = hash(i, 1), h2 = hash(i, 2), h3 = hash(i, 3), h4 = hash(i, 4), h5 = hash(i, 5), u = (T - o.delay * h5) / Math.max(1, life - o.delay);
                if (u < 0 || u > 1) {
                    continue;
                }
                double tau = u * (life - o.delay), sp = o.speed * (.5 + h4), s = o.big * (.5 + .9 * h3), k = 1;
                double[] p = new double[3];
                if ("gather".equals(o.how) || "burst".equals(o.how)) {
                    boolean g = "gather".equals(o.how);
                    double a = h1 * 6.2832, cc = 1 - 2 * h2 * o.spread, q = Math.sqrt(Math.max(0, 1 - cc * cc));
                    Vector3f n = new Vector3f(o.dir[0], o.dir[1], o.dir[2]).normalize(), e = Math.abs(n.y) > .9F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0), X = new Vector3f(n).cross(e).normalize(), Y = new Vector3f(n).cross(X);
                    double tt = g ? (1 - Track.ease('i', u)) * life : tau, G = g ? 0 : o.fall, dr = o.drag > 0 ? (1 - Math.exp(-o.drag * tt)) / o.drag : tt;
                    for (int j = 0; j < 3; j++) {
                        double w = n.get(j) * cc + (X.get(j) * Math.cos(a) + Y.get(j) * Math.sin(a)) * q, bx = o.box.length > j ? o.box[j] : 0;
                        p[j] = p0[j] + (hash(i, 11 + j) - .5) * bx + w * sp * dr;
                    }
                    p[1] -= G * tt * tt / 2;
                    k = g ? 1 : 1 - Track.ease('i', (u - .7) / .3);
                } else if ("orbit".equals(o.how)) {
                    double a = h1 * 6.2832 + tau * sp * .1, rr = o.r * (.8 + .4 * h2) * (1 - o.close * Track.ease('i', u));
                    p[0] = p0[0] + Math.cos(a) * rr;
                    p[1] = p0[1] + (h3 - .5) * o.tall + o.rise * tau;
                    p[2] = p0[2] + Math.sin(a) * rr;
                } else {
                    float[] def = {20, 10, 20};
                    for (int j = 0; j < 3; j++) {
                        p[j] = p0[j] + (hash(i, 11 + j) - .5) * (o.box.length > j ? o.box[j] : def[j]);
                    }
                    p[1] += o.rise * tau * (.6 + .8 * h2);
                    k = Math.min(1, Math.min(u * 6, (1 - u) * 6));
                }
                double w = tau * o.spin * (h2 + .3);
                float z = (float) (s * k);
                BlockState q = of != null ? of.get((int) (h3 * 97) % of.size()) : land.length == 0 ? null : land[(int) (h3 * 997) % land.length];
                if (z < .01F || q == null) {
                    continue;
                }
                this.one(b, new Matrix4f().translate((float) p[0], (float) p[1], (float) p[2]).rotateY((float) (h1 * 6 + w)).rotateX((float) (h2 * 6 + w * .7)).scale(z), q, c, y.light);
            }
        }
        RenderType rt = RenderType.cutoutMipped();
        haze(y, false);
        rt.setupRenderState();
        ShaderInstance sh = blocks(.5F);
        if (sh.CHUNK_OFFSET != null) {
            sh.CHUNK_OFFSET.set(0F, 0F, 0F);
        }
        lay(b, sh, y.view, y.lens);
        rt.clearRenderState();
    }

    // ------------------------------------------------------------------------------------- the whole picture
    private static void flat(BufferBuilder b, int tex, Matrix4f lens) {
        lay(b, plain(tex), SAME, lens);
    }

    private void act(Post o, double t, int src, Eye y, float asp, List<Integer> need) {
        switch (o.op) {
            case "cut" -> this.cut(o, t, src, y, asp, need);
            case "cubes" -> cubes(o, t, src, asp);
            default -> {
                float v = Track.at(o.v, t, 0)[0], ex = .5F, ey = .5F;
                float[] c = Track.at(o.tint, t, 1, 1, 1);
                if (o.at != null) {
                    float[] a = o.at.at(t);
                    Vector4f q = new Matrix4f(y.lens).mul(y.view).transform(new Vector4f(a[0], a[1], a[2], 1));
                    if (q.w > 0) {
                        ex = q.x / q.w * .5F + .5F;
                        ey = q.y / q.w * .5F + .5F;
                    }
                }
                int op = switch (o.op) {
                    case "pull" -> 0;
                    case "mosaic" -> 1;
                    case "flash" -> 2;
                    case "dark" -> 3;
                    case "mono" -> 4;
                    case "blur" -> 5;
                    case "tone" -> 6;
                    default -> 7;
                };
                hang(0, src);
                post.safeGetUniform("Op").set((float) op);
                post.safeGetUniform("Amount").set(v);
                post.safeGetUniform("Clock").set((float) (t / 20));
                post.safeGetUniform("Tint").set(c[0], c[1], c[2], 1F);
                post.safeGetUniform("Eye").set(ex, ey, asp, (float) y.h);
                sheet(post);
            }
        }
    }

    /** The picture in two along a line; what is behind it is seen between, and those of the room `front` stand before it. */
    private void cut(Post o, double t, int src, Eye y, float asp, List<Integer> need) {
        RenderTarget back = SEEN.get(o.behind);
        show(back == null ? white() : back.getColorTextureId());
        float[] v = Arrays.copyOf(Track.at(o.v, t, 0, 0, 0, 0, 0), 5);
        double A = Math.toRadians(o.a), dx = Math.cos(A), dy = Math.sin(A), nx = -dy, ny = dx;
        int N = 72;
        float hot = Track.at(o.hot, t, 1)[0];
        float[] c = Track.at(o.tint, t, 1, 1, 1);
        for (int s = 1; s >= -1; s -= 2) {
            double ox = s * (dx * v[0] + nx * v[1]), oy = s * (dy * v[0] + ny * v[1]) - v[3], tl = s * Math.toRadians(v[2]), ct = Math.cos(tl), sn = Math.sin(tl);
            float sh = 1 - v[4] * (s < 0 ? 1 : .8F);
            BufferBuilder b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
            BufferBuilder[] one = {b};
            for (int i = 0; i < N; i++) {
                double y0 = -1 + 2D * i / N, y1 = y0 + 2D / N, xc = Math.round(line(o, (y0 + y1) / 2, nx, ny) * N / 2) / (double) N * 2, l = nx * s > 0 ? xc : -asp, r = nx * s > 0 ? asp : xc, a = Mth.clamp(l, -asp, asp), z = Mth.clamp(r, -asp, asp);
                if (z <= a) {
                    continue;
                }
                for (double[] q : new double[][] {{a, y0}, {z, y0}, {z, y1}, {a, y1}}) {
                    one[0].addVertex((float) ((q[0] * ct - q[1] * sn + ox) / asp), (float) (q[0] * sn + q[1] * ct + oy), 0).setUv((float) (q[0] / asp / 2 + .5), (float) (q[1] / 2 + .5)).setColor(sh, sh, sh, 1F);
                }
            }
            flat(b, src, SAME);
            if (hot > .01F && Math.abs(nx) > 1e-3) {
                b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
                for (int i = 0; i < N; i++) {
                    double y0 = -1 + 2D * i / N, y1 = y0 + 2D / N, xc = Math.round(line(o, (y0 + y1) / 2, nx, ny) * N / 2) / (double) N * 2, st = Math.max(2D / N, Math.abs(ny / nx) * 2 / N), x0 = nx * s > 0 ? xc : xc - st - o.edge, x1 = nx * s > 0 ? xc + st + o.edge : xc;
                    for (double[] q : new double[][] {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}) {
                        b.addVertex((float) ((q[0] * ct - q[1] * sn + ox) / asp), (float) (q[0] * sn + q[1] * ct + oy), 0).setUv(0, 0).setColor(c[0], c[1], c[2], hot);
                    }
                }
                additive();
                flat(b, white(), SAME);
                RenderSystem.disableBlend();
                RenderSystem.defaultBlendFunc();
            }
        }
        if (o.front >= 0) {
            RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
            this.things(o.front, t, y, need, true, true);
            RenderSystem.disableDepthTest();
            RenderSystem.disableCull();
        }
    }

    private static double line(Post o, double ym, double nx, double ny) {
        return Math.abs(nx) < 1e-3 ? (ym - o.c > 0 ? 9 : -9) * Math.signum(ny) : (o.c - ym * ny) / nx;
    }

    /** The picture broken into cubes that fall. */
    private static void cubes(Post o, double t, int src, float asp) {
        RenderTarget back = SEEN.get(o.behind);
        show(back == null ? white() : back.getColorTextureId());
        RenderSystem.enableDepthTest();
        RenderSystem.enableCull();
        int nx = (int) o.nx, ny = Math.round(nx / asp);
        float v = Track.at(o.v, t, 0)[0], D = (float) (1 / Math.tan(Math.toRadians(30))), cs = 2 * asp / nx, ch = 2F / ny;
        BufferBuilder b = quads(DefaultVertexFormat.POSITION_TEX_COLOR);
        float[][][] F = {{{-1, -1, 1}, {1, -1, 1}, {1, 1, 1}, {-1, 1, 1}, {1}}, {{1, -1, 1}, {1, -1, -1}, {1, 1, -1}, {1, 1, 1}, {.6F}}, {{-1, -1, -1}, {-1, -1, 1}, {-1, 1, 1}, {-1, 1, -1}, {.6F}},
            {{-1, 1, 1}, {1, 1, 1}, {1, 1, -1}, {-1, 1, -1}, {.85F}}, {{-1, -1, -1}, {1, -1, -1}, {1, -1, 1}, {-1, -1, 1}, {.45F}}, {{1, -1, -1}, {-1, -1, -1}, {-1, 1, -1}, {1, 1, -1}, {.7F}}};
        for (int i = 0; i < nx; i++) {
            for (int j = 0; j < ny; j++) {
                double u0 = (i + .5) / nx, v0 = (j + .5) / ny, r = Math.hypot((u0 - o.from[0]) * asp, v0 - o.from[1]), h = hash(i * 31 + j, 7), h2 = hash(i * 31 + j, 8), h3 = hash(i * 31 + j, 9), T = Math.max(0, v * o.span - r * o.lag - h * 5), x = (u0 * 2 - 1) * asp, y = v0 * 2 - 1;
                Matrix4f m = new Matrix4f().translate((float) (x + (x - (o.from[0] * 2 - 1) * asp) * T * .012), (float) (y - o.g * T * T + (h2 - .3) * T * .03), (float) (-D - cs / 2 + (o.in ? -1 : 1) * T * (.02 + .05 * h3))).rotateX((float) (T * .09 * (h - .5) * 2)).rotateY((float) (T * .11 * (h2 - .5) * 2)).scale(cs / 2, ch / 2, cs / 2);
                float[][] uv = {{i / (float) nx, j / (float) ny}, {(i + 1F) / nx, j / (float) ny}, {(i + 1F) / nx, (j + 1F) / ny}, {i / (float) nx, (j + 1F) / ny}};
                for (float[][] f : F) {
                    for (int k = 0; k < 4; k++) {
                        b.addVertex(m, f[k][0], f[k][1], f[k][2]).setUv(uv[k][0], uv[k][1]).setColor(f[4][0], f[4][0], f[4][0], 1F);
                    }
                }
            }
        }
        flat(b, src, new Matrix4f().perspective((float) Math.toRadians(60), asp, .05F, 100));
        RenderSystem.disableCull();
        RenderSystem.disableDepthTest();
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void shaders(RegisterShadersEvent e) {
            try {
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_pix"), DefaultVertexFormat.POSITION_TEX_COLOR), s -> pix = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_pane"), DefaultVertexFormat.POSITION_TEX_COLOR), s -> pane = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_post"), DefaultVertexFormat.POSITION_TEX_COLOR), s -> post = s);
                e.registerShader(new ShaderInstance(e.getResourceProvider(), rl("oror_set"), DefaultVertexFormat.BLOCK), s -> set = s);
            } catch (java.io.IOException | RuntimeException ex) {
                org.slf4j.LoggerFactory.getLogger("OROR Film").error("the films' light", ex);
            }
        }

        private static ResourceLocation rl(String n) {
            return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", n);
        }
    }
}
