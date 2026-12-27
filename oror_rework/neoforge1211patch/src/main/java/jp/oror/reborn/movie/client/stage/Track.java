package jp.oror.reborn.movie.client.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import net.minecraft.util.Mth;

/** (r117) A number, or several, as they go through a film: [[tick, value..., "way"], ...]; tools/fx/stage/player.js reads them in the same way. */
final class Track {
    private final double[] when;
    private final float[][] what;
    private final char[] way;

    private Track(double[] when, float[][] what, char[] way) {
        this.when = when;
        this.what = what;
        this.way = way;
    }

    static Track of(JsonElement e) {
        if (e == null || e.isJsonNull()) {
            return null;
        }
        if (!e.isJsonArray()) {
            return new Track(new double[] {0}, new float[][] {{e.getAsFloat()}}, new char[] {'s'});
        }
        JsonArray a = e.getAsJsonArray();
        if (a.isEmpty() || !a.get(0).isJsonArray()) {
            float[] v = new float[a.size()];
            for (int i = 0; i < v.length; i++) {
                v[i] = a.get(i).getAsFloat();
            }
            return new Track(new double[] {0}, new float[][] {v}, new char[] {'s'});
        }
        int n = a.size();
        double[] t = new double[n];
        float[][] v = new float[n][];
        char[] w = new char[n];
        for (int i = 0; i < n; i++) {
            JsonArray k = a.get(i).getAsJsonArray();
            int m = k.size();
            boolean said = k.get(m - 1).getAsJsonPrimitive().isString();
            t[i] = k.get(0).getAsDouble();
            w[i] = said ? k.get(m - 1).getAsString().charAt(0) : 's';
            v[i] = new float[(said ? m - 1 : m) - 1];
            for (int j = 0; j < v[i].length; j++) {
                v[i][j] = k.get(j + 1).getAsFloat();
            }
        }
        return new Track(t, v, w);
    }

    static double ease(char m, double u) {
        u = Mth.clamp(u, 0, 1);
        return switch (m) {
            case 'l' -> u;
            case 'i' -> u * u * u;
            case 'o' -> 1 - Math.pow(1 - u, 3);
            case 'e' -> u >= 1 ? 1 : 1 - Math.pow(2, -10 * u);
            case 'b' -> 1 + 2.7 * Math.pow(u - 1, 3) + 1.7 * (u - 1) * (u - 1);
            case 'h' -> 0;
            default -> u * u * (3 - 2 * u);
        };
    }

    /** Which key is the last one before t. */
    int key(double t) {
        int i = 0;
        while (i < this.when.length - 1 && t >= this.when[i + 1]) {
            i++;
        }
        return i;
    }

    float[] raw(int i) {
        return this.what[i];
    }

    double time(int i) {
        return this.when[i];
    }

    int size() {
        return this.when.length;
    }

    float[] at(double t) {
        int n = this.when.length;
        if (n == 1 || t <= this.when[0]) {
            return this.what[0];
        }
        if (t >= this.when[n - 1]) {
            return this.what[n - 1];
        }
        int i = this.key(t);
        float[] a = this.what[i], b = this.what[i + 1], o = new float[Math.min(a.length, b.length)];
        double h = this.when[i + 1] - this.when[i], u = (t - this.when[i]) / h;
        if (this.way[i] == 'c') {
            float[] p = i > 0 && this.when[i - 1] < this.when[i] ? this.what[i - 1] : null, q = i + 2 < n && this.when[i + 2] > this.when[i + 1] ? this.what[i + 2] : null;
            double h0 = p == null ? h : this.when[i] - this.when[i - 1], h1 = q == null ? h : this.when[i + 2] - this.when[i + 1], u2 = u * u, u3 = u2 * u;
            for (int j = 0; j < o.length; j++) {
                double s = b[j] - a[j], m0 = p == null ? s : ((a[j] - p[j]) / h0 * h + s / h * h0) / (h0 + h) * h, m1 = q == null ? s : ((q[j] - b[j]) / h1 * h + s / h * h1) / (h1 + h) * h;
                o[j] = (float) ((2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * b[j] + (u3 - u2) * m1);
            }
            return o;
        }
        float e = (float) ease(this.way[i], u);
        for (int j = 0; j < o.length; j++) {
            o[j] = a[j] + (b[j] - a[j]) * e;
        }
        return o;
    }

    static float[] at(Track k, double t, float... otherwise) {
        return k == null ? otherwise : k.at(t);
    }
}
