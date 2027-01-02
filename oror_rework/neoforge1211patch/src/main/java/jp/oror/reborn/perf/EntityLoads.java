package jp.oror.reborn.perf;

import jp.oror.reborn.mixin.EntityStorageAccess;
import jp.oror.reborn.mixin.MailboxAccess;
import net.minecraft.util.thread.ProcessorMailbox;
import net.minecraft.world.level.entity.EntityPersistentStorage;

/** (r119) The creatures of new land are brought in as fast as they are read (EntityLoadsMixin). Called by the server's own thread, which is also the only one that ever opens them. */
public final class EntityLoads {
    private static final long A_TICK = 2_000_000;
    /** How many pieces of land were opened so, and the most that ever waited. */
    public static long opened, most;

    private EntityLoads() {
    }

    public static void bringIn(EntityPersistentStorage<?> storage) {
        if (!(storage instanceof EntityStorageAccess s)) {
            return;
        }
        ProcessorMailbox<Runnable> waiting = s.oror$waiting();
        int n = waiting.size();
        if (n == 0) {
            return;
        }
        most = Math.max(most, n);
        long till = System.nanoTime() + A_TICK;
        while (((MailboxAccess) waiting).oror$next()) {
            opened++;
            if (System.nanoTime() > till) {
                return;
            }
        }
    }
}
