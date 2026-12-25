package jp.oror.reborn.realm;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;

/**
 * (r114, the user: "建物はもっと細かく作りこんで色彩豊かにすべきところは豊かにしてほしいな 美しく") No two houses of a street in the same colours. A plan is drawn once, in the first colour of each of its parts; as it is
 * built each house takes others for its plaster, its roof, its shutters, its timber, its cloth and its flowers (structure/growth/&lt;country&gt;/dyes.json, tools/mc/dyes.py). Which, is kept with its ground
 * (Lot.dye): a house half built goes on in its own colours.
 */
final class Dyes {
    private record Table(Set<String> plans, List<List<Map<Block, Block>>> groups) {
    }

    private static final Map<String, Table> READ = new HashMap<>();

    private Dyes() {
    }

    static void forget() {
        READ.clear();
    }

    /** The plan as this house builds it. */
    static Plan of(ServerLevel l, Realm r, Lot lot, Plan p) {
        if (p == null || lot.dye < 0) {
            return p;
        }
        Table t = table(l, Style.of(r).id());
        if (t == null || !t.plans.contains(Realms.planName(lot.plan))) {
            return p;
        }
        if (lot.dye == 0) {
            if (lot.step > 0) {                                         // begun by a version that knew no colours
                lot.dye = -1;
                return p;
            }
            int n = 0;
            for (Lot o : r.lots) {
                n += t.plans.contains(Realms.planName(o.plan)) ? 1 : 0;
            }
            lot.dye = 1 + n + Math.floorMod(r.id == null ? 0 : r.id.hashCode(), 997);
        }
        Map<Block, Block> m = pick(t, lot.dye - 1);
        return m.isEmpty() ? p : p.dyed(s -> swap(s, m));
    }

    /** What the n-th house takes: each group in its own step, so that neighbours differ in all of them (dyes.py, pick). */
    private static Map<Block, Block> pick(Table t, int n) {
        Map<Block, Block> m = new HashMap<>();
        for (int j = 0; j < t.groups.size(); j++) {
            List<Map<Block, Block>> g = t.groups.get(j);
            m.putAll(g.get(Math.floorMod(n * (j + 1) + j * 2 + n / g.size() * j, g.size())));
        }
        return m;
    }

    private static Table table(ServerLevel l, String id) {
        if (!READ.containsKey(id)) {
            Table t = null;
            try (var in = new InputStreamReader(l.getServer().getResourceManager().open(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "structure/growth/" + id + "/dyes.json")), StandardCharsets.UTF_8)) {
                JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
                Set<String> plans = new HashSet<>();
                o.getAsJsonArray("for").forEach(q -> plans.add(q.getAsString()));
                List<List<Map<Block, Block>>> groups = new ArrayList<>();
                for (var g : o.getAsJsonArray("groups")) {
                    List<Map<Block, Block>> of = new ArrayList<>();
                    for (var c : (JsonArray) g) {
                        Map<Block, Block> m = new HashMap<>();
                        for (var e : c.getAsJsonObject().entrySet()) {
                            Block a = block(e.getKey()), b = block(e.getValue().getAsString());
                            if (a != Blocks.AIR && b != Blocks.AIR) {
                                m.put(a, b);
                            }
                        }
                        of.add(m);
                    }
                    groups.add(of);
                }
                t = new Table(plans, groups);
            } catch (Exception ex) {
                Realms.LOG.info("REALM no colours for {}: {}", id, ex.toString());
            }
            READ.put(id, t);
        }
        return READ.get(id);
    }

    private static Block block(String n) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.withDefaultNamespace(n));
    }

    /** The other block in the same position: turned, half and shape as it was. */
    private static BlockState swap(BlockState s, Map<Block, Block> m) {
        Block b = m.get(s.getBlock());
        if (b == null) {
            return s;
        }
        BlockState o = b.defaultBlockState();
        for (Property<?> q : s.getProperties()) {
            Property<?> to = b.getStateDefinition().getProperty(q.getName());
            if (to != null) {
                o = with(o, to, value(s, q));
            }
        }
        return o;
    }

    private static <T extends Comparable<T>> String value(BlockState s, Property<T> q) {
        return q.getName(s.getValue(q));
    }

    private static <T extends Comparable<T>> BlockState with(BlockState s, Property<T> q, String v) {
        return q.getValue(v).map(x -> s.setValue(q, x)).orElse(s);
    }
}
