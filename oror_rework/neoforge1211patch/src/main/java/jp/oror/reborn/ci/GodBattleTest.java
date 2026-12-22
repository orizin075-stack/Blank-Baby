package jp.oror.reborn.ci;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import jp.oror.reborn.FamiliarEntity;
import jp.oror.reborn.OrorReborn;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.raid.RaidTable;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ボス同士も戦わせて") /oror godbattle test: every one of the 41 gods fights two others (a ring), as
 * /ororboss battle sets them on each other: 12 blocks apart, each the other's target, for up to a minute. Six fields at a
 * time, 640 blocks apart. One GOD-BATTLE line a fight: each god's casts, the life it lost and got back, how long it had no
 * target, who fell; what was left on the field two seconds after both had gone. Then GOD-BATTLE-RESULT.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GodBattleTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    public static volatile boolean resultLogged;
    private static final int FIELDS = 6, HALF = 32, TICKS = 1200, APART = 640;
    private static Run run;

    private GodBattleTest() {
    }

    private static final class Side {
        String id;
        SupremeEntity god;
        float last;
        double lost, healed, min = 1;
        int idle, longest, streak;
        double far;
        String end = "";
        int casts;
    }

    private static final class Fight {
        int field;
        Side a, b;
        long since;
        int swept = -1;
        boolean done;
        Map<String, Integer> left = Map.of();
    }

    private static final class Run {
        ServerLevel level;
        long started;
        final List<BlockPos> fields = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String[]> pairs = new ArrayList<>();
        final Fight[] on = new Fight[FIELDS];
        int next, fights, falls, bothIdle, laid;
        final Set<String> cast = new TreeSet<>(), struck = new TreeSet<>();
        final List<String> idleGods = new ArrayList<>(), leftovers = new ArrayList<>(), dull = new ArrayList<>();
        double worst, sum;
        int n;
        long t0;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("godbattle").then(Commands.literal("test")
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
        List<String> ids = new ArrayList<>(RaidTable.ALL.keySet());
        Collections.shuffle(ids, new java.util.Random(113));
        for (int i = 0; i < ids.size(); i++) {
            r.pairs.add(new String[]{ids.get(i), ids.get((i + 1) % ids.size())});
        }
        // no god in two fights at once: every other pair first
        List<String[]> order = new ArrayList<>();
        for (int s = 0; s < 2; s++) {
            for (int i = s; i < r.pairs.size(); i += 2) {
                order.add(r.pairs.get(i));
            }
        }
        r.pairs.clear();
        r.pairs.addAll(order);
        for (int i = 0; i < FIELDS; i++) {
            BlockPos f = TestGround.dry(level, 9000 + APART * (i % 3), 9000 + APART * (i / 3), HALF, 80);
            r.fields.add(f);
            for (int dx = -4; dx <= 4; dx++) {
                for (int dz = -4; dz <= 4; dz++) {
                    ChunkPos p = new ChunkPos((f.getX() >> 4) + dx, (f.getZ() >> 4) + dz);
                    if (level.setChunkForced(p.x, p.z, true)) {
                        r.forced.add(p);
                    }
                }
            }
        }
        LOG.info("GOD-BATTLE-START {\"fights\":{},\"fields\":\"{}\"}", r.pairs.size(), r.fields);
        run = r;
        return 1;
    }

    @SubscribeEvent
    public static void before(ServerTickEvent.Pre e) {
        if (run != null) {
            run.t0 = System.nanoTime();
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        long now = r.level.getGameTime();
        if (r.laid < FIELDS) {
            // one field a tick (its chunks are made here if they were not)
            TestGround.level(r.level, r.fields.get(r.laid++), HALF, 24);
            return;
        }
        if (r.t0 != 0 && r.next > 0) {
            double ms = (System.nanoTime() - r.t0) / 1e6;
            r.worst = Math.max(r.worst, ms);
            r.sum += ms;
            r.n++;
        }
        boolean busy = false;
        for (int i = 0; i < FIELDS; i++) {
            Fight f = r.on[i];
            if (f == null || f.done) {
                r.on[i] = f = r.next < r.pairs.size() ? begin(r, i, r.pairs.get(r.next++), now) : null;
            }
            if (f != null) {
                busy = true;
                step(r, f, now);
            }
        }
        if (!busy) {
            finish(r);
        }
    }

    private static Fight begin(Run r, int field, String[] pair, long now) {
        Fight f = new Fight();
        f.field = field;
        f.since = now;
        BlockPos c = r.fields.get(field);
        TestGround.level(r.level, c, HALF, 24);
        f.a = side(r, pair[0], c.offset(-6, 0, 0));
        f.b = side(r, pair[1], c.offset(6, 0, 0));
        if (f.a.god != null && f.b.god != null) {
            f.a.god.arena = true;
            f.b.god.arena = true;
            f.a.god.setTarget(f.b.god);
            f.b.god.setTarget(f.a.god);
        }
        r.fights++;
        return f;
    }

    private static Side side(Run r, String id, BlockPos at) {
        Side s = new Side();
        s.id = id;
        SupremeEntity g = (SupremeEntity) OrorReborn.TYPES.get(id).get().create(r.level);
        if (g != null) {
            g.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0F, 0F);
            r.level.addFreshEntity(g);
            s.last = g.getHealth();
        }
        s.god = g;
        return s;
    }

    private static boolean look(Run r, Side s, SupremeEntity foe) {
        SupremeEntity g = s.god;
        if (g == null || g.isRemoved() || !g.isAlive()) {
            if (s.end.isEmpty()) {
                s.end = g == null ? "none" : g.getRemovalReason() == null ? "dead" : g.getRemovalReason().name().toLowerCase(Locale.ROOT);
            }
            return false;
        }
        float h = g.getHealth();
        if (h < s.last) {
            s.lost += s.last - h;
        } else {
            s.healed += h - s.last;
        }
        s.last = h;
        s.min = Math.min(s.min, h / g.getMaxHealth());
        s.casts = Math.max(s.casts, g.getPersistentData().getInt("OrorCastSequence"));
        s.far = Math.max(s.far, foe == null ? 0 : g.distanceTo(foe));
        if (g.getTarget() == null) {
            s.idle++;
            s.streak++;
            s.longest = Math.max(s.longest, s.streak);
        } else {
            s.streak = 0;
        }
        return true;
    }

    private static void step(Run r, Fight f, long now) {
        if (f.swept >= 0) {
            if (++f.swept >= 40) {
                sweep(r, f);
            }
            return;
        }
        boolean a = look(r, f.a, f.b.god), b = look(r, f.b, f.a.god);
        if (a && b && now - f.since < TICKS) {
            return;
        }
        for (Side s : new Side[]{f.a, f.b}) {
            if (s.casts > 0) {
                r.cast.add(s.id);
            }
        }
        if (f.b.lost > 0) {
            r.struck.add(f.a.id);
        }
        if (f.a.lost > 0) {
            r.struck.add(f.b.id);
        }
        r.falls += a && b ? 0 : 1;
        if (f.a.lost + f.b.lost <= 0) {
            r.dull.add(f.a.id + "-" + f.b.id);
        }
        for (Side s : new Side[]{f.a, f.b}) {
            if (s.longest > 100) {
                r.idleGods.add(s.id + " " + s.longest);
            }
            if (s.god != null && !s.god.isRemoved()) {
                s.god.discard();
            }
        }
        f.swept = 0;
        String winner = a == b ? a ? "draw" : "both fell" : a ? f.a.id : f.b.id;
        LOG.info(String.format(Locale.ROOT, "GOD-BATTLE {\"a\":\"%s\",\"b\":\"%s\",\"ticks\":%d,\"winner\":\"%s\",\"aSide\":%s,\"bSide\":%s}",
            f.a.id, f.b.id, now - f.since, winner, line(f.a), line(f.b)));
    }

    private static String line(Side s) {
        return String.format(Locale.ROOT, "{\"casts\":%d,\"lost\":%.0f,\"healed\":%.0f,\"min\":%.3f,\"noTarget\":%d,\"longest\":%d,\"far\":%.0f,\"revivals\":%d,\"evolution\":%d,\"end\":\"%s\"}",
            s.casts, s.lost, s.healed, s.min, s.idle, s.longest, s.far, s.god == null ? -1 : s.god.revivals, s.god == null ? -1 : s.god.evolution, s.end);
    }

    private static void sweep(Run r, Fight f) {
        Map<String, Integer> left = new TreeMap<>();
        for (Entity e : r.level.getEntitiesOfClass(Entity.class, new AABB(r.fields.get(f.field)).inflate(160, 160, 160), x -> x.isAlive())) {
            String ns = EntityType.getKey(e.getType()).getNamespace();
            if (e instanceof FamiliarEntity || e instanceof SupremeEntity || ns.equals("oror_supreme_bosses")) {
                left.merge(EntityType.getKey(e.getType()).getPath(), 1, Integer::sum);
            }
            e.discard();
        }
        if (!left.isEmpty()) {
            r.leftovers.add(f.a.id + "-" + f.b.id + " " + left);
            LOG.info("GOD-BATTLE-LEFT {\"fight\":\"{}-{}\",\"left\":\"{}\"}", f.a.id, f.b.id, left);
        }
        f.done = true;
    }

    private static void finish(Run r) {
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        List<String> silent = new ArrayList<>(RaidTable.ALL.keySet()), harmless = new ArrayList<>(RaidTable.ALL.keySet());
        silent.removeAll(r.cast);
        harmless.removeAll(r.struck);
        boolean pass = silent.isEmpty() && r.idleGods.isEmpty() && r.leftovers.isEmpty();
        LOG.info(String.format(Locale.ROOT, "GOD-BATTLE-RESULT {\"fights\":%d,\"falls\":%d,\"draws\":%d,\"silent\":\"%s\",\"harmless\":\"%s\",\"dull\":\"%s\",\"lostTarget\":\"%s\",\"leftovers\":\"%s\","
                + "\"msAvg\":%.1f,\"msMax\":%.0f,\"ticks\":%d,\"pass\":%b}", r.fights, r.falls, r.fights - r.falls, String.join(" ", silent), String.join(" ", harmless),
            String.join(" ", r.dull), String.join("; ", r.idleGods), String.join("; ", r.leftovers), r.sum / Math.max(1, r.n), r.worst, r.level.getGameTime() - r.started, pass));
        resultLogged = true;
        run = null;
    }
}
