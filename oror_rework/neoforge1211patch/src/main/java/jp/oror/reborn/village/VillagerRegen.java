package jp.oror.reborn.village;

import net.minecraft.world.entity.npc.AbstractVillager;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r94 debug) A villager does not heal of itself: hurt once, or given a trade share that raised its health, it stayed
 * short for good (the brain throttle's count, 85 of every 100 kept ticks kept for that alone) and in each later fight
 * healed and backed off every eight seconds instead of fighting. Out of a fight (no target, not struck for ten seconds)
 * it now mends: a fiftieth of its health and half a heart every two seconds.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class VillagerRegen {
    /** VillagerRoleHealthMixin's health share before the trade's share is set, and the health it was out of. */
    public static final ThreadLocal<float[]> RATIO = new ThreadLocal<>();
    public static boolean told;
    /** Mobs whose growth was filled (MindGrowthHealthMixin), for the log. */
    public static int grown;

    private VillagerRegen() {
    }

    @SubscribeEvent
    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof AbstractVillager v) || v.level().isClientSide || (v.tickCount + v.getId()) % 40 != 0) {
            return;
        }
        if (!v.isAlive() || v.getHealth() >= v.getMaxHealth() || v.getTarget() != null || v.hurtTime > 0
            || v.getLastHurtByMob() != null && v.tickCount - v.getLastHurtByMobTimestamp() < 200) {
            return;
        }
        v.heal(v.getMaxHealth() * 0.02F + 1.0F);
    }
}
