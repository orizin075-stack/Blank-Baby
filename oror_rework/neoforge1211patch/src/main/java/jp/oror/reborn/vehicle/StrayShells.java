package jp.oror.reborn.vehicle;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113, the king against the seven: the kingdom's great guns fired on the gods over the roofs, and the server stood still for twenty-five seconds) Superb Warfare has a shell load the
 * land it flies into, thirty-two chunks a tick, so that artillery reaches what lies out of sight. For a player's gun that is as it should be; a soldier's shell that has missed
 * goes on over the hills with nobody to see it, and dozens of them had the world loading and saving round them. A mob's shell or round ends where the loaded land does, and
 * two dozen blocks past what it was aimed at (it loads its own land ahead of itself: the loaded land alone never ended).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class StrayShells {
    private record Shot(Entity e, ServerLevel level, Vec3 from, double reach) {
    }

    private static final List<Shot> FLYING = new ArrayList<>();
    /** For the checks. */
    public static int ended;
    /** Pieces of land asked for ahead of a shell, for which nobody waited (mixin/ShellLandMixin). */
    public static int asked;

    private StrayShells() {
    }

    /** Superb Warfare's own ticket is over after a second; land that must first be read from the disk may take longer, and the shell would hang where the world ends. Five seconds of our own. */
    private static final net.minecraft.server.level.TicketType<net.minecraft.world.level.ChunkPos> AHEAD =
        net.minecraft.server.level.TicketType.create("oror_shell_ahead", java.util.Comparator.comparingLong(net.minecraft.world.level.ChunkPos::toLong), 100);

    public static void ahead(ServerLevel l, net.minecraft.world.level.ChunkPos at) {
        if (l.getChunkSource().getChunkNow(at.x, at.z) == null) {
            l.getChunkSource().addRegionTicket(AHEAD, at, 2, at);
            asked++;
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void fired(EntityJoinLevelEvent e) {
        if (e.getLevel() instanceof ServerLevel l && e.getEntity() instanceof Projectile p && p.getOwner() instanceof Mob by
            && BuiltInRegistries.ENTITY_TYPE.getKey(p.getType()).getNamespace().equals("superbwarfare")) {
            var at = by.getTarget();
            FLYING.add(new Shot(p, l, p.position(), at == null ? 128 : Math.hypot(at.getX() - p.getX(), at.getZ() - p.getZ()) + 24));
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Pre e) {
        if (FLYING.isEmpty()) {
            return;
        }
        FLYING.removeIf(s -> {
            if (s.e.isRemoved()) {
                return true;
            }
            Vec3 to = s.e.position().add(s.e.getDeltaMovement().scale(2.5));
            if (Math.hypot(s.e.getX() - s.from.x, s.e.getZ() - s.from.z) < s.reach && s.level.getChunkSource().hasChunk((int) Math.floor(to.x) >> 4, (int) Math.floor(to.z) >> 4)) {
                return false;
            }
            s.e.discard();
            ended++;
            return true;
        });
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        FLYING.clear();
    }
}
