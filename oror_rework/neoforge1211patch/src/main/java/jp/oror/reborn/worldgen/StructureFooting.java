package jp.oror.reborn.worldgen;

import com.mojang.datafixers.util.Either;
import java.lang.reflect.Field;
import java.util.BitSet;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.pools.SinglePoolElement;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r62) What world generation does after one of OROR's own templates is placed in a chunk (the user: floating buildings,
 * buildings broken inside). Its templates store only their blocks (the rooms are left empty, not air), so where the
 * land is higher than a building's floor the natural ground, rock, trees and grass stayed inside its halls, and where
 * the land falls away from its centre (a slope, a valley, a lake) its floor hung over the drop.
 * <ul>
 * <li>Inside: in each column of the template, between its lowest and highest block, a cell the template leaves empty
 * that holds natural ground (rock, dirt, sand, gravel, logs, leaves, snow, plants) is cleared to air; below its ground,
 * the land's water and lava too (r112).</li>
 * <li>Under: a column that starts at the template's ground (its most common lowest block, give or take one) gets a footing
 * down to the land, at most 64 blocks, through air, water, lava, leaves and plants, of the template's own lowest block
 * where that is a plain full block, of stone bricks otherwise.</li>
 * </ul>
 * Only cells inside the chunk being generated are touched (the box), so each chunk does its own part.
 */
public final class StructureFooting {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");
    private static final int MAX_FOOTING = 64;
    private static final Map<String, Shape> SHAPES = new ConcurrentHashMap<>();
    private static Field templateField;
    private static Field palettesField;
    private static volatile boolean failed;
    /** For CI (StructureAudit): pieces done, cells cleared inside, footing blocks laid. */
    public static final java.util.concurrent.atomic.AtomicLong PIECES = new java.util.concurrent.atomic.AtomicLong(),
        CLEARED = new java.util.concurrent.atomic.AtomicLong(), FOOTED = new java.util.concurrent.atomic.AtomicLong(),
        DRAINED = new java.util.concurrent.atomic.AtomicLong(), SEALED = new java.util.concurrent.atomic.AtomicLong();

    private StructureFooting() {
    }

    /** One template, as columns: its lowest and highest full block, the empty cells, its ground and footing blocks. */
    private record Shape(int sx, int sy, int sz, int[] low, int[] high, BitSet empty, BitSet filled, BitSet wet, int ground, BlockState[] foot, boolean rooms) {
    }

    private static Field field(Class<?> c, String name) throws NoSuchFieldException {
        for (Class<?> k = c; k != null; k = k.getSuperclass()) {
            try {
                Field f = k.getDeclaredField(name);
                f.setAccessible(true);
                return f;
            } catch (NoSuchFieldException ignored) {
            }
        }
        throw new NoSuchFieldException(c.getName() + "." + name);
    }

    private static boolean full(BlockState s) {
        return !s.isAir() && !s.is(Blocks.STRUCTURE_VOID) && s.isCollisionShapeFullBlock(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
    }

    /** Natural ground and growth that does not belong inside a building. */
    public static boolean natural(BlockState s) {
        return s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL)
            || s.is(BlockTags.LOGS) || s.is(BlockTags.LEAVES) || s.is(Blocks.SNOW) || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.POWDER_SNOW)
            || s.is(Blocks.CLAY) || s.is(BlockTags.TERRACOTTA) || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE)
            || s.is(BlockTags.COAL_ORES) || s.is(BlockTags.IRON_ORES) || s.is(BlockTags.COPPER_ORES) || s.is(Blocks.SHORT_GRASS)
            || s.is(Blocks.TALL_GRASS) || s.is(Blocks.FERN) || s.is(Blocks.LARGE_FERN) || s.is(BlockTags.FLOWERS)
            || s.is(Blocks.SWEET_BERRY_BUSH) || s.is(Blocks.DEAD_BUSH) || s.is(Blocks.VINE) || s.is(Blocks.MOSS_CARPET)
            || s.is(Blocks.MOSS_BLOCK) || s.is(Blocks.POINTED_DRIPSTONE) || s.is(Blocks.DRIPSTONE_BLOCK) || s.is(BlockTags.SAPLINGS)
            || s.is(Blocks.MUD) || s.is(Blocks.ICE) || s.is(Blocks.PACKED_ICE) || s.is(Blocks.BAMBOO) || s.is(Blocks.SUGAR_CANE)
            || s.is(Blocks.PUMPKIN) || s.is(Blocks.MELON) || s.is(Blocks.BROWN_MUSHROOM_BLOCK) || s.is(Blocks.RED_MUSHROOM_BLOCK)
            || s.is(Blocks.MUSHROOM_STEM) || s.is(Blocks.CACTUS);
    }

    /** What a footing goes down through. */
    private static boolean open(BlockState s) {
        // (r66) and sand, gravel and the like: the footing stopped on them, then they fell into the cave under them and
        // left a gap under the floor (the gods' check: under berit's, ferdinand's, mels' and yggdrasil's floors, after placing)
        return s.isAir() || s.is(Blocks.WATER) || s.is(Blocks.LAVA) || s.is(BlockTags.LEAVES) || s.canBeReplaced()
            || s.is(BlockTags.FLOWERS) || s.is(BlockTags.SAPLINGS) || s.is(Blocks.SNOW)
            || s.getBlock() instanceof net.minecraft.world.level.block.FallingBlock
            // and ice that melts (to water, or to air over a hollow): berit's and mels' gaps came after placing too
            || s.is(Blocks.ICE) || s.is(Blocks.FROSTED_ICE) || s.is(Blocks.POWDER_SNOW)
            // and plants that break off once their neighbours change (a cactus, cane, bamboo or dripstone under a floor
            // left air there: berit's two-block gap)
            || s.is(Blocks.CACTUS) || s.is(Blocks.SUGAR_CANE) || s.is(Blocks.BAMBOO) || s.is(Blocks.BAMBOO_SAPLING)
            || s.is(Blocks.POINTED_DRIPSTONE) || s.is(Blocks.KELP) || s.is(Blocks.KELP_PLANT) || s.is(Blocks.SEAGRASS)
            || s.is(Blocks.TALL_SEAGRASS) || s.is(BlockTags.CORALS) || s.is(Blocks.BIG_DRIPLEAF) || s.is(Blocks.BIG_DRIPLEAF_STEM);
    }

    /**
     * (r111) And what stands there without a body to stand on (a mushroom, a torch, a berry bush, a rail): the footing
     * stopped on it, and once it broke off (too much light, a neighbour gone) the floor's edge hung over a block of air
     * (the elseria citadel's edge, 0 to 6 columns a run, after placing; no enderman, no round and no OROR code took it).
     */
    private static boolean loose(BlockState s) {
        // not a tree's trunk: cocoa hangs on a jungle log, and with the log gone it fell off and left air under
        // shinra's floor (GODS-RESULT, the r111 trial)
        return !s.hasBlockEntity() && !s.isAir() && s.getFluidState().isEmpty()
            && s.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty()
            && s.getBlock().defaultDestroyTime() >= 0F && !s.is(Blocks.END_PORTAL) && !s.is(Blocks.NETHER_PORTAL);
    }

    /** (r111) what the footing went through as loose, and what part-block it stopped on: told by the structure audit */
    public static final java.util.concurrent.ConcurrentHashMap<String, java.util.concurrent.atomic.AtomicLong> THROUGH = new java.util.concurrent.ConcurrentHashMap<>(),
        STOPPED = new java.util.concurrent.ConcurrentHashMap<>();

    private static void tell(java.util.concurrent.ConcurrentHashMap<String, java.util.concurrent.atomic.AtomicLong> map, BlockState s) {
        String id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();
        java.util.concurrent.atomic.AtomicLong n = map.get(id);
        if (n == null && map.size() < 48) {
            n = map.computeIfAbsent(id, k -> new java.util.concurrent.atomic.AtomicLong());
        }
        if (n != null) {
            n.incrementAndGet();
        }
    }

    public static String told(java.util.concurrent.ConcurrentHashMap<String, java.util.concurrent.atomic.AtomicLong> map) {
        return map.entrySet().stream().sorted((a, b) -> Long.compare(b.getValue().get(), a.getValue().get())).limit(12)
            .map(e -> e.getKey() + " " + e.getValue().get()).collect(java.util.stream.Collectors.joining("; "));
    }

    private static boolean plainFoot(BlockState s) {
        Block b = s.getBlock();
        return full(s) && !s.hasBlockEntity() && !s.is(BlockTags.LEAVES) && !s.is(BlockTags.ICE) && !s.is(BlockTags.WOOL)
            && b != Blocks.GLASS && !s.is(Blocks.TINTED_GLASS) && !s.is(Blocks.GLOWSTONE) && !s.is(Blocks.SEA_LANTERN)
            && !s.is(Blocks.SHROOMLIGHT) && !s.is(Blocks.SLIME_BLOCK) && !s.is(Blocks.HONEY_BLOCK) && !s.is(Blocks.TNT)
            && !s.is(Blocks.BEDROCK) && !s.is(Blocks.BARRIER) && !s.is(BlockTags.CORAL_BLOCKS) && !s.is(Blocks.MAGMA_BLOCK)
            && !s.is(Blocks.GOLD_BLOCK) && !s.is(Blocks.DIAMOND_BLOCK) && !s.is(Blocks.EMERALD_BLOCK) && !s.is(Blocks.NETHERITE_BLOCK)
            && !s.is(Blocks.IRON_BLOCK) && !s.is(Blocks.REDSTONE_BLOCK) && !s.is(Blocks.LAPIS_BLOCK) && !s.is(Blocks.AMETHYST_BLOCK);
    }

    @SuppressWarnings("unchecked")
    private static Shape shape(SinglePoolElement el, PoolElementStructurePiece piece, WorldGenLevel level) throws ReflectiveOperationException {
        if (templateField == null) {
            templateField = field(SinglePoolElement.class, "template");
            palettesField = field(StructureTemplate.class, "palettes");
        }
        Either<ResourceLocation, StructureTemplate> either = (Either<ResourceLocation, StructureTemplate>) templateField.get(el);
        ResourceLocation id = either.left().orElse(null);
        if (id == null || !id.getNamespace().equals("oror_supreme_bosses")) {
            return null;
        }
        Shape cached = SHAPES.get(id.toString());
        if (cached != null) {
            return cached;
        }
        StructureTemplate t = level.getLevel().getStructureManager().getOrCreate(id);
        List<StructureTemplate.Palette> palettes = (List<StructureTemplate.Palette>) palettesField.get(t);
        int sx = t.getSize().getX(), sy = t.getSize().getY(), sz = t.getSize().getZ();
        int[] low = new int[sx * sz], high = new int[sx * sz];
        java.util.Arrays.fill(low, -1);
        java.util.Arrays.fill(high, -1);
        BlockState[] foot = new BlockState[sx * sz];
        boolean rooms = false;
        BitSet filled = new BitSet(sx * sy * sz), wet = new BitSet(sx * sy * sz);
        if (!palettes.isEmpty()) {
            for (StructureTemplate.StructureBlockInfo info : palettes.get(0).blocks()) {
                BlockPos p = info.pos();
                if (p.getX() < 0 || p.getY() < 0 || p.getZ() < 0 || p.getX() >= sx || p.getY() >= sy || p.getZ() >= sz) {
                    continue;
                }
                BlockState s = info.state();
                rooms |= s.is(Blocks.CAVE_AIR);
                if (s.isAir() || s.is(Blocks.STRUCTURE_VOID) || s.is(Blocks.JIGSAW)) {
                    continue;
                }
                filled.set((p.getX() * sz + p.getZ()) * sy + p.getY());
                if (!s.getFluidState().isEmpty()) {
                    wet.set((p.getX() * sz + p.getZ()) * sy + p.getY());
                }
                if (full(s)) {
                    int c = p.getX() * sz + p.getZ();
                    if (low[c] < 0 || p.getY() < low[c]) {
                        low[c] = p.getY();
                        foot[c] = s;
                    }
                    high[c] = Math.max(high[c], p.getY());
                }
            }
        }
        int[] count = new int[Math.max(1, sy)];
        for (int c = 0; c < low.length; c++) {
            if (low[c] >= 0) {
                count[low[c]]++;
            }
        }
        int ground = 0;
        for (int y = 1; y < count.length; y++) {
            if (count[y] > count[ground]) {
                ground = y;
            }
        }
        BitSet empty = new BitSet(sx * sy * sz);
        for (int c = 0; c < low.length; c++) {
            if (low[c] < 0) {
                continue;
            }
            for (int y = low[c] + 1; y < high[c]; y++) {
                int i = c * sy + y;
                if (!filled.get(i)) {
                    empty.set(i);
                }
            }
            if (foot[c] != null && !plainFoot(foot[c])) {
                foot[c] = Blocks.STONE_BRICKS.defaultBlockState();
            }
        }
        Shape s = new Shape(sx, sy, sz, low, high, empty, filled, wet, ground, foot, rooms);
        SHAPES.put(id.toString(), s);
        return s;
    }

    /**
     * (r113) A deep footing is a crag, not a wall of one block: under the first two courses the rock of a cliff, in patches
     * (the illagers' fortress on its hill stood on a sheer face of plain stone twenty blocks high).
     */
    private static BlockState rock(int x, int y, int z, BlockState foot) {
        if (!foot.is(BlockTags.STONE_BRICKS) && !foot.is(BlockTags.BASE_STONE_OVERWORLD) && !foot.is(Blocks.COBBLESTONE) && !foot.is(Blocks.BLACKSTONE)
            && !foot.is(Blocks.DEEPSLATE_BRICKS) && !foot.is(BlockTags.DIRT)) {
            return foot;
        }
        double n = Math.sin(x * 0.31 + y * 0.17) + Math.sin(z * 0.27 - y * 0.23) + Math.sin((x + z) * 0.11 + y * 0.4);
        int h = Math.floorMod((x * 73428767 ^ y * 912931 ^ z * 42317861) >>> 7, 100);
        if (h < 14) {
            return Blocks.COBBLESTONE.defaultBlockState();
        }
        if (h < 20) {
            return Blocks.MOSSY_COBBLESTONE.defaultBlockState();
        }
        return (n > 1.1 ? Blocks.ANDESITE : n < -1.2 ? Blocks.TUFF : Blocks.STONE).defaultBlockState();
    }

    /** After the piece has placed its blocks in the chunk of box. */
    public static void after(PoolElementStructurePiece piece, WorldGenLevel level, BoundingBox box) {
        if (failed || !(piece.getElement() instanceof SinglePoolElement el)) {
            return;
        }
        Shape s;
        try {
            s = shape(el, piece, level);
        } catch (ReflectiveOperationException | RuntimeException e) {
            failed = true;
            LOG.error("STRUCT-FOOTING off: cannot read templates", e);
            return;
        }
        if (s == null) {
            return;
        }
        Rotation rot = piece.getRotation();
        StructurePlaceSettings settings = new StructurePlaceSettings().setRotation(rot);
        BlockPos origin = piece.getPosition();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        BlockState air = Blocks.AIR.defaultBlockState();
        int minY = level.getMinBuildHeight();
        long cleared = 0, footed = 0, drained = 0, sealed = 0;
        for (int x = 0; x < s.sx(); x++) {
            for (int z = 0; z < s.sz(); z++) {
                int c = x * s.sz() + z;
                int low = s.low()[c];
                if (low < 0) {
                    continue;
                }
                BlockPos w = StructureTemplate.calculateRelativePosition(settings, new BlockPos(x, 0, z)).offset(origin);
                if (w.getX() < box.minX() || w.getX() > box.maxX() || w.getZ() < box.minZ() || w.getZ() > box.maxZ()) {
                    continue;
                }
                int base = origin.getY();
                // (r112) the cellars dry: where the land's own water or lava lay in the rock, a room below the building's
                // ground kept it (it is no "natural ground"), and it washed the torches and cobwebs away: 6853 cells of the
                // kingdom's cellars, 1533 of the illager city's. A stair or a fence set into it was waterlogged. A pit open
                // to the sky (the city's moat of spikes, its webbed shafts) is dried to its top, and where the bare land
                // beside a cellar or a pit holds water, a stone keeps it out. What the template itself holds wet stays
                // wet; a building without a cellar (enkou's, on the sea bed) is left as it is.
                if (low < s.ground()) {
                    // up to the first full block over it, at the ground or above: a shaft under a roof far up (the city's, at
                    // 40 blocks) kept the water of its top four rows, and that fell back down into the dried pit
                    for (int y = low + 1; y < s.sy(); y++) {
                        int i = c * s.sy() + y;
                        if (s.wet().get(i)) {
                            continue;
                        }
                        m.set(w.getX(), base + y, w.getZ());
                        BlockState in = level.getBlockState(m);
                        boolean kept = s.filled().get(i);
                        if (!in.getFluidState().isEmpty()) {
                            if (!kept) {
                                level.setBlock(m, air, 2);
                                drained++;
                            } else if (in.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED)) {
                                level.setBlock(m, in.setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.WATERLOGGED, false), 2);
                                drained++;
                            }
                        }
                        if (kept && full(in)) {
                            if (y >= s.ground()) {
                                break;
                            }
                            continue;
                        }
                        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) {
                            int nx = x + d.getStepX(), nz = z + d.getStepZ();
                            boolean own = nx >= 0 && nz >= 0 && nx < s.sx() && nz < s.sz();
                            if (own) {
                                int nl = s.low()[nx * s.sz() + nz];
                                if (nl >= 0 && nl <= y || s.filled().get((nx * s.sz() + nz) * s.sy() + y)) {
                                    continue;
                                }
                            }
                            BlockPos beside = StructureTemplate.calculateRelativePosition(settings, new BlockPos(nx, y, nz)).offset(origin);
                            // the next piece of the same building (the kingdom's four) dries its own rooms: no wall across them
                            if (!own && StructureGuard.inside(level.getLevel(), beside)) {
                                continue;
                            }
                            if (!level.getBlockState(beside).getFluidState().isEmpty()) {
                                level.setBlock(beside, (beside.getY() < 0 ? Blocks.DEEPSLATE : Blocks.STONE).defaultBlockState(), 2);
                                sealed++;
                            }
                        }
                    }
                }
                // (r113) a template with its cellars written out (cave air: the kingdom's) keeps the rock between them
                for (int y = s.rooms() ? Math.max(low, s.ground()) + 1 : low + 1; y < s.high()[c]; y++) {
                    if (!s.empty().get(c * s.sy() + y)) {
                        continue;
                    }
                    m.set(w.getX(), base + y, w.getZ());
                    if (natural(level.getBlockState(m))) {
                        level.setBlock(m, air, 2);
                        cleared++;
                    }
                }
                if (low > s.ground() + 1) {
                    continue;
                }
                BlockState foot = s.foot()[c];
                for (int d = 1; d <= MAX_FOOTING; d++) {
                    int y = base + low - d;
                    if (y < minY) {
                        break;
                    }
                    m.set(w.getX(), y, w.getZ());
                    BlockState under = level.getBlockState(m);
                    if (!open(under)) {
                        if (!loose(under)) {
                            if (!under.isCollisionShapeFullBlock(level, m)) {
                                tell(STOPPED, under);
                            }
                            break;
                        }
                        tell(THROUGH, under);
                    }
                    level.setBlock(m, d > 2 ? rock(w.getX(), y, w.getZ(), foot) : foot, 2);
                    footed++;
                }
                if (jp.oror.reborn.ci.FootWatch.ON && base + low - 1 >= minY) {
                    jp.oror.reborn.ci.FootWatch.laid(m.set(w.getX(), base + low - 1, w.getZ()), level.getBlockState(m));
                }
            }
        }
        if (PIECES.getAndIncrement() == 0) {
            LOG.info("STRUCT-FOOTING on (first piece {})", origin);
        }
        CLEARED.addAndGet(cleared);
        FOOTED.addAndGet(footed);
        DRAINED.addAndGet(drained);
        SEALED.addAndGet(sealed);
    }
}
