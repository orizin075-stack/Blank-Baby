package jp.oror.reborn.realm;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.GlobalPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.pathfinder.Path;

/**
 * (r114, in the tests: "they do not sleep") He stood all night on the grass behind his house, the bed a wall's breadth from him: the way a villager looks for ends at the place nearest his bed, and that is without, not round by the
 * door. At night, whoever has a bed in a house and cannot come to it from where he is goes to the door of that house first; and who after half a minute still has not found in is let in (after a whole minute the game itself takes his
 * bed from him). Who has lost his bed so, or never had one, gets one that is free. And whoever, by day or by night, stands on a roof or on a cupboard and finds no way down, is helped down to the door.
 */
final class Homeward {
    /** Since when he has sought. */
    private static final Map<UUID, Long> SEEK = new HashMap<>();
    /** Where each stood when he was last looked at, and since when. */
    private static final Map<UUID, long[]> STOOD = new HashMap<>();

    private Homeward() {
    }

    /** Every five seconds. */
    static void tick(ServerLevel l, Realm r, long now) {
        for (Villager v : Mine.people(l, r)) {
            if (!v.isAlive() || v.isSleeping() || v.isPassenger() || v.isTrading() || !stranded(l, r, v, now)) {
                continue;
            }
            STOOD.remove(v.getUUID());
        }
        if (l.isDay()) {
            SEEK.clear();
            return;
        }
        for (Villager v : Mine.people(l, r)) {
            if (v.isSleeping() || !v.isAlive() || v.isPassenger() || v.getTarget() != null || v.hurtTime > 0) {
                SEEK.remove(v.getUUID());
                continue;
            }
            BlockPos bed = v.getBrain().getMemory(MemoryModuleType.HOME).filter(g -> g.dimension() == l.dimension()).map(GlobalPos::pos).orElse(null);
            if (bed == null) {
                long since = SEEK.computeIfAbsent(v.getUUID(), k -> now);
                if (now - since > 400) {
                    SEEK.remove(v.getUUID());
                    free(l, v);
                }
                continue;
            }
            if (!l.isLoaded(bed) || !(l.getBlockState(bed).getBlock() instanceof BedBlock) || l.getBlockState(bed).getValue(BedBlock.OCCUPIED) || bed.distSqr(v.blockPosition()) > 64 * 64) {
                continue;
            }
            Path way = v.getNavigation().createPath(bed, 1);
            if (way != null && way.canReach()) {
                SEEK.remove(v.getUUID());
                continue;
            }
            long since = SEEK.computeIfAbsent(v.getUUID(), k -> now);
            BlockPos in = within(l, r, bed);
            v.getBrain().eraseMemory(MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
            if (now - since > 500) {
                BlockPos by = beside(l, bed);
                if (by != null && bed.distSqr(v.blockPosition()) < 24 * 24) {
                    v.teleportTo(by.getX() + .5, by.getY(), by.getZ() + .5);
                    v.getNavigation().stop();
                    SEEK.remove(v.getUUID());
                    Realms.LOG.info("HOMEWARD-IN {\"at\":\"{}\",\"bed\":\"{}\"}", by.toShortString(), bed.toShortString());
                }
                continue;
            }
            if (in != null && in.distSqr(v.blockPosition()) > 6) {
                v.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(in, .6F, 1));
            }
        }
    }

    /** A bed near him that is nobody's. */
    private static void free(ServerLevel l, Villager v) {
        var poi = l.getPoiManager();
        BlockPos near = poi.findClosest(t -> t.is(net.minecraft.world.entity.ai.village.poi.PoiTypes.HOME), v.blockPosition(), 48, net.minecraft.world.entity.ai.village.poi.PoiManager.Occupancy.HAS_SPACE).orElse(null);
        if (near != null) {
            poi.take(t -> t.is(net.minecraft.world.entity.ai.village.poi.PoiTypes.HOME), (t, p) -> p.equals(near), near, 1).ifPresent(p -> v.getBrain().setMemory(MemoryModuleType.HOME, GlobalPos.of(l.dimension(), p)));
        }
    }

    /**
     * (r114, the miners' check: he stood on the eaves behind his bedroom, the house being built into a slope, all night and all the next day, "going back to work"; two others stood on a bookcase) Who has not moved for forty seconds on
     * a building's plot and from there cannot come to its door: he is set down within it. True if it was so.
     */
    private static boolean stranded(ServerLevel l, Realm r, Villager v, long now) {
        BlockPos at = v.blockPosition();
        long[] o = STOOD.get(v.getUUID());
        if (o == null || BlockPos.of(o[0]).distSqr(at) > 2) {
            if (STOOD.size() > 400) {
                STOOD.clear();
            }
            STOOD.put(v.getUUID(), new long[] {at.asLong(), now});
            return false;
        }
        if (now - o[1] < 800 || !v.getBrain().hasMemoryValue(MemoryModuleType.WALK_TARGET) && l.isDay()) {
            return false;
        }
        o[1] = now;                                                         // (looked at once in forty seconds, not oftener)
        BlockPos in = within(l, r, at);
        if (in == null || in.distSqr(at) < 9 || at.getY() < in.getY() - 4) {        // (below: the mine, a cellar; Mine.mind looks after those)
            return false;
        }
        // (a table may stand on that very place: near it is there; and who can get out before the house is not stranded either)
        for (BlockPos q : new BlockPos[] {in, front(l, r, at)}) {
            Path way = q == null ? null : v.getNavigation().createPath(q, 2);
            if (way != null && (way.canReach() || way.getEndNode() != null && way.getEndNode().asBlockPos().distManhattan(q) <= 3)) {
                return false;
            }
        }
        BlockPos to = clear(l, in) ? in : null;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            to = to == null && clear(l, in.relative(d)) ? in.relative(d) : to;
        }
        if (to == null) {
            return false;
        }
        v.teleportTo(to.getX() + .5, to.getY(), to.getZ() + .5);
        v.getNavigation().stop();
        v.getBrain().eraseMemory(MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
        Realms.LOG.info("HOMEWARD-DOWN {\"from\":\"{}\",\"to\":\"{}\"}", at.toShortString(), to.toShortString());
        return true;
    }

    /** Room for one to stand there; a carpet is no hindrance (with a mat before the bed there was no place beside it, and nobody was let in). */
    private static boolean clear(ServerLevel l, BlockPos q) {
        var foot = l.getBlockState(q).getCollisionShape(l, q);
        return (foot.isEmpty() || foot.max(Direction.Axis.Y) <= .2) && l.getBlockState(q.above()).getCollisionShape(l, q.above()).isEmpty() && l.getBlockState(q.below()).isFaceSturdy(l, q.below(), Direction.UP);
    }

    /** Two steps before the door of the house on whose plot that is. */
    private static BlockPos front(ServerLevel l, Realm r, BlockPos at) {
        for (Realm.Lot lot : r.lots) {
            if (lot.done && !Realm.Lot.bare(lot.plan) && at.getX() >= lot.x && at.getX() < lot.x + lot.w && at.getZ() >= lot.z && at.getZ() < lot.z + lot.d) {
                Plan p = Plan.of(l, r, Realms.planName(lot.plan));
                return p == null || !Rampart.fits(p, lot) ? null : Terrace.sill(lot, p).relative(Terrace.out(lot), 2).above();
            }
        }
        return null;
    }

    /** Three steps within the door of the house that bed is in. */
    private static BlockPos within(ServerLevel l, Realm r, BlockPos bed) {
        for (Realm.Lot lot : r.lots) {
            if (!lot.done || Realm.Lot.bare(lot.plan) || bed.getX() < lot.x || bed.getX() >= lot.x + lot.w || bed.getZ() < lot.z || bed.getZ() >= lot.z + lot.d) {
                continue;
            }
            Plan p = Plan.of(l, r, Realms.planName(lot.plan));
            if (p == null || !Rampart.fits(p, lot)) {
                return null;
            }
            return Terrace.sill(lot, p).relative(Terrace.out(lot).getOpposite(), 3).above();
        }
        return null;
    }

    private static BlockPos beside(ServerLevel l, BlockPos bed) {
        BlockPos foot = bed.relative(BedBlock.getConnectedDirection(l.getBlockState(bed)));
        for (BlockPos b : new BlockPos[] {bed, foot}) {
            for (Direction d : Direction.Plane.HORIZONTAL) {
                BlockPos q = b.relative(d);
                if (clear(l, q)) {
                    return q;
                }
            }
        }
        for (Direction d : Direction.Plane.HORIZONTAL) {                    // (or at its corner: still near enough to lie down)
            BlockPos q = bed.relative(d).relative(d.getClockWise());
            if (clear(l, q)) {
                return q;
            }
        }
        return null;
    }
}
