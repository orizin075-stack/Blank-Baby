package jp.oror.reborn.perf;

/** (r119) When a cloud of smoke last stood anywhere (each of them says so at every tick, on both sides). */
public final class Smoke {
    public static volatile long seen;
    public static volatile boolean ever;

    private Smoke() {
    }

    public static boolean none() {
        return !ever || System.nanoTime() - seen > 3_000_000_000L;
    }
}
