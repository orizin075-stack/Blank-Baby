package jp.oror.reborn.movie;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.OrorReborn;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.ci.TestGround;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.level.ChunkPos;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "domains" (/oror domain test, DOMAIN-RESULT): every god opens its domain on a level green with two golems in
 * it: the barrier shuts, the law strikes them, no golem gets out, no block of the ground is changed; every fourth god's is
 * broken by its wedges' owner being wounded; and two gods' are set against each other.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class DomainTest {
    public static volatile boolean resultLogged;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> ids = new ArrayList<>(), failed = new ArrayList<>();
        int index;
        long since, began, ground;
        SupremeEntity god, other;
        Domains.Domain d, e;
        final List<IronGolem> golems = new ArrayList<>();
        int struck, ok;
    }

    private DomainTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("domain").requires(s -> s.hasPermission(2)).then(Commands.literal("test").executes(c -> start(c.getSource())))));
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        Run r = new Run();
        r.level = src.getServer().overworld();
        BlockPos a = TestGround.dry(r.level, 4200, 3800, 30, 90);
        for (int x = -3; x <= 3; x++) {
            for (int z = -3; z <= 3; z++) {
                ChunkPos p = new ChunkPos((a.getX() >> 4) + x, (a.getZ() >> 4) + z);
                if (r.level.setChunkForced(p.x, p.z, true)) {
                    r.forced.add(p);
                }
            }
        }
        TestGround.level(r.level, a, 32, 30);
        r.at = a;
        r.ids.addAll(jp.oror.reborn.CharacterSpec.ALL.keySet());
        r.began = r.since = r.level.getGameTime();
        r.ground = sum(r);
        run = r;
        resultLogged = false;
        return 1;
    }

    private static long sum(Run r) {
        long n = 0;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int x = -26; x <= 26; x++) {
            for (int z = -26; z <= 26; z++) {
                for (int y = -2; y <= 6; y++) {
                    n = n * 31 + net.minecraft.world.level.block.Block.getId(r.level.getBlockState(m.set(r.at.getX() + x, r.at.getY() + y, r.at.getZ() + z)));
                }
            }
        }
        return n;
    }

    private static SupremeEntity god(Run r, String id, int dx) {
        SupremeEntity g = (SupremeEntity) OrorReborn.TYPES.get(id).get().create(r.level);
        g.moveTo(r.at.getX() + .5 + dx, r.at.getY(), r.at.getZ() + .5, 0, 0);
        g.setNoAi(true);
        r.level.addFreshEntity(g);
        return g;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        long now = r.level.getGameTime(), t = now - r.since;
        try {
            if (r.god == null) {
                if (r.index > r.ids.size()) {
                    end(r);
                    return;
                }
                boolean two = r.index == r.ids.size();
                String id = two ? "kokuhaku" : r.ids.get(r.index);
                r.golems.forEach(IronGolem::discard);
                r.golems.clear();
                for (int i = 0; i < 2; i++) {
                    IronGolem g = EntityType.IRON_GOLEM.create(r.level);
                    g.moveTo(r.at.getX() + .5 + 6, r.at.getY(), r.at.getZ() + .5 + (i * 8 - 4), 0, 0);
                    Domains.class.getName();
                    var hp = g.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
                    hp.setBaseValue(1000);
                    g.setHealth(1000);
                    r.level.addFreshEntity(g);
                    r.golems.add(g);
                }
                r.god = god(r, id, 0);
                r.god.setTarget(r.golems.get(0));
                Cast.Role role = Cast.of(id);
                if (role == null) {
                    r.failed.add(id + " has no part");
                    next(r);
                    return;
                }
                r.d = Domains.open(r.level, r.god, role);
                if (two) {
                    r.other = god(r, "lucifara", 10);
                    r.other.setTarget(r.god);
                    r.e = Domains.open(r.level, r.other, Cast.of("lucifara"));
                }
                r.since = now;
                return;
            }
            String id = r.other != null ? "kokuhaku against lucifara" : r.ids.get(r.index);
            if (r.other == null && t == 60) {
                // one tries to walk out
                r.golems.get(0).teleportTo(r.at.getX() + 20.3, r.at.getY(), r.at.getZ() + .5);
                r.golems.get(0).setDeltaMovement(0.8, 0, 0);
            }
            if (r.other != null) {
                if (r.d.over() || r.e.over()) {
                    if (r.d.over() && r.e.over()) {
                        r.failed.add("both fell in the clash");
                    } else {
                        r.ok++;
                    }
                    next(r);
                } else if (t > 400) {
                    r.failed.add("the clash has no end");
                    next(r);
                }
                return;
            }
            if (t == 150 && r.index % 4 == 0) {
                r.god.setInvulnerable(false);
                Domains.wound(r.d);
            }
            if (t >= (Cast.of(id).law().equals("time") || Cast.of(id).law().equals("mind") ? 230 : 170)) {
                r.struck += r.d.struck;
                StringBuilder bad = new StringBuilder();
                if (r.d.struck == 0) {
                    bad.append("struck no one; ");
                }
                for (LivingEntity g : r.golems) {
                    if (g.isAlive() && g.position().distanceTo(r.at.getCenter()) > Domains.RADIUS + 3) {
                        bad.append("a golem got out; ");
                    }
                }
                if (r.index % 4 == 0 != r.d.over()) {
                    bad.append(r.d.over() ? "fell of itself; " : "did not break; ");
                }
                if (bad.length() > 0) {
                    r.failed.add(id + ": " + bad);
                } else {
                    r.ok++;
                }
                next(r);
            }
        } catch (RuntimeException ex) {
            Domains.LOG.error("DOMAIN test {}", r.index, ex);
            r.failed.add(r.index + ": " + ex);
            next(r);
        }
    }

    private static void next(Run r) {
        for (Mob m : new Mob[] {r.god, r.other}) {
            if (m != null) {
                m.discard();
            }
        }
        r.god = r.other = null;
        r.d = r.e = null;
        r.index++;
        r.since = r.level.getGameTime();
    }

    private static void end(Run r) {
        r.golems.forEach(IronGolem::discard);
        boolean same = sum(r) == r.ground;
        if (!same) {
            r.failed.add("the ground is changed");
        }
        r.forced.forEach(p -> r.level.setChunkForced(p.x, p.z, false));
        run = null;
        Domains.LOG.info("DOMAIN-RESULT {\"gods\":{},\"ok\":{},\"struck\":{},\"opened\":{},\"broken\":{},\"clashes\":{},\"ticks\":{},\"failed\":\"{}\",\"pass\":{}}", r.ids.size(), r.ok, r.struck, Domains.opened, Domains.broken, Domains.clashes,
            r.level.getGameTime() - r.began, String.join("; ", r.failed).replace('"', '\''), r.failed.isEmpty());
        resultLogged = true;
    }
}
