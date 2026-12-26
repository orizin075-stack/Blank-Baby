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
 * door. At night, whoever has a bed in a house and cannot come to it from where he is goes to the door of that house first; and who after a minute still has not found in is let in.
 */
final class Homeward {
    /** Since when he has sought. */
    private static final Map<UUID, Long> SEEK = new HashMap<>();

    private Homeward() {
    }

    /** Every five seconds of the night. */
    static void tick(ServerLevel l, Realm r, long now) {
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
            if (bed == null || !l.isLoaded(bed) || !(l.getBlockState(bed).getBlock() instanceof BedBlock) || l.getBlockState(bed).getValue(BedBlock.OCCUPIED) || bed.distSqr(v.blockPosition()) > 64 * 64) {
                continue;
            }
            Path way = v.getNavigation().createPath(bed, 1);
            if (way != null && way.canReach()) {
                SEEK.remove(v.getUUID());
                continue;
            }
            long since = SEEK.computeIfAbsent(v.getUUID(), k -> now);
            BlockPos in = within(l, r, bed);
            if (now - since > 1200) {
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
                v.getBrain().eraseMemory(MemoryModuleType.CANT_REACH_WALK_TARGET_SINCE);
                v.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(in, .6F, 1));
            }
        }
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
                if (l.getBlockState(q).getCollisionShape(l, q).isEmpty() && l.getBlockState(q.above()).getCollisionShape(l, q.above()).isEmpty() && l.getBlockState(q.below()).isFaceSturdy(l, q.below(), Direction.UP)) {
                    return q;
                }
            }
        }
        return null;
    }
}
