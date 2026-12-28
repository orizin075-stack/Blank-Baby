package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * CI check "metrotaboo" (/oror metrotabootest, METRO-TABOO-RESULT): in each of the eight halls each of its three taboos is broken, one after another: do the three things and the devices stand on free floor apart from one another, does
 * the rule do its harm to one who stands still, does each device do its work, does he fall (as often as the rule says) and leave the relic, and is nothing of it left in the hall?
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroTabooTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Metro");
    /** The rules whose danger has to reach one who only stands there. */
    private static final List<String> HARM = List.of("eg01", "ek01", "ek02", "pg01", "pk02", "m_end_general", "m_hell_general", "em03", "eg03", "ek03", "pm01", "pm03", "pg02", "gk03", "mg01", "mg02");
    public static volatile boolean resultLogged;
    private static List<One> run;
    private static int since;
    private static long spent, worst;
    private static final List<String> FAILED = new ArrayList<>();

    private static final class One {
        MetroBoss.Who who;
        ServerLevel l;
        int[] h;
        List<MetroTaboo.Rule> rules;
        int k, age, falls, worked;
        MetroTaboo.Fight f;
        Mob foe;
        float least;
        boolean done;
        String said = "";
    }

    private MetroTabooTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("metrotabootest").requires(s -> s.hasPermission(2)).executes(c -> {
            run = new ArrayList<>();
            FAILED.clear();
            resultLogged = false;
            since = 0;
            MetroTaboo.trial = true;
            for (MetroBoss.Who w : MetroBoss.ALL.values()) {
                One o = new One();
                o.who = w;
                o.l = w.city().level(c.getSource().getServer());
                o.h = MetroFight.hall(((MetroGenerator) o.l.getChunkSource().getGenerator()).plan(), w.role());
                o.rules = new ArrayList<>(MetroTaboo.of(w));
                o.rules.add(MetroTaboo.MANNERS.get(w.id()));
                force(o, true);
                run.add(o);
            }
            return 1;
        })));
    }

    private static void force(One o, boolean on) {
        for (int x = o.h[0] - o.h[3] >> 4; x <= o.h[0] + o.h[3] >> 4; x++) {
            for (int z = o.h[2] - o.h[4] >> 4; z <= o.h[2] + o.h[4] >> 4; z++) {
                o.l.setChunkForced(x, z, on);
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (run == null || ++since < 160) {
            return;
        }
        long took = e.getServer().getTickTimesNanos()[e.getServer().getTickCount() % 100];
        spent += took;
        worst = Math.max(worst, took);
        boolean busy = false;
        for (One o : run) {
            if (o.done) {
                continue;
            }
            try {
                step(o);
            } catch (RuntimeException ex) {
                LOG.error("METRO-TABOO " + o.who.id(), ex);
                FAILED.add(o.who.id() + " " + ex.toString().replace('"', '\''));
                o.done = true;
            }
            busy |= !o.done;
        }
        if (!busy || since > 9000) {
            if (busy) {
                FAILED.add("not done in time");
            }
            run.forEach(o -> force(o, false));
            run = null;
            MetroTaboo.trial = false;
            LOG.info(String.format(Locale.ROOT, "METRO-TABOO-RESULT {\"failed\":\"%s\",\"ticks\":%d,\"msTick\":%.1f,\"msWorst\":%.0f,\"pass\":%b}", String.join("; ", FAILED), since, spent / 1.0E6 / Math.max(1, since - 160), worst / 1.0E6, FAILED.isEmpty()));
            resultLogged = true;
        }
    }

    private static void step(One o) {
        if (o.f == null) {
            if (o.k >= o.rules.size()) {
                o.done = true;
                return;
            }
            if (o.k == 0) {
                apart(o, MetroTaboo.places(o.l, o.who, o.h), "things");
            }
            o.foe = EntityType.IRON_GOLEM.create(o.l);
            o.foe.getAttribute(Attributes.MAX_HEALTH).setBaseValue(4000);
            o.foe.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
            o.foe.setHealth(4000);
            o.foe.setNoAi(true);
            o.foe.setPersistenceRequired();
            o.foe.addTag("oror_metro_foe");
            boolean edge = List.of("em03", "pg02").contains(o.rules.get(o.k).id());
            BlockPos at = MetroTaboo.spot(o.l, o.h, 2.3, edge ? .9 : .3);
            o.foe.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5);
            o.l.addFreshEntity(o.foe);
            MetroTaboo.Rule rule = o.rules.get(o.k);
            o.f = rule.relic().isEmpty() ? MetroTaboo.met(o.l, o.who, o.h, MetroFight.call(o.l, o.who, o.h, null), null) : MetroTaboo.broken(o.l, o.who, o.h, rule, null);
            o.f.b.setTarget(o.foe);
            o.age = o.falls = o.worked = 0;
            o.said = "";
            apart(o, o.f.devices.stream().map(d -> d.at).toList(), "devices");
            return;
        }
        o.age++;
        MetroTaboo.Fight f = o.f;
        String id = f.r.id();
        int fight = switch (id) {
            case "em03", "pg02", "pm03" -> 900;                                // (the edge has a way to come)
            default -> 420;
        };
        if (o.age < fight) {
            if (!f.b.isAlive()) {
                bad(o, "he is gone after " + o.age);
                o.age = fight;
            }
            if (o.age % 90 == 80 && o.worked < f.devices.size()) {
                double was = f.reach;
                int parts = f.worked;
                MetroTaboo.work(f, f.devices.get(o.worked++), o.foe);
                boolean did = id.startsWith("m_") || f.quiet() || f.worked > parts || f.reach > was || id.equals("eg03") || o.foe.getDeltaMovement().y > 1;
                if (!did) {
                    bad(o, "device " + o.worked + " does nothing");
                }
            }
            if (o.foe.getHealth() < 1000) {
                o.foe.setHealth(4000);
                o.said += " again";
            }
            if (id.startsWith("m_") && o.age == 200) {                // (his measures: does his manner follow them?)
                f.b.setHealth(f.b.getMaxHealth() * .6F);
            }
            if (o.age == 230 && id.equals("m_end_king") && f.lives != 1 && f.worked == 0) {
                bad(o, "no veil at his second form");
            }
            if (o.age == fight - 1 && (id.equals("m_hell_king") || id.equals("m_hell_general")) && f.bodies.isEmpty()) {
                bad(o, "nobody came to him");
            }
            if (o.age == fight - 1) {
                o.least = o.foe.getHealth();
                if (HARM.contains(id) && o.least >= 4000 && o.said.isEmpty()) {
                    bad(o, "its danger never reached him");
                }
                int bodies = f.bodies.size();
                if ((id.equals("em01") || id.equals("eg02") || id.equals("pk01") || id.equals("pk03") || id.equals("mg03")) && bodies < 1) {
                    bad(o, "nobody stands with him");
                }
                o.said += " bodies " + bodies;
            }
            return;
        }
        if ((o.age - fight) % 12 == 0 && o.falls < 8) {                 // brought down, as often as it takes
            Entity b = f.b.isAlive() ? f.b : f.bodies.stream().filter(q -> q instanceof MetroBoss m && m.isAlive()).findFirst().orElse(null);
            if (id.equals("mg03") && !f.b.isAlive() && b == null || !id.equals("mg03") && !f.b.isAlive()) {
                return;
            }
            o.falls++;
            ((MetroBoss) b).setHealth(1);
            b.invulnerableTime = 0;
            b.hurt(o.l.damageSources().genericKill(), 1.0E9F);
            return;
        }
        if (o.age < fight + 130) {
            return;
        }
        AABB box = new AABB(o.h[0] - o.h[3] - 20, o.h[1] - 30, o.h[2] - o.h[4] - 20, o.h[0] + o.h[3] + 20, o.h[1] + 60, o.h[2] + o.h[4] + 20);
        List<ItemEntity> left = o.l.getEntitiesOfClass(ItemEntity.class, box);
        boolean manner = f.r.relic().isEmpty(), relic = manner || left.stream().anyMatch(i -> i.getItem().is(MetroRelic.ITEMS.get(id)));
        int shown = o.l.getEntitiesOfClass(Entity.class, box, q -> q.getTags().contains(MetroTaboo.SHOWN)).size(), men = o.l.getEntitiesOfClass(MetroBoss.class, box, Entity::isAlive).size(), helpers = o.l.getEntitiesOfClass(Mob.class, box, q -> q.getTags().contains(MetroLife.HELPER)).size();
        int falls = id.equals("pm02") ? 4 : id.equals("mg03") ? 3 : 1;
        if (!relic || shown > 0 || men > 0 || helpers > 0 || o.falls < falls || o.falls > falls + 2 || MetroTaboo.FIGHTS.containsValue(f)) {
            bad(o, "afterwards: relic " + relic + ", shown " + shown + ", great ones " + men + ", helpers " + helpers + ", falls " + o.falls + "/" + falls);
        }
        LOG.info(String.format(Locale.ROOT, "METRO-TABOO {\"id\":\"%s\",\"lost\":%.0f,\"devices\":%d,\"falls\":%d,\"relic\":%b,\"left\":%d,\"said\":\"%s\"}", id, 4000 - o.least, o.worked, o.falls, relic, left.size(), o.said.trim()));
        left.forEach(Entity::discard);
        o.foe.discard();
        MetroLaw.of(o.l).file(MetroLife.CITY).remove("Down_" + o.who.id());
        o.f = null;
        o.k++;
    }

    private static void bad(One o, String s) {
        FAILED.add((o.f == null ? o.who.id() : o.f.r.id()) + ": " + s);
    }

    private static void apart(One o, List<BlockPos> at, String what) {
        for (int i = 0; i < at.size(); i++) {
            BlockPos p = at.get(i);
            if (p.getX() == o.h[0] && p.getZ() == o.h[2]) {
                bad(o, "no free floor for " + what + " " + i);
            }
            for (int k = 0; k < i; k++) {
                if (p.closerThan(at.get(k), 5)) {
                    bad(o, what + " " + i + " and " + k + " stand together");
                }
            }
        }
    }
}
