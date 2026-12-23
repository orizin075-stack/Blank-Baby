package jp.oror.reborn.ci;

import com.mojang.datafixers.util.Pair;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import jp.oror.reborn.FamiliarEntity;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.citadel.CitadelChunkLoading;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.raid.GodInvasion;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ボスが村人王国を襲撃したらどうなるかとか") /oror godraid test: gods raid the villager kingdom as the world
 * builds it, then the capital (GodInvasion). For each raid up to two minutes: who lived there, who fell and to whom, when
 * and with what the guards struck back, the life the god lost, whether the king lived, the blocks lost, the ticks' cost.
 * GOD-RAID lines, then GOD-RAID-RESULT: it passes when in every raid the god struck and the defenders struck back.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodRaidTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    public static volatile boolean resultLogged;
    private static final int TICKS = 2400, SETTLE = 600;
    private static final String[][] PLAN = {
        {"kingdom", "brutality", "angra_mainyu", "bahamut"},
        {"capital", "fallen_savior", "demiurgos"}
    };
    private static Run run;

    private GodRaidTest() {
    }

    private static final class Run {
        ServerLevel level;
        int site = -1, raid;
        long started, siteAt;
        boolean settled;
        BlockPos middle;
        final List<ChunkPos> chunks = new ArrayList<>();
        int loaded;
        Raid now;
        final List<String> failed = new ArrayList<>();
        int raids;
        long t0;
    }

    private static final class Raid {
        String id;
        SupremeEntity god;
        long since, firstGodHit = -1, firstBack = -1, firstTarget = -1;
        Map<String, Integer> before;
        int king;
        long blocks;
        final Map<String, Integer> fallen = new TreeMap<>(), killers = new TreeMap<>(), backBy = new TreeMap<>();
        int back, godHits, peakTargeting;
        double backDamage, lost, healed, worst, sum;
        float last;
        int n;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("godraid").then(Commands.literal("test")
            .requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource().getServer().overworld())))));
    }

    private static int start(ServerLevel level) {
        if (run != null) {
            return 0;
        }
        resultLogged = false;
        Run r = new Run();
        r.level = level;
        r.started = level.getGameTime();
        run = r;
        nextSite(r);
        return 1;
    }

    private static void nextSite(Run r) {
        for (ChunkPos p : r.chunks) {
            if (PLAN[r.site][0].equals("capital")) {
                CitadelChunkLoading.force(r.level, p.x, p.z, false);
            } else {
                r.level.setChunkForced(p.x, p.z, false);
            }
        }
        r.chunks.clear();
        r.site++;
        r.raid = 1;
        r.loaded = 0;
        r.settled = false;
        if (r.site >= PLAN.length) {
            finish(r);
            return;
        }
        r.siteAt = r.level.getGameTime();
        String name = PLAN[r.site][0];
        if (name.equals("capital")) {
            CitadelSites.Site s = CitadelSites.capital();
            if (s == null) {
                r.failed.add("no capital");
                nextSite(r);
                return;
            }
            r.middle = s.center();
            ChunkPos m = new ChunkPos(r.middle);
            for (int dx = -9; dx <= 9; dx++) {
                for (int dz = -9; dz <= 9; dz++) {
                    r.chunks.add(new ChunkPos(m.x + dx, m.z + dz));
                    CitadelChunkLoading.force(r.level, m.x + dx, m.z + dz, true);
                }
            }
            return;
        }
        Holder<Structure> h = r.level.registryAccess().registryOrThrow(Registries.STRUCTURE).getHolderOrThrow(
            ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "villager_kingdom")));
        Pair<BlockPos, Holder<Structure>> at = r.level.getChunkSource().getGenerator().findNearestMapStructure(r.level, HolderSet.direct(h), BlockPos.ZERO, 48, false);
        StructureStart st = at == null ? null : r.level.getChunk(at.getFirst().getX() >> 4, at.getFirst().getZ() >> 4, ChunkStatus.STRUCTURE_STARTS)
            .getStartForStructure(h.value());
        if (st == null || !st.isValid()) {
            r.failed.add("no villager_kingdom");
            nextSite(r);
            return;
        }
        BoundingBox bb = st.getBoundingBox();
        r.middle = bb.getCenter();
        for (int x = (bb.minX() >> 4) - 1; x <= (bb.maxX() >> 4) + 1; x++) {
            for (int z = (bb.minZ() >> 4) - 1; z <= (bb.maxZ() >> 4) + 1; z++) {
                r.chunks.add(new ChunkPos(x, z));
            }
        }
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.t0 = System.nanoTime();
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        long now = r.level.getGameTime();
        if (r.loaded < r.chunks.size()) {
            boolean capital = PLAN[r.site][0].equals("capital");
            if (capital) {
                // the capital's own way of loading, as when a player comes to it
                if (r.chunks.stream().allMatch(p -> r.level.getChunkSource().getChunkNow(p.x, p.z) != null) || now - r.siteAt > 6000) {
                    r.loaded = r.chunks.size();
                    r.siteAt = now;
                }
            } else {
                for (int i = 0; i < 4 && r.loaded < r.chunks.size(); i++) {
                    ChunkPos p = r.chunks.get(r.loaded++);
                    r.level.setChunkForced(p.x, p.z, true);
                    r.level.getChunk(p.x, p.z);
                }
                r.siteAt = now;
            }
            return;
        }
        if (!r.settled) {
            if (now - r.siteAt < (PLAN[r.site][0].equals("capital") ? 2 * SETTLE : SETTLE)) {
                return;
            }
            r.settled = true;
            int ground = r.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, r.middle.getX(), r.middle.getZ());
            r.middle = new BlockPos(r.middle.getX(), PLAN[r.site][0].equals("capital") ? r.middle.getY() : Math.min(ground, r.middle.getY()), r.middle.getZ());
            if (PLAN[r.site][0].equals("capital")) {
                BoundingBox castle = new BoundingBox(r.middle.getX() - 108, r.middle.getY() - 52, r.middle.getZ() - 108, r.middle.getX() + 108,
                    r.middle.getY() + 126, r.middle.getZ() + 108);
                WorldShot.take(r.level, "capital", castle, 0);
                // the royal castle's own doors and fights (r113), as the forts' check tries theirs
                List<String> bad = new ArrayList<>();
                var marks = jp.oror.reborn.worldgen.DungeonGates.in(r.level, castle);
                for (var mark : marks) {
                    String why = jp.oror.reborn.worldgen.DungeonGates.trial(r.level, mark);
                    if (!why.isEmpty()) {
                        bad.add(mark.getBlockPos().toShortString() + ": " + why);
                    }
                }
                LOG.info("CASTLE-GATES {\"gates\":{},\"faults\":\"{}\"}", marks.size(), String.join(" | ", bad));
                if (marks.size() != 3 || !bad.isEmpty()) {
                    r.failed.add("castle gates " + marks.size() + " " + bad);
                }
            }
            LOG.info("GOD-RAID-SITE {\"site\":\"{}\",\"middle\":\"{}\",\"people\":\"{}\"}", PLAN[r.site][0], r.middle.toShortString(), census(r));
        }
        if (r.now == null) {
            if (r.raid >= PLAN[r.site].length) {
                nextSite(r);
                return;
            }
            raid(r, PLAN[r.site][r.raid++], now);
            return;
        }
        watch(r, r.now, now);
    }

    private static Map<String, Integer> census(Run r) {
        Map<String, Integer> m = new TreeMap<>();
        for (LivingEntity x : GodInvasion.residents(r.level, r.middle, 144)) {
            m.merge(EntityType.getKey(x.getType()).getPath(), 1, Integer::sum);
        }
        return m;
    }

    private static int kings(Run r) {
        return (int) GodInvasion.residents(r.level, r.middle, 144).stream().filter(x -> x instanceof RoyalMob m && m.role() == RoyalRole.KING).count();
    }

    private static long blocks(Run r) {
        long n = 0;
        for (ChunkPos p : r.chunks) {
            LevelChunk c = r.level.getChunkSource().getChunkNow(p.x, p.z);
            if (c == null) {
                continue;
            }
            for (LevelChunkSection s : c.getSections()) {
                long[] air = new long[1];
                if (s.hasOnlyAir()) {
                    continue;
                }
                s.getStates().count((state, k) -> air[0] += state.isAir() ? k : 0);
                n += 4096 - air[0];
            }
        }
        return n;
    }

    private static void raid(Run r, String id, long now) {
        Raid x = new Raid();
        x.id = id;
        x.before = census(r);
        x.king = kings(r);
        x.blocks = blocks(r);
        x.since = now;
        x.god = GodInvasion.begin(r.level, id, r.middle);
        r.raids++;
        if (x.god == null) {
            r.failed.add(PLAN[r.site][0] + " " + id + ": no god");
            return;
        }
        x.last = x.god.getHealth();
        r.now = x;
    }

    private static void watch(Run r, Raid x, long now) {
        double ms = (System.nanoTime() - r.t0) / 1e6;
        x.worst = Math.max(x.worst, ms);
        x.sum += ms;
        x.n++;
        boolean on = !x.god.isRemoved() && x.god.isAlive();
        if (on) {
            float h = x.god.getHealth();
            x.lost += Math.max(0, x.last - h);
            x.healed += Math.max(0, h - x.last);
            x.last = h;
            if (x.firstTarget < 0 && x.god.getTarget() != null) {
                x.firstTarget = now - x.since;
            }
        }
        long age = now - x.since;
        if (age % 100 == 0) {
            int targeting = 0;
            for (LivingEntity d : GodInvasion.residents(r.level, r.middle, 144)) {
                targeting += d instanceof net.minecraft.world.entity.Mob m && m.getTarget() == x.god ? 1 : 0;
            }
            x.peakTargeting = Math.max(x.peakTargeting, targeting);
            LivingEntity t = x.god.getTarget();
            LOG.info(String.format(Locale.ROOT, "GOD-RAID-STEP {\"god\":\"%s\",\"t\":%d,\"at\":\"%s\",\"hp\":%.0f,\"casts\":%d,\"target\":\"%s\",\"targetedBy\":%d,\"fallen\":\"%s\"}", x.id, age,
                x.god.blockPosition().toShortString(), x.god.getHealth(), x.god.getPersistentData().getInt("OrorCastSequence"),
                t == null ? "-" : EntityType.getKey(t.getType()).getPath(), targeting, x.fallen));
        }
        if (on && age < TICKS) {
            return;
        }
        String how = on ? "still there" : x.god.getHealth() <= 0 ? "the god fell" : GodInvasion.lastEnd.isEmpty() ? String.valueOf(x.god.getRemovalReason()) : GodInvasion.lastEnd;
        long blocks = blocks(r);
        Map<String, Integer> after = census(r);
        int casts = x.god.getPersistentData().getInt("OrorCastSequence");
        LOG.info(String.format(Locale.ROOT, "GOD-RAID {\"site\":\"%s\",\"god\":\"%s\",\"ticks\":%d,\"end\":\"%s\",\"before\":\"%s\",\"after\":\"%s\",\"fallen\":\"%s\",\"killers\":\"%s\",\"kingBefore\":%d,\"kingAfter\":%d,"
                + "\"casts\":%d,\"firstTarget\":%d,\"godHits\":%d,\"firstGodHit\":%d,\"struckBack\":%d,\"firstBack\":%d,\"backBy\":\"%s\",\"backDamage\":%.0f,\"peakTargeting\":%d,\"godLost\":%.0f,\"godHealed\":%.0f,"
                + "\"blocks\":%d,\"blocksLost\":%d,\"msAvg\":%.1f,\"msMax\":%.0f}", PLAN[r.site][0], x.id, age, how, x.before, after, x.fallen, x.killers, x.king, kings(r),
            casts, x.firstTarget, x.godHits, x.firstGodHit, x.back, x.firstBack, x.backBy, x.backDamage, x.peakTargeting, x.lost, x.healed,
            x.blocks, x.blocks - blocks, x.sum / Math.max(1, x.n), x.worst));
        int there = x.before.values().stream().mapToInt(Integer::intValue).sum();
        if (x.godHits == 0 && (there < 12 || age < 60 && how.endsWith("ruined"))) {
            // (r113) the god before had left no kingdom to raid
            LOG.info("GOD-RAID-SKIPPED {\"site\":\"{}\",\"god\":\"{}\",\"left\":{}}", PLAN[r.site][0], x.id, there);
        } else if (x.godHits == 0) {
            r.failed.add(PLAN[r.site][0] + " " + x.id + ": the god struck nobody");
        }
        // (what the raids showed: a god comes down among the court and it is gone in five seconds; a raid that nobody so much
        // as turned on, with soldiers there, is the fault looked for)
        int soldiers = x.before.entrySet().stream().filter(f -> f.getKey().startsWith("royal_") || f.getKey().contains("guard") || f.getKey().equals("villager_general")).mapToInt(Map.Entry::getValue).sum();
        if (x.back == 0 && x.peakTargeting == 0 && soldiers > 20 && age > 400) {
            r.failed.add(PLAN[r.site][0] + " " + x.id + ": nobody struck back");
        }
        if (on) {
            r.level.getServer().getCommands().performPrefixedCommand(r.level.getServer().createCommandSourceStack(), "oror godraid stop");
        }
        r.now = null;
    }

    private static String who(Entity a) {
        return a == null ? "none" : EntityType.getKey(a.getType()).getPath();
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void hurt(LivingIncomingDamageEvent e) {
        Raid x = run == null ? null : run.now;
        if (x == null || e.getEntity().level() != run.level) {
            return;
        }
        Entity by = e.getSource().getEntity();
        long age = run.level.getGameTime() - x.since;
        if (e.getEntity() == x.god) {
            if (by instanceof LivingEntity l && l != x.god && !(l instanceof FamiliarEntity)) {
                x.back++;
                x.backDamage += e.getAmount();
                x.backBy.merge(who(by), 1, Integer::sum);
                if (x.firstBack < 0) {
                    x.firstBack = age;
                }
            }
        } else if ((by == x.god || by instanceof FamiliarEntity) && RoyalMob.civilian(e.getEntity())) {
            x.godHits++;
            if (x.firstGodHit < 0) {
                x.firstGodHit = age;
            }
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        Raid x = run == null ? null : run.now;
        if (x == null || e.getEntity().level() != run.level || !RoyalMob.civilian(e.getEntity())
            || e.getEntity().blockPosition().distSqr(run.middle) > 200 * 200) {
            return;
        }
        x.fallen.merge(who(e.getEntity()), 1, Integer::sum);
        Entity by = e.getSource().getEntity();
        x.killers.merge(by == null ? e.getSource().getMsgId() : who(by), 1, Integer::sum);
    }

    private static void finish(Run r) {
        LOG.info("GOD-RAID-RESULT {\"raids\":{},\"failed\":\"{}\",\"ticks\":{},\"pass\":{}}", r.raids, String.join("; ", r.failed),
            r.level.getGameTime() - r.started, r.failed.isEmpty() && r.raids > 0);
        resultLogged = true;
        run = null;
    }
}
