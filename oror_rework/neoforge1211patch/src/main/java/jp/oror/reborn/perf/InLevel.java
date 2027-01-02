package jp.oror.reborn.perf;

/** (r120) Whether the world is being drawn just now, and not a screen or the display over it (InLevelMixin). Only the drawing thread writes and reads it. */
public final class InLevel {
    public static boolean now;

    private InLevel() {
    }
}
