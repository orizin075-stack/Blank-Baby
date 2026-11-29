package jp.oror.reborn.combat;

import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * (r80) A player who swings at a villager has attacked him, whether the blow lands or not. The village's grudge
 * (OrorVillagerHitAt, VillageReputation) was written only once the damage was dealt, so a villager who dodged, guarded,
 * parried or was down when struck (MobDodge, MobGuard, MobDown: they turn the blow away before it is dealt) let his
 * attacker go the next tick (VillageAI: no grudge, no fight with a player) and stood there while the player struck again.
 * The master villager's CI duel failed so whenever he parried the opening blow. The blow is now his grudge, landed or not;
 * the village's reputation still falls only for a blow that lands.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class VillageGrudge {
    private VillageGrudge() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void swung(LivingIncomingDamageEvent e) {
        if (!(e.getEntity() instanceof Villager v) || v.level().isClientSide || !(e.getSource().getEntity() instanceof Player p)
            || p.isCreative() || p.isSpectator() || e.getAmount() <= 0) {
            return;
        }
        p.getPersistentData().putLong("OrorVillagerHitAt", v.level().getGameTime());
    }
}
