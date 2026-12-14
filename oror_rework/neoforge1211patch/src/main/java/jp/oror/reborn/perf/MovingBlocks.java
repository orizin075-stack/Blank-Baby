package jp.oror.reborn.perf;

import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.world.entity.Entity;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.EntityLeaveLevelEvent;

/**
 * (r100) How many of Alex's Caves' moving blocks (AbstractMovingBlockEntity: blocks a magnet carries) are in any loaded
 * level, server or client. Alex's Caves replaces every entity's collision with its own (ac_collide), which also looks
 * round the entity for moving blocks on every move: a search for entities, most of the time finding none because there
 * are none anywhere. While this count is nought the search is not made (AcMovingBlocksMixin). The count follows the
 * levels' own join and leave events; if it is ever off it errs only towards searching.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MovingBlocks {
    private static final String BASE = "com.github.alexmodguy.alexscaves.server.entity.item.AbstractMovingBlockEntity";
    private static final AtomicInteger COUNT = new AtomicInteger();
    private static final ClassValue<Boolean> MOVING = new ClassValue<>() {
        @Override
        protected Boolean computeValue(Class<?> type) {
            for (Class<?> c = type; c != null; c = c.getSuperclass()) {
                if (BASE.equals(c.getName())) {
                    return Boolean.TRUE;
                }
            }
            return Boolean.FALSE;
        }
    };

    private MovingBlocks() {
    }

    /** True while no moving block of Alex's Caves is in any loaded level. */
    public static boolean none() {
        return COUNT.get() <= 0;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void joined(EntityJoinLevelEvent e) {
        Entity entity = e.getEntity();
        if (!e.isCanceled() && entity != null && MOVING.get(entity.getClass())) {
            COUNT.incrementAndGet();
        }
    }

    @SubscribeEvent
    public static void left(EntityLeaveLevelEvent e) {
        Entity entity = e.getEntity();
        if (entity != null && MOVING.get(entity.getClass())) {
            COUNT.getAndUpdate(n -> n > 0 ? n - 1 : 0);
        }
    }
}
