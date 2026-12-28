package jp.oror.reborn.citadel;

import java.io.IOException;
import java.util.Arrays;

/**
 * (r114) Unpacks an .lzma file (13 bytes of header: the properties, the dictionary's size, the length; then the range coder's stream), after the format's own specification. The capital's template takes four megabytes less
 * in the jar this way than with each of its chunks deflated for itself; Java has nothing of its own for it.
 */
public final class Lzma {
    private static final int LEN = 0, LEN_CHOICE = 0, LEN_LOW = 2, LEN_MID = LEN_LOW + (16 << 3), LEN_HIGH = LEN_MID + (16 << 3), LEN_ALL = LEN_HIGH + 256;

    private final byte[] in;
    private int at, range = -1, code;

    private Lzma(byte[] in, int at) throws IOException {
        this.in = in;
        if (in[at] != 0) {
            throw new IOException("lzma: a damaged stream");
        }
        for (int i = 1; i < 5; i++) {
            code = code << 8 | in[at + i] & 255;
        }
        this.at = at + 5;
    }

    private int bit(short[] p, int i) throws IOException {
        int bound = (range >>> 11) * p[i], b;
        if (Integer.compareUnsigned(code, bound) < 0) {
            range = bound;
            p[i] += (short) (2048 - p[i] >>> 5);
            b = 0;
        } else {
            range -= bound;
            code -= bound;
            p[i] -= (short) (p[i] >>> 5);
            b = 1;
        }
        if ((range & 0xFF000000) == 0) {
            next();
        }
        return b;
    }

    private void next() throws IOException {
        if (at >= in.length) {
            throw new IOException("lzma: the stream ends early");
        }
        range <<= 8;
        code = code << 8 | in[at++] & 255;
    }

    private int direct(int n) throws IOException {
        int r = 0;
        while (n-- > 0) {
            range >>>= 1;
            code -= range;
            int t = 0 - (code >>> 31);
            code += range & t;
            if ((range & 0xFF000000) == 0) {
                next();
            }
            r = (r << 1) + t + 1;
        }
        return r;
    }

    private int tree(short[] p, int base, int bits) throws IOException {
        int m = 1;
        for (int i = 0; i < bits; i++) {
            m = m << 1 | bit(p, base + m);
        }
        return m - (1 << bits);
    }

    private int back(short[] p, int base, int bits) throws IOException {
        int m = 1, s = 0;
        for (int i = 0; i < bits; i++) {
            int b = bit(p, base + m);
            m = m << 1 | b;
            s |= b << i;
        }
        return s;
    }

    private int length(short[] p, int pos) throws IOException {
        if (bit(p, LEN_CHOICE) == 0) {
            return tree(p, LEN_LOW + (pos << 3), 3);
        }
        return bit(p, LEN_CHOICE + 1) == 0 ? 8 + tree(p, LEN_MID + (pos << 3), 3) : 16 + tree(p, LEN_HIGH, 8);
    }

    private static short[] even(int n) {
        short[] p = new short[n];
        Arrays.fill(p, (short) 1024);
        return p;
    }

    /** size: how long it is unpacked, where the header does not say. */
    public static byte[] unpack(byte[] file, int from, int size) throws IOException {
        int d = file[from] & 255, lc = d % 9, lp = d / 9 % 5, pb = d / 45;
        long says = 0;
        for (int i = 0; i < 8; i++) {
            says |= (file[from + 5 + i] & 255L) << 8 * i;
        }
        byte[] out = new byte[says >= 0 && says < Integer.MAX_VALUE - 16 ? (int) says : size];
        Lzma z = new Lzma(file, from + 13);
        short[] lit = even(0x300 << lc + lp), match = even(12 << 4), rep = even(12), rep0 = even(12), rep1 = even(12), rep2 = even(12), rep0long = even(12 << 4), slot = even(4 << 6), far = even(128), align = even(16), len = even(LEN_ALL), again = even(LEN_ALL);
        int state = 0, r0 = 0, r1 = 0, r2 = 0, r3 = 0, n = 0;
        while (n < out.length) {
            int pos = n & (1 << pb) - 1;
            if (z.bit(match, (state << 4) + pos) == 0) {
                int before = n > 0 ? out[n - 1] & 255 : 0, base = 0x300 * (((n & (1 << lp) - 1) << lc) + (before >> 8 - lc)), m = 1;
                if (state >= 7) {
                    int by = out[n - r0 - 1] & 255;
                    do {
                        int mb = by >> 7 & 1;
                        by <<= 1;
                        int b = z.bit(lit, base + (1 + mb << 8) + m);
                        m = m << 1 | b;
                        if (mb != b) {
                            break;
                        }
                    } while (m < 0x100);
                }
                while (m < 0x100) {
                    m = m << 1 | z.bit(lit, base + m);
                }
                out[n++] = (byte) m;
                state = state < 4 ? 0 : state < 10 ? state - 3 : state - 6;
                continue;
            }
            int l;
            if (z.bit(rep, state) != 0) {
                if (n == 0) {
                    throw new IOException("lzma: damaged");
                }
                if (z.bit(rep0, state) == 0) {
                    if (z.bit(rep0long, (state << 4) + pos) == 0) {
                        state = state < 7 ? 9 : 11;
                        out[n] = out[n - r0 - 1];
                        n++;
                        continue;
                    }
                } else {
                    int dist;
                    if (z.bit(rep1, state) == 0) {
                        dist = r1;
                    } else {
                        if (z.bit(rep2, state) == 0) {
                            dist = r2;
                        } else {
                            dist = r3;
                            r3 = r2;
                        }
                        r2 = r1;
                    }
                    r1 = r0;
                    r0 = dist;
                }
                l = z.length(again, pos);
                state = state < 7 ? 8 : 11;
            } else {
                r3 = r2;
                r2 = r1;
                r1 = r0;
                l = z.length(len, pos);
                state = state < 7 ? 7 : 10;
                int s = z.tree(slot, Math.min(l, 3) << 6, 6);
                if (s < 4) {
                    r0 = s;
                } else {
                    int bits = (s >> 1) - 1;
                    r0 = (2 | s & 1) << bits;
                    r0 += s < 14 ? z.back(far, r0 - s, bits) : (z.direct(bits - 4) << 4) + z.back(align, 0, 4);
                }
                if (r0 == -1) {                                         // the mark of the end
                    return Arrays.copyOf(out, n);
                }
            }
            l += 2;
            if (r0 < 0 || r0 >= n) {
                throw new IOException("lzma: damaged");
            }
            for (int e = Math.min(out.length, n + l); n < e; n++) {
                out[n] = out[n - r0 - 1];
            }
        }
        return out;
    }
}
