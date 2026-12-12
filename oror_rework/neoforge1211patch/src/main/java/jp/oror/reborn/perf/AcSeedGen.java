package jp.oror.reborn.perf;

/** (r95) Counts Alex's Caves' resets of its seed holder (a world left): what AcSampledSeedMixin remembered before one is stale. */
public final class AcSeedGen {
    public static volatile int gen;

    private AcSeedGen() {
    }
}
