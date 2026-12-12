package jp.oror.reborn;

/**
 * (r95, the user: "重すぎる"; "パリイは抜く", "スタミナ・ガードは抜いていい") Systems taken out of play. Their code stays (the
 * checks and other systems still ask after them) but they no longer act: what they would set is never set, so every
 * question to them answers "no" (no guard raised, nobody winded, nobody down).
 */
public final class Trim {
    /** Mobs', gods' and royals' guard: block, parry, guard break, the stagger of a parried blow. */
    public static final boolean GUARD = false;
    /** Stamina for mobs and players, the player's exhaustion, the down and the execution, their bars. */
    public static final boolean STAMINA = false;

    private Trim() {
    }
}
