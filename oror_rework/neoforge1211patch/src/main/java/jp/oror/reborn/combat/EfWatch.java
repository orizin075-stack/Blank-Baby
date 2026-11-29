package jp.oror.reborn.combat;

import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r80, the r78 audit: "Epic Fightのパッチがあるだけで除外", "Epic Fight側が実際に攻撃可能か確認していない", "外部AIが動作不能
 * になってもORORへ引き継がれない") A mob Epic Fight animates is left to Epic Fight's own fighting (AdaptiveCombat steps
 * aside for it). One that stands within reach of its foe for five seconds and lands nothing (a motion it has not got, a
 * patch that cannot strike, a goal that never fires) is taken over by OROR's fighting for half a minute, then given back
 * to Epic Fight to try again (EfWatchMixin: AdaptiveCombat.drivenElsewhere).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class EfWatch {
    static final class Watch {
        long closeSince = -1, takenUntil = -1;
    }

    private static final Map<Mob, Watch> WATCH = new WeakHashMap<>();
    public static int takenOver;

    private EfWatch() {
    }

    /** Whether OROR fights for this mob now, Epic Fight having stalled. */
    public static boolean stalled(Mob m) {
        Watch w = WATCH.get(m);
        return w != null && m.level().getGameTime() < w.takenUntil;
    }

    @SubscribeEvent
    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof Mob m) || m.level().isClientSide || (m.tickCount + m.getId()) % 10 != 0 || m.isNoAi() || !m.isAlive()) {
            return;
        }
        LivingEntity t = m.getTarget();
        long now = m.level().getGameTime();
        Watch w = WATCH.get(m);
        if (t == null || !t.isAlive() || MobDown.isDown(m)) {
            if (w != null) {
                w.closeSince = -1;
            }
            return;
        }
        double reach = m.getBbWidth() * 0.5 + t.getBbWidth() * 0.5 + 2.2;
        boolean close = m.distanceToSqr(t) <= reach * reach && m.hasLineOfSight(t);
        if (!close) {
            if (w != null) {
                w.closeSince = -1;
            }
            return;
        }
        if (w == null) {
            if (jp.oror.reborn.EpicFightBridge.patch(m, false) == null) {
                return;
            }
            w = new Watch();
            WATCH.put(m, w);
        }
        if (now < w.takenUntil) {
            return;
        }
        if (w.closeSince < 0) {
            w.closeSince = now;
        }
        // its last blow on anything, in the mob's own ticks
        boolean struck = m.getLastHurtMob() == t && m.tickCount - m.getLastHurtMobTimestamp() < 100;
        if (struck) {
            w.closeSince = now;
        } else if (now - w.closeSince >= 100) {
            w.takenUntil = now + 600;
            w.closeSince = -1;
            takenOver++;
            m.getPersistentData().putInt("OrorEfTakenOver", m.getPersistentData().getInt("OrorEfTakenOver") + 1);
            if (takenOver <= 20) {
                System.out.println("[OROR] Epic Fight's fighting stalled for " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType())
                    + " (five seconds by its foe, no blow): OROR fights for it for half a minute");
            }
        }
    }
}
