package jp.oror.reborn.perf;

/** (r84) For the checks: villager brain ticks passed over far from players (VillagerBrainThrottleMixin), and why not. */
public final class VillagerThrottle {
    public static long skipped;
    /** Searches for a bed or a workplace put off (PoiSearchRestMixin). */
    public static long rested;
    /** Brain ticks kept, by the first reason: its turn, trading, riding, a target, hurt lately, short of health, a hostile sensed, fleeing, a player near. */
    public static final long[] KEPT = new long[9];
    static final String[] WHY = {"turn", "trading", "riding", "target", "hurt", "health", "hostile", "fleeing", "player"};

    private VillagerThrottle() {
    }

    public static String summary() {
        StringBuilder b = new StringBuilder("rested " + rested + " skipped " + skipped + " kept");
        for (int i = 0; i < KEPT.length; i++) {
            b.append(' ').append(WHY[i]).append('=').append(KEPT[i]);
        }
        return b.toString();
    }
}
