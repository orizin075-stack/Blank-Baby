package jp.oror.reborn.ci;

import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r112) What becomes of the block right under a floor of OROR's buildings, on the CI's server only: what stood there when
 * the footing was laid, and whatever opens it afterwards, in a chunk still being made as well as in the world (the elseria
 * citadel's floor edge hangs over a block of air in some runs; STAGE-REMOVED sees only the world's own writes).
 */
public final class FootWatch {
    public static final boolean ON = !System.getProperty("oror.ci", "").isBlank();
    private static final ConcurrentHashMap<Long, String> LAID = new ConcurrentHashMap<>(), OPENED = new ConcurrentHashMap<>();

    private FootWatch() {
    }

    public static boolean solid(BlockState s) {
        return !s.isAir() && s.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
    }

    private static String id(BlockState s) {
        return BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
    }

    public static void laid(BlockPos under, BlockState s) {
        LAID.put(under.asLong(), id(s));
    }

    /** A chunk's block about to be set (FootWatchMixin). */
    public static void set(BlockPos pos, BlockState to) {
        if (LAID.isEmpty() || solid(to)) {
            return;
        }
        long k = pos.asLong();
        if (!LAID.containsKey(k) || OPENED.containsKey(k)) {
            return;
        }
        OPENED.put(k, id(to) + " by " + who());
    }

    /** The calls that led here, the write itself left out. */
    public static String who() {
        return StackWalker.getInstance().walk(f -> String.join(" < ", f.limit(80)
            .map(s -> s.getClassName() + "." + s.getMethodName())
            .filter(c -> !c.startsWith("java.") && !c.startsWith("jdk.") && !c.startsWith("jp.oror.reborn.ci.FootWatch")
                && !c.startsWith("net.minecraft.world.level.chunk.") && !c.startsWith("net.minecraft.server.level.WorldGenRegion")
                && !c.startsWith("jp.oror.reborn.worldgen.StructureGuard"))
            .map(c -> c.replace("net.minecraft.world.level.levelgen.", "~")).limit(14).toList()));
    }

    /** For the audit: this place's story. */
    public static String told(BlockPos under) {
        String laid = LAID.get(under.asLong()), opened = OPENED.get(under.asLong());
        return (laid == null ? "no footing pass" : "laid on " + laid) + (opened == null ? ", no write opened it" : ", then " + opened);
    }
}
