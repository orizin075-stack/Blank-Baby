package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import jp.oror.reborn.waza.Waza;
import jp.oror.reborn.waza.WazaEngine;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * CI check "metroarts" (/oror metroartstest, METRO-ARTS-RESULT): each of the eight in his own hall runs each of his thirty techniques at one who stands still: does each run to its end, and does each that is a blow reach him?
 * Then they fight as they please for half a minute; then each is brought down: does he leave what he should, and does his city know of it?
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroArtsTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    public static volatile boolean resultLogged;
    private static List<One> run;
    private static int since;
    private static final List<String> FAILED = new ArrayList<>();
    private static long spent, worst;
    private static int counted;

    private static final class One {
        MetroBoss.Who who;
        ServerLevel l;
        int[] h;
        MetroBoss b;
        Mob foe;
        int n, rest, landed, blows, stage;
        WazaEngine.Cast cast;
        final List<String> missed = new ArrayList<>(), chosen = new ArrayList<>();
        WazaEngine.Cast seen;
    }

    private MetroArtsTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("metroartstest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new ArrayList<>();
            FAILED.clear();
            resultLogged = false;
            since = 0;
            for (MetroBoss.Who w : MetroBoss.ALL.values()) {
                One o = new One();
                o.who = w;
                o.l = w.city().level(c.getSource().getServer());
                o.h = MetroFight.hall(((MetroGenerator) o.l.getChunkSource().getGenerator()).plan(), w.role());
                force(o, true);
                run.add(o);
            }
            return 1;
        })));
    }

    private static void force(One o, boolean on) {
        for (int x = -3; x <= 3; x++) {
            for (int z = -3; z <= 3; z++) {
                o.l.setChunkForced((o.h[0] >> 4) + x, (o.h[2] >> 4) + z, on);
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (run == null) {
            return;
        }
        since++;
        if (since < 60) {
            return;
        }
        if (since > 100) {
            long took = e.getServer().getTickTimesNanos()[e.getServer().getTickCount() % 100];
            spent += took;
            worst = Math.max(worst, took);
            counted++;
        }
        boolean busy = false;
        for (One o : run) {
            try {
                busy |= step(o);
            } catch (RuntimeException ex) {
                LOG.error("METRO-ARTS " + o.who.id(), ex);
                FAILED.add(o.who.id() + " " + ex.toString().replace('"', '\''));
                o.stage = 9;
            }
        }
        if (!busy || since > 9000) {
            if (busy) {
                FAILED.add("not done in time");
            }
            run.forEach(o -> force(o, false));
            run = null;
            LOG.info(String.format(Locale.ROOT, "METRO-ARTS-RESULT {\"failed\":\"%s\",\"ticks\":%d,\"msTick\":%.1f,\"msWorst\":%.0f,\"pass\":%b}", String.join("; ", FAILED), since, spent / 1.0E6 / Math.max(1, counted), worst / 1.0E6, FAILED.isEmpty()));
            resultLogged = true;
        }
    }

    private static boolean step(One o) {
        switch (o.stage) {
            case 0 -> {
                o.b = MetroFight.call(o.l, o.who, o.h, null);
                o.b.told = true;
                o.b.teleportTo(o.h[0] + .5, o.h[1] + .1, o.h[2] + (o.who.id().equals("luck_king") ? 28 : 12) + .5);
                o.foe = EntityType.IRON_GOLEM.create(o.l);
                o.foe.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1.0E6);
                o.foe.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
                o.foe.setHealth(1.0E6F);
                o.foe.setNoAi(true);
                o.foe.setPersistenceRequired();
                o.foe.addTag("oror_metro_foe");
                stand(o, 4);
                o.l.addFreshEntity(o.foe);
                o.rest = 20;
                o.stage = 1;
            }
            case 1 -> {                                                 // the thirty, one after another
                if (o.cast != null) {
                    WazaEngine.drive(o.b, false);
                    if (!o.cast.ended) {
                        return true;
                    }
                    told(o);
                    o.cast = null;
                    o.rest = 12;
                }
                if (o.rest-- > 0) {
                    return true;
                }
                if (o.n >= 30) {
                    LOG.info(String.format(Locale.ROOT, "METRO-ARTS {\"who\":\"%s\",\"done\":%d,\"blows\":%d,\"landed\":%d,\"missed\":\"%s\"}", o.who.id(), o.n, o.blows, o.landed, String.join(", ", o.missed)));
                    if (o.missed.size() > 3) {
                        FAILED.add(o.who.id() + ": " + o.missed.size() + " of " + o.blows + " blows reach nobody");
                    }
                    o.stage = 2;
                    o.rest = 600;
                    o.b.told = false;
                    o.b.setTarget(o.foe);
                    return true;
                }
                Waza w = Waza.of(o.who.id(), ++o.n);
                o.b.setHealth(o.b.getMaxHealth());
                o.b.teleportTo(o.h[0] + .5, o.h[1] + .1, o.h[2] + (o.who.id().equals("luck_king") ? 28 : 12) + .5);
                stand(o, w.behaviour() == Waza.Behaviour.MELEE ? Math.min(3 + o.who.wide(), w.range() * .7) : Math.min(8, w.range() * .5));
                o.b.setTarget(o.foe);
                o.b.lookAt(o.foe, 360, 360);
                o.cast = WazaEngine.start(o.b, w, o.foe, true);
            }
            case 2 -> {                                                 // as he pleases
                WazaEngine.Cast c = WazaEngine.current(o.b);
                if (c != null && c != o.seen) {
                    o.seen = c;
                    o.chosen.add(c.w.name());
                }
                if (o.b.tickCount % 40 == 0) {                          // (about the middle of the hall: he would else be led out of the land that is awake)
                    double q = o.b.tickCount / 40 * 1.3;
                    BlockPos to = MetroTaboo.spot(o.l, o.h, q, .25);
                    o.foe.moveTo(to.getX() + .5, to.getY(), to.getZ() + .5);
                    o.foe.removeAllEffects();
                }
                if (o.rest-- > 0) {
                    return true;
                }
                double off = Math.hypot(o.b.getX() - o.h[0], o.b.getZ() - o.h[2]);
                LOG.info(String.format(Locale.ROOT, "METRO-DUEL {\"who\":\"%s\",\"techniques\":%d,\"kinds\":%d,\"fromMiddle\":%.0f,\"first\":\"%s\"}", o.who.id(), o.chosen.size(), new java.util.HashSet<>(o.chosen).size(), off, String.join(", ", o.chosen.subList(0, Math.min(8, o.chosen.size())))));
                if (o.chosen.size() < 5) {
                    FAILED.add(o.who.id() + " used only " + o.chosen.size() + " techniques in half a minute");
                }
                o.b.setHealth(o.b.getMaxHealth() * .6F);
                o.rest = 30;
                o.stage = 3;
            }
            case 3 -> {                                                 // brought down
                if (o.rest-- > 0) {
                    return true;
                }
                if (o.b.measure() != 1) {
                    FAILED.add(o.who.id() + " is in measure " + o.b.measure() + " at six tenths of his life");
                }
                o.b.setHealth(1);
                o.b.hurt(o.l.damageSources().genericKill(), 1.0E9F);
                o.rest = 30;
                o.stage = 4;
            }
            case 4 -> {
                if (o.rest-- > 0) {
                    return true;
                }
                int left = o.l.getEntitiesOfClass(ItemEntity.class, o.b.getBoundingBox().inflate(40)).size();
                long down = MetroLaw.of(o.l).file(MetroLife.CITY).getLong("Down_" + o.who.id());
                LOG.info("METRO-FALL {\"who\":\"{}\",\"left\":{},\"rests\":{}}", o.who.id(), left, down - o.l.getGameTime());
                if (left < 5 || down <= o.l.getGameTime()) {
                    FAILED.add(o.who.id() + " left " + left + " things, rests " + (down - o.l.getGameTime()));
                }
                o.l.getEntitiesOfClass(ItemEntity.class, o.b.getBoundingBox().inflate(40)).forEach(net.minecraft.world.entity.Entity::discard);
                MetroLaw.of(o.l).file(MetroLife.CITY).remove("Down_" + o.who.id());
                o.foe.discard();
                o.stage = 9;
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    private static void stand(One o, double d) {
        Vec3 b = o.b.position();
        o.foe.moveTo(b.x + d, o.h[1] + .1, b.z, 90, 0);
        o.foe.setDeltaMovement(Vec3.ZERO);
        o.foe.removeAllEffects();
    }

    private static void told(One o) {
        Waza w = o.cast.w;
        switch (w.behaviour()) {
            case MELEE, PROJECTILE, BEAM, FIELD, SONG -> {
                o.blows++;
                if (o.cast.landed > 0) {
                    o.landed++;
                } else {
                    o.missed.add(w.n() + " " + w.name() + " " + o.cast.notes);
                }
            }
            default -> {
            }
        }
    }
}
