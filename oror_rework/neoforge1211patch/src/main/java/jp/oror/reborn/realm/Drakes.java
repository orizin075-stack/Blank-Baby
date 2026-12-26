package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import jp.oror.reborn.raid.WildRaid;
import jp.oror.reborn.vehicle.RoyalPilots;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/** (r114, the user: "今だったら城の裏手からドラゴン何体かやってきたら結構ヤバいでしょ") The check of it (castledrake): four grown wild dragons come at a castle from behind, over its back wall; who shoots them, how soon, and what they get done. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class Drakes {
    static final String TAG = "oror_drake";
    private static final int LIMIT = 4800, STANDS = 62;
    private static final Object[][] WHO = {{"iceandfire:fire_dragon", 100}, {"iceandfire:ice_dragon", 100}, {"iceandfire:lightning_dragon", 90}, {"iceandfire:fire_dragon", 80}};
    static Drakes now;

    final CastleWar.Castle c;
    final long since;
    final List<Mob> beasts = new ArrayList<>();
    final Map<String, Double> dealt = new TreeMap<>();
    final Map<String, Integer> lost = new TreeMap<>(), slayers = new TreeMap<>();
    final int men, guns;
    long firstHit = -1, firstDown = -1, firstLoss = -1, t0;
    double ms, most;
    int n;

    private Drakes(CastleWar.Castle c, long now) {
        this.c = c;
        this.since = now;
        this.men = c.men.size();
        this.guns = guns(c);
    }

    static int guns(CastleWar.Castle c) {
        return c.l.getEntitiesOfClass(Entity.class, c.all.inflate(4), x -> x.isAlive() && x.getTags().contains(RoyalPilots.CREWED)).size();
    }

    static Drakes begin(CastleWar.Castle c, long now) {
        Drakes d = new Drakes(c, now);
        double deep = (c.out.getAxis() == net.minecraft.core.Direction.Axis.X ? c.lot.w : c.lot.d) / 2.0;
        BlockPos m = c.lot.middle();
        for (int i = 0; i < WHO.length; i++) {
            EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.parse((String) WHO[i][0])).orElse(null);
            if (t == null || !(t.create(c.l) instanceof Mob b)) {
                continue;
            }
            double side = (i - 1.5) * 26, x = m.getX() - c.out.getStepX() * (deep + STANDS) + c.out.getStepZ() * side, z = m.getZ() - c.out.getStepZ() * (deep + STANDS) + c.out.getStepX() * side;
            b.moveTo(x, m.getY() + 50, z, c.out.toYRot(), 0);
            b.finalizeSpawn(c.l, c.l.getCurrentDifficultyAt(b.blockPosition()), MobSpawnType.EVENT, null);
            WildRaid.call(b, "setAgeInDays", int.class, WHO[i][1]);
            WildRaid.call(b, "growDragon", int.class, 0);
            WildRaid.call(b, "setHovering", boolean.class, true);
            WildRaid.call(b, "setFlying", boolean.class, true);
            b.setHealth(b.getMaxHealth());
            b.setPersistenceRequired();
            b.addTag(TAG);
            if (c.l.addFreshEntity(b)) {
                d.beasts.add(b);
            }
        }
        Drakes.now = d;
        CastleWar.LOG.info("DRAKES-COME {\"style\":\"{}\",\"beasts\":{},\"life\":{},\"men\":{},\"guns\":{}}", Style.of(c.r).id(), d.beasts.size(), (int) d.beasts.stream().mapToDouble(Mob::getHealth).sum(), d.men, d.guns);
        return d;
    }

    /** What came of it, when it is over; null while it goes on. */
    String step(long at) {
        long nano = System.nanoTime();
        if (t0 != 0) {
            double took = (nano - t0) / 1e6;
            ms += Math.min(took, 1000);
            n++;
        }
        t0 = nano;
        BlockPos m = c.lot.middle();
        for (Mob b : beasts) {
            if (!WildRaid.up(b)) {
                continue;
            }
            double d = Math.hypot(b.getX() - m.getX(), b.getZ() - m.getZ());
            if (d > Math.max(c.lot.w, c.lot.d) / 2.0 + 14) {                // to the castle, whoever shoots: over its wall
                b.setTarget(null);
                try {
                    Object f = b.getClass().getField("flightManager").get(b);
                    f.getClass().getMethod("setFlightTarget", Vec3.class).invoke(f, new Vec3(m.getX() + .5, m.getY() + 46, m.getZ() + .5));
                } catch (ReflectiveOperationException ex) {
                    if (at % 400 == 0) {
                        CastleWar.LOG.warn("DRAKES flight {}", ex.toString());
                    }
                }
                if ((at - since) % 10 == 0) {
                    WildRaid.call(b, "setHovering", boolean.class, b.onGround());
                    if (b.onGround()) {
                        b.setDeltaMovement(b.getDeltaMovement().add(0, .9, 0));
                    }
                    WildRaid.call(b, "setFlying", boolean.class, true);
                }
            } else if ((at - since) % 40 == 0 && (b.getTarget() == null || !b.getTarget().isAlive())) {
                c.men.stream().filter(x -> x.isAlive() && c.l.canSeeSky(x.blockPosition().above())).min(java.util.Comparator.comparingDouble(x -> x.distanceToSqr(b))).ifPresent(b::setTarget);
            }
        }
        if ((at - since) % 200 == 0) {
            StringBuilder s = new StringBuilder();
            for (Mob b : beasts) {
                s.append(String.format(Locale.ROOT, " %s %.0f/%.0f @%.0f y%.0f", EntityType.getKey(b.getType()).getPath(), WildRaid.up(b) ? b.getHealth() : 0, b.getMaxHealth(), Math.hypot(b.getX() - m.getX(), b.getZ() - m.getZ()), b.getY() - m.getY()));
            }
            CastleWar.LOG.info("DRAKES-STEP {\"style\":\"{}\",\"t\":{},\"beasts\":\"{}\",\"men\":{},\"war\":{}}", Style.of(c.r).id(), (at - since) / 20, s.toString().trim(), c.men.stream().filter(LivingEntity::isAlive).count(), c.war);
        }
        int left = (int) beasts.stream().filter(WildRaid::up).count();
        if (left > 0 && at - since < LIMIT) {
            return null;
        }
        Drakes.now = null;
        int menLeft = (int) c.l.getEntitiesOfClass(Mob.class, c.all.inflate(16), x -> x.isAlive() && c.mine(x)).size(), gunsLeft = guns(c);
        beasts.forEach(Entity::discard);
        Map<String, Long> by = new TreeMap<>();
        dealt.forEach((k, v) -> by.put(k, Math.round(v)));
        String out = String.format(Locale.ROOT, "{\"style\":\"%s\",\"beasts\":%d,\"left\":%d,\"seconds\":%d,\"firstHit\":%d,\"firstDown\":%d,\"firstLoss\":%d,\"men\":\"%d of %d\",\"guns\":\"%d of %d\",\"lost\":\"%s\",\"dealt\":\"%s\",\"slayers\":\"%s\",\"msAvg\":%.1f}",
            Style.of(c.r).id(), beasts.size(), left, (at - since) / 20, firstHit / 20, firstDown / 20, firstLoss / 20, menLeft, men, gunsLeft, guns, lost, by, slayers, n == 0 ? 0 : ms / n);
        CastleWar.LOG.info("DRAKES {}", out);
        // (what is asked is whether the castle holds: its men and guns stand and most of those who came are down. One that has gone to sit in a wood two hundred blocks off is no longer at the castle.)
        return beasts.size() < 3 ? "no dragons" : left * 2 > beasts.size() ? left + " of " + beasts.size() + " dragons left after " + LIMIT / 20 + " s" : menLeft * 4 < men * 3 ? "only " + menLeft + " men of " + men + " left" : gunsLeft * 4 < guns * 3 ? "only " + gunsLeft + " guns of " + guns + " left" : "";
    }

    private static String who(DamageSource s) {
        Entity a = s.getEntity();
        Entity v = a == null ? null : a.getVehicle();
        return a == null ? s.getMsgId() : EntityType.getKey(a.getType()).getPath() + (v == null ? "" : "@" + EntityType.getKey(v.getType()).getPath());
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void hurt(LivingDamageEvent.Post e) {
        Drakes d = now;
        if (d != null && e.getEntity().getTags().contains(TAG) && !(e.getSource().getEntity() != null && e.getSource().getEntity().getTags().contains(TAG))) {
            d.dealt.merge(who(e.getSource()), (double) e.getNewDamage(), Double::sum);
            if (d.firstHit < 0) {
                d.firstHit = d.c.l.getGameTime() - d.since;
            }
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        Drakes d = now;
        if (d == null || e.getEntity().level() != d.c.l) {
            return;
        }
        long t = d.c.l.getGameTime() - d.since;
        if (e.getEntity().getTags().contains(TAG)) {
            d.slayers.merge(who(e.getSource()), 1, Integer::sum);
            d.firstDown = d.firstDown < 0 ? t : d.firstDown;
        } else if (d.c.all.inflate(16).contains(e.getEntity().position())) {
            d.lost.merge(EntityType.getKey(e.getEntity().getType()).getPath() + " by " + e.getSource().getMsgId(), 1, Integer::sum);
            d.firstLoss = d.firstLoss < 0 ? t : d.firstLoss;
        }
    }
}
