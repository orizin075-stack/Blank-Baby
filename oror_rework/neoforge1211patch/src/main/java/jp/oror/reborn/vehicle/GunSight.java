package jp.oror.reborn.vehicle;

import java.util.Comparator;
import java.util.List;
import jp.oror.reborn.combat.Sides;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * (r113, the forts' check: two of the illagers' fortress' field guns fired not one round in a minute, their mark in plain
 * sight: a golem stood at the foot of the wall under them, was the nearest, and was theirs till it died) A gun that stays
 * where it is cannot go round the wall its enemy stands behind. When it has had no line to him, or he is under its barrel, for three seconds it takes
 * the nearest enemy it can hit, for ten seconds or while it can; when there is none it keeps the one it has.
 */
final class GunSight {
    /** Seconds without a line before it looks for another, the ticks it keeps to him, how many of the nearest it tries. */
    private static final int BLIND = 3, KEEP = 200, TRIES = 24;

    private GunSight() {
    }

    static LivingEntity sighted(Entity v, CompoundTag p, LivingEntity held, double reach, double high) {
        if (!(v.level() instanceof ServerLevel level)) {
            return held;
        }
        long now = level.getGameTime();
        boolean look = v.tickCount % 20 == 7;
        if (p.hasUUID("SightOn")) {
            if (now < p.getLong("SightUntil") && level.getEntity(p.getUUID("SightOn")) instanceof LivingEntity other && fit(v, p, other, reach, high)
                && (!look || hits(v, other))) {
                return other;
            }
            p.remove("SightOn");
            p.remove("SightUntil");
        }
        if (!look) {
            return held;
        }
        if (hits(v, held)) {
            p.putInt("Blind", 0);
            return held;
        }
        int blind = p.getInt("Blind") + 1;
        p.putInt("Blind", blind >= BLIND ? 0 : blind);
        if (blind < BLIND) {
            return held;
        }
        List<LivingEntity> near = level.getEntitiesOfClass(LivingEntity.class, v.getBoundingBox().inflate(reach, high, reach),
            l -> l != held && fit(v, p, l, reach, high) && !RoyalPilots.buried(l));
        near.sort(Comparator.comparingDouble(l -> l.distanceToSqr(v)));
        for (int i = 0; i < near.size() && i < TRIES; i++) {
            LivingEntity l = near.get(i);
            if (hits(v, l)) {
                p.putUUID("SightOn", l.getUUID());
                p.putLong("SightUntil", now + KEEP);
                return l;
            }
        }
        return held;
    }

    /** A line to him, and within what the barrel goes down and up to (Superb Warfare's TurretPitchRange, two degrees over). */
    private static boolean hits(Entity v, LivingEntity l) {
        if (!RoyalPilots.lineOfFire(v, l)) {
            return false;
        }
        Vec3 d = l.getBoundingBox().getCenter().subtract(v.position().add(0, v.getBbHeight() * 0.85, 0));
        double up = Math.toDegrees(Math.atan2(d.y, d.horizontalDistance()));
        return switch (Supply.kind(v)) {
            case "bl_132" -> up > -7;
            case "mle_1934" -> up > -7 && up < 32;
            case "mk_42" -> up > -17;
            case "tow" -> up > -42 && up < 42;
            default -> true;
        };
    }

    private static boolean fit(Entity v, CompoundTag p, LivingEntity l, double reach, double high) {
        return l.isAlive() && l.getVehicle() != v && Math.abs(l.getX() - v.getX()) <= reach && Math.abs(l.getZ() - v.getZ()) <= reach
            && Math.abs(l.getY() - v.getY()) <= high && FortArms.foe(p, l)
            && v.getPassengers().stream().noneMatch(r -> r instanceof LivingEntity lr && Sides.friends(lr, l));
    }
}
