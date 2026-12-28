package jp.oror.reborn.metro;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceType;

/**
 * (r118) The door to a great city, in the world its people come from: a golden pass in the Nether, a violet one on the End's outer islands, in the overworld a stair down to the train. Who stands on the light in its middle is
 * taken there (MetroTravel). Its blocks are the city's own drawing "door".
 */
public final class MetroGate extends Structure {
    public static final MapCodec<MetroGate> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(settingsCodec(i), Codec.STRING.fieldOf("city").forGetter(g -> g.city)).apply(i, MetroGate::new));
    public static final StructureType<MetroGate> TYPE = () -> CODEC;
    public static final StructurePieceType PIECE = Piece::new;
    final String city;

    public MetroGate(StructureSettings settings, String city) {
        super(settings);
        this.city = city;
    }

    static ResourceKey<Structure> key(Metro m) {
        return ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "metro_gate_" + m.id));
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext c) {
        int x = c.chunkPos().getMiddleBlockX(), z = c.chunkPos().getMiddleBlockZ(), y = Integer.MIN_VALUE;
        if (this.city.equals("purgatory")) {                            // a floor with twenty-four blocks of air over it, the same at its corners, above the sea of lava
            NoiseColumn m = c.chunkGenerator().getBaseColumn(x, z, c.heightAccessor(), c.randomState());
            for (int q = 34; q < 92 && y == Integer.MIN_VALUE; q++) {
                if (!m.getBlock(q).isAir() && m.getBlock(q).getFluidState().isEmpty()) {
                    int free = 0;
                    while (free < 24 && m.getBlock(q + 1 + free).isAir()) {
                        free++;
                    }
                    if (free >= 24) {
                        y = q;
                    }
                }
            }
            if (y == Integer.MIN_VALUE) {
                return Optional.empty();
            }
            for (int k = 0; k < 4; k++) {
                NoiseColumn o = c.chunkGenerator().getBaseColumn(x + (k % 2 == 0 ? -9 : 9), z + (k < 2 ? -9 : 9), c.heightAccessor(), c.randomState());
                if (o.getBlock(y - 7).isAir() || !o.getBlock(y - 7).getFluidState().isEmpty() || !o.getBlock(y + 6).isAir()) {
                    return Optional.empty();
                }
            }
        } else {
            int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
            for (int k = 0; k < 9; k++) {                               // (level ground wider than the door: it is to be seen, not dug into a hill)
                int h = c.chunkGenerator().getFirstOccupiedHeight(x + (k % 3 - 1) * 14, z + (k / 3 - 1) * 14, Heightmap.Types.OCEAN_FLOOR_WG, c.heightAccessor(), c.randomState());
                lo = Math.min(lo, h);
                hi = Math.max(hi, h);
            }
            boolean end = this.city.equals("terminus");
            if (hi - lo > (end ? 7 : 4) || lo < (end ? 40 : c.chunkGenerator().getSeaLevel())) {
                return Optional.empty();
            }
            y = hi;
        }
        int at = y;
        return Optional.of(new GenerationStub(new BlockPos(x, y, z), b -> b.addPiece(new Piece(this.city, x, at, z))));
    }

    @Override
    public StructureType<?> type() {
        return TYPE;
    }

    public static final class Piece extends StructurePiece {
        final String city;
        final int x, y, z;

        Piece(String city, int x, int y, int z) {
            super(PIECE, 0, new BoundingBox(x - 12, y - 9, z - 12, x + 12, y + 20, z + 12));
            this.city = city;
            this.x = x;
            this.y = y;
            this.z = z;
        }

        Piece(StructurePieceSerializationContext c, CompoundTag t) {
            super(PIECE, t);
            this.city = t.getString("City");
            this.x = t.getInt("X");
            this.y = t.getInt("Y");
            this.z = t.getInt("Z");
        }

        @Override
        protected void addAdditionalSaveData(StructurePieceSerializationContext c, CompoundTag t) {
            t.putString("City", this.city);
            t.putInt("X", this.x);
            t.putInt("Y", this.y);
            t.putInt("Z", this.z);
        }

        @Override
        public void postProcess(WorldGenLevel l, StructureManager sm, ChunkGenerator g, RandomSource r, BoundingBox box, ChunkPos chunk, BlockPos pivot) {
            MetroPlan p = MetroPlan.of(this.city);
            MetroPlan.Drawing d = p.drawing("door");
            if (d == null) {
                return;
            }
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            int q = 0;
            for (int b = 0; b < d.h(); b++) {
                for (int c = 0; c < d.d(); c++) {
                    for (int a = 0; a < d.w(); a++, q++) {
                        int s = d.cells()[q];
                        if (s == 0 || !box.isInside(m.set(this.x + d.low()[0] + a, this.y + d.low()[1] + b, this.z + d.low()[2] + c))) {
                            continue;
                        }
                        BlockState st = p.state(0, s - 1);
                        l.setBlock(m, st, 2);
                        CompoundTag held = d.held().get(q);
                        if (held != null && l.getBlockEntity(m) instanceof BlockEntity e) {
                            CompoundTag t = held.copy();
                            t.putLong("LootTableSeed", r.nextLong());
                            e.loadWithComponents(t, l.registryAccess());
                        }
                    }
                }
            }
        }
    }
}
