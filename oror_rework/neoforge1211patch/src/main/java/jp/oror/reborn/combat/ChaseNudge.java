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
    private static final Map<Mob, Long> CLOSING = new WeakHashMap<>();
    /** For the checks: mobs sent after their foe again, and those walked in to it (r92). */
    public static int nudged, closings;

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
            // (r92) Epic Fight's chase (TargetChasingGoal) stops the path every tick once the foe is inside its own
            // radius and leaves the blow to its combat behaviour, which strikes from nearer: between the two the mob
            // stood (a vindicator 116 of 300 ticks at 4.2 blocks, a wither skeleton at 3.6) and the path just given was
            // taken away the next tick. Near (eight blocks, in sight) it is walked in by its move control instead, which
            // the chase does not stop, for at most a second, until it is within reach
            if (d < 8.0) {
                CLOSING.put(m, m.level().getGameTime() + 20);
                closings++;
            }
        }
    }

    /** (r92) A mob being walked in to its foe's reach: steered each tick before its AI runs. */
    @SubscribeEvent
    public static void closeIn(EntityTickEvent.Pre e) {
        if (!(e.getEntity() instanceof PathfinderMob m) || m.level().isClientSide) {
            return;
        }
        Long until = CLOSING.get(m);
        if (until == null) {
            return;
        }
        LivingEntity t = m.getTarget();
        if (until < m.level().getGameTime() || t == null || !t.isAlive() || m.isNoAi() || m.isPassenger() || !meleeChasing(m)
            || m.distanceTo(t) <= 1.2 + m.getBbWidth() || Busy.busy(m) || MobStamina.winded(m) || MobGuard.raised(m) || MobDown.isDown(m)
            || jp.oror.reborn.EpicFightBridge.busy(m) || jp.oror.reborn.MobMind.data(m).getLong("RetreatUntil") > m.level().getGameTime()
            || !m.getSensing().hasLineOfSight(t)) {
            CLOSING.remove(m);
            return;
        }
        m.getMoveControl().setWantedPosition(t.getX(), t.getY(), t.getZ(), 1.0);
        m.getLookControl().setLookAt(t, 30F, 30F);
    }

    private static final Map<Class<?>, Boolean> INDESTRUCTIBLE = new java.util.concurrent.ConcurrentHashMap<>();

    /**
     * (r97, the standing check: a skeleton with a stone axe stood three blocks from the player, in sight, its path done,
     * for over twenty seconds without a blow) Indestructible's own chase and combat (AdvancedChasingGoal /
     * AdvancedCombatGoal, given to the pack's zombies, skeletons and the rest) are not vanilla's melee chase, so such a mob
     * was not seen here as chasing at all. It is now, by the same rules.
     */
    private static boolean indestructible(Class<?> c) {
        return INDESTRUCTIBLE.computeIfAbsent(c, k -> {
            String n = k.getName();
            return n.contains("indestructible") && (n.endsWith("AdvancedChasingGoal") || n.endsWith("AdvancedCombatGoal"));
        });
    }

    private static boolean meleeChasing(Mob m) {
        for (WrappedGoal w : ((MobGoalSelectorAccess) m).oror$getGoals().getAvailableGoals()) {
            if (w.isRunning() && (w.getGoal() instanceof MeleeAttackGoal || indestructible(w.getGoal().getClass()))) {
                return true;
            }
        }
        return false;
    }
}
