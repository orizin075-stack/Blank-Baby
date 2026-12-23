package jp.oror.reborn.client;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;

/**
 * (r113) The rigs' meshes lie in the jar packed ("ORM4", tools/pack_mesh.py: each column by itself, as steps, high bytes apart from low), a third of their size; here they are
 * laid out again as the very bytes the readers know ("ORM3"). A file that is not packed is handed on as it is.
 */
public final class MeshPack {
    private final byte[] in;
    private final ByteArrayOutputStream out;
    private int at;

    private MeshPack(byte[] in) {
        this.in = in;
        this.out = new ByteArrayOutputStream(in.length + 16);
    }

    public static InputStream open(InputStream raw) {
        if (raw == null) {
            return null;
        }
        try (raw) {
            byte[] b = raw.readAllBytes();
            return new ByteArrayInputStream(b.length > 8 && b[0] == 'O' && b[1] == 'R' && b[2] == 'M' && b[3] == '4' ? new MeshPack(b).laidOut() : b);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private int count() {
        int n = (this.in[this.at] & 255) << 24 | (this.in[this.at + 1] & 255) << 16 | (this.in[this.at + 2] & 255) << 8 | this.in[this.at + 3] & 255;
        this.out.write(this.in, this.at, 4);
        this.at += 4;
        return n;
    }

    /** m numbers of 16 bits into `to`, each `step` bytes after the last. */
    private void column(int m, byte[] to, int from, int step) {
        int p = 0;
        for (int i = 0, o = from; i < m; i++, o += step) {
            p += (this.in[this.at + i] & 255) << 8 | this.in[this.at + m + i] & 255;
            to[o] = (byte) (p >> 8);
            to[o + 1] = (byte) p;
        }
        this.at += 2 * m;
    }

    private byte[] laidOut() {
        this.out.write('O');
        this.out.write('R');
        this.out.write('M');
        this.out.write('3');
        this.at = 4;
        for (int bones = this.count(); bones > 0; bones--) {
            int vc = this.count();
            if (vc <= 0) {
                continue;
            }
            byte[] v = new byte[vc * 13];
            for (int k = 0; k < 5; k++) {
                this.column(vc, v, 2 * k, 13);
            }
            for (int k = 10; k < 13; k++) {
                int p = 0;
                for (int i = 0; i < vc; i++) {
                    p += this.in[this.at + i];
                    v[i * 13 + k] = (byte) p;
                }
                this.at += vc;
            }
            this.out.write(v, 0, v.length);
            for (int q = 0; q < 2; q++) {
                byte[] c = new byte[this.count() * 8];
                this.column(c.length / 2, c, 0, 2);
                this.out.write(c, 0, c.length);
            }
        }
        return this.out.toByteArray();
    }

    /** For the tests: a mesh read back, against its fingerprint. */
    static byte[] bytes(byte[] packed) {
        return new MeshPack(packed).laidOut();
    }
}
