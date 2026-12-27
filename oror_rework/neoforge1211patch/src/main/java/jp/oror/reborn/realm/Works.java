package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.BuiltInLootTables;
import net.minecraft.world.phys.AABB;

/**
 * (r113) A building going up: first its ground (the trees felled, the floor's ground made level, the land round it sloped to it), then block after block, then
 * the path to its door. What comes next is asked for ({@link #next}) and done ({@link #act}) one stroke at a time, by whoever stands there (Crew); the check has it
 * done all at once ({@link #work}). Made anew from its Lot when the land is loaded again.
 */
final class Works {
    /** What is hidden in a castle (data/.../loot_table/chests/castle_hidden.json). */
    static final net.minecraft.resources.ResourceKey<net.minecraft.world.level.storage.loot.LootTable> HIDDEN = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.LOOT_TABLE,
        net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "chests/castle_hidden"));

    /** What a stroke is: a tree (each hand takes one of its own: claim), the ground, a block, a stretch of wall, a step of path, the eye going over the land. */
    enum Kind {
        FELL, EARTH, LAY, WALL, ROAD, LOOK
    }

    /** part: which of the plan's blocks (one pair of hands has its own: lay), or -1: the next. */
    record Step(Kind kind, BlockPos at, BlockState block, int part) {
        Step(Kind kind, BlockPos at, BlockState block) {
            this(kind, at, block, -1);
        }
    }

    private final Lot lot;
    private final Plan plan;
    private final List<Terrace.Op> earth = new ArrayList<>();
    private final java.util.ArrayDeque<BlockPos> trees = new java.util.ArrayDeque<>();
    private int dug, claimed, paved;
    /** Blocks of the plan set out of their turn, beyond lot.step. */
    private final java.util.BitSet ahead = new java.util.BitSet();
    /** The path to the door: where, and whether a lamp stands beside. */
    private List<int[]> way;
    /** The end of the steps before the door; how high the path is where it has got to, and where its other lane is. */
    private BlockPos foot;
    private int rise = Integer.MIN_VALUE, beside = Integer.MIN_VALUE, next = Integer.MIN_VALUE;
    BlockPos last;

    Works(ServerLevel l, Realm r, Lot lot, Plan plan) {
        this.lot = lot;
        this.plan = Dyes.of(l, r, lot, plan);
        this.last = lot.middle();
        if (lot.plan.equals(SkyDock.SHIP)) {                            // she lies on her trestles, there is no ground to make
            way = new ArrayList<>();
        } else if (plan != null && lot.step == 0) {
            for (int x = lot.x - 2; x < lot.x + lot.w + 2; x++) {       // a footpath that ran here is earth again
                for (int z = lot.z - 2; z < lot.z + lot.d + 2; z++) {
                    BlockPos p = new BlockPos(x, l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
                    if (l.getBlockState(p).is(Blocks.DIRT_PATH) || Infill.alley(l, r, p) && Math.max(Math.max(lot.x - x, x - lot.x - lot.w + 1), Math.max(lot.z - z, z - lot.z - lot.d + 1)) <= Infill.by(lot) && !taken(r, x, z)) {
                        Land.put(l, p, Blocks.DIRT.defaultBlockState());
                    }
                }
            }
            if (Terrace.soft(r, lot.plan)) {
                level(l, r);
            } else {
                BlockPos[] end = new BlockPos[1];
                List<Terrace.Op> fill = new ArrayList<>();
                List<BlockPos> trunks = new ArrayList<>();
                Terrace.shape(l, r, lot, plan, (x, z) -> taken(r, x, z), earth, fill, trunks, end);
                earth.addAll(fill);
                if (lot.plan.equals("mine")) {
                    Mine.shaft(l, r, lot, plan, earth);
                }
                if (lot.plan.equals("workshop") || lot.plan.equals("skydock") || lot.plan.equals(Factory.PLAN) || lot.plan.equals(Quarry.PLAN)) {
                    woods(l, trunks);
                }
                trunks.sort(java.util.Comparator.comparingInt(BlockPos::getY));
                trees.addAll(new java.util.LinkedHashSet<>(trunks));
                Land.sure(trunks);
                foot = end[0];
            }
        }
    }

    /** (r116, seen in the tests: the boughs of the next tree hung in the water wheel's room, and it came off its shaft) Every tree and bough that is over any of the plot, not only over its walls. */
    private void woods(ServerLevel l, List<BlockPos> trunks) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = lot.x - 1; x <= lot.x + lot.w; x++) {
            for (int z = lot.z - 1; z <= lot.z + lot.d; z++) {
                int top = Math.min(lot.y + lot.h + 40, l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z));
                for (int y = top; y > lot.y - 4; y--) {
                    BlockState s = l.getBlockState(m.set(x, y, z));
                    if (!Land.tree(s)) {
                        continue;
                    }
                    if (!s.is(BlockTags.LOGS)) {
                        earth.add(new Terrace.Op(m.immutable(), Blocks.AIR.defaultBlockState()));
                    } else if (!l.getBlockState(new BlockPos(x, y - 1, z)).is(BlockTags.LOGS)) {
                        trunks.add(m.immutable());
                    }
                }
            }
        }
    }

    Lot lot() {
        return lot;
    }

    /** (r114) How many blocks one stroke sets: the houses have four and five times the blocks they had, and are built in the time they took (seen: a store of 2,600 blocks was six minutes' work for four). */
    int size() {
        return plan == null ? 1 : plan.parts.size();
    }

    int stones() {
        return plan == null ? 1 : Math.max(Infill.any(lot.plan) ? 3 : 1, Math.min(16, plan.parts.size() / 200));
    }

    /** Where the steps before the door end. */
    BlockPos foot() {
        return foot;
    }

    /** (the checks) How long the way from its door is; -1 before it is found. */
    int road() {
        return way == null ? -1 : way.size();
    }

    static boolean loaded(ServerLevel l, Realm r, Lot lot) {
        if (lot.bare()) {
            int h = r.half + 6;
            return l.hasChunksAt(r.center.offset(-h, 0, -h), r.center.offset(h, 0, h));
        }
        return l.hasChunksAt(new BlockPos(lot.x - 6, lot.y, lot.z - 6), new BlockPos(lot.x + lot.w + 6, lot.y, lot.z + lot.d + 6));
    }

    // ------------------------------------------------------------------------------------- the ground
    private void level(ServerLevel l, Realm r) {
        BlockState base = (r.dark ? Blocks.COBBLED_DEEPSLATE : Blocks.COBBLESTONE).defaultBlockState();
        int f = lot.y;
        List<Terrace.Op> fill = new ArrayList<>();
        java.util.Set<BlockPos> caps = new java.util.LinkedHashSet<>();
        List<BlockPos> trunks = new ArrayList<>();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = lot.x - 4; x < lot.x + lot.w + 4; x++) {
            for (int z = lot.z - 4; z < lot.z + lot.d + 4; z++) {
                int d = Math.max(Math.max(lot.x - x, x - (lot.x + lot.w - 1)), Math.max(Math.max(lot.z - z, z - (lot.z + lot.d - 1)), 0));
                if (d > 0 && taken(r, x, z)) {
                    continue;
                }
                int g = Land.ground(l, x, z);
                if (g == Land.WET && d <= 1) {
                    // a quay: a wall of stone up from the bed all round, two courses under the floor, a pier every fifth block
                    int[] w = Land.water(l, x, z);
                    if (w != null) {
                        boolean solid = d == 1 || Math.floorMod(x - lot.x, 5) == 2 && Math.floorMod(z - lot.z, 5) == 2;
                        for (int y = solid ? w[1] + 1 : Math.max(w[1] + 1, f - 1); y <= f; y++) {
                            fill.add(new Terrace.Op(new BlockPos(x, y, z), base));
                        }
                    }
                    continue;
                }
                if (g == Land.WET || g == Land.BUILT) {
                    continue;
                }
                int top = d <= 1 ? f : f + d - 1, low = d <= 1 ? f : f - d + 1;
                BlockState skin = l.getBlockState(m.set(x, g, z));
                BlockState under = skin.is(BlockTags.DIRT) ? Blocks.DIRT.defaultBlockState() : skin;
                if (d <= 1 || g > top || g < low) {
                    int to = d <= 1 ? f + lot.h + (lot.w * lot.d < 2500 ? 12 : 0) : Math.max(g, top) + 1;       // (r115: and what hangs over the roof)
                    for (int y = to; y > Math.min(top, g); y--) {
                        BlockState s = l.getBlockState(m.set(x, y, z));
                        if (s.isAir()) {
                            continue;
                        }
                        if (Land.fungus(s)) {
                            // (r115, the user: "なんか一部の建物重なってない？"; in the tests a great mushroom's cap lay on the roofs of a town in a dark forest) the whole of it goes, wherever it stands
                            Land.cap(l, r, lot, m, caps);
                        } else if (Land.tree(s)) {
                            if (s.is(BlockTags.LOGS)) {
                                if (!l.getBlockState(new BlockPos(x, y - 1, z)).is(BlockTags.LOGS)) {
                                    trunks.add(m.immutable());
                                }
                            } else {
                                earth.add(new Terrace.Op(m.immutable(), Blocks.AIR.defaultBlockState()));
                            }
                        } else if (Land.wild(s)) {
                            earth.add(new Terrace.Op(m.immutable(), Blocks.AIR.defaultBlockState()));
                        }
                    }
                }
                if (g > top) {
                    fill.add(new Terrace.Op(new BlockPos(x, top, z), skin));
                } else if (g < low) {
                    fill.add(new Terrace.Op(new BlockPos(x, g, z), under));
                    for (int y = g + 1; y < low; y++) {
                        fill.add(new Terrace.Op(new BlockPos(x, y, z), d == 0 ? base : under));
                    }
                    fill.add(new Terrace.Op(new BlockPos(x, low, z), d == 0 ? base : skin));
                }
            }
        }
        for (BlockPos p : caps) {
            earth.add(new Terrace.Op(p, Blocks.AIR.defaultBlockState()));
        }
        earth.addAll(fill);
        trunks.sort(java.util.Comparator.comparingInt(BlockPos::getY));
        trees.addAll(trunks);
    }

    private boolean taken(Realm r, int x, int z) {
        for (Lot o : r.lots) {
            if (o != lot && !o.bare() && x >= o.x && x < o.x + o.w && z >= o.z && z < o.z + o.d) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------------------------- stroke after stroke
    /** Everything at once, up to so many blocks (the check's fast days); true when the building stands. */
    boolean work(ServerLevel l, Realm r, int blocks, boolean seen) {
        int left = blocks * 12;
        while (true) {
            Step s = next(l, r);
            if (s == null) {
                return true;
            }
            if (left <= 0) {
                return false;
            }
            if (s.kind == Kind.FELL) {
                BlockPos t = claim(l);
                if (t != null) {
                    ItemStack wood = Land.fell(l, t);
                    r.store += wood.isEmpty() ? 0 : 8;
                    last = t;
                }
                gone();
                left -= 12;
                continue;
            }
            int c = act(l, r, s, seen);
            if (c < 0) {
                return false;
            }
            left -= c;
        }
    }

    /** What is to be done next; null when the building stands and its path is laid. */
    Step next(ServerLevel l, Realm r) {
        if (plan == null) {
            if (lot.plan.startsWith("clear")) {
                int h = reach(r), n = 2 * h + 1;
                return lot.step < n * n && trees.size() < 4 ? new Step(Kind.LOOK, null, null) : !trees.isEmpty() || claimed > 0 ? new Step(Kind.FELL, null, null) : null;
            }
            if (lot.plan.startsWith("yard")) {
                if (way == null) {
                    way = Infill.yard(r, lot.plan.charAt(5) - '0');
                }
                return paved < way.size() ? new Step(Kind.ROAD, new BlockPos(way.get(paved)[0], r.center.getY(), way.get(paved)[1]), Blocks.COBBLESTONE.defaultBlockState()) : null;
            }
            int n = 2 * r.half + 1, side = lot.plan.charAt(4) - '0', o = Math.min(lot.step, n - 1) - r.half;
            int x = r.center.getX() + (side == 1 ? r.half : side == 3 ? -r.half : o), z = r.center.getZ() + (side == 0 ? -r.half : side == 2 ? r.half : o);
            if (lot.step >= n) {
                if (way == null) {                                      // (r114, seen in the pictures: a gate that found no ground, and its avenue was never paved) the wall's builders lay it, and the lane of a tower that is not there
                    way = new ArrayList<>();
                    for (String w : new String[] {"gate:" + side, "corner:" + side}) {
                        if (r.lots.stream().noneMatch(q -> q.plan.equals(w))) {
                            way.addAll(street(l, r, w));
                        }
                    }
                }
                return paved < way.size() ? new Step(Kind.ROAD, new BlockPos(way.get(paved)[0], r.center.getY(), way.get(paved)[1]), Blocks.COBBLESTONE.defaultBlockState()) : null;
            }
            return new Step(Kind.WALL, new BlockPos(x, lot.aux == 0 ? r.center.getY() : lot.aux - 3, z), (r.dark ? Blocks.COBBLED_DEEPSLATE : Blocks.STONE_BRICKS).defaultBlockState());
        }
        if (!trees.isEmpty() || claimed > 0) {
            return new Step(Kind.FELL, null, null);
        }
        while (dug < earth.size()) {
            Terrace.Op o = earth.get(dug);
            BlockState here = l.getBlockState(o.at());
            if (here != o.state() && !(here.isAir() && o.state().isAir())) {
                return new Step(Kind.EARTH, o.at(), o.state().isAir() ? here : o.state());
            }
            dug++;
        }
        while (lot.step < plan.parts.size()) {
            if (ahead.get(lot.step)) {
                lot.step++;
                continue;
            }
            Plan.Part p = plan.parts.get(lot.step);
            BlockPos at = plan.at(p, lot.turn, lot.x, lot.y, lot.z);
            BlockState s = Plan.turned(p.state(), lot.turn);
            if (!s.isAir()) {
                return new Step(Kind.LAY, at, s);
            }
            lot.step++;
            BlockState here = l.getBlockState(at);
            if (!here.isAir() && (Land.wild(here) || Land.edge(lot.plan) && !here.hasBlockEntity())) {
                Land.air(l, at);
            }
        }
        if (way == null) {
            way = new ArrayList<>();
            if (lot.plan.startsWith("gate:") || lot.plan.startsWith("corner:")) {
                way.addAll(street(l, r, lot.plan));
            } else if (!lot.plan.equals("square") && !Infill.any(lot.plan)) {
                way.addAll(road(l, r, Terrace.soft(r, lot.plan) ? door(lot) : foot != null ? foot : Terrace.foot(l, lot, plan)));
            }
            Infill.apron(r, lot, way);                                  // (r114, "余白多すぎん") and the ground about it
        }
        return paved < way.size() ? new Step(Kind.ROAD, new BlockPos(way.get(paved)[0], lot.y, way.get(paved)[1]), Blocks.COBBLESTONE.defaultBlockState()) : null;
    }

    /** One stroke at what comes next. What it took (a block: 12), or -1: it cannot be done now (no material, or someone stands there). */
    int act(ServerLevel l, Realm r, Step s, boolean seen) {
        switch (s.kind) {
            case LOOK -> {
                look(l, r);
                return 12;
            }
            case EARTH -> {
                Terrace.Op o = earth.get(dug);
                if (seen && !o.state().getCollisionShape(l, o.at()).isEmpty()) {
                    if (!l.getEntitiesOfClass(Player.class, new AABB(o.at())).isEmpty()) {
                        return -1;                                     // someone stands there: the diggers wait
                    }
                    aside(l, o.at());
                }
                dug++;
                if (o.state().isAir()) {
                    if (s.block.is(BlockTags.BASE_STONE_OVERWORLD) || s.block.is(Blocks.SANDSTONE)) {
                        r.store += 0.5;                                // the stone they dig out is stone to build with
                    }
                    Land.air(l, o.at());
                } else {
                    Land.put(l, o.at(), o.state());
                }
                last = o.at();
                if (seen && dug % 3 == 0) {
                    show(l, o.at(), s.block);
                }
                return 2;
            }
            case LAY -> {
                int part = s.part < 0 ? lot.step : s.part;
                Plan.Part p = plan.parts.get(part);
                BlockState here = l.getBlockState(s.at);
                if (r.store < 1 || here != s.block && !s.block.getCollisionShape(l, s.at).isEmpty() && !l.getEntitiesOfClass(Player.class, new AABB(s.at)).isEmpty()) {
                    return -1;                                         // no material; or someone stands there: the builders wait
                }
                if (seen && here != s.block && !s.block.getCollisionShape(l, s.at).isEmpty()) {
                    aside(l, s.at);
                }
                if (part == lot.step) {
                    lot.step++;
                } else {
                    ahead.set(part);
                }
                r.store -= plan.parts.size() > 25000 ? 0.12 : Infill.any(lot.plan) ? 0.25 : Math.min(1, 650.0 / plan.parts.size());    // (a castle's stone they cut themselves; the store gives the rest)
                if (here != s.block) {
                    Land.put(l, s.at, s.block);
                    boolean castle = lot.plan.equals("keep");
                    boolean shed = Infill.any(lot.plan) && !r.dark;
                    if (p.be() != null && (r.dark || castle || shed) && l.getBlockEntity(s.at) instanceof net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity c && (castle || c instanceof ChestBlockEntity)) {
                        // (r114) a castle's chests are worth the climb: the illagers' what their mansions hold, the villagers' what their smiths and priests lay by
                        // (r114, "隠し宝箱なんかも") what lies under a carpet or behind a panel is worth the search: such a chest is a trapped one, such a cask stands open in the plan
                        boolean hid = castle && (s.block.is(net.minecraft.world.level.block.Blocks.TRAPPED_CHEST) || s.block.is(net.minecraft.world.level.block.Blocks.BARREL) && s.block.getValue(net.minecraft.world.level.block.BarrelBlock.OPEN));
                        c.setLootTable(hid ? HIDDEN : shed ? List.of(BuiltInLootTables.VILLAGE_PLAINS_HOUSE, BuiltInLootTables.VILLAGE_TOOLSMITH, BuiltInLootTables.VILLAGE_TAIGA_HOUSE).get(l.random.nextInt(3)) : !castle ? BuiltInLootTables.PILLAGER_OUTPOST : r.dark ? BuiltInLootTables.WOODLAND_MANSION : List.of(BuiltInLootTables.VILLAGE_WEAPONSMITH, BuiltInLootTables.VILLAGE_ARMORER, BuiltInLootTables.VILLAGE_TOOLSMITH,
                            BuiltInLootTables.VILLAGE_TEMPLE).get(l.random.nextInt(4)), l.random.nextLong());
                    }
                    if (p.be() != null && l.getBlockEntity(s.at) instanceof net.minecraft.world.level.block.entity.BannerBlockEntity b) {
                        // (r114) the braces of a timber front are cloth: their pattern comes with the plan
                        b.loadWithComponents(p.be(), l.registryAccess());
                        b.setChanged();
                        l.sendBlockUpdated(s.at, s.block, s.block, 2);
                    }
                    last = s.at;
                    if (seen) {
                        show(l, s.at, s.block);
                    }
                }
                return 12;
            }
            case WALL -> {
                int used = wall(l, r, seen);
                return used < 0 ? -1 : Math.max(2, used * 12);
            }
            case ROAD -> {
                int[] c = way.get(paved++);
                if (c[2] == Infill.SPAN) {
                    Infill.span(l, r, c[0], c[1], c[3] == 1, c[4]);
                } else if (c[2] == Infill.RUNNEL) {
                    Infill.runnel(l, r, c[0], c[1], c[3] == 1);
                } else if (c[2] >= Infill.ALLEY) {
                    if (!inLot(r, c[0], c[1]) && r.street(c[0] - r.center.getX(), c[1] - r.center.getZ()) == 0) {
                        Infill.lay(l, r, c[0], c[1], c[2]);
                    }
                } else if (c[2] == 2) {
                    tree(l, r, c[0], c[1]);
                } else if (c[2] != 0) {
                    lamp(l, r, c[0], c[1], lot.plan.startsWith("gate:") || lot.plan.startsWith("corner:") || lot.plan.startsWith("run:"));
                } else {
                    path(l, r, c);
                }
                last = s.at;
                if (seen && paved % 3 == 0) {
                    show(l, new BlockPos(c[0], l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c[0], c[1]) - 1, c[1]), Blocks.DIRT_PATH.defaultBlockState());
                }
                return 2;
            }
            default -> {
                return 12;
            }
        }
    }

    /** Of the course that is being laid, the block nearest to him that nobody else has taken on; null if the others have them all. */
    Step lay(net.minecraft.world.phys.Vec3 from, java.util.Set<Integer> taken) {
        if (plan == null || lot.step >= plan.parts.size()) {
            return null;
        }
        int y = plan.parts.get(lot.step).y();
        Step best = null;
        double least = Double.MAX_VALUE;
        for (int i = lot.step, n = 0; i < plan.parts.size() && n < 120 && plan.parts.get(i).y() == y; i++) {
            Plan.Part p = plan.parts.get(i);
            if (p.state().isAir() || ahead.get(i) || taken.contains(i)) {
                continue;
            }
            n++;
            BlockPos at = plan.at(p, lot.turn, lot.x, lot.y, lot.z);
            double d = at.distToCenterSqr(from.x, at.getY() + .5, from.z);
            if (d < least) {
                least = d;
                best = new Step(Kind.LAY, at, Plan.turned(p.state(), lot.turn), i);
            }
        }
        return best;
    }

    // ------------------------------------------------------------------------------------- the trees
    /** A tree for one pair of hands; null: the others have what is left. gone() when it is down, or given up. */
    BlockPos claim(ServerLevel l) {
        while (!trees.isEmpty()) {
            BlockPos t = trees.poll();
            if (l.getBlockState(t).is(BlockTags.LOGS)) {
                claimed++;
                return t;
            }
        }
        claimed++;
        return null;
    }

    void gone() {
        claimed = Math.max(0, claimed - 1);
    }

    /** Left standing by the one who had it: another takes it. */
    void back(BlockPos t) {
        gone();
        trees.add(t);
    }

    private int reach(Realm r) {
        return lot.plan.endsWith("0") ? 28 : r.half + 5;
    }

    /** The eye goes over the next rows of the land for trees (one in seven is left standing). */
    private void look(ServerLevel l, Realm r) {
        int h = reach(r), n = 2 * h + 1;
        for (int k = 0; k < 160 && lot.step < n * n && trees.size() < 8; k++) {
            int i = lot.step++, x = r.center.getX() - h + i % n, z = r.center.getZ() - h + i / n;
            BlockPos t = trunk(l, x, z);
            if (t != null && (Math.floorMod(x * 31 + z * 17, 7) != 0 || Math.max(Math.abs(x - r.center.getX()), Math.abs(z - r.center.getZ())) < 12)) {
                trees.add(t);
            }
        }
    }

    /** The foot of the tree that stands there, or null. */
    static BlockPos trunk(ServerLevel l, int x, int z) {
        int y = l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z) - 1;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int q = 0; q < 48; q++) {
            BlockState s = l.getBlockState(m.set(x, y - q, z));
            if (s.is(BlockTags.LOGS) && (Land.earth(l.getBlockState(m.below())) || l.getBlockState(m.below()).is(Blocks.MANGROVE_ROOTS))) {
                return m.immutable();
            }
            if (!s.isAir() && !Land.tree(s) && !s.canBeReplaced() && !s.is(Blocks.VINE) && !s.is(Blocks.COCOA)) {
                return null;
            }
        }
        return null;
    }

    static void show(ServerLevel l, BlockPos at, BlockState s) {
        var snd = s.getSoundType(l, at, null);
        l.playSound(null, at, snd.getPlaceSound(), SoundSource.BLOCKS, 0.6F, snd.getPitch() * 0.85F);
        l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), at.getX() + .5, at.getY() + .6, at.getZ() + .5, 4, .3, .2, .3, 0);
    }

    // ------------------------------------------------------------------------------------- the wall between gates and corner towers
    /** The next stretch of it: the blocks used, or -1 without material. */
    private int wall(ServerLevel l, Realm r, boolean seen) {
        int side = lot.plan.charAt(4) - '0', n = 2 * r.half + 1;
        int ox = side == 1 ? 1 : side == 3 ? -1 : 0, oz = side == 0 ? -1 : side == 2 ? 1 : 0;
        boolean gate = false;
        for (Lot g : r.lots) {
            gate |= g.done && g.plan.equals("gate:" + side);
        }
        if (filled == null) {
            filled = Rampart.filled(l, r);
        }
        // where no gate could stand: an opening on dry land, the wall closed over water
        int way = gate ? 2 : Land.ground(l, r.center.getX() + ox * r.half, r.center.getZ() + oz * r.half) == Land.WET ? -1 : 2;
        while (lot.step < n) {
            if (r.store < 10) {
                return -1;
            }
            int o = lot.step - r.half, i = lot.step++;
            if (Math.abs(o) <= way) {
                continue;
            }
            int x = r.center.getX() + (ox != 0 ? ox * r.half : o), z = r.center.getZ() + (oz != 0 ? oz * r.half : o);
            if (filled.contains(BlockPos.asLong(x, 0, z))) {
                continue;
            }
            Lot in = Rampart.at(r, x, z);
            boolean ladder = in == null && o > way && !stairs;
            int used = in != null ? gap(l, r, x, z, in, i) : column(l, r, x, z, ox, oz, i, ladder);
            stairs |= ladder;
            r.store -= used;
            if (used > 0) {
                last = new BlockPos(x, lot.aux, z);
                if (seen) {
                    show(l, last, Blocks.STONE_BRICKS.defaultBlockState());
                }
            }
            return used;
        }
        return 0;
    }

    /** The columns the gates and the corner towers fill; whether this side's ladder to the walk is set. */
    private java.util.Set<Long> filled;
    private boolean stairs;

    /** Beside a round tower, within its square: the wall closed up to its side, and nothing of the tower touched. */
    private int gap(ServerLevel l, Realm r, int x, int z, Lot in, int i) {
        if (!in.plan.startsWith("gate") && !in.plan.startsWith("corner")) {
            return 0;                                                   // a house stands there: the wall ends at it
        }
        Rampart.Kind k = Rampart.of(r);
        int top = lot.aux == 0 || Math.abs(lot.aux - in.y - 6) > 3 ? in.y + 6 : lot.aux, used = 0;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int y = top + 1; y > in.y - 8; y--) {
            BlockState s = l.getBlockState(m.set(x, y, z));
            if (s.isAir() || s.canBeReplaced()) {
                BlockState w = y > top ? Rampart.crest(k, i, false)[0] : Rampart.stone(l, k, y - in.y, top - in.y, false);
                used += w == null ? 0 : lay(l, m, w);
            } else if (y < in.y) {
                break;
            }
        }
        return used;
    }

    private int column(ServerLevel l, Realm r, int x, int z, int ox, int oz, int i, boolean ladder) {
        Rampart.Kind k = Rampart.of(r);
        int g = Land.ground(l, x, z);
        if (g == Land.BUILT) {
            return 0; // a house stands there: the wall ends at it
        }
        int foot = g;
        if (g == Land.WET) {
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos(x, l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, x, z) - 1, z);
            g = m.getY();
            while (m.getY() > l.getMinBuildHeight() + 1 && g - m.getY() < 24 && !l.getBlockState(m).isCollisionShapeFullBlock(l, m)) {
                m.move(0, -1, 0);
            }
            foot = m.getY();
        }
        int want = g + 6;
        if (lot.aux == 0 || lot.aux < g + 5 || lot.aux > g + 8) {
            lot.aux = want;
        }
        int top = lot.aux, used = 0;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int q = 0; q <= 2; q++) {
            if (q > 0 && inLot(r, x - ox * q, z - oz * q)) {
                continue;
            }
            for (int y = g + 1; y <= top + 3; y++) {
                BlockState s = l.getBlockState(m.set(x - ox * q, y, z - oz * q));
                if (s.is(BlockTags.LOGS)) {
                    Land.fell(l, m.immutable());
                } else if (!s.isAir() && Land.wild(s) && s.getFluidState().isEmpty()) {
                    Land.air(l, m.immutable());
                }
            }
        }
        boolean post = Math.floorMod(i, 6) == 0;
        for (int y = foot; y <= top; y++) {
            used += lay(l, m.set(x, y, z), Rampart.stone(l, k, y - g, top - g, post));
        }
        BlockState[] crest = Rampart.crest(k, i, post);
        for (int q = 0; q < 2; q++) {
            if (crest[q] != null) {
                used += lay(l, m.set(x, top + 1 + q, z), crest[q]);
            }
        }
        if (k.crest() == 1) {                                          // the eaves of its roof
            used += slab(l, m.set(x + ox, top + 1, z + oz), Rampart.eave(k, Direction.fromDelta(-ox, 0, -oz)));
            used += slab(l, m.set(x - ox, top + 1, z - oz), Rampart.eave(k, Direction.fromDelta(ox, 0, oz)));
        }
        if (post) {                                                    // a buttress on the outside
            int bg = Land.ground(l, x + ox, z + oz);
            if (bg != Land.WET && bg != Land.BUILT) {
                for (int y = bg; y < top - 1; y++) {
                    used += lay(l, m.set(x + ox, y, z + oz), Rampart.stone(l, k, y - bg, top - g, true));
                }
            }
        }
        // the walk behind the battlements, on posts
        BlockState walk = Rampart.walk(k);
        if (ladder) {
            Direction in = Direction.fromDelta(-ox, 0, -oz);
            for (int y = g + 1; y <= top - 1; y++) {
                BlockState there = l.getBlockState(m.set(x - ox, y, z - oz));
                if (there.isAir() || there.canBeReplaced()) {
                    used += lay(l, m, Blocks.LADDER.defaultBlockState().setValue(LadderBlock.FACING, in == null ? Direction.NORTH : in));
                }
            }
        } else {
            used += slab(l, m.set(x - ox, top - 1, z - oz), walk);
        }
        used += slab(l, m.set(x - ox * 2, top - 1, z - oz * 2), walk);
        if (post) {
            int ig = Land.ground(l, x - ox * 2, z - oz * 2);
            if (ig != Land.WET && ig != Land.BUILT) {
                for (int y = ig + 1; y < top - 1; y++) {
                    used += lay(l, m.set(x - ox * 2, y, z - oz * 2), k.stake().defaultBlockState());
                }
            }
        }
        if (Math.floorMod(i, 12) == 3 && !ladder) {
            m.set(x - ox, top - 2, z - oz);
            if (l.getBlockState(m).isAir()) {
                used += lay(l, m, Terrace.of(r).lamp().defaultBlockState().setValue(LanternBlock.HANGING, true));
            }
        }
        return used;
    }

    private static int slab(ServerLevel l, BlockPos p, BlockState s) {
        return l.getBlockState(p).isAir() ? lay(l, p, s) : 0;
    }

    private static int lay(ServerLevel l, BlockPos p, BlockState s) {
        if (l.getBlockState(p) == s) {
            return 0;
        }
        Land.put(l, p.immutable(), s);
        return 1;
    }

    // ------------------------------------------------------------------------------------- done
    /** Before its door. */
    static BlockPos door(Lot lot) {
        return switch (lot.turn & 3) {
            case 1 -> new BlockPos(lot.x - 1, lot.y, lot.z + lot.d / 2);
            case 2 -> new BlockPos(lot.x + lot.w / 2, lot.y, lot.z - 1);
            case 3 -> new BlockPos(lot.x + lot.w, lot.y, lot.z + lot.d / 2);
            default -> new BlockPos(lot.x + lot.w / 2, lot.y, lot.z + lot.d);
        };
    }

    /** (r114, in the tests: a builder choked in the bank his fellows were heaping up) Whoever of them stands where a block comes steps up on it, or beside it. */
    private static void aside(ServerLevel l, BlockPos at) {
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, new AABB(at).deflate(.02), x -> !(x instanceof Player) && !x.isPassenger())) {
            for (int[] o : new int[][] {{0, 1, 0}, {1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}, {1, 1, 0}, {-1, 1, 0}, {0, 1, 1}, {0, 1, -1}, {0, 2, 0}, {0, 3, 0}}) {
                BlockPos to = at.offset(o[0], o[1], o[2]);
                if (l.noCollision(e, e.getDimensions(e.getPose()).makeBoundingBox(to.getX() + .5, to.getY(), to.getZ() + .5).deflate(.01)) && (o[0] == 0 && o[2] == 0 || !l.getBlockState(to.below()).getCollisionShape(l, to.below()).isEmpty())) {
                    e.teleportTo(to.getX() + .5, to.getY(), to.getZ() + .5);
                    break;
                }
            }
        }
    }

    /** Whoever was walled in comes out at the door. */
    void finish(ServerLevel l, Realm r) {
        if (plan == null) {
            return;
        }
        BlockPos door = door(lot);
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, AABB.of(lot.box(0)), x -> !(x instanceof Player) && !x.isPassenger() && !l.noCollision(x))) {
            int y = Land.ground(l, door.getX(), door.getZ());
            if (y != Land.WET && y != Land.BUILT) {
                e.teleportTo(door.getX() + .5, y + 1, door.getZ() + .5);
            }
        }
    }

    /** A path two wide from there to the middle, on natural ground only, round the other buildings; a lamp every ten steps. {x, z, lamp} step by step. */
    static List<int[]> road(ServerLevel l, Realm r, BlockPos from) {
        List<int[]> out = new ArrayList<>();
        List<int[]> found = Route.find(l, r, from);
        if (found != null) {
            for (int i = 0; i + 1 < found.size(); i++) {
                int[] c = found.get(i), n = found.get(i + 1);
                boolean alongX = n[0] != c[0];
                int to = alongX ? n[0] > c[0] ? 3 : 1 : n[1] > c[1] ? 0 : 2;
                for (int k = 0; k < 2; k++) {
                    out.add(new int[] {c[0] + (alongX ? 0 : k), c[1] + (alongX ? k : 0), 0, k, to, i});
                }
                if (i > 0 && (found.get(i - 1)[0] != c[0]) != alongX) {  // the outer corner of a bend
                    out.add(new int[] {c[0] + 1, c[1] + 1, 0, 1, to, i});
                    out.add(new int[] {c[0] + (alongX ? 1 : 0), c[1] + (alongX ? 0 : 1), 0, 1, to, i});
                }
                if (i % 10 == 4) {
                    out.add(new int[] {c[0] + (alongX ? 0 : 2), c[1] + (alongX ? 2 : 0), 1});
                }
            }
            return out;
        }
        int x = from.getX(), z = from.getZ(), cx = r.center.getX(), cz = r.center.getZ();
        for (int i = 0; i < 110 && Math.max(Math.abs(x - cx), Math.abs(z - cz)) > 6; i++) {
            boolean alongX = Math.abs(x - cx) > Math.abs(z - cz);
            for (int k = 0; k < 2; k++) {
                out.add(new int[] {x + (alongX ? 0 : k), z + (alongX ? k : 0), 0, k, alongX ? cx > x ? 3 : 1 : cz > z ? 0 : 2, i});
            }
            if (i % 10 == 4) {
                out.add(new int[] {x + (alongX ? 0 : 2), z + (alongX ? 2 : 0), 1});
            }
            int sx = Integer.signum(cx - x), sz = Integer.signum(cz - z);
            if (sx == 0 && sz == 0) {
                break;
            }
            if (alongX) {
                if (!inLot(r, x + sx, z)) {
                    x += sx;
                } else {
                    z += sz != 0 ? sz : 1;
                }
            } else if (!inLot(r, x, z + sz)) {
                z += sz;
            } else {
                x += sx != 0 ? sx : 1;
            }
        }
        return out;
    }

    /**
     * (r114, "街も同じ感じで作っていって") With each gate its avenue is paved, five broad from the gate to the square, a kerb to either hand, lamps and trees by turns; with each corner tower one of the lanes, three broad. {x, z, what, lane, to, i, 1 or 2: the kerb}
     */
    static List<int[]> street(ServerLevel l, Realm r, String plan) {
        List<int[]> out = new ArrayList<>();
        int n = plan.charAt(plan.length() - 1) - '0', cx = r.center.getX(), cz = r.center.getZ();
        if (plan.startsWith("gate")) {
            int ox = new int[] {0, 1, 0, -1}[n], oz = new int[] {-1, 0, 1, 0}[n];
            for (int i = 0, q = r.half - 9; q >= 7; q--, i++) {
                for (int k : new int[] {0, 1, -1, 2, -2}) {
                    out.add(new int[] {cx + ox * q + (ox == 0 ? k : 0), cz + oz * q + (oz == 0 ? k : 0), 0, k, n, i, Math.abs(k) == 2 ? 2 : 1});
                }
                for (int s = -1; s <= 1 && q > 9 && i % 5 == 2; s += 2) {
                    if (i % 10 == 2 || i % 20 == 7 && Infill.shaded(r)) {
                        out.add(new int[] {cx + ox * q + (ox == 0 ? 3 * s : 0), cz + oz * q + (oz == 0 ? 3 * s : 0), i % 20 == 7 ? 2 : 1});
                    }
                }
            }
            for (int q : Infill.spans(r, true, r.lanes()[new int[] {2, 1, 3, 0}[n]])) {
                out.add(new int[] {cx + ox * q, cz + oz * q, Infill.SPAN, ox != 0 ? 1 : 0, 5});
            }
            return out;
        }
        int at = r.lanes()[n];
        for (int i = 0, q = -r.half + 8; q <= r.half - 8; q++, i++) {
            for (int k : new int[] {0, 1, -1}) {
                out.add(new int[] {n < 2 ? cx + at + k : cx + q, n < 2 ? cz + q : cz + at + k, 0, k, n < 2 ? 0 : 3, i, k == 0 ? 1 : 2});
            }
            if (i % 11 == 5) {
                int s = i % 22 == 5 ? 2 : -2;
                out.add(new int[] {n < 2 ? cx + at + s : cx + q, n < 2 ? cz + q : cz + at + s, 1});
            }
        }
        for (int q : Infill.spans(r, false, r.lanes()[n < 2 ? 3 : 1])) {
            if (Math.abs(q) < r.half - 9) {
                out.add(new int[] {n < 2 ? cx + at : cx + q, n < 2 ? cz + q : cz + at, Infill.SPAN, n < 2 ? 0 : 1, 3});
            }
        }
        return out;
    }

    /** Whether one comes out of a door there. */
    private static boolean doorway(ServerLevel l, Realm r, int x, int z) {
        for (Lot o : r.lots) {
            if (o.bare() || Math.abs(x - o.x - o.w / 2) > o.w / 2 + 4 || Math.abs(z - o.z - o.d / 2) > o.d / 2 + 4) {
                continue;
            }
            Plan p = Plan.of(l, r, Realms.planName(o.plan));
            if (p != null && Rampart.fits(p, o)) {
                BlockPos s = Terrace.sill(o, p);
                if (Math.max(Math.abs(s.getX() - x), Math.abs(s.getZ() - z)) <= 3) {
                    return true;
                }
            }
        }
        return false;
    }

    /** A slender tree by the street, in a frame of stone, as the country has them. */
    private static void tree(ServerLevel l, Realm r, int x, int z) {
        String id = Style.of(r).id();
        Block[] w = switch (id) {
            case "folk" -> new Block[] {Blocks.OAK_LOG, Blocks.OAK_LEAVES};
            case "folk_wa" -> new Block[] {Blocks.CHERRY_LOG, Blocks.CHERRY_LEAVES};
            case "folk_heian" -> new Block[] {Blocks.OAK_LOG, Blocks.AZALEA_LEAVES};       // (willows)
            case "folk_kara" -> new Block[] {Blocks.OAK_LOG, Blocks.FLOWERING_AZALEA_LEAVES};
            case "folk_sand", "folk_jungle" -> new Block[] {Blocks.JUNGLE_LOG, Blocks.JUNGLE_LEAVES};
            case "folk_terra" -> new Block[] {Blocks.ACACIA_LOG, Blocks.ACACIA_LEAVES};
            case "folk_snow" -> new Block[] {Blocks.SPRUCE_LOG, Blocks.SPRUCE_LEAVES};
            default -> null;
        };
        int g = Land.ground(l, x, z);
        if (w == null || inLot(r, x, z) || r.street(x - r.center.getX(), z - r.center.getZ()) != 0 || g == Land.WET || g == Land.BUILT || doorway(l, r, x, z)) {
            return;
        }
        for (int y = 1; y < 9; y++) {
            BlockState s = l.getBlockState(new BlockPos(x, g + y, z));
            if (!s.isAir() && !s.canBeReplaced()) {
                return;
            }
        }
        Land.put(l, new BlockPos(x, g, z), Terrace.of(r).trim());
        // (r114) a crown one walks under: five of trunk, the leaves from the fourth up; a fir narrows to its point
        boolean fir = id.equals("folk_snow");
        int[] wide = fir ? new int[] {0, 0, 0, 2, 1, 2, 1, 1, 0} : new int[] {0, 0, 0, 0, 2, 3, 2, 1};
        BlockState leaf = w[1].defaultBlockState().setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true);
        for (int y = 1; y < wide.length; y++) {
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    BlockPos p = new BlockPos(x + dx, g + y, z + dz);
                    if (dx == 0 && dz == 0) {
                        Land.put(l, p, y < wide.length - 2 ? w[0].defaultBlockState() : leaf);
                    } else if (Math.abs(dx) + Math.abs(dz) <= wide[y] && l.getBlockState(p).isAir()) {
                        Land.put(l, p, leaf);
                    }
                }
            }
        }
    }

    private static boolean inLot(Realm r, int x, int z) {
        for (Lot o : r.lots) {
            if (!o.bare() && x >= o.x && x < o.x + o.w && z >= o.z && z < o.z + o.d) {
                return true;
            }
        }
        return false;
    }

    /** (r114) A path from a door that runs along a street to be is paved as the street will be: 1 its stone, 2 its kerb, 0 no street. */
    private static int paving(Realm r, int dx, int dz) {
        int s = r.street(dx, dz), a = Math.min(Math.abs(dx), Math.abs(dz));
        return s == 0 ? 0 : s == 2 && a == 2 ? 2 : 1;
    }

    private void path(ServerLevel l, Realm r, int[] c) {
        boolean street = c.length > 6;
        if (street && c[3] == 0) {
            rise = next;                                                // (five abreast: the middle one says how high the others lie, and is a step behind for the next)
            next = Integer.MIN_VALUE;
        }
        if (inLot(r, c[0], c[1]) || !l.isLoaded(new BlockPos(c[0], 0, c[1]))) {
            if (c[3] == 0) {
                beside = Integer.MIN_VALUE;
            } else if (!street) {
                rise = Integer.MIN_VALUE;
            }
            return;
        }
        int h = Terrace.path(l, r, c[0], c[1], rise, c[3] != 0 ? beside : Integer.MIN_VALUE, net.minecraft.core.Direction.from2DDataValue(c[4]), c[5], street ? c[6] : paving(r, c[0] - r.center.getX(), c[1] - r.center.getZ()));
        if (c[3] == 0) {
            beside = h;
            next = street ? h : next;
        } else if (!street) {
            rise = h == Integer.MIN_VALUE ? beside : h;
        }
    }

    private static void lamp(ServerLevel l, Realm r, int x, int z, boolean near) {
        // (r114, seen in the pictures of the finished towns: lamps in the middle of the avenues, left from the paths that ran there before, and rows of them like fences) none where a street is to run, none beside another
        if (inLot(r, x, z) || r.street(x - r.center.getX(), z - r.center.getZ()) != 0 || doorway(l, r, x, z)) {
            return;
        }
        int g = Land.ground(l, x, z);
        if (g == Land.WET || g == Land.BUILT) {
            return;
        }
        BlockPos p = new BlockPos(x, g + 1, z);
        for (int y = 0; y < 4; y++) {
            BlockState s = l.getBlockState(p.above(y));
            if (!s.isAir() && !s.canBeReplaced()) {
                return;
            }
        }
        Terrace.Stones k = Terrace.of(r);
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-8, 0, -8), p.offset(8, 5, 8))) {
            int dx = q.getX() - x, dz = q.getZ() - z;
            if (dx * dx + dz * dz < (near ? 30 : 72) && l.getBlockState(q).is(k.lamp())) {
                return;
            }
        }
        Block post = Rampart.of(r).stake();
        Land.put(l, p, k.wall().defaultBlockState());
        Land.put(l, p.above(), post.defaultBlockState());
        Land.put(l, p.above(2), post.defaultBlockState());
        Land.put(l, p.above(3), k.lamp().defaultBlockState());
    }
}
