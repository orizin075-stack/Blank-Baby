package jp.oror.reborn.realm;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;

/**
 * (r114, the user: "都市であると同時に戦略拠点兼防衛拠点だからだいぶ軍隊の砲台やら兵器やらあるよ 対空対地両方ね") The guns of a grown place: which of the country's great guns stands where, the close-in gun against what flies, the launcher.
 * A field battery before the walls has two great guns, one that looks up and a launcher between them (tools/mc/battery.py; where they stand: structure/growth/&lt;country&gt;/battery.json).
 */
final class Battery {
    static final String SKY = "hpj_11", LAUNCHER = "tow";
    /** So many batteries at each stage. */
    private static final int[] MANY = {0, 0, 0, 1, 2, 3};
    private static final Map<String, int[][]> READ = new HashMap<>();

    private Battery() {
    }

    static void forget() {
        READ.clear();
    }

    static int wanted(Realm r) {
        return MANY[Math.max(0, Math.min(MANY.length - 1, r.stage()))];
    }

    static int built(Realm r) {
        int n = 0;
        for (Lot o : r.lots) {
            n += o.plan.equals("battery") ? 1 : 0;
        }
        return n;
    }

    /** Before the walls, where there is room for it; its back to the town. */
    static Lot place(ServerLevel l, Realm r, Plan p, int miss) {
        return Land.find(l, r, "battery", p, r.half + 14, r.half + 44, 4 + 2 * miss);
    }

    /** The country's great guns in turn. */
    static String great(Realm r, int nth) {
        List<String> can = new ArrayList<>();
        for (String g : Style.of(r).cannons()) {
            if (!g.equals(SKY) && !g.equals(LAUNCHER) && Sbw.has(g)) {
                can.add(g);
            }
        }
        return can.isEmpty() ? "mle_1934" : can.get(Math.floorMod(nth, can.size()));
    }

    /** It is built: its guns are brought out, those who serve them with them. */
    static void man(ServerLevel l, Realm r, Lot lot) {
        Plan p = Plan.of(l, r, "battery");
        int[][] at = marks(l, Style.of(r).id());
        if (p == null || at == null) {
            return;
        }
        float yaw = new float[] {180, 270, 0, 90}[lot.turn & 3];
        int n = built(r) * 2;
        for (int[] g : at) {
            BlockPos q = p.at(new Plan.Part(g[0], g[1], g[2], null, null), lot.turn, lot.x, lot.y, lot.z);
            Realms.gun(l, r, q, yaw, g[3] == 1 ? SKY : g[3] == 2 ? LAUNCHER : great(r, n++));
        }
        Realms.LOG.info("REALM-BATTERY {\"place\":\"{}\",\"style\":\"{}\",\"nth\":{},\"guns\":{},\"at\":\"{}\"}", Realms.name(l, r), Style.of(r).id(), built(r), at.length, lot.middle().toShortString());
    }

    private static int[][] marks(ServerLevel l, String id) {
        if (!READ.containsKey(id)) {
            int[][] v = null;
            try (var in = new InputStreamReader(l.getServer().getResourceManager().open(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "structure/growth/" + id + "/battery.json")), StandardCharsets.UTF_8)) {
                JsonArray a = JsonParser.parseReader(in).getAsJsonObject().getAsJsonArray("guns");
                v = new int[a.size()][4];
                for (int i = 0; i < v.length; i++) {
                    for (int k = 0; k < 4; k++) {
                        v[i][k] = a.get(i).getAsJsonArray().get(k).getAsInt();
                    }
                }
            } catch (Exception ex) {
                Realms.LOG.error("REALM no guns for the battery of {}", id, ex);
            }
            READ.put(id, v);
        }
        return READ.get(id);
    }
}
