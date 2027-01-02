import java.util.Random;
import jp.oror.reborn.metro.FarCity;

/** What is drawn of the far city from places a player stands at, looking any way: as it was (all that lies ahead) and as FarCity.seen finds it; and that nothing is missing which could be seen. */
public class Cost {
    static void of(FarCity f, FarCity wide, int half, String city) {
        double[][] eyes = switch (city) {
            case "jackpot" -> new double[][] {{4, 102, 720}, {-9, 106, 262}, {0, 190, 1290}, {-520, 430, 930}, {60, 700, 60}, {-900, 112, 640}};
            case "purgatory" -> new double[][] {{0, 190, 1000}, {0, 190, 300}, {600, 260, 600}, {0, 420, 900}};
            default -> new double[][] {{0, 100, 900}, {0, 100, 200}, {500, 160, 500}, {0, 400, 900}};
        };
        int m = f.tiles * f.tiles;
        Random r = new Random(5);
        for (double[] e : eyes) {
            boolean[] near = new boolean[m];
            for (int t = 0; t < m; t++) {
                double x = (t % f.tiles + .5) * 32 - half - e[0], z = (t / f.tiles + .5) * 32 - half - e[2];
                near[t] = Math.hypot(x, z) < 120;
            }
            if (e[0] == 4 || e[0] == -520 || e[2] == 1000 || e[2] == 900) {  // (the two looks the real client was timed at)
                double yaw = Math.toRadians((e[0] == 4 ? 180 : 208) + 90), pitch = Math.toRadians(e[0] == 4 ? 10 : -14), cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
                double[] d = {cy * cp, sp, sy * cp}, rt = {-sy, 0, cy}, up = {-cy * sp, cp, -sy * sp};
                for (int fov = 70; fov <= 110; fov += 20) {
                    double ty = Math.tan(Math.toRadians(fov / 2.0)), tx = ty * 16 / 9;
                    float[] p = new float[16];
                    for (int k = 0; k < 3; k++) {
                        p[k] = (float) (d[k] * tx + rt[k]);
                        p[4 + k] = (float) (d[k] * tx - rt[k]);
                        p[8 + k] = (float) (d[k] * ty + up[k]);
                        p[12 + k] = (float) (d[k] * ty - up[k]);
                    }
                    int c = f.seen(e[0], e[1], e[2], p, near, 16383), w = 0;
                    for (int k = 0; k < c; k++) {
                        w += f.runs[k * 2 + 1];
                    }
                    boolean[] not = new boolean[m];
                    int w2 = 0, c2 = 0;
                    for (FarCity g : new FarCity[] {f, wide}) {
                        g.leave(e[0], e[1], e[2], near, not);
                        int n2 = g.seen(e[0], e[1], e[2], p, not, 16383);
                        c2 += n2;
                        for (int k = 0; k < n2; k++) {
                            w2 += g.runs[k * 2 + 1];
                        }
                    }
                    System.out.printf("   at that look, fov %d: %d in %d runs; with the wide one %d in %d%n", fov, w, c, w2, c2);
                }
            }
            long was = 0, is = 0, runs = 0, need = 0, lost = 0, ns = 0;
            int n = 24;
            for (int i = 0; i < n; i++) {
                double yaw = i * Math.PI * 2 / n, pitch = (i % 3 - 1) * .2, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
                double[] d = {cy * cp, sp, sy * cp}, rt = {-sy, 0, cy}, up = {-cy * sp, cp, -sy * sp};
                double ty = Math.tan(Math.toRadians(35)), tx = ty * 16 / 9;
                float[] p = new float[16];
                for (int k = 0; k < 3; k++) {
                    p[k] = (float) (d[k] * tx + rt[k]);
                    p[4 + k] = (float) (d[k] * tx - rt[k]);
                    p[8 + k] = (float) (d[k] * ty + up[k]);
                    p[12 + k] = (float) (d[k] * ty - up[k]);
                }
                for (int t = 0; t < m; t++) {
                    double x = (t % f.tiles + .5) * 32 - half - e[0], z = (t / f.tiles + .5) * 32 - half - e[2];
                    if (!near[t] && x * d[0] + z * d[2] + Math.max((60 - e[1]) * d[1], (780 - e[1]) * d[1]) > -40) {
                        was += f.first[t * 6 + 6] - f.first[t * 6];
                    }
                }
                long t0 = System.nanoTime();
                int c = f.seen(e[0], e[1], e[2], p, near, 16383);
                if (i == 0) {
                    int w = 0, k0 = f.seen(e[0], e[1], e[2], new float[0], near, 16383);
                    for (int k = 0; k < k0; k++) {
                        w += f.runs[k * 2 + 1];
                    }
                    System.out.println("   by the sides alone " + w);
                    c = f.seen(e[0], e[1], e[2], p, near, 16383);
                }
                ns += System.nanoTime() - t0;
                runs += c;
                boolean[] drawn = new boolean[f.count];
                for (int k = 0; k < c; k++) {
                    is += f.runs[k * 2 + 1];
                    for (int q = 0; q < f.runs[k * 2 + 1]; q++) {
                        if (drawn[f.runs[k * 2] + q]) {
                            throw new IllegalStateException("twice");
                        }
                        drawn[f.runs[k * 2] + q] = true;
                    }
                }
                for (int t = 0; t < m; t++) {                           // (each piece by itself: does it look this way, is its middle in sight)
                    for (int q = f.first[t * 6]; !near[t] && q < f.first[t * 6 + 6]; q++) {
                        long a = f.at[q];
                        int k = FarCity.way(a);
                        double x = FarCity.x(a) + (k < 2 ? 0 : FarCity.u(a) / 2.0) - e[0], y = FarCity.y(a) + (k == 2 || k == 3 ? 0 : FarCity.v(a) / 2.0) - e[1], z = FarCity.z(a) + (k < 2 ? FarCity.u(a) / 2.0 : k < 4 ? FarCity.v(a) / 2.0 : 0) - e[2];
                        boolean to = switch (k) {
                            case 0 -> x > 0;
                            case 1 -> x < 0;
                            case 2 -> y > 0;
                            case 3 -> y < 0;
                            case 4 -> z > 0;
                            default -> z < 0;
                        };
                        for (int j = 0; j < 16 && to; j += 4) {
                            to = p[j] * x + p[j + 1] * y + p[j + 2] * z > 0;
                        }
                        need += to ? 1 : 0;
                        lost += to && !drawn[q] ? 1 : 0;
                    }
                }
            }
            System.out.printf("%s %5.0f %4.0f %5.0f: was %d, is %d (%.0f %%), runs %d, in sight %d, missing %d, %.2f ms%n", city, e[0], e[1], e[2], was / n, is / n, 100.0 * is / was, runs / n, need / n, lost, ns / 1e6 / n);
        }
    }
}
