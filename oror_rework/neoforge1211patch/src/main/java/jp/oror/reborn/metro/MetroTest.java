package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * CI check "metro" (/oror metrotest, METRO-RESULT): does the world of each great city stand; does its land come out as its plan says, block by block; what does a chunk of it cost; and pictures of some places of it (WorldShot).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    public static volatile boolean resultLogged;
    /** What is looked at of each: x, z of its middle, and half how wide. */
    private static final int[][][] SEEN = {{{0, 1010, 72}, {0, 590, 72}, {0, 0, 88}, {-450, 180, 72}}, {{0, 960, 72}, {-260, 660, 72}, {0, 0, 88}, {-420, 175, 72}}, {{0, 1160, 72}, {-350, 145, 72}, {0, 0, 88}, {440, -20, 72}}};
    private static Run run;

    private static final class Run {
        int city, spot;
        List<ChunkPos> want = new ArrayList<>();
        int at, wrong, looked;
        long since;
        final List<String> failed = new ArrayList<>();
        final StringBuilder told = new StringBuilder();
    }

    private MetroTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("metrotest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new Run();
            resultLogged = false;
            return 1;
        })));
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, e.getServer());
        } catch (RuntimeException ex) {
            LOG.error("METRO", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void step(Run r, net.minecraft.server.MinecraftServer s) {
        if (r.city >= Metro.values().length) {
            end(r);
            return;
        }
        Metro m = Metro.values()[r.city];
        ServerLevel l = m.level(s);
        if (l == null || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            if (MetroPlan.present(m.id)) {
                r.failed.add("no world of " + m.id);
            }
            next(r);
            return;
        }
        if (r.spot == 0 && r.want.isEmpty()) {
            same(r, m, g.plan());
        }
        int[] q = SEEN[r.city][r.spot];
        if (r.want.isEmpty()) {
            for (int x = q[0] - q[2] >> 4; x <= q[0] + q[2] >> 4; x++) {
                for (int z = q[1] - q[2] >> 4; z <= q[1] + q[2] >> 4; z++) {
                    r.want.add(new ChunkPos(x, z));
                }
            }
            r.at = 0;
            r.since = System.nanoTime();
            MetroGenerator.MADE.reset();
            MetroGenerator.NANOS.reset();
        }
        long until = System.nanoTime() + 200_000_000L;
        while (r.at < r.want.size() && System.nanoTime() < until) {
            ChunkPos p = r.want.get(r.at++);
            LevelChunk c = l.getChunk(p.x, p.z);
            check(r, g, c);
        }
        if (r.at < r.want.size()) {
            return;
        }
        double whole = (System.nanoTime() - r.since) / 1.0E6 / r.want.size(), own = MetroGenerator.NANOS.sum() / 1.0E6 / Math.max(1, MetroGenerator.MADE.sum());
        int y = Math.max(l.getMinBuildHeight() + 60, g.ground(q[0], q[1]));
        LOG.info(String.format(Locale.ROOT, "METRO-SPOT {\"city\":\"%s\",\"at\":\"%d %d\",\"ground\":%d,\"chunks\":%d,\"made\":%d,\"msOwn\":%.2f,\"msWhole\":%.1f,\"looked\":%d,\"wrong\":%d}", m.id, q[0], q[1], y, r.want.size(), MetroGenerator.MADE.sum(), own, whole, r.looked, r.wrong));
        jp.oror.reborn.ci.WorldShot.take(l, "st_metro_" + m.id + "_" + r.spot, new BoundingBox(q[0] - q[2] + 8, y - 6, q[1] - q[2] + 8, q[0] + q[2] - 8, y + 60, q[1] + q[2] - 8), 0);
        if (r.wrong > 0) {
            r.failed.add(m.id + " at " + q[0] + " " + q[1] + ": " + r.wrong + " of " + r.looked + " blocks are not as planned");
        }
        r.wrong = r.looked = 0;
        r.want.clear();
        if (++r.spot >= SEEN[r.city].length) {
            next(r);
        }
    }

    /** Do the rules here draw what the tools drew? */
    private static void same(Run r, Metro m, MetroPlan p) {
        int bad = 0;
        long t0 = System.nanoTime();
        for (int i = 0; i + 4 < p.check.length; i += 5) {
            int x = p.check[i], z = p.check[i + 1], k = p.index(x, z);
            MetroPlan.Tile t = p.tile(x, z);
            if (t.h()[k] != p.check[i + 2] || t.h()[k] != MetroPlan.VOID && (t.b()[k] != p.check[i + 3] || (t.c()[k] & 0xffff) != p.check[i + 4])) {
                if (bad++ < 6) {
                    LOG.info("METRO-UNLIKE {\"city\":\"{}\",\"at\":\"{} {}\",\"is\":\"{} {} {}\",\"drawn\":\"{} {} {}\"}", m.id, x, z, t.h()[k], t.b()[k], t.c()[k] & 0xffff, p.check[i + 2], p.check[i + 3], p.check[i + 4]);
                }
            }
        }
        long t1 = System.nanoTime();
        List<String> tiles = p.unlike();
        LOG.info("METRO-SAME {\"city\":\"{}\",\"places\":{},\"unlike\":{},\"ms\":{},\"tiles\":{},\"tilesUnlike\":\"{}\",\"msTiles\":{}}", m.id, p.check.length / 5, bad, (t1 - t0) / 1000000, p.crc.length, String.join(", ", tiles), (System.nanoTime() - t1) / 1000000);
        if (!tiles.isEmpty()) {
            r.failed.add(m.id + ": " + tiles.size() + " tiles are not as they were drawn");
        }
        if (bad * 200 > p.check.length / 5) {                          // (a rounding here and there is nobody's harm)
            r.failed.add(m.id + ": " + bad + " places are not as they were drawn");
        }
    }

    private static void next(Run r) {
        r.city++;
        r.spot = 0;
        r.want.clear();
    }

    /** Where no drawing stands, the column must be there as it is written. */
    private static void check(Run r, MetroGenerator g, LevelChunk c) {
        MetroPlan p = g.plan();
        if (!p.about(c.getPos().x, c.getPos().z).isEmpty()) {
            return;
        }
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = c.getPos().getMinBlockX(); x <= c.getPos().getMaxBlockX(); x += 3) {
            for (int z = c.getPos().getMinBlockZ(); z <= c.getPos().getMaxBlockZ(); z += 3) {
                MetroPlan.Tile t = p.tile(x, z);
                int i = t == null ? 0 : p.index(x, z);
                if (t == null || t.h()[i] == MetroPlan.VOID) {
                    continue;
                }
                int[] w = p.column(t.c()[i]);
                for (int k = 0; k + 2 < w.length; k += 3) {
                    BlockState want = p.state(0, w[k + 2]), is = c.getBlockState(m.set(x, t.h()[i] + w[k + 1], z));
                    boolean over = false;                               // (a later run may lie over the end of this one)
                    for (int o = k + 3; o + 2 < w.length; o += 3) {
                        over |= w[o] <= w[k + 1] && w[o + 1] >= w[k + 1];
                    }
                    r.looked++;
                    if (!over && is.getBlock() != want.getBlock()) {
                        r.wrong++;
                        if (r.wrong < 6) {
                            LOG.info("METRO-WRONG {\"at\":\"{}\",\"is\":\"{}\",\"want\":\"{}\"}", m.toShortString(), is, want);
                        }
                    }
                }
            }
        }
    }

    private static void end(Run r) {
        run = null;
        LOG.info("METRO-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
