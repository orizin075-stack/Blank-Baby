package jp.oror.reborn.combat;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.WanderingTrader;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r114, the events' check: the whole caravan showed its true colours, and three seconds later not one of its six guards was after the one who had struck it) They were set on him once,
 * the moment he struck, and who let go of him (too far below, out of sight) did not take it up again while the merchants fought on. They stand by them as long as those fight.
 */
public final class CaravanGuards {
    private static final String OF = "OrorCaravan";

    private CaravanGuards() {
    }

    /** EntityTickHub: once a second a merchant at blows calls the guards that are in reach of his foe and have none. */
    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof WanderingTrader t) || !(t.level() instanceof ServerLevel l) || (t.tickCount + t.getId()) % 20 != 0 || !t.isAlive()) {
            return;
        }
        CompoundTag d = t.getPersistentData();
        LivingEntity foe = t.getTarget();
        if (!d.getBoolean("OrorRevealed") || !d.hasUUID(OF) || foe == null || !foe.isAlive()) {
            return;
        }
        for (Villager g : l.getEntitiesOfClass(Villager.class, t.getBoundingBox().inflate(48), x -> x.isAlive() && x.getPersistentData().hasUUID(OF) && x.getPersistentData().getUUID(OF).equals(d.getUUID(OF)))) {
            if ((g.getTarget() == null || !g.getTarget().isAlive()) && g.distanceToSqr(foe) < 44 * 44 && Math.abs(g.getY() - foe.getY()) < 7) {
                g.setTarget(foe);
            }
        }
    }
}
