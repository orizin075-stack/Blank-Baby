package jp.oror.reborn.ci;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.VillageLedger;
import jp.oror.reborn.village.BuildingGuard;
import jp.oror.reborn.village.HutKeeper;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r84) /oror huts test: the villagers' houses on a cleared field of a village made for the test. A house left half
 * built for a day is taken down (only its builders' blocks: a plank a player set in its wall stays), a finished one left
 * as long stays, one worked on now stays; a house from an older world is found from the village's records; no house
 * is begun on a road's gravel. Logged as HUTS-RESULT.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class HutTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Village");
    public static volatile boolean resultLogged;

    private HutTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("huts").then(Commands.literal("test")
            .requires(s -> s.hasPermission(2)).executes(c -> test(c.getSource())))));
    }

    private static void set(ServerLevel lv, BlockPos p, BlockState st) {
        lv.setBlock(p, st, Block.UPDATE_CLIENTS);
    }

    /** A house's parts placed by its builders (in the village's records) up to `parts` of the plan's order. */
    private static void house(ServerLevel lv, VillageLedger.Village v, BlockPos at, int parts) {
        int n = 0;
        for (int[] p : planOf()) {
            if (n++ >= parts) {
                break;
            }
            BlockPos q = at.offset(p[0], p[1], p[2]);
            BlockState st = switch (p[3]) {
                case 'F' -> Blocks.COBBLESTONE.defaultBlockState();
                case 'W', 'R' -> Blocks.OAK_PLANKS.defaultBlockState();
                case 'T' -> Blocks.TORCH.defaultBlockState();
                default -> null;
            };
            if (st != null) {
                set(lv, q, st);
                v.communal.add(q.asLong());
            }
        }
    }

    private static int[][] planOf() {
        try {
            java.lang.reflect.Field f = HutKeeper.class.getDeclaredField("PLAN");
            f.setAccessible(true);
            return (int[][]) f.get(null);
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static int standing(ServerLevel lv, BlockPos at) {
        int n = 0;
        for (int[] p : planOf()) {
            if (!lv.getBlockState(at.offset(p[0], p[1], p[2])).canBeReplaced() && p[1] >= 0) {
                n++;
            }
        }
        return n;
    }

    private static int test(CommandSourceStack src) {
        ServerLevel lv = src.getServer().overworld();
        BlockPos c = new BlockPos(7000, 0, 7000);
        for (int cx = -3; cx <= 3; cx++) {
            for (int cz = -3; cz <= 3; cz++) {
                lv.getChunk((c.getX() >> 4) + cx, (c.getZ() >> 4) + cz);
            }
        }
        int y = lv.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ());
        c = c.atY(y);
        // a flat field: grass at y - 1, air above
        for (int x = -30; x <= 30; x++) {
            for (int z = -30; z <= 30; z++) {
                set(lv, c.offset(x, -2, z), Blocks.DIRT.defaultBlockState());
                set(lv, c.offset(x, -1, z), Blocks.GRASS_BLOCK.defaultBlockState());
                for (int h = 0; h < 12; h++) {
                    set(lv, c.offset(x, h, z), Blocks.AIR.defaultBlockState());
                }
            }
        }
        VillageLedger ledger = VillageLedger.get(lv);
        boolean fresh = ledger.nearest(c) == null;
        VillageLedger.Village v = ledger.register(c);
        long now = lv.getGameTime();
        var houses = HutKeeper.houses(lv);
        BlockPos left = c.offset(8, 0, 0), done = c.offset(-14, 0, 0), busy = c.offset(0, 0, 8), old = c.offset(0, 0, -14);
        int all = planOf().length;
        house(lv, v, left, 45);
        BlockPos players = left.offset(4, 2, 4);
        set(lv, players, Blocks.OAK_PLANKS.defaultBlockState());
        house(lv, v, done, all);
        house(lv, v, busy, 45);
        house(lv, v, old, 50);
        int leftBefore = standing(lv, left), doneBefore = standing(lv, done), busyBefore = standing(lv, busy), oldBefore = standing(lv, old);
        houses.put(left.asLong(), now - 24001L);
        houses.put(done.asLong(), now - 24001L);
        houses.put(busy.asLong(), now);
        houses.remove(old.asLong());
        // the older world's house: found from the records, then left five minutes
        int seededBefore = HutKeeper.seeded;
        try {
            java.lang.reflect.Method seed = HutKeeper.class.getDeclaredMethod("seed", ServerLevel.class,
                Class.forName("jp.oror.reborn.village.HutKeeper$Data"), long.class);
            java.lang.reflect.Method data = HutKeeper.class.getDeclaredMethod("data", ServerLevel.class);
            seed.setAccessible(true);
            data.setAccessible(true);
            seed.invoke(null, lv, data.invoke(null, lv), now);
        } catch (ReflectiveOperationException ex) {
            LOG.warn("HUTS seed call failed", ex);
        }
        boolean oldFound = houses.containsKey(old.asLong());
        HutKeeper.sweep(lv, now);
        int leftAfter = standing(lv, left), doneAfter = standing(lv, done), busyAfter = standing(lv, busy);
        boolean playersStays = lv.getBlockState(players).is(Blocks.OAK_PLANKS);
        boolean floorGround = lv.getBlockState(left.offset(2, -1, 2)).is(Blocks.DIRT);
        HutKeeper.sweep(lv, now + 6001L);
        int oldAfter = standing(lv, old), doneLater = standing(lv, done);
        // a plot on a road's gravel
        BlockPos road = c.offset(16, 0, 16);
        for (int x = -1; x <= 5; x++) {
            set(lv, road.offset(x, -1, 2), Blocks.GRAVEL.defaultBlockState());
        }
        boolean onRoad = BuildingGuard.hutMay(lv, road);
        boolean clear = BuildingGuard.hutMay(lv, c.offset(-16, 0, 16));
        boolean pass = leftAfter == 1 && playersStays && floorGround && doneAfter == doneBefore && doneLater == doneBefore && busyAfter == busyBefore
            && oldFound && oldAfter == 0 && !onRoad && HutKeeper.seeded - seededBefore >= 1 && !houses.containsKey(left.asLong()) && !houses.containsKey(done.asLong())
            && houses.containsKey(busy.asLong());
        List<String> why = new ArrayList<>();
        if (!clear) {
            why.add("clearPlotRefused");
        }
        LOG.info("HUTS-RESULT {\"left\":[{},{}],\"playersPlank\":{},\"floorGround\":{},\"done\":[{},{},{}],\"busy\":[{},{}],\"old\":[{},{},{}],"
            + "\"seeded\":{},\"roadRefused\":{},\"clearPlot\":{},\"dismantled\":{},\"blocks\":{},\"note\":\"{}\",\"pass\":{}}",
            leftBefore, leftAfter, playersStays, floorGround, doneBefore, doneAfter, doneLater, busyBefore, busyAfter, oldBefore, oldFound, oldAfter,
            HutKeeper.seeded - seededBefore, !onRoad, clear, HutKeeper.dismantled, HutKeeper.blocksTaken, String.join(",", why), pass);
        houses.remove(busy.asLong());
        houses.remove(old.asLong());
        if (fresh) {
            ledger.villages.remove(v.id);
        }
        ledger.setDirty();
        resultLogged = true;
        return 1;
    }
}
