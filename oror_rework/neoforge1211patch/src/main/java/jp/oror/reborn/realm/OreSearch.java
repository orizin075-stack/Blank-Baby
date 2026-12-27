package jp.oror.reborn.realm;

import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.MobLevels;
import jp.oror.reborn.RebornConfig;
import jp.oror.reborn.VillagerIndustry;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.npc.Villager;

/**
 * (r116; seen for a long time: now and then a miner stood "looking for a vein" till the check's time was over, the ore under his feet) He looks at sixty-four places at a time. They were gone through layer by layer from
 * above, each from end to end, and the higher his level the wider the layers: a master with an ore five blocks below him came to it only after several hundred looks. Now the nearest places come first, whatever his level.
 */
public final class OreSearch {
    private static final Map<Integer, int[]> ORDER = new HashMap<>();
    private static final int AT_ONCE = 64;
    /** For the small tests, that lie side by side: no farther than their own ground (the miner of one went off to dig the next one's ore, and his furnace waited). 0: as far as he may. */
    public static volatile int within;

    private OreSearch() {
    }

    /** Every place of his range, the nearest to his furnace first; each packed as x, y, z from it, 128 added. */
    private static int[] order(int r, int deep) {
        return ORDER.computeIfAbsent(r << 8 | deep, k -> {
            Integer[] all = new Integer[(2 * r + 1) * (2 * r + 1) * deep];
            int n = 0;
            for (int y = 2; y > 2 - deep; y--) {
                for (int z = -r; z <= r; z++) {
                    for (int x = -r; x <= r; x++) {
                        all[n++] = x + 128 << 16 | y + 128 << 8 | z + 128;
                    }
                }
            }
            Arrays.sort(all, Comparator.comparingInt(OreSearch::far));
            return Arrays.stream(all).mapToInt(Integer::intValue).toArray();
        });
    }

    private static int far(int p) {
        int x = (p >> 16) - 128, y = (p >> 8 & 255) - 128, z = (p & 255) - 128;
        return x * x + y * y + z * z;
    }

    /** What VillagerIndustry.scan does, in that order: the ore nearest to him of the next sixty-four places, null if there is none among them. */
    public static BlockPos next(Villager v, ServerLevel l) {
        CompoundTag d = VillagerIndustry.data(v);
        BlockPos home = VillagerIndustry.station(v), best = null;
        if (home == null) {
            return null;
        }
        int[] order = order(Math.min(RebornConfig.MINER_RANGE.get(), 6 + MobLevels.level(v) * 2), RebornConfig.MINER_DEPTH.get() + 3);
        int at = Math.floorMod(d.getInt("Scan"), order.length);
        double least = Double.MAX_VALUE;
        boolean passed = false;
        for (int i = 0; i < AT_ONCE; i++) {
            int p = order[(at + i) % order.length];
            if (within > 0 && (Math.abs((p >> 16) - 128) > within || Math.abs((p & 255) - 128) > within)) {
                continue;
            }
            BlockPos q = home.offset((p >> 16) - 128, (p >> 8 & 255) - 128, (p & 255) - 128);
            if (q.getY() < l.getMinBuildHeight() || !l.hasChunkAt(q) || !l.getWorldBorder().isWithinBounds(q) || !VillagerIndustry.ore(l.getBlockState(q))) {
                continue;
            }
            if (Realms.left(l, v, q)) {                                 // (he has tried it, and leaves it for a while)
                passed = true;
                continue;
            }
            double far = q.distSqr(v.blockPosition());
            if (far < least) {
                best = q;
                least = far;
            }
        }
        // (where there was one there may be another: the rest of a vein is next to it, and was come to again only after the whole round)
        d.putInt("Scan", best != null ? at : (at + AT_ONCE) % order.length);
        d.putInt("Scanned", Math.min(2147483583, d.getInt("Scanned")) + AT_ONCE);
        return best == null && passed ? Realms.other(l, v) : best;
    }
}
