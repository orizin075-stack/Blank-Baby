package jp.oror.reborn.ci;

import java.util.Map;
import java.util.TreeMap;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r116, in the calamity's test: one tick of four or five seconds in every battle, and nobody could say of what) Looks at the server's own thread from beside it, every fortieth of a second: a tick that has gone on for more than
 * seven tenths of a second is written down as to where the thread stands, and when it is over the places it was found in most are told. For the checks only.
 */
public final class StallWatch {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static volatile Thread eye;
    private static volatile long since;

    private StallWatch() {
    }

    /** A tick begins. */
    public static void begin(Thread server) {
        since = System.nanoTime();
        if (eye == null) {
            Thread t = new Thread(() -> look(server), "OROR stall watch");
            t.setDaemon(true);
            eye = t;
            t.start();
        }
    }

    public static void stop() {
        Thread t = eye;
        eye = null;
        if (t != null) {
            t.interrupt();
        }
    }

    private static void look(Thread server) {
        long tick = 0;
        Map<String, Integer> where = new TreeMap<>(), ours = new TreeMap<>();
        int n = 0;
        StackTraceElement[] first = null;
        while (eye == Thread.currentThread()) {
            try {
                Thread.sleep(25);
            } catch (InterruptedException e) {
                return;
            }
            long s = since;
            if (s != tick) {
                if (n > 8) {
                    tell(n, where, ours, first);
                }
                tick = s;
                where.clear();
                ours.clear();
                n = 0;
                first = null;
            }
            if (System.nanoTime() - s < 700_000_000L) {
                continue;
            }
            StackTraceElement[] st = server.getStackTrace();
            n++;
            first = first == null ? st : first;
            java.util.Set<String> seen = new java.util.HashSet<>();
            for (int i = 0; i < st.length; i++) {
                String m = st[i].getClassName() + "." + st[i].getMethodName() + ":" + st[i].getLineNumber();
                if (seen.add(m)) {
                    (st[i].getClassName().startsWith("jp.oror") || !st[i].getClassName().startsWith("net.") && !st[i].getClassName().startsWith("java") ? ours : where).merge(m, 1, Integer::sum);
                }
            }
        }
    }

    private static void tell(int n, Map<String, Integer> where, Map<String, Integer> ours, StackTraceElement[] first) {
        StringBuilder a = new StringBuilder(), b = new StringBuilder(), c = new StringBuilder();
        ours.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).limit(24).forEach(e -> a.append(e.getValue()).append(' ').append(e.getKey()).append("; "));
        where.entrySet().stream().sorted((x, y) -> y.getValue() - x.getValue()).limit(40).forEach(e -> b.append(e.getValue()).append(' ').append(e.getKey()).append("; "));
        for (int i = 0; first != null && i < Math.min(26, first.length); i++) {
            c.append(first[i].getClassName().substring(first[i].getClassName().lastIndexOf('.') + 1)).append('.').append(first[i].getMethodName()).append(':').append(first[i].getLineNumber()).append(" < ");
        }
        LOG.info("CALAMITY-STALL-WHERE {\"samples\":{},\"mods\":\"{}\"}", n, a);
        LOG.info("CALAMITY-STALL-GAME {\"samples\":{},\"game\":\"{}\"}", n, b);
        LOG.info("CALAMITY-STALL-FIRST {\"stack\":\"{}\"}", c);
    }
}
