package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.VillagerIndustry;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.realm.Terrace.Op;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.level.block.BarrelBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.FallingBlock;
import net.minecraft.world.level.block.FurnaceBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallTorchBlock;
import net.minecraft.world.level.block.entity.FurnaceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/**
 * (r114, the user: "鉱夫っている？ きちんとした挙動してる？") The mine of a town that grows. The villagers' miners (採掘精錬師) work round a furnace: sixteen blocks about it and sixteen down. In the towns that furnace stood in a
 * house on the grass, so they dug at the house's own floor, or stood before what they may not break. Now the town digs a mine: under a shed with its winding frame a stair goes down twenty, to a chamber with two
 * furnaces, chests and a gallery to either hand; there two of its people are set to work, and come up to sleep.
 */
final class Mine {
    static final int DEEP = 20, GALLERY = 10, MINERS = 2;

    private Mine() {
    }

    /** The first step, and which way it goes down. */
    private record Head(BlockPos top, Direction in, Direction side) {
    }

    private static Head head(Lot lot, Plan p) {
        int z = -1;
        for (Plan.Part q : p.parts) {
            if (q.y() == 0 && q.state().isAir() && q.x() == p.w / 2) {
                z = Math.max(z, q.z());
            }
        }
        Direction in = Terrace.out(lot).getOpposite();
        return new Head(p.at(new Plan.Part(p.w / 2, 0, Math.max(0, z), null, null), lot.turn, lot.x, lot.y, lot.z), in, in.getClockWise());
    }

    /** What is dug and set, step after step from the top: each stretch is made tight against water, sand and hollows before it is opened. */
    static void shaft(ServerLevel l, Realm r, Lot lot, Plan p, List<Op> out) {
        Terrace.Stones k = Terrace.of(r);
        Head h = head(lot, p);
        BlockState step = k.stair().defaultBlockState().setValue(StairBlock.FACING, h.in.getOpposite());
        for (int i = 0; i < DEEP; i++) {
            BlockPos c = h.top.relative(h.in, i).below(i);
            for (int y = -1; y <= 4; y++) {
                for (int s = -2; s <= 2; s++) {
                    boolean inside = Math.abs(s) < 2 && y >= 0 && y < 4;
                    if (!inside && (y < 4 || i > 5)) {
                        tight(l, k, c.above(y).relative(h.side, s), i % 4 == 2 && Math.abs(s) == 2 && y >= 0 && i > 3, y == 4 && i % 4 == 2, out);
                    }
                }
            }
            for (int s = -1; s <= 1; s++) {
                for (int y = 3; y >= 1; y--) {
                    out.add(new Op(c.above(y).relative(h.side, s), Blocks.AIR.defaultBlockState()));
                }
                out.add(new Op(c.relative(h.side, s), step));
            }
            if (i % 5 == 4) {
                out.add(new Op(c.above(2).relative(h.side), Blocks.WALL_TORCH.defaultBlockState().setValue(WallTorchBlock.FACING, h.side.getOpposite())));
            }
        }
        // the chamber
        BlockPos b = h.top.relative(h.in, DEEP).below(DEEP);
        room(l, k, b, h, 0, 6, -3, 3, 4, out);
        for (int f : new int[] {0, 6}) {
            for (int s : new int[] {-3, 3}) {
                for (int y = 1; y <= 4; y++) {
                    out.add(new Op(at(b, h, f, s, y), k.post().defaultBlockState()));
                }
            }
        }
        Direction face = h.in.getOpposite();
        for (int s : new int[] {-1, 1}) {
            out.add(new Op(at(b, h, 6, s, 1), Blocks.FURNACE.defaultBlockState().setValue(FurnaceBlock.FACING, face)));
            out.add(new Op(at(b, h, 6, 2 * s, 1), Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, face)));
            out.add(new Op(at(b, h, 0, 2 * s, 1), Blocks.BARREL.defaultBlockState().setValue(BarrelBlock.FACING, Direction.UP)));
            out.add(new Op(at(b, h, 6, 0, 3), Blocks.WALL_TORCH.defaultBlockState().setValue(WallTorchBlock.FACING, face)));
        }
        out.add(new Op(at(b, h, 6, 0, 1), Blocks.CRAFTING_TABLE.defaultBlockState()));
        // a gallery to either hand, timbered
        for (int s : new int[] {-1, 1}) {
            for (int g = 4; g < 4 + GALLERY; g++) {
                room(l, k, b, h, 3, 3, s * g, s * g, 2, out);
                if (g % 4 == 1) {
                    out.add(new Op(at(b, h, 3, s * g, 3), k.post().defaultBlockState()));
                }
                if (g % 5 == 0) {
                    out.add(new Op(at(b, h, 3, s * g, 2), Blocks.WALL_TORCH.defaultBlockState().setValue(WallTorchBlock.FACING, face)));
                }
            }
        }
    }

    private static BlockPos at(BlockPos b, Head h, int f, int s, int y) {
        return b.relative(h.in, f).relative(h.side, s).above(y);
    }

    /** A hollow so high over its floor, everything about it tight; the ways into it from what is dug already stay open. */
    private static void room(ServerLevel l, Terrace.Stones k, BlockPos b, Head h, int f0, int f1, int s0, int s1, int high, List<Op> out) {
        int a = Math.min(s0, s1), z = Math.max(s0, s1);
        for (int f = f0 - 1; f <= f1 + 1; f++) {
            for (int s = a - 1; s <= z + 1; s++) {
                for (int y = 0; y <= high + 1; y++) {
                    boolean in = f >= f0 && f <= f1 && s >= a && s <= z && y > 0 && y <= high;
                    BlockPos p = at(b, h, f, s, y);
                    if (in) {
                        continue;
                    }
                    if (y == 0 && f >= f0 && f <= f1 && s >= a && s <= z && high > 2) {
                        out.add(new Op(p, k.at(p.getX(), p.getY(), p.getZ())));
                    } else {
                        tight(l, k, p, false, false, out);
                    }
                }
            }
        }
        for (int y = high; y >= 1; y--) {
            for (int f = f0; f <= f1; f++) {
                for (int s = a; s <= z; s++) {
                    out.add(new Op(at(b, h, f, s, y), Blocks.AIR.defaultBlockState()));
                }
            }
        }
    }

    private static void tight(ServerLevel l, Terrace.Stones k, BlockPos p, boolean post, boolean beam, List<Op> out) {
        BlockState s = l.getBlockState(p);
        for (int i = out.size() - 1; i >= 0 && i > out.size() - 1600; i--) {
            if (out.get(i).at().equals(p)) {
                return;                                                 // dug by them, or set already
            }
        }
        if (post || beam) {
            out.add(new Op(p, k.post().defaultBlockState()));
        } else if (s.isAir() || !s.getFluidState().isEmpty() || s.canBeReplaced() || s.getBlock() instanceof FallingBlock) {
            out.add(new Op(p, k.at(p.getX(), p.getY(), p.getZ())));
        }
    }

    /** The two furnaces below. */
    static List<BlockPos> furnaces(ServerLevel l, Realm r) {
        List<BlockPos> out = new ArrayList<>();
        for (Lot lot : r.lots) {
            if (lot.done && lot.plan.equals("mine")) {
                Plan p = Plan.of(l, r, "mine");
                if (p != null && Rampart.fits(p, lot)) {
                    Head h = head(lot, p);
                    BlockPos b = h.top.relative(h.in, DEEP).below(DEEP);
                    out.add(at(b, h, 6, -1, 1));
                    out.add(at(b, h, 6, 1, 1));
                }
            }
        }
        return out;
    }

    /** (r114: they stood on the grass over their furnace, for there they were nearest to it) The way down goes by the stair and nowhere else: to its head, down it by sixes, and from its foot on as they like; and so up again. */
    static BlockPos toward(ServerLevel l, Villager v, BlockPos to) {
        Realm r = Realms.get(l).at(v.blockPosition());
        if (r == null || r.dark) {
            return to;
        }
        for (Lot lot : r.lots) {
            Plan p = lot.done && lot.plan.equals("mine") ? Plan.of(l, r, "mine") : null;
            if (p == null || !Rampart.fits(p, lot)) {
                continue;
            }
            Head h = head(lot, p);
            BlockPos at = v.blockPosition(), foot = h.top.relative(h.in, DEEP).below(DEEP);
            // (r114, seen: in the greater towns his bed lay more than forty blocks off, nobody showed him the stair, and he dug his own way up through the lawn) the way up is the stair wherever he is going
            if (to.getY() < h.top.getY() - 5 && Math.max(Math.abs(to.getX() - foot.getX()), Math.abs(to.getZ() - foot.getZ())) > 40) {
                continue;
            }
            int along = (at.getX() - h.top.getX()) * h.in.getStepX() + (at.getZ() - h.top.getZ()) * h.in.getStepZ();
            int aside = Math.abs((at.getX() - h.top.getX()) * h.side.getStepX() + (at.getZ() - h.top.getZ()) * h.side.getStepZ());
            boolean on = aside <= 2 && along >= -2 && along <= DEEP + 1 && Math.abs(h.top.getY() - Math.max(0, along) + 1 - at.getY()) <= 2;
            boolean under = at.getY() < h.top.getY() - 3, down = to.getY() < h.top.getY() - 5;
            if (!on && under && lost(l, v, to)) {                       // fallen into a cave under his own gallery: the others let a rope down
                BlockPos up = step(h, DEEP);
                v.teleportTo(up.getX() + .5, up.getY(), up.getZ() + .5);
                v.getNavigation().stop();
                refused(l, v, to);                                      // (else he went back to the same place, all day)
                return to;
            }
            if (on && along < DEEP - 1 && down) {
                return step(h, Math.min(DEEP, Math.max(0, along) + 6));
            }
            if (on && along > 1 && !down) {
                return step(h, Math.max(0, along - 6));
            }
            if (!on && !under && down) {
                return h.top.relative(h.in.getOpposite(), 1).above();
            }
            if (!on && under && !down) {
                return step(h, DEEP);
            }
            return to;
        }
        return to;
    }

    /** Where each was when he set out, and when; so long as he asks his way and comes no further. */
    private static final java.util.Map<java.util.UUID, long[]> SET_OUT = new java.util.HashMap<>();

    /** Whether he has walked at one spot for half a minute, and is not there. */
    private static boolean lost(ServerLevel l, Villager v, BlockPos to) {
        long now = l.getGameTime();
        BlockPos at = v.blockPosition();
        if (SET_OUT.size() > 400) {
            SET_OUT.clear();
        }
        long[] o = SET_OUT.get(v.getUUID());
        if (o == null || now - o[2] > 400 || BlockPos.of(o[0]).distSqr(at) > 9 || at.distSqr(to) < 9) {
            SET_OUT.put(v.getUUID(), new long[] {at.asLong(), now, now});
            return false;
        }
        o[2] = now;
        if (now - o[1] < 600) {
            return false;
        }
        SET_OUT.remove(v.getUUID());
        return true;
    }

    /** Where each stood when he was last looked at, and since when. */
    private static final java.util.Map<java.util.UUID, long[]> STOOD = new java.util.HashMap<>();

    /**
     * (r114, in the tests: he stood at the edge of a pit he had dug, the ore four blocks under him and no step down to it; the trade's own mind waits there for ever, and at evening it leaves him to go home by himself, which out of a
     * pit he cannot: he lay awake below all night, and lost his bed) Every other second, whoever is below: by day one who wants to go somewhere and has not moved for half a minute gives that ore up and is let up to the stair by
     * a rope; at nightfall he is led to the stair, up it and home.
     */
    static void mind(ServerLevel l, Realm r, long now) {
        if (!ROUND.isEmpty()) {
            rounds(l, r, people(l, r));
        }
        BlockPos top = null;
        List<BlockPos> f = furnaces(l, r);
        for (Lot lot : r.lots) {
            Plan p = lot.done && lot.plan.equals("mine") ? Plan.of(l, r, "mine") : null;
            if (p == null || !Rampart.fits(p, lot)) {
                continue;
            }
            Head h = head(lot, p);
            top = h.top;
            for (Villager v : people(l, r)) {
                if (!VillagerIndustry.miner(v) || v.isSleeping()) {
                    STOOD.remove(v.getUUID());
                    continue;
                }
                if (v.getBlockY() > top.getY() - 3) {
                    // (r114, in the tests: he set out in the morning, found no way through the lanes and stood in one spot of the street till night: a day without a stone) who has not moved for forty seconds on the way
                    // down is shown the way by the others: he goes on from the head of the stair
                    BlockPos s = VillagerIndustry.station(v);
                    String state = VillagerIndustry.data(v).getString("State");
                    long[] o = STOOD.get(v.getUUID());
                    if (!l.isDay() || s == null || !f.contains(s) || !state.contains("戻って") && !state.contains("移動")) {
                        STOOD.remove(v.getUUID());
                    } else if (o == null || BlockPos.of(o[0]).distSqr(v.blockPosition()) > 2) {
                        STOOD.put(v.getUUID(), new long[] {v.blockPosition().asLong(), now});
                    } else if (now - o[1] > 800) {
                        BlockPos in = step(h, 0);
                        net.minecraft.world.level.pathfinder.Path way = v.getNavigation().createPath(in, 1);
                        StringBuilder b = new StringBuilder();
                        for (int y = -1; y <= 2; y++) {
                            for (int z = -1; z <= 1; z++) {
                                for (int x = -1; x <= 1; x++) {
                                    b.append(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(l.getBlockState(v.blockPosition().offset(x, y, z)).getBlock()).getPath()).append(x == 1 ? z == 1 ? " | " : " / " : " ");
                                }
                            }
                        }
                        Realms.LOG.info("MINE-LED {\"from\":\"{}\",\"exact\":\"{}\",\"about\":\"{}\",\"to\":\"{}\",\"way\":\"{}\"}", v.blockPosition().toShortString(), v.position(), b, in.toShortString(),
                            way == null ? "none" : way.canReach() + " " + way.getNodeCount() + " " + (way.getEndNode() == null ? "-" : way.getEndNode().asBlockPos().toShortString()));
                        STOOD.remove(v.getUUID());
                        v.teleportTo(in.getX() + .5, in.getY(), in.getZ() + .5);
                        v.getNavigation().stop();
                        v.getBrain().eraseMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
                    }
                    continue;
                }
                BlockPos s = VillagerIndustry.station(v);
                if (s == null || !f.contains(s)) {
                    continue;
                }
                BlockPos at = v.blockPosition();
                String state = VillagerIndustry.data(v).getString("State");
                boolean home = !l.isDay();
                boolean going = home || state.contains("移動") || state.contains("戻って") || state.contains("運んで") || state.contains("障害物");
                long[] o = STOOD.get(v.getUUID());
                if (o == null || !going || BlockPos.of(o[0]).distSqr(at) > 2) {
                    if (STOOD.size() > 400) {
                        STOOD.clear();
                    }
                    STOOD.put(v.getUUID(), o = new long[] {at.asLong(), now});
                }
                boolean stuck = now - o[1] > 600;
                if (stuck) {
                    STOOD.remove(v.getUUID());
                    if (!home) {
                        refused(l, v, at);
                    }
                    int along = (at.getX() - top.getX()) * h.in.getStepX() + (at.getZ() - top.getZ()) * h.in.getStepZ();
                    boolean foot = at.distSqr(step(h, DEEP)) < 9;
                    BlockPos up = home && foot || along < DEEP - 2 && Math.abs(top.getY() - Math.max(0, along) + 1 - at.getY()) <= 2 ? step(h, 0) : step(h, DEEP);      // (on the stair itself already: to its head)
                    v.teleportTo(up.getX() + .5, up.getY(), up.getZ() + .5);
                    v.getNavigation().stop();
                    v.getBrain().eraseMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
                    continue;
                }
                if (home) {
                    BlockPos bed = v.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.HOME).map(net.minecraft.core.GlobalPos::pos).orElse(step(h, 0));
                    BlockPos to = toward(l, v, bed);
                    v.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.WALK_TARGET, new net.minecraft.world.entity.ai.memory.WalkTarget(to, .6F, 1));
                    if (v.getNavigation().isDone()) {
                        v.getNavigation().moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, .6);
                    }
                }
            }
        }
    }

    /** (r114) A miner is so long below that he never finds a bed of his own: the town gives him one. */
    private static void bed(ServerLevel l, Realm r, Villager v) {
        var home = net.minecraft.world.entity.ai.memory.MemoryModuleType.HOME;
        if (v.getBrain().getMemory(home).isPresent()) {
            return;
        }
        // the nearest to his stair, not any in the town
        BlockPos from = r.center;
        for (Lot lot : r.lots) {
            Plan p = lot.done && lot.plan.equals("mine") ? Plan.of(l, r, "mine") : null;
            if (p != null && Rampart.fits(p, lot)) {
                from = head(lot, p).top;
            }
        }
        BlockPos near = l.getPoiManager().findClosest(t -> t.is(net.minecraft.world.entity.ai.village.poi.PoiTypes.HOME), p -> p.getY() > r.center.getY() - 16, from, 96,
            net.minecraft.world.entity.ai.village.poi.PoiManager.Occupancy.HAS_SPACE).orElse(null);
        if (near == null) {
            return;
        }
        l.getPoiManager().take(t -> t.is(net.minecraft.world.entity.ai.village.poi.PoiTypes.HOME), (t, p) -> p.equals(near), near, 1)
            .ifPresent(p -> v.getBrain().setMemory(home, net.minecraft.core.GlobalPos.of(l.dimension(), p)));
    }

    private static BlockPos step(Head h, int i) {
        return h.top.relative(h.in, i).below(i).above();
    }

    /** (r114: half his day a miner stood before the brick of his own gallery, for behind it lay the nearest ore) What he could not dig his way to he leaves for five minutes, and looks for another. */
    private static final java.util.Map<java.util.UUID, java.util.Map<Long, Long>> REFUSED = new java.util.HashMap<>();

    static void refused(ServerLevel l, Villager v, BlockPos at) {
        net.minecraft.nbt.CompoundTag d = VillagerIndustry.data(v);
        long ore = d.contains("Target") ? d.getLong("Target") : at.asLong();
        if (d.contains("Target") && around(l, v, BlockPos.of(ore))) {
            return;
        }
        if (REFUSED.size() > 400) {
            REFUSED.clear();
        }
        REFUSED.computeIfAbsent(v.getUUID(), k -> new java.util.HashMap<>()).put(ore, l.getGameTime() + 6000);
        d.remove("Target");
    }

    /** The ore a miner goes round to, the place in the gallery he sets out from, the wall there, and till when. */
    private record Round(long ore, BlockPos from, BlockPos wall, long until) {
    }

    private static final java.util.Map<java.util.UUID, Round> ROUND = new java.util.HashMap<>();
    /** What each has gone round to already: a second refusal is one. */
    private static final java.util.Map<java.util.UUID, java.util.Set<Long>> ROUNDED = new java.util.HashMap<>();

    /**
     * (r114, the miners' check: two ores one day, twenty-two the next, one the next; the nearest lay under the chamber's floor or behind its furnace, and he dug straight at it and was refused, one after another) He goes along the gallery
     * to where its side wall is nearest to that ore, and begins a drift there. True if there is such a place.
     */
    private static boolean around(ServerLevel l, Villager v, BlockPos ore) {
        Realm r = Realms.get(l).at(v.blockPosition());
        if (r == null || r.dark) {
            return false;
        }
        java.util.Set<Long> had = ROUNDED.computeIfAbsent(v.getUUID(), k -> new java.util.HashSet<>());
        if (had.size() > 200) {
            had.clear();
        }
        if (!had.add(ore.asLong())) {
            return false;
        }
        for (Lot lot : r.lots) {
            Plan q = lot.done && lot.plan.equals("mine") ? Plan.of(l, r, "mine") : null;
            if (q == null || !Rampart.fits(q, lot)) {
                continue;
            }
            Head h = head(lot, q);
            BlockPos b = h.top.relative(h.in, DEEP).below(DEEP);
            if (v.blockPosition().distSqr(b) > 24 * 24) {
                continue;
            }
            BlockPos from = null, wall = null;
            double least = Double.MAX_VALUE;
            for (int s = 1 - 4 - GALLERY; s < 4 + GALLERY; s++) {
                if (Math.abs(s) <= 4) {
                    continue;                                               // (the chamber itself: posts, furnaces, chests)
                }
                for (int side : new int[] {-1, 1}) {
                    BlockPos in = at(b, h, 3, s, 1), w = at(b, h, 3 + side, s, 1);
                    int beyond = (ore.getX() - in.getX()) * h.in.getStepX() * side + (ore.getZ() - in.getZ()) * h.in.getStepZ() * side;
                    double d = w.distSqr(ore);
                    if (beyond < 1 || d >= least || !l.getBlockState(in).getCollisionShape(l, in).isEmpty()) {
                        continue;
                    }
                    least = d;
                    from = in;
                    wall = w;
                }
            }
            if (from != null && least < 16 * 16) {
                ROUND.put(v.getUUID(), new Round(ore.asLong(), from, wall, l.getGameTime() + 500));
                return true;
            }
        }
        return false;
    }

    /** Every other second: whoever is on his way round; there he opens the wall and has his ore before him. */
    private static void rounds(ServerLevel l, Realm r, List<Villager> people) {
        long now = l.getGameTime();
        for (Villager v : people) {
            Round o = ROUND.get(v.getUUID());
            if (o == null) {
                continue;
            }
            net.minecraft.nbt.CompoundTag d = VillagerIndustry.data(v);
            if (now > o.until || !l.isDay() || !v.isAlive()) {
                ROUND.remove(v.getUUID());
                continue;
            }
            if (v.blockPosition().distSqr(o.from) <= 2) {
                for (int y = 1; y >= 0; y--) {
                    drift(l, o.wall.above(y));
                }
                d.putLong("Target", o.ore);
                d.putLong("NextWork", now + 5);
                ROUND.remove(v.getUUID());
                continue;
            }
            d.putLong("NextWork", now + 60);
            v.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.WALK_TARGET, new net.minecraft.world.entity.ai.memory.WalkTarget(o.from, .8F, 0));
            if (v.getNavigation().isDone()) {
                v.getNavigation().moveTo(o.from.getX() + .5, o.from.getY(), o.from.getZ() + .5, .8);
            }
        }
    }

    /** (r114, seen: "掘削できない障害物" half the day) Water or lava beside what he is to dig stops him for good: under the ground of his own town he stops it up with stone first, as any miner does. */
    static void plug(ServerLevel l, BlockPos p) {
        Realm r = Realms.get(l).at(p);
        if (r == null || r.dark || p.getY() > r.center.getY() - 8) {
            return;
        }
        BlockState stone = (p.getY() < 4 ? Blocks.COBBLED_DEEPSLATE : Blocks.COBBLESTONE).defaultBlockState();
        for (Direction d : Direction.values()) {
            BlockPos q = p.relative(d);
            BlockState s = l.getBlockState(q);
            if (s.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock || !s.getFluidState().isEmpty() && s.getCollisionShape(l, q).isEmpty()) {
                l.setBlock(q, stone, 2);
            }
        }
        BlockState at = l.getBlockState(p);
        if (at.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock) {
            l.setBlock(p, stone, 2);
        }
    }

    /**
     * (r114, the miners' check: five ores in two days one time, twelve the next; the ore lay behind the wall of his own gallery, and he gave it up) The walls to either hand of the chamber and the galleries he may open, two high, as a
     * drift is begun; their floors, their ends at the stair, the timber and what stands there he leaves. True if it is open now.
     */
    static boolean drift(ServerLevel l, BlockPos p) {
        Realm r = Realms.get(l).at(p);
        if (r == null || r.dark || p.getY() > r.center.getY() - 8) {
            return false;
        }
        for (Lot lot : r.lots) {
            Plan q = lot.done && lot.plan.equals("mine") ? Plan.of(l, r, "mine") : null;
            if (q == null || !Rampart.fits(q, lot)) {
                continue;
            }
            Head h = head(lot, q);
            BlockPos b = h.top.relative(h.in, DEEP).below(DEEP);
            int f = (p.getX() - b.getX()) * h.in.getStepX() + (p.getZ() - b.getZ()) * h.in.getStepZ(), y = p.getY() - b.getY();
            int s = Math.abs((p.getX() - b.getX()) * h.side.getStepX() + (p.getZ() - b.getZ()) * h.side.getStepZ());
            boolean under = y == 0 && (f == 2 || f == 4) && s > 4 && s < 4 + GALLERY;               // (the foot of the wall: from there a drift goes down)
            boolean wall = s == 4 && f >= 1 && f <= 5 || (f == 2 || f == 4) && s > 4 && s < 4 + GALLERY || f == 3 && s == 4 + GALLERY;
            BlockState at = l.getBlockState(p);
            if (!under && (y < 1 || y > 2 || !wall) || at.isAir() || at.is(net.minecraft.tags.BlockTags.LOGS) || l.getBlockEntity(p) != null || at.getDestroySpeed(l, p) < 0 || VillagerIndustry.ore(at)) {
                continue;
            }
            plug(l, p);
            BlockPos over = p.above();
            if (l.getBlockState(over).getBlock() instanceof FallingBlock) {
                l.setBlock(over, Blocks.COBBLESTONE.defaultBlockState(), 2);
            }
            return l.destroyBlock(p, false);
        }
        return false;
    }

    /** (r114, the miners' check: six ores in two days) His own mind knows but the one nearest ore; was that given up, he found none at all for five minutes. The next nearest that he has not given up. */
    static BlockPos other(ServerLevel l, Villager v) {
        BlockPos at = v.blockPosition(), best = null;
        double least = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-12, -7, -12), at.offset(12, 6, 12))) {
            double d = p.distSqr(at);
            if (d < least && VillagerIndustry.ore(l.getBlockState(p)) && !left(l, v, p) && jp.oror.reborn.village.BuildingGuard.minerMay(l, p)) {
                least = d;
                best = p.immutable();
            }
        }
        return best;
    }

    static boolean left(ServerLevel l, Villager v, BlockPos ore) {
        java.util.Map<Long, Long> m = REFUSED.get(v.getUUID());
        Long till = m == null ? null : m.get(ore.asLong());
        if (till == null) {
            return false;
        }
        if (l.getGameTime() > till) {
            m.remove(ore.asLong());
            return false;
        }
        return true;
    }

    /** (they waited for fuel all day) The town's charcoal for its two furnaces, out of its store of wood. */
    static void fuel(ServerLevel l, Realm r) {
        for (BlockPos f : furnaces(l, r)) {
            if (l.isLoaded(f) && l.getBlockEntity(f) instanceof FurnaceBlockEntity o && o.getItem(1).isEmpty() && r.store > 60) {
                o.setItem(1, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.CHARCOAL, 8));
                o.setChanged();
                r.store -= 8;
            }
        }
    }

    /** Two of its people work there: first who mines already (up on the grass), then who has no trade, then who has learnt least of his. One in five at most. */
    static int staff(ServerLevel l, Realm r, List<Villager> people) {
        int n = 0;
        for (BlockPos f : furnaces(l, r)) {
            if (!l.isLoaded(f) || !(l.getBlockEntity(f) instanceof FurnaceBlockEntity)) {
                continue;
            }
            boolean held = false;
            Villager best = null;
            int least = Integer.MAX_VALUE, miners = 0, grown = 0;
            for (Villager v : people) {
                if (!v.isAlive() || v.isBaby()) {
                    continue;
                }
                grown++;
                boolean miner = VillagerIndustry.miner(v);
                miners += miner ? 1 : 0;
                BlockPos s = miner ? VillagerIndustry.station(v) : null;
                if (f.equals(s)) {
                    bed(l, r, v);
                    held = true;
                    break;
                }
                VillagerProfession of = v.getVillagerData().getProfession();
                int worth = miner ? s != null && furnaces(l, r).contains(s) ? 9999 : -1 : of == VillagerProfession.NONE ? 0 : of == VillagerProfession.NITWIT || of == VillagerProfession.FARMER ? 9999 : 10 + v.getVillagerXp();
                if (worth < least && worth < 60) {
                    least = worth;
                    best = v;
                }
            }
            if (!held && best != null && (least < 0 || miners < Math.max(1, grown / 5)) && VillagerIndustry.hire(best, f, null)) {
                n++;
                bed(l, r, best);
                if (best.getVillagerXp() < 1) {
                    best.setVillagerXp(1);                              // (one with no work block of the common kind and nothing learnt forgets his trade the same minute)
                }
                Realms.LOG.info("REALM-MINER {\"at\":\"{}\",\"was\":{}}", f.toShortString(), least);
            }
        }
        return n;
    }

    /** Whether a miner may not dig there: a building of the place, and four blocks under it. */
    static boolean built(ServerLevel l, BlockPos p) {
        Realm r = Realms.get(l).at(p);
        if (r == null) {
            return false;
        }
        for (Lot o : r.lots) {
            if (!o.bare() && p.getY() >= o.y - 4 && p.getX() >= o.x - 1 && p.getX() <= o.x + o.w && p.getZ() >= o.z - 1 && p.getZ() <= o.z + o.d) {
                return true;
            }
        }
        return false;
    }

    static List<Villager> people(ServerLevel l, Realm r) {
        return l.getEntitiesOfClass(Villager.class, r.land(24, 60), Villager::isAlive);
    }
}
