package jp.oror.reborn.worldgen;

import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.zip.InflaterInputStream;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113) OROR's great structures packed small (tools/citadel/osb.py, structure_packed/&lt;path&gt;.osb): a template's own list of
 * blocks spends forty bytes on each; a number a cell, deflated, makes the file a sixth. Read back into the template the
 * game knows when it is asked for (PackedStructureMixin), it is the same from there on.
 */
public final class PackedStructures {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Structures");

    private PackedStructures() {
    }

    /** The template's NBT, or null if this one is not packed. */
    public static CompoundTag read(ResourceManager from, ResourceLocation id) {
        if (from == null || !id.getNamespace().equals("oror_supreme_bosses")) {
            return null;
        }
        Optional<Resource> r = from.getResource(id.withPath(p -> "structure_packed/" + p + ".osb"));
        if (r.isEmpty()) {
            return null;
        }
        try (InputStream in = new BufferedInputStream(r.get().open())) {
            byte[] magic = in.readNBytes(4);
            if (magic.length < 4 || magic[0] != 'O' || magic[1] != 'S' || magic[2] != 'B' || magic[3] != '1') {
                throw new IOException("not a packed structure");
            }
            DataInputStream d = new DataInputStream(new InflaterInputStream(in));
            byte[] head = new byte[d.readInt()];
            d.readFully(head);
            CompoundTag t = NbtIo.read(new DataInputStream(new ByteArrayInputStream(head)), NbtAccounter.unlimitedHeap());
            ListTag size = t.getList("size", Tag.TAG_INT);
            int w = size.getInt(0), h = size.getInt(1), z = size.getInt(2);
            byte[] lo = new byte[w * h * z], hi = new byte[w * h * z];
            d.readFully(lo);
            d.readFully(hi);
            Map<Integer, CompoundTag> own = new HashMap<>();
            for (Tag b : t.getList("be", Tag.TAG_COMPOUND)) {
                int[] at = ((CompoundTag) b).getIntArray("at");
                own.put((at[1] * z + at[2]) * w + at[0], ((CompoundTag) b).getCompound("nbt"));
            }
            ListTag blocks = new ListTag();
            for (int i = 0; i < lo.length; i++) {
                int s = (lo[i] & 255) | (hi[i] & 255) << 8;
                if (s == 0) {
                    continue;
                }
                CompoundTag b = new CompoundTag();
                ListTag p = new ListTag();
                p.add(IntTag.valueOf(i % w));
                p.add(IntTag.valueOf(i / w / z));
                p.add(IntTag.valueOf(i / w % z));
                b.put("pos", p);
                b.putInt("state", s - 1);
                CompoundTag n = own.get(i);
                if (n != null) {
                    b.put("nbt", n);
                }
                blocks.add(b);
            }
            t.remove("be");
            t.put("blocks", blocks);
            return t;
        } catch (IOException | RuntimeException ex) {
            LOG.error("PACKED-STRUCTURE {} cannot be read", id, ex);
            return null;
        }
    }
}
