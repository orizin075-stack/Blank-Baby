package jp.oror.reborn.perf;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r95, the user: "FPS をもうちょい上げれるようにして") AAA Particles copies the whole depth buffer of the screen at the end
 * of every frame, and pastes it back to draw its effects, whether or not one plays: 7% of the render thread in a world
 * (the r95 tour's profile). It is needed only while an effect is about: any emitter made in the last half minute (its
 * effects last a few seconds). AaaIdleMixin notes each new emitter here and leaves the copy and the effect pass out
 * while there is none.
 */
public final class AaaIdle {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Perf");
    private static final long WINDOW = 30_000_000_000L;
    private static volatile long last = Long.MIN_VALUE / 2;
    private static boolean told;

    private AaaIdle() {
    }

    public static void emitted() {
        last = System.nanoTime();
    }

    public static boolean idle() {
        boolean idle = System.nanoTime() - last > WINDOW;
        if (idle && !told) {
            told = true;
            LOG.info("AAA-IDLE-SKIP no AAA Particles effect about: its depth copy left out until one is made");
        }
        return idle;
    }
}
