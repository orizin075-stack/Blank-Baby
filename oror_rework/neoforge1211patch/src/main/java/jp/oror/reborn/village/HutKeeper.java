package jp.oror.reborn.village;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.VillageLedger;
import jp.oror.reborn.VillagerLife;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.Container;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r84, the user: "旧建物の残骸が道にある", "建物の作りが変") The 5 x 5 houses the villagers build for their homeless
 * (VillagerLife.build) were left as they stood when their builder stopped: a builder killed, gone on an expedition or
 * moved to another village, or a house given up (in the capital, since 053), left a cobblestone floor, a ring of plank
 * walls a block or two high, a door frame, for good, wherever the plot was. Nobody took a plot up again: the house
 * under way is the builder's own (its BuildOrigin), and a new builder starts a house of its own elsewhere.
 * <p>
 * Each house under way is kept with the last time its builder worked on it. A house nobody has worked on for a day
 * (a night's sleep is half that) and that is not finished is taken down: only the blocks the builders placed (the
 * village's communal blocks, as VillagerLife records them) and only of the house's own materials where its plan has
 * them; its floor gives the ground back as dirt, a chest with anything in it stays. A finished house is let be. The
 * houses already standing unfinished in a world from before are found once from the village's records (the positions
 * its builders placed that fit the house's plan) and are given five minutes for a builder to come back to them.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class HutKeeper {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Village");
    /** The builder's house as VillagerLife.plan() lays it: x, y, z and the part's kind. */
    static final int[][] PLAN = plan();
    /** A day without work and the house is given up. */
    static final long ORPHANED = 24000L;
    /** Houses already left unfinished in an older world: five minutes for their builder. */
    static final long SEEDED_GRACE = 6000L;
    public static int dismantled, finished, blocksTaken, seeded, refused;

    private HutKeeper() {
    }

    private static int[][] plan() {
        List<int[]> out = new ArrayList<>();
        for (int x = 0; x < 5; x++) {
            for (int z = 0; z < 5; z++) {
                out.add(new int[]{x, -1, z, 'F'});
            }
        }
        for (int y = 0; y < 3; y++) {
            for (int x = 0; x < 5; x++) {
                for (int z = 0; z < 5; z++) {
                    if ((x == 0 || x == 4 || z == 0 || z == 4) && (x != 2 || z != 0 || y >= 2)) {
                        out.add(new int[]{x, y, z, 'W'});
                    }
                }
            }
        }
        for (int x = 0; x < 5; x++) {
            for (int z = 0; z < 5; z++) {
                out.add(new int[]{x, 3, z, 'R'});
            }
        }
        out.add(new int[]{1, 0, 2, 'C'});
        out.add(new int[]{2, 0, 0, 'D'});
        out.add(new int[]{2, 1, 0, 'D'});
        out.add(new int[]{3, 0, 2, 'B'});
        out.add(new int[]{3, 0, 3, 'B'});
        out.add(new int[]{1, 0, 3, 'T'});
        return out.toArray(new int[0][]);
    }

    // ------------------------------------------------------------------------------------------------------------ data

    static final class Data extends SavedData {
        static final Factory<Data> FACTORY = new Factory<>(Data::new, Data::load, null);
        /** A house's corner (its floor level) and the last tick its builder worked on it. */
        final Map<Long, Long> work = new HashMap<>();
        boolean seeded;

        static Data load(CompoundTag tag, HolderLookup.Provider registries) {
            Data d = new Data();
            d.seeded = tag.getBoolean("Seeded");
            for (Tag t : tag.getList("Houses", Tag.TAG_COMPOUND)) {
                CompoundTag c = (CompoundTag) t;
                d.work.put(c.getLong("At"), c.getLong("Worked"));
            }
            return d;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            tag.putBoolean("Seeded", seeded);
            ListTag list = new ListTag();
            work.forEach((at, worked) -> {
                CompoundTag c = new CompoundTag();
                c.putLong("At", at);
                c.putLong("Worked", worked);
                list.add(c);
            });
            tag.put("Houses", list);
            return tag;
        }
    }

    static Data data(ServerLevel sl) {
        return sl.getServer().overworld().getDataStorage().computeIfAbsent(Data.FACTORY, "oror_village_houses");
    }

    // ------------------------------------------------------------------------------------------------------------ hooks

    /** After a builder's step (VillagerBuildMixin): the house it is on was worked on now. */
    public static void worked(ServerLevel sl, Villager v) {
        CompoundTag life = VillagerLife.data(v);
        if (life.contains("BuildOrigin") && sl == sl.getServer().overworld()) {
            Data d = data(sl);
            Long before = d.work.put(life.getLong("BuildOrigin"), sl.getGameTime());
            if (before == null || sl.getGameTime() - before > 200) {
                d.setDirty();
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel sl = e.getServer().overworld();
        long now = sl.getGameTime();
        if (now % 200 != 37) {
            return;
        }
        sweep(sl, now);
    }

    /** Every house under way: one left a day is taken down if it is not finished. */
    public static void sweep(ServerLevel sl, long now) {
        Data d = data(sl);
        if (!d.seeded) {
            seed(sl, d, now);
        }
        for (Iterator<Map.Entry<Long, Long>> it = d.work.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<Long, Long> en = it.next();
            if (now - en.getValue() < ORPHANED) {
                continue;
            }
            BlockPos at = BlockPos.of(en.getKey());
            if (!sl.isLoaded(at) || !sl.isLoaded(at.offset(4, 0, 4))) {
                continue;
            }
            it.remove();
            d.setDirty();
            if (done(sl, at)) {
                finished++;
                continue;
            }
            int taken = dismantle(sl, at);
            if (taken > 0) {
                dismantled++;
                blocksTaken += taken;
                LOG.info("VILLAGE-HOUSE-TAKEN-DOWN {\"at\":\"{}\",\"blocks\":{},\"idle\":{}}", at.toShortString(), taken, now - en.getValue());
            }
        }
    }

    /** The house's walls, floor and roof stand (a few gaps a player made aside). */
    static boolean done(ServerLevel sl, BlockPos at) {
        int parts = 0, standing = 0;
        for (int[] p : PLAN) {
            if (p[3] == 'F' || p[3] == 'W' || p[3] == 'R') {
                parts++;
                if (!sl.getBlockState(at.offset(p[0], p[1], p[2])).canBeReplaced()) {
                    standing++;
                }
            }
        }
        return standing * 100 >= parts * 95;
    }

    private static boolean material(BlockState st, int kind) {
        return switch (kind) {
            case 'F' -> st.is(Blocks.COBBLESTONE) || st.is(BlockTags.PLANKS);
            case 'W', 'R' -> st.is(BlockTags.PLANKS);
            case 'C' -> st.is(Blocks.CHEST);
            case 'D' -> st.is(BlockTags.WOODEN_DOORS);
            case 'B' -> st.is(BlockTags.BEDS);
            case 'T' -> st.is(Blocks.TORCH) || st.is(Blocks.WALL_TORCH);
            default -> false;
        };
    }

    /** The builders' blocks of an unfinished house taken away; the count. */
    static int dismantle(ServerLevel sl, BlockPos at) {
        VillageLedger ledger = VillageLedger.get(sl);
        VillageLedger.Village village = ledger.nearest(at);
        if (village == null) {
            return 0;
        }
        int taken = 0;
        // the roof and the walls first, the floor last: nothing is left hanging on another's removal
        for (int i = PLAN.length - 1; i >= 0; i--) {
            int[] p = PLAN[i];
            BlockPos q = at.offset(p[0], p[1], p[2]);
            long key = q.asLong();
            BlockState st = sl.getBlockState(q);
            if (!village.communal.contains(key) || !material(st, p[3])) {
                continue;
            }
            if (p[3] == 'C' && sl.getBlockEntity(q) instanceof Container c && !c.isEmpty()) {
                continue;
            }
            BlockState put = p[3] == 'F' && !sl.getBlockState(q.below()).canBeReplaced() ? Blocks.DIRT.defaultBlockState() : Blocks.AIR.defaultBlockState();
            if (p[3] == 'C') {
                sl.removeBlockEntity(q);
            }
            sl.setBlock(q, put, Block.UPDATE_ALL);
            village.communal.remove(key);
            village.property.remove(key);
            taken++;
        }
        if (taken > 0) {
            ledger.setDirty();
        }
        // a builder still holding the plot (far off for a day) begins anew rather than going on from where it was
        for (Villager b : sl.getEntitiesOfClass(Villager.class, new net.minecraft.world.phys.AABB(at).inflate(96))) {
            CompoundTag life = VillagerLife.data(b);
            if (life.getLong("BuildOrigin") == at.asLong() && life.contains("BuildOrigin")) {
                life.remove("BuildOrigin");
                life.remove("BuildStep");
            }
        }
        return taken;
    }

    /**
     * The houses already standing in a world from before: from each village's record of the blocks its builders placed,
     * the corners whose plan those blocks fit (at least twelve of its parts), each kept to be looked at when it loads.
     */
    static void seed(ServerLevel sl, Data d, long now) {
        d.seeded = true;
        d.setDirty();
        for (VillageLedger.Village v : VillageLedger.get(sl).villages.values()) {
            Map<Long, Integer> votes = new HashMap<>();
            for (long key : v.communal) {
                BlockPos p = BlockPos.of(key);
                for (int[] part : PLAN) {
                    votes.merge(p.offset(-part[0], -part[1], -part[2]).asLong(), 1, Integer::sum);
                }
            }
            List<Map.Entry<Long, Integer>> best = new ArrayList<>(votes.entrySet());
            // a corner whose floor would lie on another house's walls (its roof read as a floor) is no house
            best.removeIf(en -> en.getValue() < 12 || stacked(v, BlockPos.of(en.getKey())));
            best.sort((a, b) -> b.getValue() - a.getValue());
            List<BlockPos> taken = new ArrayList<>();
            for (Map.Entry<Long, Integer> en : best) {
                BlockPos at = BlockPos.of(en.getKey());
                boolean near = false;
                for (BlockPos o : taken) {
                    near |= Math.abs(o.getX() - at.getX()) < 5 && Math.abs(o.getZ() - at.getZ()) < 5 && Math.abs(o.getY() - at.getY()) < 6;
                }
                if (near) {
                    continue;
                }
                taken.add(at);
                d.work.putIfAbsent(en.getKey(), now - ORPHANED + SEEDED_GRACE);
                seeded++;
            }
        }
        LOG.info("VILLAGE-HOUSES-SEEDED {\"houses\":{}}", seeded);
    }

    /** The floor this corner would have stands over the builders' blocks (another house's walls under its roof). */
    private static boolean stacked(VillageLedger.Village v, BlockPos at) {
        int under = 0;
        for (int[] part : PLAN) {
            if (part[3] == 'F' && v.communal.contains(at.offset(part[0], -2, part[2]).asLong())) {
                under++;
            }
        }
        return under >= 6;
    }

    /** For the checks. */
    public static Map<Long, Long> houses(ServerLevel sl) {
        return data(sl).work;
    }
}
