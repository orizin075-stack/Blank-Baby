package jp.oror.reborn.safety;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (059) No entity moves more than 64 blocks in one step, nor by a vector that is not a number (SaneMoveMixin, at the
 * head of Entity.move). A move's collisions are sought over the whole box it sweeps, a chunk lookup a column: the
 * thirteenth CI run's server froze in one (a vex in an Epic Fight attack's motion, its step sweeping chunk after chunk),
 * the kind of stall that makes a world "heavy" at random. A real step is never near the cap; teleports do not move.
 */
public final class SaneMoves {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Safety");
    private static final double MAX = 64.0;
    /** (r108) a living thing's motion or step past 32 blocks a tick (see SaneMotionMixin) */
    public static final double LIVING_MAX = 32.0, LIVING_MAX_SQR = LIVING_MAX * LIVING_MAX;
    public static int capped, invalid;

    private SaneMoves() {
    }

    public static Vec3 check(Entity e, Vec3 v) {
        double x = v.x, y = v.y, z = v.z;
        if (!Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z)) {
            invalid++;
            if (invalid <= 3) {
                LOG.warn("SANE-MOVE: {} at {} was to move by {}: not moved", EntityType.getKey(e.getType()), e.blockPosition().toShortString(), v);
            }
            e.setDeltaMovement(Vec3.ZERO);
            return Vec3.ZERO;
        }
        double l2 = x * x + y * y + z * z;
        if (l2 > LIVING_MAX_SQR && (l2 > MAX * MAX || e instanceof net.minecraft.world.entity.LivingEntity)) {
            capped++;
            // (r80 debug: seventy a CI run, every one a vex, each step the way back to the world's origin, 400 to 1300
            // blocks) a living thing that would cross more than 64 blocks in one step does not move, and its motion is
            // stopped: cut to 64 it was thrown 64 blocks toward the origin at each such step. A shot is still cut.
            boolean living = e instanceof net.minecraft.world.entity.LivingEntity;
            if (capped <= 3) {
                LOG.warn("SANE-MOVE: {} at {} was to move {} blocks in one step ({}, {}, {}): {} by{}", EntityType.getKey(e.getType()),
                    e.blockPosition().toShortString(), Math.round(Math.sqrt(l2)), Math.round(x), Math.round(y), Math.round(z),
                    living ? "not moved" : "cut to " + (int) MAX, caller());
            }
            if (living) {
                e.setDeltaMovement(Vec3.ZERO);
                return Vec3.ZERO;
            }
            return v.scale(MAX / Math.sqrt(l2));
        }
        return v;
    }

    private static int motions;

    /** A living thing given a motion of more than 64 blocks a tick is stopped; the first few are told, with who gave it. */
    public static Vec3 motion(Entity e, Vec3 v) {
        if (!(e instanceof net.minecraft.world.entity.LivingEntity)) {
            return v;
        }
        stopped++;
        if (!e.level().isClientSide && ++motions <= 8) {
            LOG.warn("SANE-MOTION: {} at {} given ({}, {}, {}): stopped, by{}", EntityType.getKey(e.getType()), e.blockPosition().toShortString(),
                Math.round(v.x), Math.round(v.y), Math.round(v.z), caller());
        }
        return Vec3.ZERO;
    }

    public static int stopped;

    private static String caller() {
        StringBuilder at = new StringBuilder();
        int n = 0;
        for (StackTraceElement f : Thread.currentThread().getStackTrace()) {
            String c = f.getClassName();
            if (c.startsWith("java.") || c.startsWith("jdk.") || c.endsWith("SaneMoves") || c.contains("SaneMo")
                || f.getMethodName().equals("move") || f.getMethodName().equals("setDeltaMovement")) {
                continue;
            }
            at.append(' ').append(c.substring(c.lastIndexOf('.') + 1)).append('.').append(f.getMethodName()).append(':').append(f.getLineNumber());
            if (++n >= 10) {
                break;
            }
        }
        return at.toString();
    }

    public static String report() {
        return "capped=" + capped + " invalid=" + invalid + " motionStopped=" + stopped;
    }
}
