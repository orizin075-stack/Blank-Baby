package jp.oror.reborn.metro;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.EnumSet;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.PalettedContainer;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;

/**
 * (r118) The land of a great city: its plan (MetroPlan) set down chunk by chunk, as somebody comes near and no sooner. The rules are those of tools/capitals/cityrender.c: rock up to the ground, the column on it, and then the
 * drawings in the order of their places, each block of which takes the place of what is there.
 */
public final class MetroGenerator extends ChunkGenerator {
    public static final MapCodec<MetroGenerator> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
        BiomeSource.CODEC.fieldOf("biome_source").forGetter(g -> g.biomeSource),
        Codec.STRING.fieldOf("city").forGetter(g -> g.city)).apply(i, MetroGenerator::new));
    /** (the checks) How many chunks were made, and how long it took. */
    public static final java.util.concurrent.atomic.LongAdder MADE = new java.util.concurrent.atomic.LongAdder(), NANOS = new java.util.concurrent.atomic.LongAdder();

    public final String city;
    private volatile MetroPlan plan;

    public MetroGenerator(BiomeSource biomes, String city) {
        super(biomes);
        this.city = city;
    }

    public MetroPlan plan() {
        if (this.plan == null) {
            this.plan = MetroPlan.of(this.city);
        }
        return this.plan;
    }

    @Override
    protected MapCodec<? extends ChunkGenerator> codec() {
        return CODEC;
    }

    @Override
    public CompletableFuture<ChunkAccess> fillFromNoise(Blender blender, RandomState random, StructureManager structures, ChunkAccess chunk) {
        return CompletableFuture.supplyAsync(Util.wrapThreadWithTaskName("oror_metro", () -> {
            fill(chunk);
            return chunk;
        }), Util.backgroundExecutor());
    }

    private void fill(ChunkAccess chunk) {
        long t0 = System.nanoTime();
        MetroPlan p = plan();
        int cx = chunk.getPos().x, cz = chunk.getPos().z, low = chunk.getMinBuildHeight(), high = chunk.getMaxBuildHeight();
        int x0 = cx << 4, z0 = cz << 4, lo = Integer.MAX_VALUE, deep = Integer.MIN_VALUE;
        boolean all = true;
        int[] h = new int[256], b = new int[256];
        int[][] c = new int[256][];
        for (int z = 0; z < 16; z++) {
            for (int x = 0; x < 16; x++) {
                int k = z << 4 | x;
                // (beyond the map's edge it goes on as it is there: the sea of fire, the void, the plain)
                int px = Math.clamp(x0 + x, -p.half, p.half - 1), pz = Math.clamp(z0 + z, -p.half, p.half - 1);
                MetroPlan.Tile t = p.tile(px, pz);
                int i = t == null ? 0 : p.index(px, pz);
                if (t == null || t.h()[i] == MetroPlan.VOID) {
                    all = false;
                    h[k] = Integer.MIN_VALUE;
                    continue;
                }
                h[k] = t.h()[i];
                b[k] = Math.max(low, t.b()[i]);
                c[k] = p.column(t.c()[i]);
                int from = c[k].length > 0 ? Math.min(0, c[k][0]) : 0;
                lo = Math.min(lo, h[k] + from);
                deep = Math.max(deep, b[k]);
            }
        }
        LevelChunkSection[] sections = chunk.getSections();
        int whole = 0, first = Integer.MAX_VALUE;
        if (all) {                                                      // the rock below everything: whole sections of it at once
            for (int s = (deep - low + 15) >> 4; low + (s + 1) * 16 <= lo && s < sections.length; s++) {
                LevelChunkSection old = sections[s];
                sections[s] = new LevelChunkSection(new PalettedContainer<>(Block.BLOCK_STATE_REGISTRY, p.rock, PalettedContainer.Strategy.SECTION_STATES), old.getBiomes());
                first = Math.min(first, s);
                whole = s + 1;
            }
        }
        Hand hand = new Hand(chunk, sections, low, high);
        for (int k = 0; k < 256; k++) {
            if (h[k] == Integer.MIN_VALUE) {
                continue;
            }
            int x = k & 15, z = k >> 4;
            for (int y = b[k]; y <= h[k]; y++) {
                int s = y - low >> 4;
                if (s >= first && s < whole) {
                    y = low + whole * 16 - 1;
                    continue;
                }
                hand.put(x, y, z, p.rock);
            }
            int[] r = c[k];
            for (int i = 0; i + 2 < r.length; i += 3) {
                BlockState st = p.state(0, r[i + 2]);
                for (int y = h[k] + r[i], e = h[k] + r[i + 1]; y <= e; y++) {
                    hand.put(x, y, z, st);
                }
            }
            if (b[k] == low) {
                hand.put(x, low, z, Blocks.BEDROCK.defaultBlockState());
            }
        }
        List<Integer> places = p.about(cx, cz);
        for (int at : places) {
            draw(p, hand, at, x0, z0);
        }
        hand.close();
        Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.OCEAN_FLOOR_WG, Heightmap.Types.WORLD_SURFACE_WG));
        MADE.increment();
        NANOS.add(System.nanoTime() - t0);
    }

    private static void draw(MetroPlan p, Hand hand, int at, int x0, int z0) {
        MetroPlan.Drawing g = p.drawing(p.place(at));
        int px = p.place(at + 1), py = p.place(at + 2), pz = p.place(at + 3), way = p.place(at + 4), t = way & 3;
        boolean flip = way >= 4;
        int w = g.w(), d = g.d(), wide = (t & 1) == 0 ? w : d, long_ = (t & 1) == 0 ? d : w;
        for (int X = Math.max(px, x0); X < Math.min(px + wide, x0 + 16); X++) {
            for (int Z = Math.max(pz, z0); Z < Math.min(pz + long_, z0 + 16); Z++) {
                int i = X - px, k = Z - pz, a, b;                       // where that is in the drawing
                switch (t) {
                    case 0 -> {
                        a = i;
                        b = k;
                    }
                    case 1 -> {
                        a = k;
                        b = d - 1 - i;
                    }
                    case 2 -> {
                        a = w - 1 - i;
                        b = d - 1 - k;
                    }
                    default -> {
                        a = w - 1 - k;
                        b = i;
                    }
                }
                int x = flip ? w - 1 - a : a;
                for (int y = 0; y < g.h(); y++) {
                    int q = (y * d + b) * w + x, s = g.cells()[q];
                    if (s != 0) {
                        hand.put(X & 15, py + y, Z & 15, p.state(way, s - 1));
                        CompoundTag held = g.held().get(q);
                        if (held != null) {
                            hand.hold(X, py + y, Z, held);
                        }
                    }
                }
            }
        }
    }

    /** Writes into the chunk's own sections, and tells it of what holds something. */
    private static final class Hand {
        private final ChunkAccess chunk;
        private final LevelChunkSection[] sections;
        private final int low, high;
        private final boolean[] open;
        private final BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();

        Hand(ChunkAccess chunk, LevelChunkSection[] sections, int low, int high) {
            this.chunk = chunk;
            this.sections = sections;
            this.low = low;
            this.high = high;
            this.open = new boolean[sections.length];
        }

        void put(int x, int y, int z, BlockState s) {
            if (y < this.low || y >= this.high) {
                return;
            }
            int i = y - this.low >> 4;
            LevelChunkSection sec = this.sections[i];
            if (!this.open[i]) {
                sec.acquire();
                this.open[i] = true;
            }
            BlockState was = sec.setBlockState(x, y - this.low & 15, z, s, false);
            if (was.hasBlockEntity() || s.hasBlockEntity()) {
                ChunkAccess c = this.chunk;
                this.m.set(c.getPos().getMinBlockX() + x, y, c.getPos().getMinBlockZ() + z);
                c.removeBlockEntity(this.m);
                if (s.hasBlockEntity()) {                               // (as the game's own hand does it while a world is made)
                    CompoundTag t = new CompoundTag();
                    t.putInt("x", this.m.getX());
                    t.putInt("y", y);
                    t.putInt("z", this.m.getZ());
                    t.putString("id", "DUMMY");
                    c.setBlockEntityNbt(t);
                }
            }
        }

        void hold(int x, int y, int z, CompoundTag held) {
            CompoundTag t = held.copy();
            t.putInt("x", x);
            t.putInt("y", y);
            t.putInt("z", z);
            if (t.contains("LootTable")) {
                t.putLong("LootTableSeed", BlockPos.asLong(x, y, z) * 0x5DEECE66DL + 11);
            }
            this.chunk.setBlockEntityNbt(t);
        }

        void close() {
            for (int i = 0; i < this.open.length; i++) {
                if (this.open[i]) {
                    this.sections[i].release();
                }
            }
        }
    }

    @Override
    public void applyCarvers(WorldGenRegion region, long seed, RandomState random, BiomeManager biomes, StructureManager structures, ChunkAccess chunk, GenerationStep.Carving step) {
    }

    @Override
    public void buildSurface(WorldGenRegion region, StructureManager structures, RandomState random, ChunkAccess chunk) {
    }

    @Override
    public void spawnOriginalMobs(WorldGenRegion region) {
    }

    @Override
    public int getGenDepth() {
        return plan().high - plan().low;
    }

    @Override
    public int getSeaLevel() {
        return plan().low;
    }

    @Override
    public int getMinY() {
        return plan().low;
    }

    /** The ground there, and what stands on it by its column (not the buildings). */
    public int ground(int x, int z) {
        MetroPlan p = plan();
        x = Math.clamp(x, -p.half, p.half - 1);
        z = Math.clamp(z, -p.half, p.half - 1);
        MetroPlan.Tile t = p.tile(x, z);
        int i = t == null ? 0 : p.index(x, z);
        return t == null || t.h()[i] == MetroPlan.VOID ? Integer.MIN_VALUE : t.h()[i];
    }

    @Override
    public int getBaseHeight(int x, int z, Heightmap.Types type, LevelHeightAccessor level, RandomState random) {
        int g = ground(x, z);
        return g == Integer.MIN_VALUE ? level.getMinBuildHeight() : g + 1;
    }

    @Override
    public NoiseColumn getBaseColumn(int x, int z, LevelHeightAccessor level, RandomState random) {
        int g = ground(x, z), low = level.getMinBuildHeight();
        BlockState[] s = new BlockState[g == Integer.MIN_VALUE ? 0 : Math.max(0, g - low + 1)];
        java.util.Arrays.fill(s, plan().rock);
        return new NoiseColumn(low, s);
    }

    @Override
    public void addDebugScreenInfo(List<String> info, RandomState random, BlockPos pos) {
        info.add("OROR metro: " + this.city);
    }
}
