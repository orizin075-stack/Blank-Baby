package jp.oror.reborn.metro;

/**
 * (r118) The wild land about each great city, worked out from a rule and kept nowhere; the same rule stands in tools/capitals/land.py. Each gives the ground's height, how deep its rock goes (the void: Short.MIN_VALUE) and which
 * of the land's columns stands there.
 */
final class MetroLand {
    static final int VOID = Short.MIN_VALUE;

    private MetroLand() {
    }

    interface Rule {
        /** out: ground, depth, column. */
        void at(int x, int z, int[] out);
    }

    static Rule of(String city, int low) {
        return switch (city) {
            case "purgatory" -> (x, z, o) -> {
                purgatory(x, z, o);
                o[1] = low;
            };
            case "terminus" -> MetroLand::terminus;
            default -> (x, z, o) -> {
                jackpot(x, z, o);
                o[1] = low;
            };
        };
    }

    private static double value(long i, long k, int seed) {
        long h = i * 374761393L + k * 668265263L + seed * 1274126177L & 0xffffffffL;
        h = (h ^ h >>> 13) * 1274126177L & 0xffffffffL;
        h ^= h >>> 16;
        return (h & 0xffff) / 32767.5 - 1;
    }

    /** Smooth noise from -1 to 1. */
    static double noise(double x, double z, int cell, int seed, int octaves) {
        double out = 0, amp = 1, tot = 0;
        for (int o = 0; o < octaves; o++) {
            double s = Math.max(2, cell >> o), fx = x / s, fz = z / s;
            long ix = (long) Math.floor(fx), iz = (long) Math.floor(fz);
            double tx = fx - ix, tz = fz - iz;
            tx = tx * tx * (3 - 2 * tx);
            tz = tz * tz * (3 - 2 * tz);
            int q = seed + o;
            out += amp * ((value(ix, iz, q) * (1 - tx) + value(ix + 1, iz, q) * tx) * (1 - tz) + (value(ix, iz + 1, q) * (1 - tx) + value(ix + 1, iz + 1, q) * tx) * tz);
            tot += amp;
            amp *= .5;
        }
        return out / tot;
    }

    private static double unit(double v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
    }

    private static int round(double v) {
        return (int) Math.floor(v + .5);
    }

    private static void purgatory(int x, int z, int[] o) {
        double e = Math.hypot(x, z) - 1035, n = noise(x, z, 96, 3, 3), m = noise(x, z, 24, 40, 2), shore = unit((e - 24 + n * 40) / 30), crag = unit((n - .36) * 3.2) * unit((e - 60) / 60);
        int g = round(161 - Math.pow(shore, 1.4) * 26 + m * 1.6 + crag * 66 + (crag > 0 ? m * 7 : 0));
        if (g < 148) {
            int bed = Math.clamp(g, 130, 145);
            o[0] = bed;
            o[2] = 4 + bed - 130;
        } else {
            o[0] = g;
            o[2] = m > .42 ? 3 : m > .12 ? 2 : m > -.3 ? 1 : 0;
        }
    }

    private static double dice(long ix, long iz, int s) {
        long v = ix * 374761393L + iz * 668265263L + s * 1274126177L & 0xffffffffL;
        return (((v ^ v >>> 13) * 1274126177L & 0xffffffffL) >>> 8 & 0xffff) / 65535.0;
    }

    private static void terminus(int x, int z, int[] o) {
        double r = Math.hypot(x, z), a = Math.atan2(z, x), c = Math.cos(8 * a), star = 1090 + 34 * Math.signum(c) * Math.pow(Math.abs(c), .45), n = noise(x, z, 120, 7, 3), m = noise(x, z, 22, 50, 2), rim = star + n * 26 - r;
        o[2] = m > .35 ? 1 : 0;
        if (rim > 0) {
            double u = unit((70 - rim) / 70), d = Math.min(rim, 1100);
            o[0] = round(rim > 70 ? 96 : 96 - u * u * 22 + m * 2.4);
            o[1] = round(o[0] - 6 - 150 * Math.pow(d / 1100, .62) - Math.abs(n) * 26 * unit(d / 90) + m * 6);
            return;
        }
        long ix = (long) Math.floor(x / 190.0), iz = (long) Math.floor(z / 190.0);
        double cx = (ix + .3 + .4 * dice(ix, iz, 61)) * 190, cz = (iz + .3 + .4 * dice(ix, iz, 62)) * 190, w = 16 + 34 * dice(ix, iz, 63) - Math.hypot(x - cx, z - cz) + m * 5;
        if (w > 0 && Math.hypot(cx, cz) > 1210 && dice(ix, iz, 64) < .42) {
            o[0] = round(70 + 90 * dice(ix, iz, 65) + Math.min(w, 8) * .3 + m * 1.5);
            o[1] = round(o[0] - 3 - w * 1.15 - Math.abs(m) * 5);
            return;
        }
        o[0] = o[1] = VOID;
    }

    private static void jackpot(int x, int z, int[] o) {
        double r = Math.hypot(x, z), n = noise(x, z, 220, 11, 3), m = noise(x, z, 30, 60, 2), coast = -1130 - n * 60 + Math.max(0, -z) * .12 - x, hill = unit((r - 1330 + n * 120) / 300);
        hill = hill * hill * (3 - 2 * hill);
        double g = 96 + hill * (46 + 40 * n) + m * 1.2 * unit((r - 1290) / 40);
        if (coast > -60) {
            g = Math.min(g, 96 - unit((coast + 60) / 90) * 16);
        }
        int h = round(g);
        if (h < 92) {
            int bed = Math.clamp(h, 78, 91);
            o[0] = bed;
            o[2] = 3 + bed - 78;
        } else {
            o[0] = h;
            o[2] = coast > -110 && h < 97 ? 2 : m > .4 ? 1 : 0;
        }
    }
}
