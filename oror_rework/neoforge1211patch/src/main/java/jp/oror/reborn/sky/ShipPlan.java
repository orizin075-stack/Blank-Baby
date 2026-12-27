package jp.oror.reborn.sky;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.HolderGetter;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r116) One country's sky battleship as it is drawn (tools/mc/fleetgen.py): its blocks, and what the ship has to know of itself, both out of the mod's own jar (assets/oror_supreme_bosses/fleet), so
 * that the server and whoever looks at it have the same. In the plan the stern lies at z 0 and the bow toward +z; a place on the ship is told from its middle, the way it looks at yaw 0.
 */
public final class ShipPlan {
    /** A gun on its side: where the shot leaves it, and which side (1: +x, -1: -x). */
    public record Gun(Vec3 at, int side) {
    }

    /** A wheel that turns: its hub, how long its blades are and how many; about which axis (z: it drives, x: a paddle wheel, y: it lifts). */
    public record Wheel(Vec3 at, float r, int blades, int side, char axis) {
    }

    /** A length of the hull, or of what stands on it or holds it: the middle of its foot, how wide and high. */
    public record Length(Vec3 at, float wide, float high) {
    }

    static final Logger LOG = LoggerFactory.getLogger("OROR Fleet");
    public static final List<String> ALL = List.of("folk", "folk_wa", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "folk_jungle", "dark", "dark_ash", "dark_ice");
    /** The capital's: a flying fortress. */
    public static final String ROYAL = "royal";
    /** (r117, the user: "飛空要塞や戦艦や空母も　防衛で邪悪は移動略奪") The kingdom's carrier and the dark one's, the dark fortress that wanders, and what flies from the two carriers (tools/mc/fleetgreat.py). */
    public static final String CARRIER = "carrier", DARK_CARRIER = "dark_carrier", DARK_FORT = "dark_fort", PLANE = "plane", DARK_PLANE = "dark_plane";
    private static final List<String> GREAT = List.of(ROYAL, CARRIER, DARK_CARRIER, DARK_FORT, PLANE, DARK_PLANE);

    /** What sort of ship: a battleship fights with its sides, a carrier with what flies from it, a fortress on every side at once. */
    public enum Kind {
        BATTLESHIP("飛行戦艦", 1F, 700F, 400), CARRIER("飛行空母", 1.25F, 900F, 600), FORTRESS("飛空要塞", 2.5F, 1900F, 900), PLANE("艦載機", 0.03F, 0F, 0);

        public final String say;
        /** What she can take, against a battleship; what her ward can; how many ticks it is gone once broken. */
        final float life, ward;
        final int rest;

        Kind(String say, float life, float ward, int rest) {
            this.say = say;
            this.life = life;
            this.ward = ward;
            this.rest = rest;
        }
    }

    public static Kind kind(String style) {
        return switch (style) {
            case ROYAL, DARK_FORT -> Kind.FORTRESS;
            case CARRIER, DARK_CARRIER -> Kind.CARRIER;
            case PLANE, DARK_PLANE -> Kind.PLANE;
            default -> Kind.BATTLESHIP;
        };
    }

    private static final Map<String, ShipPlan> READ = new ConcurrentHashMap<>();
    public final String style;
    public final int w, h, d;
    /** The middle it turns about, in the plan's own coordinates; y: the main deck's planks. */
    public final Vec3 mid;
    public final List<Gun> side = new ArrayList<>();
    public final List<Vec3> under = new ArrayList<>(), up = new ArrayList<>(), crew = new ArrayList<>(), main = new ArrayList<>();
    public final List<Wheel> wheels = new ArrayList<>();
    public final List<Length> lengths = new ArrayList<>();
    /** Where its funnels smoke, and its furnaces blow. */
    public final List<Vec3> smoke = new ArrayList<>(), jets = new ArrayList<>();
    /** A carrier's: from where to where her aircraft run before they are in the air, and where they come down again. */
    public final List<Vec3> deck = new ArrayList<>();
    public final Vec3 down;
    /** Where the plan's corner lies in the plan of its dock. */
    public final int[] dock = new int[3];
    /** How far down its keel (or what hangs under it) reaches from its deck. */
    public final double deep;
    public final Vec3 helm;

    private ShipPlan(String style, JsonObject j) {
        this.style = style;
        JsonArray s = j.getAsJsonArray("size");
        this.w = s.get(0).getAsInt();
        this.h = s.get(1).getAsInt();
        this.d = s.get(2).getAsInt();
        this.mid = vec(j.get("mid"));
        for (JsonElement e : j.getAsJsonArray("side")) {
            this.side.add(new Gun(vec(e).subtract(this.mid), e.getAsJsonArray().get(3).getAsInt()));
        }
        j.getAsJsonArray("under").forEach(e -> this.under.add(vec(e).subtract(this.mid)));
        j.getAsJsonArray("up").forEach(e -> this.up.add(vec(e).subtract(this.mid)));
        j.getAsJsonArray("crew").forEach(e -> this.crew.add(vec(e).subtract(this.mid)));
        for (JsonElement e : j.getAsJsonArray("wheels")) {
            JsonObject o = e.getAsJsonObject();
            this.wheels.add(new Wheel(vec(o.get("at")).subtract(this.mid), o.get("r").getAsFloat(), o.get("blades").getAsInt(), o.get("s").getAsInt(), o.get("axis").getAsString().charAt(0)));
        }
        this.helm = vec(j.get("helm")).subtract(this.mid);
        for (JsonElement e : j.getAsJsonArray("parts")) {
            JsonArray a = e.getAsJsonArray();
            this.lengths.add(new Length(vec(e).subtract(this.mid), a.get(3).getAsFloat(), a.get(4).getAsFloat()));
        }
        if (j.has("deck")) {
            j.getAsJsonArray("deck").forEach(e -> this.deck.add(vec(e).subtract(this.mid)));
        }
        this.down = j.has("land") ? vec(j.get("land")).subtract(this.mid) : null;
        for (String s2 : new String[] {"smoke", "jets", "main"}) {
            if (j.has(s2)) {
                j.getAsJsonArray(s2).forEach(e -> (s2.equals("jets") ? this.jets : s2.equals("main") ? this.main : this.smoke).add(vec(e).subtract(this.mid)));
            }
        }
        for (int i = 0; i < 3; i++) {
            this.dock[i] = j.getAsJsonArray("dock").get(i).getAsInt();
        }
        this.deep = this.mid.y;
    }

    private static Vec3 vec(JsonElement e) {
        JsonArray a = e.getAsJsonArray();
        return new Vec3(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble());
    }

    private static InputStream open(String file) {
        return ShipPlan.class.getResourceAsStream("/assets/oror_supreme_bosses/fleet/" + file);
    }

    public static boolean has(String style) {
        return of(style) != null;
    }

    /** null if that country has none. */
    public static ShipPlan of(String style) {
        if (style == null || style.isEmpty()) {
            return null;
        }
        ShipPlan p = READ.get(style);
        if (p == null && (ALL.contains(style) || GREAT.contains(style))) {
            try (InputStream in = open(style + ".json")) {
                if (in != null) {
                    p = new ShipPlan(style, JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
                    READ.put(style, p);
                }
            } catch (Exception ex) {
                LOG.error("fleet {}", style, ex);
            }
        }
        return p;
    }

    /** What takes a block and its place in the plan. */
    public interface Each {
        void at(int x, int y, int z, BlockState s);
    }

    /** Its blocks as they are written (tools/mc/structgen.py, dense). */
    public CompoundTag drawn() throws java.io.IOException {
        try (InputStream in = open(style + ".nbt")) {
            return NbtIo.readCompressed(in, NbtAccounter.unlimitedHeap());
        }
    }

    public boolean blocks(HolderGetter<Block> from, Each to) {
        try {
            CompoundTag t = drawn();
            ListTag pal = t.getList("palette", Tag.TAG_COMPOUND);
            BlockState[] states = new BlockState[pal.size()];
            for (int i = 0; i < states.length; i++) {
                states[i] = NbtUtils.readBlockState(from, pal.getCompound(i));
            }
            int at = 0;
            for (int v : t.getIntArray("cells")) {
                int n = v >>> 12, k = v & 4095;
                for (int i = at; k > 0 && i < at + n; i++) {
                    if (!states[k - 1].isAir()) {
                        to.at(i % w, i / (w * d), i / w % d, states[k - 1]);
                    }
                }
                at += n;
            }
            return true;
        } catch (Exception ex) {
            LOG.error("fleet {}", style, ex);
            return false;
        }
    }
}
