package jp.oror.reborn.realm;

import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.lang.ref.SoftReference;
import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.citadel.Lzma;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;

/** (r118) The towns' plans, a country's packed in one piece (tools/pack_towns.py): unpacked when the first of them is asked for, and let go when the room is wanted. */
public final class Towns {
    private record Country(byte[] all, Map<String, int[]> at) {
    }

    private static final Map<String, SoftReference<Country>> READ = new HashMap<>();

    private Towns() {
    }

    /** "folk_wa/castle", "folk/keep" ... */
    public static CompoundTag read(String key) throws IOException {
        int i = key.indexOf('/');
        Country c = country(key.substring(0, i));
        int[] at = c.at.get(key.substring(i + 1));
        if (at == null) {
            throw new FileNotFoundException("growth/" + key);
        }
        return NbtIo.read(new DataInputStream(new ByteArrayInputStream(c.all, at[0], at[1])), NbtAccounter.unlimitedHeap());
    }

    private static synchronized Country country(String name) throws IOException {
        SoftReference<Country> r = READ.get(name);
        Country c = r == null ? null : r.get();
        if (c != null) {
            return c;
        }
        byte[] file;
        try (InputStream in = Towns.class.getResourceAsStream("/data/oror_supreme_bosses/structure_packed/growth/" + name + ".otl")) {
            if (in == null) {
                throw new FileNotFoundException("growth/" + name);
            }
            file = in.readAllBytes();
        }
        ByteArrayInputStream b = new ByteArrayInputStream(file);
        DataInputStream d = new DataInputStream(b);
        if (d.readInt() != 0x4F544C31) {
            throw new IOException("growth/" + name + " is no such file");
        }
        Map<String, int[]> at = new HashMap<>();
        int n = d.readInt(), from = 0;
        for (int i = 0; i < n; i++) {
            String s = d.readUTF();
            int size = d.readInt();
            at.put(s, new int[] {from, size});
            from += size;
        }
        c = new Country(Lzma.unpack(file, file.length - b.available(), from), at);
        READ.put(name, new SoftReference<>(c));
        return c;
    }
}
