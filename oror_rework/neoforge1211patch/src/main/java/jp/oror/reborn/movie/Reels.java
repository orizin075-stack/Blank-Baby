package jp.oror.reborn.movie;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** (r117, the user: "本人が動く3Dにする", "マイクラらしさが無い") The films that are played with real blocks and the one himself (films/&lt;kind&gt;_&lt;who&gt;.json, written by tools/fx/stage). Both sides read how long each is. */
public final class Reels {
    private static final JsonObject NONE = new JsonObject();
    private static final Map<String, JsonObject> READ = new ConcurrentHashMap<>();

    private Reels() {
    }

    /** The page of that film, or null. */
    public static JsonObject page(String kind, String who) {
        JsonObject j = READ.computeIfAbsent(kind + "_" + who, k -> {
            if (!k.matches("[a-z0-9_]{1,80}")) {
                return NONE;
            }
            try (InputStream in = Reels.class.getResourceAsStream("/assets/oror_supreme_bosses/films/" + k + ".json")) {
                return in == null ? NONE : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            } catch (java.io.IOException | RuntimeException ex) {
                Movies.LOG.error("film {}", k, ex);
                return NONE;
            }
        });
        return j == NONE ? null : j;
    }

    public static int ticks(String kind, String who, int otherwise) {
        JsonObject j = page(kind, who);
        return j == null ? otherwise : j.get("ticks").getAsInt();
    }
}
