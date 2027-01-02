package jp.oror.reborn.perf;

import it.unimi.dsi.fastutil.longs.Long2LongOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongIterator;
import it.unimi.dsi.fastutil.longs.LongSet;
import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.mixin.ChunkPeek;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/** (r119) Whether the beginnings of the buildings about a place are there to be read; where not, they are ordered, and nobody waits (SpawnStartsReadyMixin). */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class StartsReady {
    /** When each that is not there was first ordered. After a minute the game does as it always did. */
    private static final Map<ResourceKey<Level>, Long2LongOpenHashMap> ORDERED = new HashMap<>();
    private static final int PATIENCE = 1200, AGAIN = 100;
    /** How often nobody waited. */
    public static long spared, orders, waited;

    private StartsReady() {
    }

    public static boolean known(ServerLevel l, StructureManager buildings, MobCategory category, BlockPos at) {
        boolean all = true;
        for (Map.Entry<Structure, LongSet> e : buildings.getAllStructuresAt(at).entrySet()) {
            if (e.getKey().spawnOverrides().get(category) == null) {
                continue;                                               // (the game does not ask where such a one begins)
            }
            for (LongIterator i = e.getValue().iterator(); i.hasNext();) {
                all &= there(l, i.nextLong());
            }
        }
        if (!all) {
            spared++;
        }
        return all;
    }

    private static boolean there(ServerLevel l, long p) {
        ChunkPeek land = (ChunkPeek) l.getChunkSource();
        ChunkHolder h = land.oror$visible(p);
        Long2LongOpenHashMap ordered = ORDERED.computeIfAbsent(l.dimension(), k -> new Long2LongOpenHashMap());
        if (h != null && h.getChunkIfPresentUnchecked(ChunkStatus.STRUCTURE_STARTS) != null) {
            if (!ordered.isEmpty()) {
                ordered.remove(p);
            }
            return true;
        }
        long now = l.getGameTime(), since = ordered.containsKey(p) ? now - ordered.get(p) : -1;
        if (since > PATIENCE) {
            waited++;
            ordered.remove(p);
            return true;
        }
        if (since < 0 || since % AGAIN == AGAIN - 1) {
            ordered.putIfAbsent(p, now);
            orders++;
            return land.oror$order(ChunkPos.getX(p), ChunkPos.getZ(p), ChunkStatus.STRUCTURE_STARTS, true).isDone();
        }
        return false;
    }

    @SubscribeEvent
    public static void over(ServerStoppedEvent e) {
        ORDERED.clear();
    }
}
