package jp.oror.reborn.raid;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "王都に野生の火竜とか複数体外部から襲撃させて防衛できるか知りたい") Wild beasts come at the capital from outside its walls:
 * /oror wildraid start [1-3] (an operator, anywhere): 1 three grown fire dragons, 2 six dragons of all three kinds, old ones
 * among them, 3 five of the oldest fire dragons with cyclopes on the ground. They are the wild ones Ice and Fire makes, no
 * stronger and no weaker; they are only shown the way: flown over the walls (left to themselves they came down on the farms
 * outside and ate the cattle), and there the nearest resident is their prey. What the
 * capital did about it is told at the end: who fell, who struck, how long it took. It never happens of itself.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WildRaid {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static final int LIMIT = 7200;
    /** Blocks from the castle: the town's third wall stands at about 335, the beasts come from beyond it; whom they may prey on. */
    private static final int WALL = 335, OUT = 430, TOWN = 340;
    /** kind, how many, the age in days (a dragon's stage: 25 a stage, the fifth from 100). */
    private static final Object[][][] WAVES = {
        {{"iceandfire:fire_dragon", 3, 80}},
        {{"iceandfire:fire_dragon", 3, 100}, {"iceandfire:ice_dragon", 2, 90}, {"iceandfire:lightning_dragon", 1, 90}},
        {{"iceandfire:fire_dragon", 5, 125}, {"iceandfire:cyclops", 4, 0}},          // no trolls: the day turns them to stone
    };
    public static volatile Raid now;
    /** The last raid's account (the check reads it). */
    public static volatile String last = "";

    private WildRaid() {
    }

    public static final class Raid {
        public ServerLevel level;
        public BlockPos middle;
        public int wave, peak;
        public long since;
        public final List<Mob> beasts = new ArrayList<>();
        /** Those that have reached the town and fight as they will. */
        final java.util.Set<UUID> come = new java.util.HashSet<>();
        final Map<UUID, Float> life = new java.util.HashMap<>();
        /** Since when a dragon has fought before the walls (or, on its way over them, until when). */
        final Map<UUID, Long> stood = new java.util.HashMap<>();
        public final Map<String, Integer> fallen = new TreeMap<>(), slain = new TreeMap<>(), slayers = new TreeMap<>();
        public final Map<String, Double> dealt = new TreeMap<>();
        public double nearest = 1e9, hurt;
        public long firstHit = -1, firstLoss = -1, firstDown = -1;
        public int before, kingBefore;
        CommandSourceStack asked;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("wildraid").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").executes(c -> begin(c.getSource(), 1)).then(Commands.argument("wave", IntegerArgumentType.integer(1, WAVES.length))
                .executes(c -> begin(c.getSource(), IntegerArgumentType.getInteger(c, "wave")))))
            .then(Commands.literal("stop").executes(c -> {
                if (now != null) {
                    end(now, "止めた");
                }
                return 1;
            }))));
    }

    private static int begin(CommandSourceStack s, int wave) {
        Raid r = begin(s.getServer().overworld(), wave);
        if (r == null) {
            s.sendFailure(Component.literal(now != null ? "もう襲撃が続いています（/oror wildraid stop で止まります）" : "王都がまだ見つかっていないか、Ice and Fire がありません"));
            return 0;
        }
        r.asked = s;
        s.sendSuccess(() -> Component.literal("§c野生の竜の群れが王都へ向かっている——" + r.beasts.size() + "体"), true);
        return r.beasts.size();
    }

    public static Raid begin(ServerLevel level, int wave) {
        CitadelSites.Site site = CitadelSites.capital();
        if (now != null || site == null) {
            return null;
        }
        Raid r = new Raid();
        r.level = level;
        r.middle = site.center();
        r.wave = wave;
        r.since = level.getGameTime();
        r.before = people(r).size();
        r.kingBefore = kings(r);
        int n = 0, all = 0;
        for (Object[] k : WAVES[wave - 1]) {
            all += (Integer) k[1];
        }
        for (Object[] k : WAVES[wave - 1]) {
            EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.parse((String) k[0])).orElse(null);
            for (int i = 0; t != null && i < (Integer) k[1]; i++, n++) {
                int age = (Integer) k[2];
                double a = age > 0 ? Math.PI * 2 * n / all + 0.4 : Math.PI / 2 * (n % 4) + 0.02;          // on foot: up the roads to the four gates
                int x = r.middle.getX() + (int) (Math.cos(a) * OUT), z = r.middle.getZ() + (int) (Math.sin(a) * OUT);
                level.getChunk(x >> 4, z >> 4);
                wake(level, new BlockPos(x, 64, z));
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                if (!(t.create(level) instanceof Mob m)) {
                    continue;
                }
                m.moveTo(x + 0.5, y + (age > 0 ? 30 : 1), z + 0.5, (float) Math.toDegrees(a) + 90F, 0F);
                m.finalizeSpawn(level, level.getCurrentDifficultyAt(m.blockPosition()), MobSpawnType.EVENT, null);
                if (age > 0) {
                    call(m, "setAgeInDays", int.class, age);
                    call(m, "growDragon", int.class, 0);                                   // its life and its strength reckoned from that age
                    call(m, "setHovering", boolean.class, true);
                    call(m, "setFlying", boolean.class, true);
                    m.setHealth(m.getMaxHealth());
                }
                m.setPersistenceRequired();
                m.addTag("oror_wildraid");
                if (level.addFreshEntity(m)) {
                    r.beasts.add(m);
                    r.life.put(m.getUUID(), m.getHealth());
                }
            }
        }
        if (r.beasts.isEmpty()) {
            return null;
        }
        now = r;
        LOG.info("WILD-RAID-START {\"wave\":{},\"beasts\":\"{}\",\"life\":{},\"people\":{},\"kings\":{}}", wave, names(r), (int) r.life.values().stream().mapToDouble(f -> f).sum(), r.before, r.kingBefore);
        return r;
    }

    private static void call(Object o, String name, Class<?> type, Object value) {
        try {
            Method m = o.getClass().getMethod(name, type);
            m.invoke(o, value);
        } catch (ReflectiveOperationException ex) {
            LOG.warn("WILD-RAID {} {}", name, ex.toString());
        }
    }

    /** The world about a beast moves though no player is near. */
    private static void wake(ServerLevel l, BlockPos p) {
        l.getChunkSource().addRegionTicket(net.minecraft.server.level.TicketType.PORTAL, new net.minecraft.world.level.ChunkPos(p), 6, p);
    }

    /** Still on its feet: a slain dragon lies there and says it is alive. */
    public static boolean up(Mob b) {
        return !b.isRemoved() && b.getHealth() > 0F;
    }

    private static boolean dragon(Mob b) {
        return EntityType.getKey(b.getType()).getPath().endsWith("_dragon");
    }

    /** On the way to the town: a dragon keeps to the air and to its course, a beast on foot goes on step by step. */
    private static void lead(Raid r, Mob b, double d, long age) {
        double mx = r.middle.getX() + 0.5, mz = r.middle.getZ() + 0.5;
        if (dragon(b)) {
            if (b.getTarget() != null) {
                b.setTarget(null);
            }
            try {
                Object f = b.getClass().getField("flightManager").get(b);
                f.getClass().getMethod("setFlightTarget", net.minecraft.world.phys.Vec3.class).invoke(f, new net.minecraft.world.phys.Vec3(mx, r.middle.getY() + 50, mz));
            } catch (ReflectiveOperationException ex) {
                if (age % 200 == 0) {
                    LOG.warn("WILD-RAID flight {}", ex.toString());
                }
            }
            if (age % 10 == 0) {
                // from the ground it must first rise: hovering, with a beat of its wings
                call(b, "setHovering", boolean.class, b.onGround());
                if (b.onGround()) {
                    b.setDeltaMovement(b.getDeltaMovement().add(0, 0.9, 0));
                }
                call(b, "setFlying", boolean.class, true);
            }
        } else if (age % 20 == 0 && (b.getTarget() == null || b.getTarget().distanceToSqr(b) > 24 * 24)) {
            double k = Math.min(1, 24 / Math.max(1, d)), x = b.getX() + (mx - b.getX()) * k, z = b.getZ() + (mz - b.getZ()) * k;
            b.getNavigation().moveTo(x, r.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(x), (int) Math.floor(z)), z, 1.1);
        }
    }

    private static String names(Raid r) {
        Map<String, Integer> m = new TreeMap<>();
        r.beasts.forEach(b -> m.merge(EntityType.getKey(b.getType()).getPath(), 1, Integer::sum));
        return m.toString();
    }

    public static List<LivingEntity> people(Raid r) {
        return GodInvasion.residents(r.level, r.middle, TOWN);
    }

    private static int kings(Raid r) {
        return (int) people(r).stream().filter(x -> x instanceof RoyalMob m && m.role() == RoyalRole.KING).count();
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Raid r = now;
        if (r == null) {
            return;
        }
        long age = r.level.getGameTime() - r.since;
        List<LivingEntity> prey = null;
        for (Mob b : r.beasts) {
            if (!up(b)) {
                continue;
            }
            double d = Math.hypot(b.getX() - r.middle.getX(), b.getZ() - r.middle.getZ());
            r.nearest = Math.min(r.nearest, d);
            if (age % 100 == 0) {
                wake(r.level, b.blockPosition());
            }
            // (r113) the walls hold against a dragon now: one hurt before them fought from the ground outside for ever, out of every gun's sight. It fights
            // back where it stands for ten seconds at most and then takes wing over the wall
            boolean outside = dragon(b) && d > WALL - 30;
            if (outside && r.come.contains(b.getUUID()) && age - r.stood.getOrDefault(b.getUUID(), age) > 200) {
                r.come.remove(b.getUUID());
                r.stood.put(b.getUUID(), age + 400);                                    // on its way for as long as it takes, whoever shoots
                LOG.info("WILD-RAID-WING {\"t\":{},\"who\":\"{}\",\"at\":{}}", age, EntityType.getKey(b.getType()).getPath(), (int) d);
            }
            boolean underway = outside && r.stood.getOrDefault(b.getUUID(), -1L) > age;
            if (d < WALL - 90 || !underway && d < WALL + 40 && b.getLastHurtByMob() != null && b.tickCount - b.getLastHurtByMobTimestamp() < 60) {
                if (!r.come.contains(b.getUUID())) {
                    r.stood.put(b.getUUID(), age);
                }
                if (r.come.add(b.getUUID())) {
                    LOG.info("WILD-RAID-COME {\"t\":{},\"who\":\"{}\",\"at\":{}}", age, EntityType.getKey(b.getType()).getPath(), (int) d);
                }
            } else if (d > WALL + 60) {
                r.come.remove(b.getUUID());
            }
            if (!r.come.contains(b.getUUID())) {
                lead(r, b, d, age);
            } else if (age % 40 == 0) {
                if (prey == null) {
                    prey = people(r);
                }
                LivingEntity t = b.getTarget();
                if (t == null || !t.isAlive() || !(prey.contains(t) || t instanceof net.minecraft.world.entity.player.Player)) {
                    // the nearest who stands under the sky: what a dragon coming over the wall would see first
                    prey.stream().filter(p -> r.level.canSeeSky(p.blockPosition().above())).min(java.util.Comparator.comparingDouble(p -> p.distanceToSqr(b))).ifPresent(b::setTarget);
                }
                // the alarm is raised (as when a god comes): who can fight and stands near turns on it
                for (LivingEntity x : GodInvasion.residents(r.level, b.blockPosition(), 64)) {
                    if (x instanceof Mob m && GodInvasion.defender(m) && !m.isNoAi() && (m.getTarget() == null || !m.getTarget().isAlive() || m.getTarget().getHealth() <= 0F) && m.canAttack(b)) {
                        m.setTarget(b);
                    }
                }
            }
        }
        if (age % 200 == 0) {
            StringBuilder s = new StringBuilder();
            for (Mob b : r.beasts) {
                s.append(String.format(Locale.ROOT, "%s%s %.0f/%.0f @%.0f y%.0f", s.isEmpty() ? "" : "; ", EntityType.getKey(b.getType()).getPath(), up(b) ? b.getHealth() : 0, b.getMaxHealth(),
                    Math.hypot(b.getX() - r.middle.getX(), b.getZ() - r.middle.getZ()), b.getY()));
            }
            int on = (int) people(r).stream().filter(p -> p instanceof Mob m && m.getTarget() != null && m.getTarget().getTags().contains("oror_wildraid")).count();
            r.peak = Math.max(r.peak, on);
            LOG.info("WILD-RAID-STEP {\"t\":{},\"beasts\":\"{}\",\"aimedAtBy\":{},\"fallen\":\"{}\"}", age, s, on, r.fallen);
        }
        if (r.beasts.stream().noneMatch(WildRaid::up)) {
            end(r, "すべて倒した");
        } else if (age >= LIMIT) {
            end(r, "時間切れ");
        }
    }

    private static void end(Raid r, String how) {
        now = null;
        long took = r.level.getGameTime() - r.since;
        int left = (int) r.beasts.stream().filter(WildRaid::up).count(), lost = r.fallen.values().stream().mapToInt(Integer::intValue).sum();
        boolean held = left == 0 && kings(r) >= r.kingBefore;
        last = String.format(Locale.ROOT, "{\"wave\":%d,\"end\":\"%s\",\"held\":%b,\"ticks\":%d,\"beasts\":\"%s\",\"left\":%d,\"people\":%d,\"lost\":%d,\"fallen\":\"%s\",\"kingBefore\":%d,\"kingAfter\":%d,"
                + "\"nearest\":%.0f,\"firstHit\":%d,\"firstDown\":%d,\"firstLoss\":%d,\"aimedAtBy\":%d,\"slayers\":\"%s\",\"dealt\":\"%s\"}", r.wave, how, held, took, names(r), left, r.before, lost, r.fallen,
            r.kingBefore, kings(r), r.nearest, r.firstHit, r.firstDown, r.firstLoss, r.peak, r.slayers, round(r.dealt));
        LOG.info("WILD-RAID {}", last);
        for (Mob b : r.beasts) {
            if (up(b)) {
                b.discard();
            }
        }
        if (r.asked != null) {
            r.asked.sendSuccess(() -> Component.literal((held ? "§a王都は守りきった" : "§c王都は守りきれなかった") + "§r（" + how + "、" + took / 20 + "秒）倒した竜と獣 " + (r.beasts.size() - left) + "/" + r.beasts.size()
                + "、失った人 " + lost + "/" + r.before + "、国王 " + (kings(r) >= r.kingBefore ? "無事" : "倒れた")), true);
        }
    }

    private static Map<String, Long> round(Map<String, Double> m) {
        Map<String, Long> o = new TreeMap<>();
        m.forEach((k, v) -> o.put(k, Math.round(v)));
        return o;
    }

    private static String who(Entity a, net.minecraft.world.damagesource.DamageSource s) {
        if (a == null) {
            return s.getMsgId();
        }
        Entity v = a.getVehicle();
        return EntityType.getKey(a.getType()).getPath() + (v == null ? "" : "@" + EntityType.getKey(v.getType()).getPath());
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void hurt(LivingDamageEvent.Post e) {
        Raid r = now;
        if (r == null || !e.getEntity().getTags().contains("oror_wildraid")) {
            return;
        }
        Entity by = e.getSource().getEntity();
        if (by != null && by.getTags().contains("oror_wildraid")) {
            return;
        }
        r.hurt += e.getNewDamage();
        r.dealt.merge(who(by, e.getSource()), (double) e.getNewDamage(), Double::sum);
        if (r.firstHit < 0) {
            r.firstHit = r.level.getGameTime() - r.since;
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        Raid r = now;
        if (r == null || e.getEntity().level() != r.level) {
            return;
        }
        String name = EntityType.getKey(e.getEntity().getType()).getPath();
        if (e.getEntity().getTags().contains("oror_wildraid")) {
            r.slain.merge(name, 1, Integer::sum);
            r.slayers.merge(who(e.getSource().getEntity(), e.getSource()), 1, Integer::sum);
            if (r.firstDown < 0) {
                r.firstDown = r.level.getGameTime() - r.since;
            }
        } else if (RoyalMob.civilian(e.getEntity()) && e.getEntity().blockPosition().distSqr(r.middle) < 460 * 460) {
            r.fallen.merge(name, 1, Integer::sum);
            if (r.firstLoss < 0) {
                r.firstLoss = r.level.getGameTime() - r.since;
            }
        }
    }
}
