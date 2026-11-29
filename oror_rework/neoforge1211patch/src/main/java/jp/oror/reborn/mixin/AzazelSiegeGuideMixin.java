package jp.oror.reborn.mixin;

import java.lang.reflect.Field;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.combat.MobDown;
import jp.oror.reborn.combat.Sides;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Coerce;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r80, the r78 audit) Azazel's siege army's orders, each cycle forty of them:
 * <ul>
 * <li>"集団戦闘AIが決めた攻撃対象を襲撃AIが上書き": a target it is already fighting (one of the kingdom's, a golem, alive, here,
 * within 48 blocks, not of its own side) is kept, not swapped for the nearest guard every cycle;</li>
 * <li>"最寄りの候補が無効でも次の敵を探索しない": the nearest of the kingdom's that is a foe (alive, not one of its own side, not
 * a civilian the siege spares) is taken, not the nearest of them all;</li>
 * <li>"王国兵士が見つからないと既存ターゲットを解除" / "アイアンゴーレムなどとの交戦を途中で中断": with no guard by, a golem or
 * a village's guard it was fighting is kept;</li>
 * <li>"襲撃軍が王都中心45ブロック以内で移動指示を失う" / "王都到達後の次の作戦目標が不足": in the capital with no foe near, it
 * makes for the nearest of the kingdom's within 96 blocks, else sweeps the streets (a point within thirty blocks of the
 * centre);</li>
 * <li>a player it was set on is let go as before (the army is for the capital), unless that player struck it in the last
 * five seconds; a downed one takes no orders.</li>
 * </ul>
 */
@Mixin(targets = "jp.oror.reborn.siege.AzazelCapitalSiege", remap = false)
public abstract class AzazelSiegeGuideMixin {
    private static Field actorsF, cursorF, cycleF, centerF;
    /** CooperativeTactics.tickRaid and SiegeMobWaypoints.moveTo (classes of the overlay's, reached by name) */
    private static java.lang.reflect.Method tickRaid, moveTo;
    private static boolean broken;

    @Inject(method = "guide", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    @SuppressWarnings("unchecked")
    private static void oror$guide(ServerLevel level, @Coerce Object siege, CallbackInfo ci) {
        if (broken) {
            return;
        }
        try {
            if (actorsF == null) {
                Class<?> k = siege.getClass();
                actorsF = k.getDeclaredField("actors");
                cursorF = k.getDeclaredField("guideCursor");
                cycleF = k.getDeclaredField("cycle");
                centerF = k.getDeclaredField("center");
                for (Field f : new Field[]{actorsF, cursorF, cycleF, centerF}) {
                    f.setAccessible(true);
                }
                tickRaid = Class.forName("jp.oror.reborn.ai.CooperativeTactics").getMethod("tickRaid", ServerLevel.class, List.class, int.class);
                moveTo = Class.forName("jp.oror.reborn.siege.SiegeMobWaypoints").getMethod("moveTo", net.minecraft.world.entity.ai.navigation.PathNavigation.class,
                    double.class, double.class, double.class, double.class, Mob.class);
            }
            List<UUID> actors = (List<UUID>) actorsF.get(siege);
            BlockPos center = (BlockPos) centerF.get(siege);
            tickRaid.invoke(null, level, actors, cycleF.getInt(siege));
            int n = actors.size();
            ci.cancel();
            if (n == 0) {
                return;
            }
            int cursor = cursorF.getInt(siege);
            for (int i = 0; i < Math.min(40, n); i++) {
                Entity e = level.getEntity(actors.get(Math.floorMod(cursor++, n)));
                if (!(e instanceof Mob m) || !m.isAlive() || MobDown.isDown(m)) {
                    continue;
                }
                order(level, m, center);
            }
            cursorF.setInt(siege, cursor);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            broken = true;
            System.out.println("[OROR] the siege's orders left to its own guide: " + ex);
        }
    }

    private static boolean foe(Mob m, LivingEntity t, double range) {
        return t != null && t.isAlive() && !t.isSpectator() && t.level() == m.level() && m.distanceToSqr(t) <= range * range && !Sides.friends(m, t)
            && !(t instanceof RoyalMob && RoyalMob.civilian(t));
    }

    private static void go(Mob m, double x, double y, double z, double speed) {
        try {
            moveTo.invoke(null, m.getNavigation(), x, y, z, speed, m);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            m.getNavigation().moveTo(x, y, z, speed);
        }
    }

    private static void order(ServerLevel level, Mob m, BlockPos center) {
        LivingEntity t = m.getTarget();
        if (t instanceof Player p && !(m.getLastHurtByMob() == p && m.tickCount - m.getLastHurtByMobTimestamp() < 100)) {
            m.setTarget(null);
            t = null;
        }
        if (t != null && foe(m, t, 48) && (t instanceof RoyalMob || t instanceof net.minecraft.world.entity.animal.IronGolem || t instanceof Player
            || t.getType().builtInRegistryHolder().key().location().getNamespace().equals("guardvillagers"))) {
            return;
        }
        RoyalMob near = nearest(level, m, 32);
        if (near != null) {
            m.setTarget(near);
            return;
        }
        LivingEntity golem = level.getEntitiesOfClass(net.minecraft.world.entity.animal.IronGolem.class, m.getBoundingBox().inflate(16), g -> foe(m, g, 16))
            .stream().min(java.util.Comparator.comparingDouble(m::distanceToSqr)).orElse(null);
        if (golem != null) {
            m.setTarget(golem);
            return;
        }
        if (t != null && !foe(m, t, 48)) {
            m.setTarget(null);
        }
        if (m.distanceToSqr(center.getX(), center.getY(), center.getZ()) > 45 * 45) {
            go(m, center.getX(), center.getY(), center.getZ(), 1.14);
            return;
        }
        // in the capital with no foe by: the nearest of the kingdom's further off, or a sweep of the streets
        RoyalMob far = nearest(level, m, 96);
        if (far != null) {
            m.setTarget(far);
        } else if (m.getNavigation().isDone()) {
            double a = level.random.nextDouble() * Math.PI * 2, r = 8 + level.random.nextDouble() * 22;
            go(m, center.getX() + Math.cos(a) * r, center.getY(), center.getZ() + Math.sin(a) * r, 1.0);
        }
    }

    private static RoyalMob nearest(ServerLevel level, Mob m, double range) {
        return level.getEntitiesOfClass(RoyalMob.class, m.getBoundingBox().inflate(range), r -> foe(m, r, range))
            .stream().min(java.util.Comparator.comparingDouble(m::distanceToSqr)).orElse(null);
    }
}
