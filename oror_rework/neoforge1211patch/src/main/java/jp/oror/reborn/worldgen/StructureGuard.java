package jp.oror.reborn.worldgen;

import com.mojang.datafixers.util.Either;
import java.lang.reflect.Field;
import java.util.Arrays;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.pools.SinglePoolElement;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r63) The walls of OROR's buildings kept whole (the user: "建物の壁とか壊れてる"). The kingdom and the other buildings
 * are placed at the last step of a chunk's decoration, but a chunk decorated later writes its own features (lava lakes
 * and their stone rims, geodes, fossils, dungeons, trees) up to a chunk into its neighbours, through the buildings
 * already standing there: holes in the walls (the structure audit: stone bricks gone to air, stone, bone block).
 * <p>
 * Each OROR piece's box is known once its structure start is made (or loaded); while a world-generation region writes a
 * block inside one of them, the write is refused unless it is an OROR piece placing itself (its template, its clearing
 * and its footing).
 */
@net.neoforged.fml.common.EventBusSubscriber(modid = "oror_supreme_bosses")
public final class StructureGuard {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    /** (r80) A piece's box and the structure it is of (its dimension told by the structure's biomes). */
    record Box(BoundingBox box, net.minecraft.world.level.levelgen.structure.Structure structure) {
    }

    private static final ConcurrentHashMap<Long, Box[]> BOXES = new ConcurrentHashMap<>();
    /** (r80) per dimension: whether a structure's biomes can be there */
    private static final ConcurrentHashMap<net.minecraft.resources.ResourceKey<net.minecraft.world.level.Level>, java.util.Map<net.minecraft.world.level.levelgen.structure.Structure, Boolean>> HERE = new ConcurrentHashMap<>();
    private static final ThreadLocal<int[]> PLACING = ThreadLocal.withInitial(() -> new int[1]);
    public static final AtomicLong REFUSED = new AtomicLong(), STARTS = new AtomicLong();
    /** (r111) blocks of OROR buildings (and under their floors) an enderman would have taken (StructureGuardEndermanMixin) */
    public static final AtomicLong ENDER_KEPT = new AtomicLong();
    /** (r112) blocks under a floor of OROR's that a later feature would have opened */
    public static final AtomicLong UNDER_KEPT = new AtomicLong();
    /** For CI: each kind of feature kept from opening the ground under a floor, told once */
    private static final java.util.Set<String> UNDER_WHO = ConcurrentHashMap.newKeySet();
    private static Field templateField;
    private static volatile boolean failed, said;

    private StructureGuard() {
    }

    /** Another world opened next (single player) must not keep this one's boxes. */
    @net.neoforged.bus.api.SubscribeEvent
    public static void stopped(net.neoforged.neoforge.event.server.ServerStoppedEvent e) {
        BOXES.clear();
        HERE.clear();
    }

    /** The template a pool element places, if it is one of OROR's. */
    public static boolean oror(SinglePoolElement el) {
        if (failed) {
            return false;
        }
        try {
            if (templateField == null) {
                Field f = SinglePoolElement.class.getDeclaredField("template");
                f.setAccessible(true);
                templateField = f;
            }
            @SuppressWarnings("unchecked")
            Either<ResourceLocation, ?> e = (Either<ResourceLocation, ?>) templateField.get(el);
            ResourceLocation id = e.left().orElse(null);
            return id != null && id.getNamespace().equals("oror_supreme_bosses");
        } catch (ReflectiveOperationException | RuntimeException ex) {
            failed = true;
            LOG.warn("STRUCT-GUARD off: {}", ex.toString());
            return false;
        }
    }

    public static boolean oror(StructurePiece piece) {
        return piece instanceof PoolElementStructurePiece pe && pe.getElement() instanceof SinglePoolElement el && oror(el);
    }

    /** A structure start made or loaded: its OROR pieces' boxes, by the chunks they cross. */
    public static void started(StructureStart start) {
        boolean any = false;
        for (StructurePiece piece : start.getPieces()) {
            if (!oror(piece)) {
                continue;
            }
            any = true;
            BoundingBox bb = piece.getBoundingBox();
            Box b = new Box(bb, start.getStructure());
            for (int cx = bb.minX() >> 4; cx <= bb.maxX() >> 4; cx++) {
                for (int cz = bb.minZ() >> 4; cz <= bb.maxZ() >> 4; cz++) {
                    BOXES.compute(ChunkPos.asLong(cx, cz), (k, old) -> {
                        if (old == null) {
                            return new Box[] {b};
                        }
                        for (Box o : old) {
                            if (o.box().equals(bb) && o.structure() == b.structure()) {
                                return old;
                            }
                        }
                        Box[] n = Arrays.copyOf(old, old.length + 1);
                        n[old.length] = b;
                        return n;
                    });
                }
            }
        }
        if (any) {
            STARTS.incrementAndGet();
            if (!said) {
                said = true;
                LOG.info("STRUCT-GUARD on (first start {})", start.getChunkPos());
            }
        }
    }

    public static void placing(StructurePiece piece) {
        if (oror(piece)) {
            PLACING.get()[0]++;
        }
    }

    public static void placed(StructurePiece piece) {
        int[] n = PLACING.get();
        if (n[0] > 0 && oror(piece)) {
            n[0]--;
        }
    }

    /**
     * (r80, the r78 audit: "構造物の保護キーにディメンション情報がない", "異なるディメンションの同一座標で保護情報が混在") Whether a
     * structure can stand in this level: its biomes are among those the level's generator makes. With no level known
     * (an older caller), any level's.
     */
    static boolean here(net.minecraft.world.level.Level level, net.minecraft.world.level.levelgen.structure.Structure st) {
        if (!(level instanceof net.minecraft.server.level.ServerLevel sl) || st == null) {
            return true;
        }
        return HERE.computeIfAbsent(sl.dimension(), k -> new ConcurrentHashMap<>()).computeIfAbsent(st, x -> {
            try {
                java.util.Set<net.minecraft.core.Holder<net.minecraft.world.level.biome.Biome>> possible = sl.getChunkSource().getGenerator().getBiomeSource().possibleBiomes();
                for (net.minecraft.core.Holder<net.minecraft.world.level.biome.Biome> b : x.biomes()) {
                    if (possible.contains(b)) {
                        return true;
                    }
                }
                return x.biomes().size() == 0;
            } catch (RuntimeException ex) {
                return true;
            }
        });
    }

    /** (r66) Whether the place lies in one of OROR's pieces, of any dimension's (the older callers'). */
    public static boolean inside(BlockPos pos) {
        return inside(null, pos);
    }

    /** (r80) Whether the place lies in one of OROR's pieces in this level. */
    public static boolean inside(net.minecraft.world.level.Level level, BlockPos pos) {
        Box[] boxes = BOXES.get(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4));
        if (boxes != null) {
            for (Box b : boxes) {
                if (b.box().isInside(pos) && here(level, b.structure())) {
                    return true;
                }
            }
        }
        return false;
    }

    /** (r66) In one of OROR's pieces, or in the four blocks under one (its footing, under the floor). */
    public static boolean insideOrUnder(BlockPos pos) {
        return insideOrUnder(null, pos);
    }

    public static boolean insideOrUnder(net.minecraft.world.level.Level level, BlockPos pos) {
        for (int d = 0; d <= 4; d++) {
            if (inside(level, pos.above(d))) {
                return true;
            }
        }
        return false;
    }

    /** Whether a world-generation write at the place is to be refused. */
    public static boolean refuse(BlockPos pos) {
        return refuse(null, pos);
    }

    public static boolean refuse(net.minecraft.world.level.Level level, BlockPos pos) {
        if (BOXES.isEmpty() || PLACING.get()[0] > 0) {
            return false;
        }
        Box[] boxes = BOXES.get(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4));
        if (boxes == null) {
            return false;
        }
        for (Box b : boxes) {
            if (b.box().isInside(pos) && here(level, b.structure())) {
                REFUSED.incrementAndGet();
                return true;
            }
        }
        return false;
    }

    /**
     * (r112) Whether a world-generation write is to be refused because it would open the ground under one of OROR's floors:
     * a full block in the four under a piece, about to become air, a fluid or a part-block. The guard above holds only the
     * piece's own box, so the land its footing stands on was still open to the features that come after it, the
     * neighbouring chunks' among them. What is as full as before (ore, dirt under a tree) is let through.
     */
    public static boolean refuseUnder(net.minecraft.server.level.WorldGenRegion region, BlockPos pos, net.minecraft.world.level.block.state.BlockState to) {
        if (BOXES.isEmpty() || PLACING.get()[0] > 0) {
            return false;
        }
        Box[] boxes = BOXES.get(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4));
        if (boxes == null) {
            return false;
        }
        for (Box b : boxes) {
            BoundingBox bb = b.box();
            if (pos.getY() < bb.minY() && pos.getY() >= bb.minY() - 4 && pos.getX() >= bb.minX() && pos.getX() <= bb.maxX()
                && pos.getZ() >= bb.minZ() && pos.getZ() <= bb.maxZ() && here(region.getLevel(), b.structure())) {
                if (full(to) || !full(region.getBlockState(pos))) {
                    return false;
                }
                UNDER_KEPT.incrementAndGet();
                if (jp.oror.reborn.ci.FootWatch.ON && UNDER_WHO.size() < 40) {
                    String who = jp.oror.reborn.ci.FootWatch.who();
                    if (UNDER_WHO.add(who)) {
                        LOG.info("STRUCT-UNDER {\"at\":\"{}\",\"under\":{},\"was\":\"{}\",\"to\":\"{}\",\"by\":\"{}\"}", pos.toShortString(), bb.minY() - pos.getY(),
                            net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(region.getBlockState(pos).getBlock()).getPath(),
                            net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(to.getBlock()).getPath(), who);
                    }
                }
                return true;
            }
        }
        return false;
    }

    private static boolean full(net.minecraft.world.level.block.state.BlockState s) {
        return !s.isAir() && s.isCollisionShapeFullBlock(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
    }
}
