package jp.oror.reborn.combat;

import java.lang.reflect.Field;
import java.util.Map;
import java.util.WeakHashMap;
import jp.oror.reborn.mixin.MobGoalSelectorAccess;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.WrappedGoal;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r83) JEG's GunAttackGoal on a mob OROR armed with a JEG gun, set to JEG's own pace: a walking speed of 1.2 (OROR's
 * had 32: the mob crossed eight to eleven blocks a tick) and a range of 24 blocks (OROR's had a block and a quarter: it
 * ran up to its target to shoot). JegGoalArgsMixin makes it so; this sets the goal's fields as well, so that a JEG whose
 * constructor takes them otherwise is still right.
 */
public final class JegGoals {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Guns");
    /**
     * (r94 debug: GUN-MOBS, a JEG gun in the open hit nothing in fifteen seconds from 12 to 15 blocks, four to seven lanes
     * a run since the range became 24) fourteen blocks: they come within their guns' reach of a moving foe and still
     * fight from range.
     */
    public static final double SPEED = 1.2, RANGE = 14.0;
    private static final Map<Goal, Boolean> TUNED = new WeakHashMap<>();
    private static Field speed, radiusSqr;
    private static boolean looked, told;
    public static int tuned;

    private JegGoals() {
    }

    public static void tune(Mob mob) {
        if (!(mob instanceof MobGoalSelectorAccess a)) {
            return;
        }
        for (WrappedGoal w : a.oror$getGoals().getAvailableGoals()) {
            Goal g = w.getGoal();
            if (!g.getClass().getName().equals("ttv.migami.jeg.entity.ai.GunAttackGoal") || TUNED.containsKey(g)) {
                continue;
            }
            TUNED.put(g, true);
            look(g.getClass());
            try {
                String before = describe(g);
                if (speed != null && speed.getDouble(g) > 3.0) {
                    speed.setDouble(g, SPEED);
                }
                if (radiusSqr != null && (radiusSqr.getFloat(g) < 64F || radiusSqr.getFloat(g) > (float) (RANGE * RANGE) + 1F)) {
                    radiusSqr.setFloat(g, (float) (RANGE * RANGE));
                }
                tuned++;
                if (!told) {
                    told = true;
                    LOG.info("JEG-GOAL {\"mob\":\"{}\",\"before\":\"{}\",\"after\":\"{}\"}", mob.getType().toShortString(), before, describe(g));
                }
            } catch (ReflectiveOperationException | RuntimeException ex) {
                LOG.info("JEG-GOAL {\"error\":\"{}\"}", ex.toString().replace('"', '\''));
            }
        }
    }

    public static String describe(Goal g) throws IllegalAccessException {
        look(g.getClass());
        return "speed " + (speed == null ? "?" : speed.get(g)) + " radiusSqr " + (radiusSqr == null ? "?" : radiusSqr.get(g));
    }

    private static void look(Class<?> k) {
        if (looked) {
            return;
        }
        looked = true;
        for (Field f : k.getDeclaredFields()) {
            if (f.getName().equals("speedModifier") && f.getType() == double.class) {
                f.setAccessible(true);
                speed = f;
            } else if (f.getName().equals("attackRadiusSqr") && f.getType() == float.class) {
                f.setAccessible(true);
                radiusSqr = f;
            }
        }
        LOG.info("JEG-GOAL-FIELDS {\"speed\":{},\"radiusSqr\":{}}", speed != null, radiusSqr != null);
    }
}
