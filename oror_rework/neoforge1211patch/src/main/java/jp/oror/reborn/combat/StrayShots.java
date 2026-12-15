package jp.oror.reborn.combat;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r102, the standing check with more monsters about: a village's armed folk struck the player 98 times in six minutes,
 * none of them after him: their rounds at the zombies round the player went into him) A shot (a bullet, an arrow, a spell:
 * anything not struck by the shooter's own hand) from the village's folk (a villager, an iron golem, a guard), from a
 * player's own beast or hired ally, or from any mob of the player's side, does him no harm unless he is the one it is
 * shooting at, or he struck it in the last five seconds. Shots at the player on purpose, and every blow by hand, are as
 * before.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class StrayShots {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Combat");
    private static boolean told;

    private StrayShots() {
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void incoming(LivingIncomingDamageEvent e) {
        if (!(e.getEntity() instanceof Player p) || p.level().isClientSide) {
            return;
        }
        Entity by = e.getSource().getEntity(), direct = e.getSource().getDirectEntity();
        if (!(by instanceof Mob m) || direct == null || direct == by || m.getTarget() == p) {
            return;
        }
        if (m.getLastHurtByMob() == p && m.tickCount - m.getLastHurtByMobTimestamp() < 100) {
            return;
        }
        if (!folk(m) && !Sides.friends(m, p)) {
            return;
        }
        e.setCanceled(true);
        if (!told) {
            told = true;
            LOG.info("STRAY-SHOTS a shot from the village's folk or the player's side at another target does the player no harm ({})",
                BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()));
        }
    }

    private static boolean folk(Mob m) {
        return m instanceof AbstractVillager || m instanceof IronGolem
            || BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).getNamespace().equals("guardvillagers");
    }
}
