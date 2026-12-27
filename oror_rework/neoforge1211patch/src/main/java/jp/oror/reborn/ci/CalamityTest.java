package jp.oror.reborn.ci;

import com.mojang.datafixers.util.Pair;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import jp.oror.reborn.raid.CalamityProbe;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113) CI check "calamity" (/oror calamitytest, CALAMITY-RESULT): the seven fall on the villagers' kingdom as the world builds it. All seven come, each has blood on its
 * hands or at least is there, none hurts another, what the ticks cost meanwhile; and afterwards the dead are back, the king among them.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CalamityTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int phase, loaded, n;
        long since, t0;
        BlockPos at;
        double sum, worst;
        long gc;
        boolean capital;
        int before, kings, low = 1 << 30;
        final List<ChunkPos> chunks = new ArrayList<>();
        final List<String> failed = new ArrayList<>();
        String battle = "{}";
    }

    private CalamityTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("calamitytest").requires(s -> s.hasPermission(2)).executes(c -> {
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            return 1;
        }).then(Commands.literal("capital").executes(c -> {
            // the capital, with the tanks and the helicopters it has
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            run.capital = true;
            return 1;
        }))));
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.t0 = System.nanoTime();
            StallWatch.begin(Thread.currentThread());
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            LOG.error("CALAMITY test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            finish(r, "{}");
        }
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.phase) {
            case 0 -> {
                if (r.capital) {
                    var s = jp.oror.reborn.citadel.CitadelSites.capital();
                    if (s == null) {
                        r.failed.add("no capital");
                        finish(r, "{}");
                        return;
                    }
                    r.at = s.center();
                    ChunkPos m = new ChunkPos(r.at);
                    for (int x = -27; x <= 27; x++) {
                        for (int z = -27; z <= 27; z++) {
                            r.chunks.add(new ChunkPos(m.x + x, m.z + z));
                            jp.oror.reborn.citadel.CitadelChunkLoading.force(l, m.x + x, m.z + z, true);
                        }
                    }
                    r.since = now;
                    r.phase = 1;
                    return;
                }
                Holder<Structure> h = l.registryAccess().registryOrThrow(Registries.STRUCTURE).getHolderOrThrow(
                    ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "villager_kingdom")));
                Pair<BlockPos, Holder<Structure>> at = l.getChunkSource().getGenerator().findNearestMapStructure(l, HolderSet.direct(h), BlockPos.ZERO, 48, false);
                StructureStart st = at == null ? null : l.getChunk(at.getFirst().getX() >> 4, at.getFirst().getZ() >> 4, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(h.value());
                if (st == null || !st.isValid()) {
                    r.failed.add("no villager_kingdom");
                    finish(r, "{}");
                    return;
                }
                BoundingBox b = st.getBoundingBox();
                r.at = b.getCenter();
                for (int x = (b.minX() >> 4) - 1; x <= (b.maxX() >> 4) + 1; x++) {
                    for (int z = (b.minZ() >> 4) - 1; z <= (b.maxZ() >> 4) + 1; z++) {
                        r.chunks.add(new ChunkPos(x, z));
                    }
                }
                r.phase = 1;
            }
            case 1 -> {
                if (r.capital) {
                    if (now % 20 == 0 && (r.chunks.stream().allMatch(p -> l.getChunkSource().getChunkNow(p.x, p.z) != null) || now - r.since > 6000)) {
                        LOG.info("CALAMITY-CAPITAL-LOADED {\"ticks\":{}}", now - r.since);
                        r.since = now;
                        r.phase = 2;
                    }
                    return;
                }
                for (int i = 0; i < 4 && r.loaded < r.chunks.size(); i++) {
                    ChunkPos p = r.chunks.get(r.loaded++);
                    l.setChunkForced(p.x, p.z, true);
                    l.getChunk(p.x, p.z);
                }
                r.since = now;
                if (r.loaded >= r.chunks.size()) {
                    r.phase = 2;
                }
            }
            case 2 -> {
                if (now - r.since < (r.capital ? 1200 : 600)) {
                    return;
                }
                int[] c = CalamityProbe.people(l, r.at);
                if (c == null || !CalamityProbe.begin(l, r.at)) {
                    r.failed.add("no kingdom there");
                    finish(r, "{}");
                    return;
                }
                r.before = c[0];
                r.kings = c[1];
                r.since = now;
                r.phase = 3;
            }
            case 3 -> {
                double ms = (System.nanoTime() - r.t0) / 1e6;
                r.sum += ms;
                r.n++;
                long gc = java.lang.management.ManagementFactory.getGarbageCollectorMXBeans().stream().mapToLong(b -> Math.max(0, b.getCollectionTime())).sum();
                if (ms > 1500) {
                    LOG.info(String.format(Locale.ROOT, "CALAMITY-STALL {\"t\":%d,\"ms\":%.0f,\"gc\":%d,\"tick\":%d}", now - r.since, ms, gc - r.gc, l.getServer().getTickCount() % 6000));
                }
                r.gc = gc;
                r.worst = Math.max(r.worst, ms);
                if (now % 200 == 0) {
                    int[] c = CalamityProbe.people(l, r.at);
                    r.low = Math.min(r.low, c[0]);
                    LOG.info("CALAMITY-STEP {\"t\":{},\"people\":{},\"kings\":{},\"gods\":\"{}\",\"msAvg\":{}}", now - r.since, c[0], c[1], CalamityProbe.gods(), String.format(Locale.ROOT, "%.0f", r.sum / r.n));
                }
                if ((CalamityProbe.on() || CalamityProbe.closing()) && now - r.since < 9000) {
                    return;
                }
                int came = CalamityProbe.came();
                CalamityProbe.stop();
                r.battle = String.format(Locale.ROOT, "{\"came\":%d,\"before\":%d,\"kings\":%d,\"fewest\":%d,\"msAvg\":%.1f,\"msMax\":%.0f,\"strayShells\":%d,\"landAhead\":%d,\"army\":%s,\"inEarnest\":%d,\"king\":%s,\"end\":%s}", came, r.before, r.kings, r.low, r.sum / Math.max(1, r.n), r.worst, CalamityProbe.strayShells(), jp.oror.reborn.vehicle.StrayShells.asked, CalamityProbe.army(), CalamityProbe.earnest(), CalamityProbe.king(), CalamityProbe.last());
                LOG.info("CALAMITY {}", r.battle);
                if (came < 7) {
                    r.failed.add("not all seven came");
                }
                if (r.worst > 5000) {
                    r.failed.add("the server stood still");
                }
                for (String k : new String[] {"tanks=", "air=", "generals=", "soldiers=", "villagers="}) {
                    if (!CalamityProbe.army().contains(k)) {
                        r.failed.add("no part in it: " + k.replace("=", ""));
                    }
                }
                if (!CalamityProbe.king().contains("felled")) {
                    r.failed.add("the king did not stand");
                } else {
                    // a near thing: most of them down before he falls, and if he wins it takes his last form
                    var q = java.util.regex.Pattern.compile("\"end\":\"(\\w+)\",\"felled\":(\\d+),\"life\":(\\d+)").matcher(CalamityProbe.king());
                    if (!q.find()) {
                        r.failed.add("nothing known of the king");
                    } else if (!CalamityProbe.last().matches(".*\"slain\":[4-7].*")) {
                        r.failed.add("the kingdom was no match for them");
                    } else if (q.group(1).equals("won") && Integer.parseInt(q.group(3)) < 3) {
                        r.failed.add("the king had it easy");
                    }
                }
                if (CalamityProbe.killers() < 4) {
                    r.failed.add("only " + CalamityProbe.killers() + " of them killed");
                }
                r.since = now;
                r.phase = 4;
            }
            default -> {
                if ((CalamityProbe.owed(l) > 0 || CalamityProbe.machines(l) > 0) && now - r.since < 2400) {
                    return;
                }
                int[] c = CalamityProbe.people(l, r.at);
                int owed = CalamityProbe.owed(l);
                String back = "{\"after\":" + c[0] + ",\"kings\":" + c[1] + ",\"kingLivesSpent\":" + CalamityProbe.spent(l, r.at) + ",\"stillOwed\":" + owed + ",\"ticks\":" + (now - r.since) + "}";
                LOG.info("CALAMITY-BACK {}", back);
                if (CalamityProbe.machines(l) > 0) {
                    r.failed.add("machines not made good");
                }
                if (owed > 0 || c[0] < r.before * 0.85 || c[1] < r.kings && !r.capital ||          // (the capital's king is his court's to bring back: CourtKeeper, five minutes)
                     CalamityProbe.spent(l, r.at) != 0) {
                    r.failed.add("not made good");
                }
                finish(r, back);
            }
        }
    }

    private static void finish(Run r, String back) {
        run = null;
        CalamityProbe.stop();
        CalamityProbe.done();
        for (ChunkPos p : r.chunks) {
            if (r.capital) {
                jp.oror.reborn.citadel.CitadelChunkLoading.force(r.level, p.x, p.z, false);
            } else {
                r.level.setChunkForced(p.x, p.z, false);
            }
        }
        LOG.info("CALAMITY-VILLAGERS {}", jp.oror.reborn.perf.VillagerThrottle.summary());
        LOG.info((r.capital ? "CALAMITY-CAPITAL-RESULT" : "CALAMITY-RESULT") + " {\"battle\":{},\"back\":{},\"failed\":\"{}\",\"pass\":{}}", r.battle, back, String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
        StallWatch.stop();
    }
}
