package jp.oror.reborn.ci;

import java.io.BufferedOutputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.zip.GZIPOutputStream;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "砦とかがきちんと生成されていてどんな場所化を画像で確かめて") The blocks of a structure as the world built
 * it, with the land round it, written to worldshots/&lt;name&gt;.bin.gz for tools/worldshot: a line of JSON (its place, size, the
 * states with their map colour, light, kind and boxes; the people), then one short a block (y, z, x).
 */
public final class WorldShot {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");

    private WorldShot() {
    }

    public static void take(ServerLevel level, String name, BoundingBox bb, int margin) {
        long t0 = System.nanoTime();
        try {
            int x0 = bb.minX() - margin, x1 = bb.maxX() + margin, z0 = bb.minZ() - margin, z1 = bb.maxZ() + margin;
            int low = bb.minY(), high = level.getMinBuildHeight();
            for (int x = x0; x <= x1; x++) {
                for (int z = z0; z <= z1; z++) {
                    LevelChunk c = level.getChunkSource().getChunkNow(x >> 4, z >> 4);
                    if (c != null) {
                        int h = c.getHeight(Heightmap.Types.WORLD_SURFACE, x & 15, z & 15);
                        low = Math.min(low, h - 3);
                        high = Math.max(high, h + 1);
                    }
                }
            }
            low = Math.max(level.getMinBuildHeight(), Math.max(low, bb.minY() - 48));
            high = Math.min(level.getMaxBuildHeight() - 1, Math.max(high, bb.minY() + 1));
            int w = x1 - x0 + 1, h = high - low + 1, d = z1 - z0 + 1;
            byte[] cells = new byte[w * h * d * 2];
            Map<BlockState, Integer> ids = new HashMap<>();
            StringBuilder pal = new StringBuilder();
            BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
            int holes = 0;
            for (int z = 0; z < d; z++) {
                for (int x = 0; x < w; x++) {
                    LevelChunk c = level.getChunkSource().getChunkNow(x0 + x >> 4, z0 + z >> 4);
                    holes += c == null ? 1 : 0;
                    for (int y = 0; y < h && c != null; y++) {
                        BlockState s = c.getBlockState(m.set(x0 + x, low + y, z0 + z));
                        Integer id = s.isAir() ? Integer.valueOf(0) : ids.get(s);
                        if (id == null) {
                            id = ids.size() + 1;
                            ids.put(s, id);
                            pal.append(pal.length() > 0 ? "," : "").append("[\"").append(s.toString().replace("\"", "")).append("\",")
                                .append(s.getMapColor(level, m).col).append(',').append(s.getLightEmission()).append(',').append(kind(s)).append(",[").append(boxes(s)).append("]]");
                        }
                        int i = ((y * d + z) * w + x) * 2;
                        cells[i] = (byte) (int) id;
                        cells[i + 1] = (byte) (id >> 8);
                    }
                }
            }
            StringBuilder who = new StringBuilder();
            for (Entity e : level.getEntitiesOfClass(Entity.class, new AABB(x0, low, z0, x1 + 1, high + 1, z1 + 1),
                x -> x.isAlive() && (x instanceof LivingEntity || x.getTags().contains(jp.oror.reborn.vehicle.RoyalPilots.CREWED)))) {
                who.append(who.length() > 0 ? "," : "").append(String.format(Locale.ROOT, "[\"%s\",%.1f,%.1f,%.1f,%.1f,%.1f]", EntityType.getKey(e.getType()),
                    e.getX() - x0, e.getY() - low, e.getZ() - z0, e.getBbWidth(), e.getBbHeight()));
            }
            BlockPos mid = bb.getCenter();
            String biome = level.getBiome(new BlockPos(mid.getX(), level.getHeight(Heightmap.Types.WORLD_SURFACE, mid.getX(), mid.getZ()), mid.getZ()))
                .unwrapKey().map(k -> k.location().toString()).orElse("?");
            String head = String.format(Locale.ROOT, "{\"id\":\"%s\",\"dim\":\"%s\",\"biome\":\"%s\",\"origin\":[%d,%d,%d],\"size\":[%d,%d,%d],\"box\":[%d,%d,%d,%d,%d,%d],\"holes\":%d,\"palette\":[%s],\"entities\":[%s]}\n",
                name, level.dimension().location(), biome, x0, low, z0, w, h, d, bb.minX() - x0, bb.minY() - low, bb.minZ() - z0, bb.maxX() - x0, bb.maxY() - low,
                bb.maxZ() - z0, holes, pal, who);
            Path dir = Path.of("worldshots");
            Files.createDirectories(dir);
            try (OutputStream o = new GZIPOutputStream(new BufferedOutputStream(Files.newOutputStream(dir.resolve(name + ".bin.gz"))))) {
                o.write(head.getBytes(StandardCharsets.UTF_8));
                o.write(cells);
            }
            LOG.info("WORLD-SHOT {\"id\":\"{}\",\"size\":\"{}x{}x{}\",\"holes\":{},\"ms\":{}}", name, w, h, d, holes, (System.nanoTime() - t0) / 1000000);
        } catch (Exception | OutOfMemoryError ex) {
            LOG.warn("WORLD-SHOT of {} failed", name, ex);
        }
    }

    /** 0 a block, 1 a fluid, 2 something one walks through (a plant, a torch). */
    private static int kind(BlockState s) {
        return s.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock ? 1 : s.blocksMotion() ? 0 : 2;
    }

    /** Its shape, in sixteenths (six numbers a box); nothing for a full block. */
    private static String boxes(BlockState s) {
        try {
            VoxelShape shape = s.getShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
            StringBuilder b = new StringBuilder();
            for (AABB a : shape.toAabbs()) {
                double[] v = {a.minX, a.minY, a.minZ, a.maxX, a.maxY, a.maxZ};
                for (double x : v) {
                    b.append(b.length() > 0 ? "," : "").append(Math.max(0, Math.min(16, Math.round(x * 16))));
                }
            }
            return b.toString().equals("0,0,0,16,16,16") ? "" : b.toString();
        } catch (RuntimeException ex) {
            return "";
        }
    }
}
