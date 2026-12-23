package jp.oror.reborn.ci;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.citadel.CitadelChunkLoading;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.raid.WildRaid;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** (r113) /oror wildtest: the three wild raids on the capital, one after another (WildRaid), with the blocks lost and the ticks' cost. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WildRaidTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    public static volatile boolean resultLogged;
    private static ServerLevel level;
    private static final List<ChunkPos> CHUNKS = new ArrayList<>();
    private static final List<String> OUT = new ArrayList<>();
    private static int wave, held;
    private static long at, blocks, town, t0;
    private static double worst, sum;
    private static int n;
    private static boolean loaded;

    private WildRaidTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("wildtest").requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource().getServer().overworld()))));
    }

    private static int start(ServerLevel l) {
        resultLogged = false;
        CitadelSites.Site s = CitadelSites.capital();
        if (level != null || s == null) {
            LOG.info("WILD-RAID-RESULT {\"waves\":0,\"why\":\"no capital\",\"pass\":false}");
            resultLogged = true;
            return 0;
        }
        level = l;
        wave = held = 0;
        loaded = false;
        OUT.clear();
        CHUNKS.clear();
        at = l.getGameTime();
        BlockPos m = s.center();
        ChunkPos c = new ChunkPos(m);
        for (int dx = -18; dx <= 18; dx++) {
            for (int dz = -18; dz <= 18; dz++) {
                CHUNKS.add(new ChunkPos(c.x + dx, c.z + dz));
                CitadelChunkLoading.force(l, c.x + dx, c.z + dz, true);
            }
        }
        return 1;
    }

    private static long count(boolean town) {
        long k = 0;
        CitadelSites.Site site = CitadelSites.capital();
        for (ChunkPos p : CHUNKS) {
            if (town && !site.contains(p.x, p.z, 0)) {
                continue;
            }
            LevelChunk c = level.getChunkSource().getChunkNow(p.x, p.z);
            if (c == null) {
                continue;
            }
            for (LevelChunkSection s : c.getSections()) {
                if (!s.hasOnlyAir()) {
                    long[] air = new long[1];
                    s.getStates().count((state, q) -> air[0] += state.isAir() ? q : 0);
                    k += 4096 - air[0];
                }
            }
        }
        return k;
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        t0 = System.nanoTime();
    }

    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOWEST)
    public static void tick(ServerTickEvent.Post e) {
        if (level == null) {
            return;
        }
        long now = level.getGameTime();
        if (!loaded) {
            if (CHUNKS.stream().allMatch(p -> level.getChunkSource().getChunkNow(p.x, p.z) != null) || now - at > 6000) {
                loaded = true;
                at = now + 1200;
            }
            return;
        }
        if (WildRaid.now != null) {
            double ms = (System.nanoTime() - t0) / 1e6;
            worst = Math.max(worst, ms);
            sum += ms;
            n++;
            return;
        }
        if (n > 0) {                                              // one has just ended
            OUT.add(WildRaid.last);
            held += WildRaid.last.contains("\"held\":true") ? 1 : 0;
            LOG.info(String.format(java.util.Locale.ROOT, "WILD-RAID-COST {\"wave\":%d,\"blocksLost\":%d,\"townLost\":%d,\"msAvg\":%.1f,\"msMax\":%.0f}", wave, blocks - count(false), town - count(true), sum / n, worst));
            n = 0;
            sum = worst = 0;
            at = now + 400;
            return;
        }
        if (now < at) {
            return;
        }
        if (wave >= 3) {
            LOG.info("WILD-RAID-RESULT {\"waves\":{},\"held\":{},\"pass\":{}}", wave, held, held > 0);
            CHUNKS.forEach(p -> CitadelChunkLoading.force(level, p.x, p.z, false));
            level = null;
            resultLogged = true;
            return;
        }
        blocks = count(false);
        town = count(true);
        wave++;
        if (WildRaid.begin(level, wave) == null) {
            LOG.info("WILD-RAID {\"wave\":{},\"end\":\"nothing came\"}", wave);
            at = now + 20;
        }
    }
}
