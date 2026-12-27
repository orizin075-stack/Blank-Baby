package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/** (r113) One village of the villagers, or one camp of the illagers, that grows (Realms). */
public final class Realm {
    /** What is built, in this order. A number after a colon: which side or corner of the wall. */
    static final List<String> WORKS = List.of(
        "square", "home_1", "field",
        "home_2", "store", "clear:0", "home_3",
        "forge", "tower", "home_2", "tavern", "field", "home_3",
        "clear:1", "barracks", "home_2", "gate:0", "gate:1", "gate:2", "gate:3", "corner:0", "corner:1", "corner:2", "corner:3", "run:0", "run:1", "run:2", "run:3", "home_3", "home_1",
        "bastion", "keep", "bastion",
        // (a kingdom goes on: more guns on its walls, each of another kind)
        "bastion", "tower", "bastion", "field", "bastion", "row_1", "shop_1", "manor_1", "hall_3", "row_2", "shop_5", "hall_5");
    /** So many of them, and it may be a kingdom. */
    static final int KINGDOM = 33;
    /** How many of those make a village, a town, a castle town, a capital. */
    static final int[] STAGES = {3, 7, 13, 30, KINGDOM};
    static final String[] FOLK = {"開拓地", "村", "町", "城下町", "都", "王国"};
    static final String[] DARK = {"野営地", "集落", "砦町", "城塞都市", "闇の都", "闇の王国"};
    private static final String[] DARK_NAMES = {"黒牙", "夜鴉", "骸谷", "血錆", "灰骨", "宵闇", "毒沼", "鉄棘", "狼煙", "亡霊坂", "赤月", "呪い森"};

    /** A building's place: its low corner (y: its floor), the way it is turned, how far it has come. */
    static final class Lot {
        String plan;
        int x, y, z, w, h, d, turn, step, aux, dye;
        boolean done;

        /** Without a plan and without ground of its own: the wall between the gates, the felling of the trees. */
        boolean bare() {
            return bare(plan);
        }

        static boolean bare(String plan) {
            return plan.startsWith("run") || plan.startsWith("clear") || plan.startsWith("yard");
        }

        BoundingBox box(int by) {
            return new BoundingBox(x - by, y - 4, z - by, x + w - 1 + by, y + h, z + d - 1 + by);
        }

        BlockPos middle() {
            return new BlockPos(x + w / 2, y + 1, z + d / 2);
        }

        CompoundTag save() {
            CompoundTag t = new CompoundTag();
            t.putString("Plan", plan);
            t.putIntArray("At", new int[] {x, y, z, w, h, d, turn, step, aux, dye});
            t.putBoolean("Done", done);
            return t;
        }

        static Lot load(CompoundTag t) {
            Lot l = new Lot();
            l.plan = t.getString("Plan");
            int[] a = t.getIntArray("At");
            if (a.length >= 9) {
                l.x = a[0];
                l.y = a[1];
                l.z = a[2];
                l.w = a[3];
                l.h = a[4];
                l.d = a[5];
                l.turn = a[6];
                l.step = a[7];
                l.aux = a[8];
                l.dye = a.length > 9 ? a[9] : l.step > 0 || t.getBoolean("Done") ? -1 : 0;
            }
            l.done = t.getBoolean("Done");
            return l;
        }
    }

    final UUID id;
    final boolean dark;
    public BlockPos center;
    /** The villagers' own record of the place (VillageLedger), once there is one. */
    UUID village;
    UUID parent;
    /** The next of WORKS; tried so many times without finding ground for it. */
    public int next;
    int tries;
    /** How often no ground was found for a daughter: they look farther each time. */
    int farther;
    /** The middle found on real ground (a new place is chosen from the map, before its land is there). */
    boolean settled;
    /** Half the wall's square (r114: the houses are twice as broad as they were; the older towns keep theirs). */
    int half = WIDE;
    /** So wide that the ground between two lanes takes the broadest of the houses, of thirty-seven: at 72 there was none for the barracks, the inn and the forge of most countries. */
    static final int WIDE = 84;
    double store;
    public int head;
    int empty, births;
    public int daughters, guns;
    /** (r113) the villagers' guns counted at the last look, and how often in a row none was made. */
    transient int smithed, idle;
    public boolean kingdom;
    /** (r114) The castle has had its men and guns (CastleWar); no siege before; its men come back after. */
    boolean manned;
    long nextSiege, shaken;
    /** (r114) The mine is dug beside the list of WORKS: when it is next looked for, and how often no ground was found. */
    long nextMine;
    int mineTries;
    /** (r116) And the workshop with the pack's Create machines, once the place has a store and a forge; who works in it. */
    long nextShop;
    int shopTries;
    final transient Workshop shop = new Workshop();
    /** (r117) The works and the quarry (Factory, Quarry): when ground is next looked for, how often there was none; and what the quarry has brought up. */
    long nextWorks, nextPit;
    int worksTries, pitTries;
    final transient Factory works = new Factory();
    final transient Quarry pit = new Quarry();
    final java.util.Map<net.minecraft.world.item.Item, Integer> pile = new java.util.LinkedHashMap<>();
    /** (r116) The dock and its ship (SkyDock): when ground is next looked for, how often there was none; whether a ship is afloat, when the next is laid down, how many there were. */
    long nextDock, nextShip;
    int dockTries, launched;
    boolean afloat;
    transient int unseen;
    /** What has come against them of late, through the air and over the ground (Needs). */
    double sky, ground;
    /** (r114) So are the gardens between the houses: what was built when the last was laid out, how often no ground was found for one, when it is next looked for. */
    transient int gardenAt = -1, gardenMiss, nookMiss, miniMiss, homeMiss, cotMiss, shedMiss, filled, batteryMiss;
    transient long nextGarden, nextBattery;

    /** How many of the finished ones are of the list of WORKS. */
    int main() {
        int n = 0;
        for (Lot o : lots) {
            n += aside(o.plan) ? 0 : 1;
        }
        return n;
    }

    /** Built beside the list of WORKS, not one of it. */
    static boolean aside(String plan) {
        return plan.equals("mine") || plan.equals("workshop") || plan.equals(Factory.PLAN) || plan.equals(Quarry.PLAN) || plan.equals("skydock") || plan.equals("battery") || Infill.any(plan) || plan.endsWith(":9") || plan.startsWith("yard");
    }
    /** The country's own way of building and arming (Style); "" until they settle. */
    String style = "";
    /** (r114, the user: "お城とかも大きくしたいならもっと大きくしていいよ　紫禁城とか江戸城とか") Its castle is the great one of the country (growth/&lt;country&gt;/castle.nbt), for which it found ground; else the lesser (keep.nbt). */
    boolean grand;
    long nextMade;
    int made, bred;
    long born, seen, nextGun, nextBirth, nextFound, nextTry;
    final List<Lot> lots = new ArrayList<>();
    Lot work;
    /** People on their way here, come with the land. */
    ListTag arrivals = new ListTag();
    long arriveAt;
    // while the world runs only
    transient Works site;
    transient int dryAt;
    transient Trek trek;
    /** Seconds with every bed taken; when a party last went out. */
    transient int full;
    transient long sentAt;
    transient Crew crew;

    Realm(UUID id, boolean dark, BlockPos center) {
        this.id = id;
        this.dark = dark;
        this.center = center;
    }

    public UUID id() {
        return id;
    }

    public boolean dark() {
        return dark;
    }

    /** Half its square. */
    public int reach() {
        return half;
    }

    public int stage() {
        if (kingdom) {
            return 5;
        }
        int s = 0;
        while (s < STAGES.length - 1 && next >= STAGES[s]) {
            s++;
        }
        return Math.min(s, 4);
    }

    public String title() {
        return (dark ? DARK : FOLK)[stage()];
    }

    String darkName() {
        String n = DARK_NAMES[Math.floorMod(id.hashCode(), DARK_NAMES.length)];
        return kingdom ? n + "の闇の王国" : n + "の" + title();
    }

    /** (r114) The castle, standing or going up; it lies without the wall. */
    Lot castle() {
        if (work != null && work.plan.equals("keep")) {
            return work;
        }
        for (Lot l : lots) {
            if (l.done && l.plan.equals("keep")) {
                return l;
            }
        }
        return null;
    }

    /** (r114, the user: "街も同じ感じで作っていって") Where the lanes run, from the middle: two from north to south (their x), two from west to east (their z); each town's a little otherwise. */
    int[] lanes() {
        long h = id.getMostSignificantBits() ^ id.getLeastSignificantBits();
        if (half >= WIDE) {
            int m = 43;                                                 // (from the avenue to the lane 37 or 38, from there to the wall 34)
            return new int[] {-m - (int) (h & 1), m + (int) (h >> 2 & 1), -m - (int) (h >> 4 & 1), m + (int) (h >> 6 & 1)};
        }
        int m = half / 2;
        return new int[] {-m - (int) (h & 3) + 1, m + (int) (h >> 2 & 3) - 1, -m - (int) (h >> 4 & 3) + 1, m + (int) (h >> 6 & 3) - 1};
    }

    /** What street that is, so far from the middle: 2 an avenue from the square to a gate, 1 a lane, 0 none. */
    int street(int dx, int dz) {
        if (Math.max(Math.abs(dx), Math.abs(dz)) >= half - 2) {
            return 0;
        }
        if (Math.abs(dx) <= 2 || Math.abs(dz) <= 2) {
            return 2;
        }
        int[] n = lanes();
        return Math.abs(dx - n[0]) <= 1 || Math.abs(dx - n[1]) <= 1 || Math.abs(dz - n[2]) <= 1 || Math.abs(dz - n[3]) <= 1 ? 1 : 0;
    }

    /** Whether a building that lies there would stand in a street. */
    boolean across(int x0, int z0, int x1, int z1) {
        if (x0 <= 3 && x1 >= -3 || z0 <= 3 && z1 >= -3) {
            return true;
        }
        if (Math.min(Math.abs(x0), Math.abs(x1)) > half || Math.min(Math.abs(z0), Math.abs(z1)) > half) {
            return false;
        }
        int[] n = lanes();
        return x0 <= n[0] + 2 && x1 >= n[0] - 2 || x0 <= n[1] + 2 && x1 >= n[1] - 2 || z0 <= n[2] + 2 && z1 >= n[2] - 2 || z0 <= n[3] + 2 && z1 >= n[3] - 2;
    }

    private transient int farOf = -1;
    private transient List<Lot> far = List.of();

    /** Whether that is in the town or that near it, or by its castle. */
    boolean about(double x, double z, int by) {
        if (Math.abs(center.getX() - x) <= half + by && Math.abs(center.getZ() - z) <= half + by) {
            return true;
        }
        Lot c = castle(), k = work != null && (work.plan.equals(SkyDock.DOCK) || work.plan.equals(SkyDock.SHIP)) ? work : SkyDock.dock(this);
        if (over(c, x, z, by) || over(k, x, z, by)) {
            return true;
        }
        if (lots.size() != farOf) {                                      // (r117: the works and the quarry lie out there too; asked for every villager, so they are looked up once)
            farOf = lots.size();
            far = lots.stream().filter(o -> o.plan.equals(Factory.PLAN) || o.plan.equals(Quarry.PLAN)).toList();
        }
        for (Lot o : far) {
            if (over(o, x, z, by)) {
                return true;
            }
        }
        return work != null && (work.plan.equals(Factory.PLAN) || work.plan.equals(Quarry.PLAN)) && over(work, x, z, by);
    }

    private static boolean over(Lot c, double x, double z, int by) {
        return c != null && x >= c.x - by - 6 && x <= c.x + c.w + by + 6 && z >= c.z - by - 6 && z <= c.z + c.d + by + 6;
    }

    /** All of that, for a look at who is there. */
    net.minecraft.world.phys.AABB land(int by, int up) {
        net.minecraft.world.phys.AABB a = new net.minecraft.world.phys.AABB(center).inflate(half + by, up, half + by);
        Lot c = castle();
        return c == null ? a : a.minmax(net.minecraft.world.phys.AABB.of(c.box(by)));
    }

    /** The four grounds a castle may have, looked at one after another (Realms.site); not kept. */
    int keepSide;
    /** The land about it as its castle's builders see it, while they look. */
    Wards wards;
    Lot keepBest;
    double keepScore;

    boolean has(String plan) {
        for (Lot l : lots) {
            if (l.done && l.plan.equals(plan)) {
                return true;
            }
        }
        return false;
    }

    CompoundTag save() {
        CompoundTag t = new CompoundTag();
        t.putUUID("Id", id);
        t.putBoolean("Dark", dark);
        t.putLong("Center", center.asLong());
        if (village != null) {
            t.putUUID("Village", village);
        }
        if (parent != null) {
            t.putUUID("Parent", parent);
        }
        t.putInt("Next", next);
        t.putInt("Tries", tries);
        t.putBoolean("Settled", settled);
        t.putInt("Half", half);
        t.putDouble("Store", store);
        t.putInt("Head", head);
        t.putInt("Births", births);
        t.putInt("Daughters", daughters);
        t.putInt("Guns", guns);
        t.putBoolean("Kingdom", kingdom);
        t.putString("Style", style);
        t.putBoolean("Grand", grand);
        t.putBoolean("Manned", manned);
        t.putLongArray("Siege", new long[] {nextSiege, shaken, nextMine, mineTries, nextShop, shopTries});
        t.putLongArray("Sky", new long[] {nextDock, dockTries, nextShip, launched, afloat ? 1 : 0, (long) sky, (long) ground});
        t.putLongArray("Works", new long[] {nextWorks, worksTries, nextPit, pitTries});
        CompoundTag heap = new CompoundTag();
        pile.forEach((i, n) -> heap.putInt(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(i).toString(), n));
        t.put("Pile", heap);
        t.putLong("NextMade", nextMade);
        t.putInt("Made", made);
        t.putInt("Bred", bred);
        t.putLongArray("Times", new long[] {born, seen, nextGun, nextBirth, nextFound, nextTry, arriveAt});
        ListTag all = new ListTag();
        for (Lot l : lots) {
            all.add(l.save());
        }
        t.put("Lots", all);
        if (work != null) {
            t.put("Work", work.save());
        }
        t.put("Arrivals", arrivals);
        return t;
    }

    static Realm load(CompoundTag t) {
        Realm r = new Realm(t.getUUID("Id"), t.getBoolean("Dark"), BlockPos.of(t.getLong("Center")));
        r.village = t.hasUUID("Village") ? t.getUUID("Village") : null;
        r.parent = t.hasUUID("Parent") ? t.getUUID("Parent") : null;
        r.next = t.getInt("Next");
        r.tries = t.getInt("Tries");
        r.settled = t.getBoolean("Settled");
        r.half = t.getInt("Half");
        r.store = t.getDouble("Store");
        r.head = t.getInt("Head");
        r.births = t.getInt("Births");
        r.daughters = t.getInt("Daughters");
        r.guns = t.getInt("Guns");
        r.kingdom = t.getBoolean("Kingdom");
        r.style = t.getString("Style");
        r.grand = t.getBoolean("Grand");
        r.manned = t.getBoolean("Manned");
        long[] w = t.getLongArray("Works");
        if (w.length >= 4) {
            r.nextWorks = w[0];
            r.worksTries = (int) w[1];
            r.nextPit = w[2];
            r.pitTries = (int) w[3];
        }
        CompoundTag heap = t.getCompound("Pile");
        for (String i : heap.getAllKeys()) {
            net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(net.minecraft.resources.ResourceLocation.tryParse(i)).ifPresent(x -> r.pile.put(x, heap.getInt(i)));
        }
        long[] s = t.getLongArray("Siege");
        if (s.length >= 2) {
            r.nextSiege = s[0];
            r.shaken = s[1];
        }
        if (s.length >= 4) {
            r.nextMine = s[2];
            r.mineTries = (int) s[3];
        }
        if (s.length >= 6) {
            r.nextShop = s[4];
            r.shopTries = (int) s[5];
        }
        long[] k = t.getLongArray("Sky");
        if (k.length >= 7) {
            r.nextDock = k[0];
            r.dockTries = (int) k[1];
            r.nextShip = k[2];
            r.launched = (int) k[3];
            r.afloat = k[4] == 1;
            r.sky = k[5];
            r.ground = k[6];
        }
        r.nextMade = t.getLong("NextMade");
        r.made = t.getInt("Made");
        r.bred = t.getInt("Bred");
        long[] a = t.getLongArray("Times");
        if (a.length >= 7) {
            r.born = a[0];
            r.seen = a[1];
            r.nextGun = a[2];
            r.nextBirth = a[3];
            r.nextFound = a[4];
            r.nextTry = a[5];
            r.arriveAt = a[6];
        }
        for (Tag l : t.getList("Lots", Tag.TAG_COMPOUND)) {
            r.lots.add(Lot.load((CompoundTag) l));
        }
        r.work = t.contains("Work") ? Lot.load(t.getCompound("Work")) : null;
        r.arrivals = t.getList("Arrivals", Tag.TAG_COMPOUND);
        return r;
    }
}
