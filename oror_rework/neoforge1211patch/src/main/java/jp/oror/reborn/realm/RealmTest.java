package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import jp.oror.reborn.ci.TestGround;
import jp.oror.reborn.ci.WorldShot;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "realms" (/oror realms test, REALMS-RESULT), the user: "村人や邪悪な村人はきちんと銃を作ったり建物建築したり新しい
 * 村の場所を探したりして建築する？ 王国の発展まで行ける？ 検証して". Eight villagers, then eight illagers, come to a stretch of natural
 * land; their days run fast (Realms.hurry). Each must build its way up from a camp to a castle on that land, make guns, send
 * people out who found a second place that is built too, and proclaim its kingdom. Pictures of both are taken.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class RealmTest {
    private static final int LONGEST = 9000;
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int side = -1;
        long began;
        Realm realm, child;
        boolean sent;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>(), steps = new ArrayList<>();
        int stage;
    }

    private RealmTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("realms")
            .executes(c -> list(c.getSource()))
            .then(Commands.literal("test").requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource())))
            .then(Commands.literal("found").requires(s -> s.hasPermission(2))
                .then(Commands.literal("village").executes(c -> found(c.getSource(), false)))
                .then(Commands.literal("camp").executes(c -> found(c.getSource(), true))))));
    }

    /** /oror realms: the places that grow, and how far they have come. */
    private static int list(CommandSourceStack src) {
        ServerLevel level = src.getServer().overworld();
        BlockPos at = BlockPos.containing(src.getPosition());
        List<Realm> all = Realms.get(level).all();
        if (all.isEmpty()) {
            src.sendSuccess(() -> Component.literal("育っている村や拠点は、まだありません（村人4人以上の村に近づくと育ちはじめます）"), false);
            return 0;
        }
        for (Realm r : all) {
            src.sendSuccess(() -> Component.literal((r.dark ? "§8" : "§a") + Realms.name(level, r) + "§r　" + r.title() + "　住人" + r.head + "　建物" + r.lots.size() + "　銃" + Realms.get(level).guns(level, r)
                + "　" + Realms.way(at, r.center) + "へ" + (int) Math.sqrt(at.distSqr(r.center)) + "ブロック" + (r.work == null ? "" : "　建築中：" + r.work.plan)), false);
        }
        return all.size();
    }

    private static int found(CommandSourceStack src, boolean dark) {
        BlockPos at = BlockPos.containing(src.getPosition());
        Realms.plant(src.getServer().overworld(), dark, at, 6);
        src.sendSuccess(() -> Component.literal((dark ? "邪悪な村人" : "村人") + "6人がこの地に向かっています"), true);
        return 1;
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        run = new Run();
        run.level = src.getServer().overworld();
        resultLogged = false;
        return 1;
    }

    private static void force(Run r, BlockPos c, int chunks) {
        for (int x = -chunks; x <= chunks; x++) {
            for (int z = -chunks; z <= chunks; z++) {
                ChunkPos p = new ChunkPos((c.getX() >> 4) + x, (c.getZ() >> 4) + z);
                if (r.level.setChunkForced(p.x, p.z, true)) {
                    r.forced.add(p);
                }
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r);
        } catch (RuntimeException ex) {
            Realms.LOG.error("REALMS test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            end(r);
        }
    }

    private static void step(Run r) {
        ServerLevel level = r.level;
        long now = level.getGameTime();
        if (r.realm == null) {
            r.side++;
            if (r.side > 1) {
                end(r);
                return;
            }
            BlockPos at = TestGround.dry(level, r.side == 0 ? -5200 : -5200, r.side == 0 ? 3400 : 6200, 56, 170);
            force(r, at, 6);
            Realms.hurry = true;
            r.realm = Realms.plant(level, r.side == 1, at, 8);
            r.child = null;
            r.sent = false;
            r.began = now;
            r.stage = 0;
            Realms.LOG.info("REALMS-BEGIN {\"dark\":{},\"at\":\"{}\"}", r.side == 1, at.toShortString());
            return;
        }
        Realm m = r.realm;
        if (m.stage() != r.stage) {
            r.stage = m.stage();
            r.steps.add(m.title() + "@" + (now - r.began));
        }
        if (!r.sent && m.next >= Realm.STAGES[2] && m.head >= 6) {
            m.nextFound = now;
            r.sent = true;
        }
        if (r.sent && m.daughters == 0 && m.trek == null && m.nextFound > now + 1000 && !Realms.get(level).seeking()) {
            m.nextFound = now + 100;                                   // no ground found the first time: they look again
        }
        if (r.child == null) {
            for (Realm c : Realms.get(level).all()) {
                if (m.id.equals(c.parent)) {
                    r.child = c;
                    force(r, c.center, 5);
                    r.steps.add("founded@" + (now - r.began) + " " + (int) Math.sqrt(c.center.distSqr(m.center)) + " blocks away");
                }
            }
        }
        boolean gone = !Realms.get(level).all().contains(m);
        boolean whole = m.kingdom && r.child != null && r.child.next >= Realm.STAGES[0] && Realms.get(level).guns(level, m) > 0;
        if (whole || gone || now - r.began > LONGEST) {
            report(r, m, now, gone);
        }
    }

    private static void report(Run r, Realm m, long now, boolean gone) {
        ServerLevel level = r.level;
        Map<String, Integer> built = new TreeMap<>();
        for (Realm.Lot l : m.lots) {
            built.merge(l.plan.replaceAll(":.*", ""), 1, Integer::sum);
        }
        int armed = 0, manned = 0;
        AABB in = new AABB(m.center).inflate(m.half + 16, 60, m.half + 16);
        for (Mob x : Realms.get(level).people(level, m)) {
            String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(x.getMainHandItem().getItem()).toString();
            armed += id.startsWith("superbwarfare:") ? 1 : 0;
        }
        for (Entity v : level.getEntitiesOfClass(Entity.class, in, x -> !(x instanceof LivingEntity) && !x.getPassengers().isEmpty())) {
            manned++;
        }
        int guns = Realms.get(level).guns(level, m);
        boolean pass = !gone && m.kingdom && m.has("keep") && r.child != null && r.child.settled && r.child.lots.size() >= 2 && guns > 0;
        String side = m.dark ? "dark" : "folk";
        Realms.LOG.info(String.format(Locale.ROOT, "REALMS {\"side\":\"%s\",\"name\":\"%s\",\"title\":\"%s\",\"ticks\":%d,\"steps\":\"%s\",\"built\":\"%s\",\"next\":%d,\"work\":\"%s\",\"people\":%d,\"guns\":%d,\"armed\":%d,\"manned\":%d,"
            + "\"daughters\":%d,\"child\":\"%s\",\"childBuilt\":%d,\"childPeople\":%d,\"gone\":%s,\"pass\":%s}", side, Realms.name(level, m), m.title(), now - r.began, String.join(", ", r.steps), built, m.next,
            m.work == null ? "" : m.work.plan + " " + m.work.step, m.head, guns, armed, manned, m.daughters, r.child == null ? "none" : r.child.center.toShortString() + (r.child.settled ? "" : " not settled"),
            r.child == null ? 0 : r.child.lots.size(), r.child == null ? 0 : r.child.head, gone, pass));
        if (!pass) {
            r.failed.add(side);
        }
        shot(level, m, "realm_" + side);
        if (r.child != null && r.child.settled) {
            shot(level, r.child, "realm_" + side + "_daughter");
        }
        for (Realm x : new ArrayList<>(Realms.get(level).all())) {
            if (x == m || x == r.child) {
                Realms.get(level).people(level, x).forEach(Entity::discard);
                Realms.get(level).remove(x);
            }
        }
        release(r);
        r.realm = null;
        r.steps.clear();
    }

    private static void shot(ServerLevel level, Realm m, String name) {
        int h = Math.max(24, m.lots.stream().mapToInt(l -> Math.max(Math.abs(l.x - m.center.getX()), Math.abs(l.z - m.center.getZ())) + 16).max().orElse(24));
        h = Math.min(h, 88);
        WorldShot.take(level, name, new BoundingBox(m.center.getX() - h, m.center.getY() - 4, m.center.getZ() - h, m.center.getX() + h, m.center.getY() + 44, m.center.getZ() + h), 4);
    }

    private static void release(Run r) {
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        r.forced.clear();
        Realms.hurry = false;
    }

    private static void end(Run r) {
        release(r);
        run = null;
        Realms.LOG.info("REALMS-RESULT {\"failed\":\"{}\",\"pass\":{}}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
