import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.channels.FileChannel;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import jp.oror.reborn.metro.FarCity;

/** java Try <raw> <out.png> <hole> ex ey ez ax ay az fov [...]: the far view of a city (metro/FarCity) alone, as MetroFar will show it. */
public class Try {
    static ByteBuffer b;

    public static void main(String[] a) throws Exception {
        long t0 = System.nanoTime();
        try (FileChannel c = FileChannel.open(Path.of(a[0]))) {
            b = c.map(FileChannel.MapMode.READ_ONLY, 0, c.size()).order(ByteOrder.LITTLE_ENDIAN);
        }
        String city = new File(a[0]).getName().replace(".raw", "");
        int n = b.getInt(), low = b.getInt(), high = b.getInt(), np = b.getInt(), nb = b.getInt(), nc = b.getInt(), nr = b.getInt(), nt = b.getInt(), nl = b.getInt(), base = b.getInt(), half = n / 2;
        int[] rgb = new int[np];
        byte[] light = new byte[np];
        boolean[] clear = new boolean[np];
        for (int i = 0; i < np; i++) {
            float[] f = new float[8];
            for (int k = 0; k < 8; k++) {
                f[k] = b.getFloat();
            }
            b.position(b.position() + 12);
            for (int k = 0; k < 3; k++) {
                rgb[i] |= Math.min(255, (int) ((f[k] + f[3 + k]) * 127.5F)) << 16 - 8 * k;
            }
            light[i] = (byte) Math.round(f[6] * 15);
            clear[i] = f[7] < .9F;
        }
        b.position(b.position() + nb * 36 + 8 * base * 2 + 4);
        int at = b.position();
        int H = at, B = at + n * n * 2, C = B + n * n * 2, q = C + n * n * 2;
        int[] cat = new int[nc + 1];
        for (int i = 0; i <= nc; i++) {
            cat[i] = b.getInt(q + i * 4);
        }
        q += (nc + 1) * 4;
        int[][] col = new int[nc][3];
        for (int i = 0; i < nc; i++) {                                  // (as MetroFar.tops does it)
            int top = 0, up = 0, lit = 0, best = -99;
            for (int r = cat[i]; r < cat[i + 1]; r++) {
                int from = b.getInt(q + r * 12), to = b.getInt(q + r * 12 + 4), st = b.getInt(q + r * 12 + 8);
                if (st == 0) {
                    continue;
                }
                if (from <= 0 && to >= best) {
                    best = to;
                    top = st;
                }
                lit = Math.max(lit, light[st]);
                if (from >= 6 && !clear[st]) {
                    up = Math.max(up, to);
                    top = st;
                }
            }
            col[i] = new int[] {top, up, lit};
        }
        q += nr * 12;
        float[] dusk = switch (city) {
            case "jackpot" -> new float[] {.15F, .14F, .24F};
            case "purgatory" -> new float[] {.40F, .24F, .20F};
            default -> new float[] {.36F, .31F, .46F};
        }, lamp = switch (city) {
            case "jackpot" -> new float[] {1F, .88F, .70F};
            case "purgatory" -> new float[] {1F, .62F, .34F};
            default -> new float[] {.86F, .74F, 1F};
        };
        FarCity far = new FarCity(half, rgb, light, clear, dusk, lamp, 1), wide = new FarCity(half, rgb, light, clear, dusk, lamp, 2);
        FarCity.Shape[] s = new FarCity.Shape[nt], s2 = new FarCity.Shape[nt];
        long cells = 0;
        for (int i = 0; i < nt; i++) {
            int w = b.getInt(q), h = b.getInt(q + 4), d = b.getInt(q + 8);
            char[] c = new char[w * h * d];
            b.position(q + 12);
            b.slice().order(ByteOrder.LITTLE_ENDIAN).asCharBuffer().get(c);
            q += 12 + c.length * 2;
            s[i] = far.shape(w, h, d, c);
            s2[i] = wide.shape(w, h, d, c);
            cells += c.length;
        }
        long t1 = System.nanoTime();
        far.face = wide.face = city.equals("jackpot") ? 100 : city.equals("purgatory") ? 150 : 170;
        far.floor = wide.floor = city.equals("jackpot") ? 90 : -4096;
        if (a.length < 3) {
            long[] by = new long[nt], many = new long[nt];
            for (int i = 0; i < nl; i++) {
                int k = b.getInt(q + i * 20);
                by[k] += far.pieces(s[k]);
                many[k]++;
            }
            Integer[] o = new Integer[nt];
            java.util.Arrays.setAll(o, i -> i);
            java.util.Arrays.sort(o, (x, y) -> Long.compare(by[y], by[x]));
            for (int i = 0; i < 30; i++) {
                System.out.println("  drawing " + o[i] + " places " + many[o[i]] + " pieces " + by[o[i]]);
            }
            return;
        }
        for (int i = 0; i < nl; i++) {
            far.place(s[b.getInt(q)], b.getInt(q + 4), b.getInt(q + 8), b.getInt(q + 12), b.getInt(q + 16));
            wide.place(s2[b.getInt(q)], b.getInt(q + 4), b.getInt(q + 8), b.getInt(q + 12), b.getInt(q + 16));
            q += 20;
        }
        int houses = far.count;
        FarCity.Land land = (x, z, o) -> {
            int i = ((z + half) * n + x + half) * 2;
            int c = b.getShort(C + i) & 0xffff;
            o[0] = b.getShort(H + i);
            o[1] = b.getShort(B + i);
            if (o[0] != FarCity.VOID) {
                o[0] += col[c][1];
            }
            o[2] = col[c][0];
            o[3] = col[c][2];
        };
        far.ground(land, city.equals("terminus"));
        wide.ground(land, city.equals("terminus"));
        far.sort();
        wide.sort();
        System.out.println("the wide one " + wide.count);
        long t2 = System.nanoTime();
        System.out.printf("%s: cells %d M, pieces of buildings %d, of the ground %d, all %d = %d MB; drawings %d ms, the rest %d ms%n", city, cells / 1000000, houses, far.count - houses, far.count, far.count * 64L >> 20, (t1 - t0) / 1000000, (t2 - t1) / 1000000);
        if (a[1].equals("cost")) {
            Cost.of(far, wide, half, city);
            return;
        }
        for (int k = 1; k + 8 < a.length; k += 9) {
            double[] v = new double[8];
            for (int i = 0; i < 8; i++) {
                v[i] = Double.parseDouble(a[k + 1 + i]);
            }
            draw(far, wide, half, city, a[k], v);
        }
    }

    static void draw(FarCity f1, FarCity f2, int half, String city, String out, double[] v) throws Exception {
        FarCity f = f1;
        int W = 1280, H = 720;
        float[] zb = new float[W * H];
        int[] px = new int[W * H];
        double hole = v[0];
        double[] e = {v[1], v[2], v[3]}, d = {v[4] - v[1], v[5] - v[2], v[6] - v[3]};
        double l = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
        for (int i = 0; i < 3; i++) {
            d[i] /= l;
        }
        double rl = Math.hypot(d[0], d[2]);
        double[] r = {-d[2] / rl, 0, d[0] / rl}, u = {r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]};
        double lens = H / 2.0 / Math.tan(Math.toRadians(v[7]) / 2);
        int[] fog = city.equals("jackpot") ? new int[] {0x3A, 0x22, 0x3E} : city.equals("purgatory") ? new int[] {0x4A, 0x18, 0x10} : new int[] {0x2A, 0x1C, 0x3E};
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
                double dy = d[1] * lens + u[1] * (H / 2.0 - y), len = Math.sqrt(lens * lens + (x - W / 2.0) * (x - W / 2.0) + (H / 2.0 - y) * (H / 2.0 - y)), s = Math.max(0, dy / len), g = Math.exp(-s * 5) * .9 + .1;
                px[y * W + x] = (int) (fog[0] * g) << 16 | (int) (fog[1] * g) << 8 | (int) (Math.min(255, fog[2] * g + 6));
            }
        }
        int drawn = 0;
        boolean[] near = new boolean[f1.tiles * f1.tiles], not = new boolean[near.length];
        boolean one = System.getenv("ONE") != null;
        for (int z2 = 0; z2 < (one ? 1 : 2); z2++) {
        f = z2 == 0 ? f1 : f2;
        if (!one) {
            f.leave(e[0], e[1], e[2], near, not);
        }
        for (int t = 0; t < f.tiles * f.tiles; t++) {
            double tx = (t % f.tiles + .5) * FarCity.TILE - half, tz = (t / f.tiles + .5) * FarCity.TILE - half;
            if (not[t] || Math.hypot(tx - e[0], tz - e[2]) < hole) {
                continue;
            }
            for (int i = f.first[t * 6]; i < f.first[t * 6 + 6]; i++) {
                long q = f.at[i];
                int k = FarCity.way(q);
                double x = FarCity.x(q), y = FarCity.y(q), z = FarCity.z(q), a = FarCity.u(q), b = FarCity.v(q);
                if (k == 0 && e[0] > x || k == 1 && e[0] < x || k == 2 && e[1] > y || k == 3 && e[1] < y || k == 4 && e[2] > z || k == 5 && e[2] < z) {
                    continue;
                }
                double[][] p = {{x, y, z}, k < 2 ? new double[] {x, y, z + a} : new double[] {x + a, y, z}, k < 2 ? new double[] {x, y + b, z + a} : k < 4 ? new double[] {x + a, y, z + b} : new double[] {x + a, y + b, z}, k == 2 || k == 3 ? new double[] {x, y, z + b} : new double[] {x, y + b, z}};
                double[][] s = new double[4][];
                boolean ok = true;
                for (int c = 0; c < 4; c++) {
                    double qx = p[c][0] - e[0], qy = p[c][1] - e[1], qz = p[c][2] - e[2], w = qx * d[0] + qy * d[1] + qz * d[2];
                    if (w < 1) {
                        ok = false;
                        break;
                    }
                    s[c] = new double[] {W / 2.0 + (qx * r[0] + qy * r[1] + qz * r[2]) / w * lens, H / 2.0 - (qx * u[0] + qy * u[1] + qz * u[2]) / w * lens, 1 / w};
                }
                if (!ok) {
                    continue;
                }
                drawn++;
                double w = 1 / s[0][2], haze = (1 - Math.exp(-Math.max(0, w - 150) / 1500)) * (1 - .45 * ((f.colour[i] >>> 24) / 15.0));
                int c = f.colour[i], rr = (int) ((c >> 16 & 255) * (1 - haze) + fog[0] * haze), gg = (int) ((c >> 8 & 255) * (1 - haze) + fog[1] * haze), bb = (int) ((c & 255) * (1 - haze) + fog[2] * haze);
                tri(s[0], s[1], s[2], rr << 16 | gg << 8 | bb, zb, px, W, H);
                tri(s[0], s[2], s[3], rr << 16 | gg << 8 | bb, zb, px, W, H);
            }
        }
        }
        BufferedImage im = new BufferedImage(W, H, BufferedImage.TYPE_INT_RGB);
        im.setRGB(0, 0, W, H, px, 0, W);
        ImageIO.write(im, "png", new File(out));
        System.out.println(out + " " + drawn);
    }

    static void tri(double[] a, double[] b, double[] c, int col, float[] zb, int[] px, int W, int H) {
        double area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (Math.abs(area) < 1e-9) {
            return;
        }
        int x0 = (int) Math.max(0, Math.floor(Math.min(a[0], Math.min(b[0], c[0])))), x1 = (int) Math.min(W - 1, Math.ceil(Math.max(a[0], Math.max(b[0], c[0])))), y0 = (int) Math.max(0, Math.floor(Math.min(a[1], Math.min(b[1], c[1])))), y1 = (int) Math.min(H - 1, Math.ceil(Math.max(a[1], Math.max(b[1], c[1]))));
        for (int y = y0; y <= y1; y++) {
            for (int x = x0; x <= x1; x++) {
                double qx = x + .5, qy = y + .5, u = ((b[0] - qx) * (c[1] - qy) - (b[1] - qy) * (c[0] - qx)) / area, v = ((c[0] - qx) * (a[1] - qy) - (c[1] - qy) * (a[0] - qx)) / area, w = 1 - u - v;
                if (u >= -1e-6 && v >= -1e-6 && w >= -1e-6) {
                    float z = (float) (u * a[2] + v * b[2] + w * c[2]);
                    if (z > zb[y * W + x]) {
                        zb[y * W + x] = z;
                        px[y * W + x] = col;
                    }
                }
            }
        }
    }
}
