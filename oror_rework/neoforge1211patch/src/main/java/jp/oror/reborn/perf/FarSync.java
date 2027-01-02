package jp.oror.reborn.perf;

import com.atsuishio.superbwarfare.tools.ServerSyncedEntityHandler;
import it.unimi.dsi.fastutil.ints.Int2IntOpenHashMap;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import jp.oror.reborn.mixin.SeenByAccess;
import jp.oror.reborn.mixin.TrackedAccess;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;

/**
 * (r120; measured: with its 168 turrets the capital paid for this on both sides, every tick) Superb Warfare tells every player at every tick of every one of its machines in the world, for its radar and its marks: where it is, whither it looks, what
 * lies in its guns. A turret at rest was written down anew and sent twenty times a second, and the client read each such letter as if a new machine had come. Now one in whom nothing has changed is written down once a second and told five times a second,
 * as is one that the player sees with his own eyes anyway (the client then goes by the real one). One that flies, drives or aims out of sight is told at every tick, as before; missiles and all else too.
 */
public final class FarSync {
    /** Ticks between two words about one of whom there is nothing new. (The client forgets one after a whole second without a word.) */
    private static final int WORD = 4;
    private static final Int2IntOpenHashMap TOLD = new Int2IntOpenHashMap();
    /** For the trials: letters not written, words not sent, words sent, and guns not sent. */
    public static long spared, held, sent, guns;

    private FarSync() {
    }

    /** What a machine keeps to know whether there is anything new about it (VehicleSyncMixin). */
    public interface News {
        /** True: nothing has changed since it was last written down, and that is less than a second ago. */
        boolean oror$nothingNew();

        /** The client's: true when it has read the very same letter about this one last. */
        boolean oror$read(net.minecraft.nbt.CompoundTag letter);
    }

    public static Collection<?> toTell(Collection<?> all, ServerLevel level, int tick) {
        if (all.isEmpty()) {
            return all;
        }
        if (TOLD.size() > 8192) {
            TOLD.clear();
        }
        int players = level.players().size();
        List<Object> now = new ArrayList<>(all.size());
        for (Object o : all) {
            if (!(o instanceof ServerSyncedEntityHandler.Entry e)) {
                return all;
            }
            Entity v = e.getEntityRef();
            int letter = System.identityHashCode(e);
            if (!(v instanceof News) || !v.isAlive() || v.isRemoved() || (tick + v.getId()) % WORD == 0 || TOLD.get(v.getId()) != letter && !seenByAll(level, v, players)) {
                TOLD.put(v.getId(), letter);
                now.add(o);
                sent++;
            } else {
                held++;
            }
        }
        return now;
    }

    private static boolean seenByAll(ServerLevel level, Entity v, int players) {
        Object t = ((TrackedAccess) level.getChunkSource().chunkMap).oror$tracked().get(v.getId());
        return t instanceof SeenByAccess s && s.oror$seenBy().size() >= players;
    }
}
