package jp.oror.reborn.relic;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.player.Player;
import org.slf4j.LoggerFactory;

/**
 * (r117, the user: "武器のモーションやエフェクトや動画") How the body goes with a technique, each of the 123 its own way: how he stands while it gathers, the stroke that lets it go (begun so long before that its blow falls when the
 * technique does), and for the third the last movement, when what was formed comes down. The table is tools/fx/motions.py's; the motions are the pack's own, played by their names (RelicTech.Ef).
 */
public final class RelicMotion {
    public static final class Course {
        List<String> stand = List.of(), stroke = List.of(), last = List.of();
        int[] falls = {}, lastFalls = {};
    }

    static final Map<String, Course> ALL = new HashMap<>();

    static {
        try (InputStream in = RelicMotion.class.getResourceAsStream("/assets/oror_supreme_bosses/relic_motion.json")) {
            if (in != null) {
                JsonObject top = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                for (String id : top.keySet()) {
                    JsonObject o = top.getAsJsonObject(id);
                    Course c = new Course();
                    c.stand = names(o.getAsJsonArray("stand"));
                    c.stroke = names(o.getAsJsonArray("stroke"));
                    c.last = names(o.getAsJsonArray("last"));
                    c.falls = numbers(o.getAsJsonArray("falls"));
                    c.lastFalls = numbers(o.getAsJsonArray("lastFalls"));
                    ALL.put(id, c);
                }
            }
        } catch (Exception ex) {
            LoggerFactory.getLogger("OROR Relics").error("relic motions", ex);
        }
    }

    private RelicMotion() {
    }

    private static List<String> names(JsonArray a) {
        List<String> l = new ArrayList<>();
        for (JsonElement e : a) {
            l.add(e.getAsString());
        }
        return List.copyOf(l);
    }

    private static int[] numbers(JsonArray a) {
        int[] n = new int[a.size()];
        for (int i = 0; i < n.length; i++) {
            n[i] = a.get(i).getAsInt();
        }
        return n;
    }

    /** The first of these that this pack has: its place in the list, -1 if none. */
    private static int first(List<String> of) {
        for (int i = 0; i < of.size(); i++) {
            if (RelicTech.Ef.anim(of.get(i)) != null) {
                return i;
            }
        }
        return -1;
    }

    /** So many ticks before the technique falls its stroke begins (six where it has none of its own). */
    static int before(RelicV9.Tech t) {
        Course c = ALL.get(t.id);
        int i = c == null ? -1 : first(c.stroke);
        return i < 0 ? 6 : Math.min(Math.max(1, t.windup()), c.falls[i]);
    }

    /** He takes his stance: only where there is time for one. */
    static void stand(Player p, RelicV9.Tech t) {
        Course c = ALL.get(t.id);
        if (c != null && !c.stand.isEmpty() && t.windup() - before(t) >= 8) {
            RelicTech.Ef.play(p, c.stand);
        }
    }

    static void stroke(ServerLevel sl, Player p, RelicV9.Tech t) {
        Course c = ALL.get(t.id);
        if (c == null || first(c.stroke) < 0 || RelicTech.Ef.play(p, c.stroke) == null) {
            RelicTech.Ef.play(p, t.anim);
            return;
        }
        int i = first(c.last);
        if (i >= 0 && t.forming() > 20) {
            RelicTech.later(sl, Math.max(12, before(t) + t.forming() - c.lastFalls[i]), () -> {
                if (p.isAlive() && !p.isRemoved()) {
                    RelicTech.Ef.play(p, c.last);
                }
            });
        }
    }

    /** The crowning of a legend: the stance and the strokes of the same character's third technique, in its own time (the cut at 61, the breaking at 84). */
    static void crown(ServerLevel sl, Player p, String character, int wait) {
        Course c = ALL.get(character + "_weapon#2");
        if (c == null) {
            return;
        }
        RelicTech.Ef.play(p, c.stand);
        if (wait > 0) {                                                 // (the film's act under the sky: he stands so much longer)
            RelicTech.later(sl, wait, () -> RelicTech.Ef.play(p, c.stand));
        }
        int i = first(c.stroke), k = first(c.last);
        if (i >= 0) {
            RelicTech.later(sl, wait + 61 - c.falls[i], () -> RelicTech.Ef.play(p, c.stroke));
        }
        if (k >= 0) {
            RelicTech.later(sl, wait + Math.max(68, 84 - c.lastFalls[k]), () -> RelicTech.Ef.play(p, c.last));
        }
    }

    /** For the checks: how many of the courses this pack can play, and the names it does not know. */
    static String census() {
        int[] n = new int[3];
        java.util.Set<String> all = new java.util.TreeSet<>(), not = new java.util.TreeSet<>();
        for (Course c : ALL.values()) {
            List<List<String>> parts = List.of(c.stand, c.stroke, c.last);
            for (int i = 0; i < 3; i++) {
                List<String> l = parts.get(i);
                n[i] += !l.isEmpty() && first(l) < 0 ? 1 : 0;
                for (String s : l) {
                    all.add(s);
                    if (RelicTech.Ef.anim(s) == null) {
                        not.add(s);
                    }
                }
            }
        }
        return ALL.size() + " courses, motions " + (all.size() - not.size()) + "/" + all.size() + ", without a stance " + n[0] + ", a stroke " + n[1] + ", a last " + n[2] + ", unknown=" + not;
    }
}
