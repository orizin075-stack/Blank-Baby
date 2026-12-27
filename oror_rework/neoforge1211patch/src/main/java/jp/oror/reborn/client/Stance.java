package jp.oror.reborn.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/**
 * (r113, the user: "人型キャラそれぞれもっと個性欲しいです") how each of them stands when nothing is asked of them, and the small thing each does now and then (a
 * yawn, a coin tossed, a flower smelt): stances.json, written by tools/mc/stance113.py, angles added to the rig's rest. It fades as they begin to walk.
 */
public final class Stance {
    /** What a part turns by (x, y, z), moves by (x, y, z). */
    private record Turn(String bone, float[] v) {
    }

    private record Shake(String bone, int axis, float amount, float times) {
    }

    private record Kept(Turn[] pose, int every, int length, Turn[] gesture, Shake[] shake, float[] aim) {
    }

    private static Map<String, Kept> all;

    private Stance() {
    }

    private static Turn[] turns(JsonObject o) {
        Turn[] t = new Turn[o.size()];
        int i = 0;
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            float[] v = new float[6];
            for (int k = 0; k < Math.min(6, a.size()); k++) {
                v[k] = a.get(k).getAsFloat();
            }
            t[i++] = new Turn(e.getKey(), v);
        }
        return t;
    }

    /** Whither the held thing points, and its edge (client/Hold). */
    private static float[] aim(JsonObject o) {
        if (!o.has("aim")) {
            return null;
        }
        JsonArray a = o.getAsJsonArray("aim");
        float[] v = new float[6];
        for (int i = 0; i < 6; i++) {
            v[i] = a.get(i).getAsFloat();
        }
        return v;
    }

    /** (r117) After the stance is laid: what is held points as the stance has it. */
    public static void hold(Object model, Map<String, ModelPart> parts, String key, net.minecraft.world.entity.LivingEntity e, float moving) {
        Kept k = all == null ? null : all.get(key);
        float w = 1F - Mth.clamp(moving * 3.2F, 0F, 1F);
        if (k == null || parts == null || e.getMainHandItem().isEmpty()) {
            return;
        }
        if (k.aim != null) {
            Hold.turn(model, false, Hold.aim(e, parts, false, null, k.aim, w * w * (3F - 2F * w)));
        } else {
            Hold.bare(model, -1);                                       // (the user: "別に武器は持たせなくてもいいのよ") empty hands; a sword is in its scabbard, if there is one
        }
    }

    private static Map<String, Kept> load() {
        Map<String, Kept> m = new HashMap<>();
        try (InputStream in = Stance.class.getResourceAsStream("/assets/oror_supreme_bosses/stances.json")) {
            if (in != null) {
                JsonObject all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                for (Map.Entry<String, JsonElement> e : all.entrySet()) {
                    JsonObject o = e.getValue().getAsJsonObject(), g = o.getAsJsonObject("gesture"), s = g.getAsJsonObject("shake");
                    Shake[] shake = new Shake[s.size()];
                    int i = 0;
                    for (Map.Entry<String, JsonElement> x : s.entrySet()) {
                        JsonArray a = x.getValue().getAsJsonArray();
                        shake[i++] = new Shake(x.getKey(), a.get(0).getAsInt(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
                    }
                    m.put(e.getKey(), new Kept(turns(o.getAsJsonObject("pose")), g.get("every").getAsInt(), g.get("len").getAsInt(), turns(g.getAsJsonObject("pose")), shake, aim(o)));
                }
            }
        } catch (java.io.IOException | RuntimeException ex) {
            org.slf4j.LoggerFactory.getLogger("OROR Stance").warn("stances.json could not be read: they stand as they did", ex);
        }
        return m;
    }

    /** Lays the stance of `key` over the parts as they are. moving: the walk's strength, 0 to 1; seed: whose it is (the gestures of two never fall together). */
    public static void apply(Map<String, ModelPart> parts, String key, float age, float moving, int seed) {
        if (all == null) {
            all = load();
        }
        Kept k = all.get(key);
        float w = 1F - Mth.clamp(moving * 3.2F, 0F, 1F);
        if (k == null || parts == null || w <= 0.01F) {
            return;
        }
        w = w * w * (3F - 2F * w);
        for (Turn t : k.pose) {
            turn(parts.get(t.bone), t.v, w);
        }
        float at = (age + (seed & 1023) * 7F) % k.every;
        if (at < k.length) {
            float u = at / k.length, in = Mth.clamp(Math.min(u, 1F - u) * 4F, 0F, 1F);
            in = in * in * (3F - 2F * in) * w;
            for (Turn t : k.gesture) {
                turn(parts.get(t.bone), t.v, in);
            }
            for (Shake s : k.shake) {
                ModelPart p = parts.get(s.bone);
                if (p != null) {
                    float d = Mth.sin(u * s.times * Mth.TWO_PI) * s.amount * in;
                    if (s.axis == 0) {
                        p.xRot += d;
                    } else if (s.axis == 1) {
                        p.yRot += d;
                    } else {
                        p.zRot += d;
                    }
                }
            }
        }
    }

    private static final Map<Map<String, ModelPart>, ModelPart[]> FINE = new java.util.IdentityHashMap<>();

    /** The small things sewn on (bones named "...~"; tools/mc/fine113.py) are drawn only from near by: beyond it they are less than a pixel. */
    public static void near(Map<String, ModelPart> parts, net.minecraft.world.entity.Entity e, double within) {
        if (parts == null) {
            return;
        }
        ModelPart[] fine = FINE.computeIfAbsent(parts, p -> p.entrySet().stream().filter(x -> x.getKey().endsWith("~")).map(Map.Entry::getValue).toArray(ModelPart[]::new));
        if (fine.length == 0) {
            return;
        }
        float s = net.minecraft.client.Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(e.position()) < within * within ? 1F : 0F;
        for (ModelPart p : fine) {
            p.xScale = p.yScale = p.zScale = s;
        }
    }

    private static void turn(ModelPart p, float[] v, float w) {
        if (p != null) {
            p.xRot += v[0] * w;
            p.yRot += v[1] * w;
            p.zRot += v[2] * w;
            p.x += v[3] * w;
            p.y += v[4] * w;
            p.z += v[5] * w;
        }
    }
}
