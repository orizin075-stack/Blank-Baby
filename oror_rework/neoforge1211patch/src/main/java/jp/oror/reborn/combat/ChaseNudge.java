package jp.oror.reborn.combat;

import java.util.Map;
import java.util.WeakHashMap;
import jp.oror.reborn.mixin.MobGoalSelectorAccess;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.WrappedGoal;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r83, the behaviour probe: "モブの挙動が変") A melee mob chasing a foe it can see, out of its reach, stood with its path
 * done and nothing else to do (a vindicator 131 of 300 ticks at 4-7 blocks, a wither skeleton and a zombified piglin at
 * 6-8): the chase (vanilla's MeleeAttackGoal, under Epic Fight's TargetChasingGoal too) asks for a new path only when the
 * foe has moved a block from where the last one led, and not at all for a while after a path that could not be made
 * (in the air from a blow or a hop). Such a mob, still for half a second, on the ground, not in a blow, a motion, a down,
 * winded, a guard or a retreat of its own, is sent after the foe again. A mob whose chase is not a melee one (a gunner,
 * an archer, a brain's) is left to its own.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class ChaseNudge {
    private static final Map<Mob, int[]> STILL = new WeakHashMap<>();
    /** For the checks: mobs sent after their foe again. */
    public static int nudged;

    private ChaseNudge() {
    }

    @SubscribeEvent
    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof PathfinderMob m) || m.level().isClientSide || (m.tickCount + m.getId()) % 4 != 0) {
            return;
        }
        LivingEntity t = m.getTarget();
        if (t == null || !t.isAlive() || m.isNoAi() || m.isPassenger() || !meleeChasing(m)) {
            STILL.remove(m);
            return;
        }
        double d = m.distanceTo(t);
        double reach = 2.0 + m.getBbWidth();
        boolean stalled = d > reach && d < 32.0 && m.getNavigation().isDone() && (m.onGround() || m.isInWater())
            && m.zza == 0F && m.xxa == 0F && !Busy.busy(m) && !MobStamina.winded(m) && !MobGuard.raised(m)
            && !jp.oror.reborn.EpicFightBridge.busy(m) && jp.oror.reborn.MobMind.data(m).getLong("RetreatUntil") <= m.level().getGameTime()
            && m.getSensing().hasLineOfSight(t);
        if (!stalled) {
            STILL.remove(m);
            return;
        }
        int[] n = STILL.computeIfAbsent(m, k -> new int[1]);
        if (++n[0] >= 3) {
            n[0] = 0;
            if (m.getNavigation().moveTo(t, 1.0)) {
                nudged++;
            }
        }
    }

    private static boolean meleeChasing(Mob m) {
        for (WrappedGoal w : ((MobGoalSelectorAccess) m).oror$getGoals().getAvailableGoals()) {
            if (w.isRunning() && w.getGoal() instanceof MeleeAttackGoal) {
                return true;
            }
        }
        return false;
    }
}
