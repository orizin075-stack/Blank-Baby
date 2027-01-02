package jp.oror.reborn.safety;

import net.minecraft.world.entity.Entity;
import org.slf4j.LoggerFactory;

/** (r119) Who changes the list of the creatures that are seen while the server goes through it, or from a thread that is not the server's (TrackedCopyMixin). Told a few times, with the way there. */
public final class TrackedList {
    private static int told;

    private TrackedList() {
    }

    public static void changed(boolean goingThrough, Entity e, boolean comes) {
        boolean stranger = e.getServer() != null && !e.getServer().isSameThread();
        if ((goingThrough || stranger) && told < 6) {
            told++;
            StringBuilder way = new StringBuilder();
            for (StackTraceElement x : new Throwable().getStackTrace()) {
                if (way.length() < 2400 && !x.getClassName().endsWith("TrackedList")) {
                    way.append(way.isEmpty() ? "" : " < ").append(x.getClassName().replaceAll(".*[.]", "")).append('.').append(x.getMethodName()).append(':').append(x.getLineNumber());
                }
            }
            LoggerFactory.getLogger("OROR Safety").warn("TRACKED-LIST {} {} while the list was {} (thread {}): {}", e.getType(), comes ? "came" : "went", goingThrough ? "gone through" : "at rest", Thread.currentThread().getName(), way);
        }
    }
}
