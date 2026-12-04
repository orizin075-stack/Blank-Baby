package jp.oror.reborn.citadel;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.DeflaterOutputStream;
import java.util.zip.InflaterInputStream;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.util.datafix.DataFixers;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r91) /oror citadel upgrade (CI): the capital's template, saved by 1.20.1 (data version 3465), put through the game's own
 * data fixer once and written again at the game's version, region file by region file, into the server's folder
 * (citadel_upgraded/), for the build to ship. A chunk at the game's version is read as it is (CitadelData), without the
 * data fixer, which after the server had run a while worked its rules out again for minutes on one worker for each
 * chunk of the capital: in every full CI run the capital never finished loading and its people never came.
 * <p>
 * Each chunk's tag is fixed as CitadelData fixes it (the chunk without its entities, then the entities on their own) and
 * written back with the entities in it; the files keep their layout (the chunks in the same order, each zlib'd NBT).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CitadelUpgrade {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Citadel");
    public static volatile boolean done;

    private CitadelUpgrade() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("citadel").requires(s -> s.hasPermission(2))
            .then(Commands.literal("upgrade").executes(c -> start(c.getSource())))));
    }

    private static int start(CommandSourceStack src) {
        Path out = src.getServer().getServerDirectory().resolve("citadel_upgraded");
        Thread t = new Thread(() -> {
            try {
                run(out);
            } catch (Throwable ex) {
                LOG.error("CITADEL-UPGRADE failed", ex);
                LOG.info("CITADEL-UPGRADE {\"ok\":false,\"error\":\"{}\"}", ex.toString().replace('"', '\''));
            } finally {
                done = true;
            }
        }, "OROR citadel upgrade");
        t.setDaemon(true);
        t.start();
        src.sendSuccess(() -> Component.literal("citadel upgrade started"), false);
        return 1;
    }

    static void run(Path out) throws Exception {
        Files.createDirectories(out);
        int current = CitadelData.CURRENT, files = 0, chunks = 0, fixed = 0, entityChunks = 0;
        long bytesIn = 0, bytesOut = 0, t0 = System.nanoTime();
        for (int rx = -2; rx <= 1; rx++) {
            for (int rz = -2; rz <= 1; rz++) {
                byte[] data = CitadelData.regionBytes(rx, rz);
                if (data == null) {
                    continue;
                }
                if (data.length < 10 || !new String(data, 0, 5, StandardCharsets.US_ASCII).equals("OCV12") || data[5] != 1) {
                    throw new IllegalStateException("region " + rx + " " + rz + " has an unknown format");
                }
                ByteBuffer b = ByteBuffer.wrap(data);
                int count = b.getInt(6), base = 10 + count * 10;
                byte[][] payloads = new byte[count][];
                byte[] lx = new byte[count], lz = new byte[count];
                for (int i = 0; i < count; i++) {
                    int p = 10 + i * 10;
                    lx[i] = data[p];
                    lz[i] = data[p + 1];
                    int off = b.getInt(p + 2), len = b.getInt(p + 6);
                    CompoundTag tag;
                    try (DataInputStream in = new DataInputStream(new InflaterInputStream(new ByteArrayInputStream(data, base + off, len)))) {
                        tag = NbtIo.read(in);
                    }
                    int version = tag.contains("DataVersion", Tag.TAG_ANY_NUMERIC) ? tag.getInt("DataVersion") : CitadelData.DATA_VERSION;
                    if (version < current) {
                        CompoundTag entities = tag.getCompound("Entities");
                        tag.remove("Entities");
                        tag = DataFixTypes.CHUNK.updateToCurrentVersion(DataFixers.getDataFixer(), tag, version);
                        NbtUtils.addCurrentDataVersion(tag);
                        if (!entities.isEmpty()) {
                            int ev = entities.contains("DataVersion", Tag.TAG_ANY_NUMERIC) ? entities.getInt("DataVersion") : version;
                            entities = DataFixTypes.ENTITY_CHUNK.updateToCurrentVersion(DataFixers.getDataFixer(), entities, ev);
                            NbtUtils.addCurrentDataVersion(entities);
                            tag.put("Entities", entities);
                            entityChunks++;
                        }
                        fixed++;
                    }
                    ByteArrayOutputStream raw = new ByteArrayOutputStream();
                    try (DataOutputStream o = new DataOutputStream(new DeflaterOutputStream(raw))) {
                        NbtIo.write(tag, o);
                    }
                    payloads[i] = raw.toByteArray();
                    bytesIn += len;
                    bytesOut += payloads[i].length;
                    chunks++;
                    if (chunks % 500 == 0) {
                        LOG.info("CITADEL-UPGRADE-PROGRESS {\"chunks\":{},\"seconds\":{}}", chunks, (System.nanoTime() - t0) / 1_000_000_000L);
                    }
                }
                ByteArrayOutputStream file = new ByteArrayOutputStream();
                DataOutputStream o = new DataOutputStream(file);
                o.write("OCV12".getBytes(StandardCharsets.US_ASCII));
                o.writeByte(1);
                o.writeInt(count);
                int off = 0;
                for (int i = 0; i < count; i++) {
                    o.writeByte(lx[i]);
                    o.writeByte(lz[i]);
                    o.writeInt(off);
                    o.writeInt(payloads[i].length);
                    off += payloads[i].length;
                }
                for (byte[] p : payloads) {
                    o.write(p);
                }
                o.flush();
                Files.write(out.resolve("r." + rx + "." + rz + ".bin"), file.toByteArray());
                files++;
            }
        }
        LOG.info("CITADEL-UPGRADE {\"ok\":true,\"to\":{},\"files\":{},\"chunks\":{},\"fixed\":{},\"entityChunks\":{},\"bytesIn\":{},\"bytesOut\":{},\"seconds\":{}}",
            current, files, chunks, fixed, entityChunks, bytesIn, bytesOut, (System.nanoTime() - t0) / 1_000_000_000L);
    }
}
