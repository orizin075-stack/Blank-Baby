package jp.oror.reborn.relic.client;

import jp.oror.reborn.fx.client.Screen;
import jp.oror.reborn.fx.client.Strike;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * (r117, the user: "武器のモーションやエフェクトや動画は以下のMOD参考にしてみて") The techniques' shapes in the new light (fx/client/Strike), and what each of them does to the picture (fx/client/Screen). Kinds 0 to 17 are what the
 * server has always told of (RelicFx.KINDS); 18 and on are the crowning attack's: ink, hush, tear, shards, storm.
 */
final class RelicLight {
    private RelicLight() {
    }

    private static Vec3 flat(Vec3 d) {
        Vec3 f = new Vec3(d.x, 0, d.z);
        return f.lengthSqr() < 1.0E-6 ? new Vec3(0, 0, 1) : f.normalize();
    }

    private static Vec3 side(Vec3 d) {
        Vec3 f = flat(d);
        return new Vec3(-f.z, 0, f.x);
    }

    private static double hash(long seed, int k) {
        long h = seed * 0x9E3779B97F4A7C15L + k * 0xC2B2AE3D27D4EB4FL;
        h ^= h >>> 29;
        h *= 0xBF58476D1CE4E5B9L;
        h ^= h >>> 32;
        return (h >>> 11) / (double) (1L << 53);
    }

    // ------------------------------------------------------------------------------------------- what it does to the picture
    /** A shape has come: the strongest of what is asked counts (Screen), so a rain of blows is no earthquake. */
    static void felt(RelicClient.Shape s) {
        var me = Minecraft.getInstance().player;
        float near = Screen.near(s.at, 34), own = me != null && s.owner == me.getId() ? 1F : 0.6F, k = near * own;
        if (k <= 0.02F) {
            return;
        }
        switch (s.kind) {
            case 0 -> {
                if (s.size >= 3.5F) {
                    Screen.shake(0.10F * s.size * k, 5, 0);
                    Screen.split(0.10F * s.size * k, 5, 0, s.at);
                    Screen.kick(-0.012F * s.size * own, 5, 0);
                }
            }
            case 1 -> Screen.shake(0.35F * k, 5, 0);
            case 2 -> {
                Screen.shake((0.5F + s.a) * k, Math.min(20, s.life), 0);
                Screen.lines(0.45F * k, 7, 0, s.at);
            }
            case 3 -> {
                if (s.size >= 6) {
                    Screen.shake(Math.min(2.2F, 0.10F * s.size) * k, 10, 0);
                }
            }
            case 5 -> {
                if (s.size >= 1.5F) {
                    Screen.shake(1.6F * k, 14, 0);
                    Screen.flash(s.colour, 0.30F * k, 8, 0);
                }
            }
            case 6 -> Screen.shake(0.7F * k, 8, 0);
            case 12 -> {
                if (s.size >= 2F) {
                    float n = Math.min(1F, s.size / 5F);
                    Screen.flash(0xFFFFFF, 0.30F * n * k, 5, 0);
                    Screen.split(1.1F * n * k, 8, 0, s.at);
                    Screen.shake(1.3F * n * k, 8, 0);
                }
            }
            case 16 -> {
                Screen.lines(0.8F * k, 9, 0, s.at);
                Screen.shake(1.1F * k, 9, 0);
                Screen.kick(0.06F * own, 8, 0);
            }
            case 18 -> {
                Screen.ink(1F, Math.max(2, s.life), 0, s.at);
                Screen.split(1.6F * k, 10, s.life, s.at);
            }
            case 19 -> {
                Screen.drain(0.9F * Math.max(own, 0.6F), s.life, 0);
                Screen.veil(0x02030A, 0.75F * k, s.life, 0);
            }
            case 20 -> Screen.split(0.8F * k, s.life, 0, s.at);
            case 21 -> {
                Screen.flash(0xFFFFFF, 0.75F * k, 9, 0);
                Screen.shake(2.6F * k, 18, 0);
                Screen.lines(0.9F * k, 12, 0, s.at);
                Screen.kick(0.12F * own, 14, 0);
            }
            case 22 -> Screen.shake(0.9F * k, s.life, 0);
            default -> {
            }
        }
    }

    // ------------------------------------------------------------------------------------------------------- the shapes
    /** One cut, and its thin fellow a few degrees off. tilt: 0 level, a quarter turn upright. */
    static void cut(Strike k, Vec3 c, Vec3 dir, double tilt, float size, float age, long seed, int col, float power) {
        Vec3 f = dir.lengthSqr() < 1.0E-6 ? new Vec3(0, 0, 1) : dir.normalize(), sd = side(f), up = sd.cross(f).normalize();
        if (up.y < 0) {
            up = up.scale(-1);
        }
        Vec3 s = sd.scale(Math.cos(tilt)).add(up.scale(Math.sin(tilt))), s2 = sd.scale(Math.cos(tilt + .1)).add(up.scale(Math.sin(tilt + .1)));
        k.of(Strike.CUT, age, seed, col, 1F, power).cut(c, f, s, size, Math.min(size * 0.62, 3.4), -1.8, 1.8, 0.62);
        k.of(Strike.CUT, Math.min(1F, age * 1.12F), seed + 9, col, 0.8F, power * 0.7F).cut(c, f, s2, size * 1.05, Math.min(size * 0.24, 1.2), -1.65, 1.95, 0.62);
    }

    /** False: this kind is still drawn the old way. */
    /** A tree of light: each limb grows out of the last, and panes stand for its leaves. */
    private static void limb(Strike k, Vec3 from, Vec3 way, double len, int depth, float age, float t, long seed, int col) {
        double grow = Mth.clamp((age - depth * 3.5) / 5, 0, 1);
        if (grow <= 0 || len < 0.25) {
            return;
        }
        Vec3 to = from.add(way.scale(len * grow));
        float at = t < 0.75F ? 0.3F : 0.3F + (t - 0.75F) / 0.25F * 0.7F;
        k.of(Strike.BEAM, at, seed, col, 1F, depth == 0 ? 1F : 0.8F).beam(from, to, Math.max(0.24, 1.15 - depth * 0.32) * Math.min(1.4, 0.5 + len * 0.14));
        if (depth == 3) {
            for (int i = 0; i < 2; i++) {
                double a = hash(seed, i) * Math.PI * 2;
                Vec3 u = new Vec3(Math.cos(a), 0.4, Math.sin(a)).normalize(), w = u.cross(way).normalize();
                k.of(Strike.GLASS, t < 0.75F ? 0.2F : at, seed + i, i == 0 ? 0xFFFFFF : col, 1F, 1.2F).plate(to.add(u.scale(0.25)).add(0, t < 0.75F ? 0 : -(t - 0.75F) * 6, 0), u, w, 0.12 + 0.10 * len);
            }
            return;
        }
        for (int i = 0; i < 3; i++) {
            double a = (i + hash(seed, depth * 7 + i) * 0.8) * Math.PI * 2 / 3;
            limb(k, to, way.add(Math.cos(a) * 0.95, 0.12, Math.sin(a) * 0.95).normalize(), len * 0.66, depth + 1, age, t, seed * 31 + i, col);
        }
    }

    // ------------------------------------------------------------------------------------- before the blow, and what stands about him after it
    /** A thread of light on the ground from a to b, drawn to a point at both ends; w: which way its edge lies, and how broad. */
    private static void thread(Strike k, Vec3 a, Vec3 b, Vec3 w) {
        Vec3[] in = new Vec3[21], out = new Vec3[21];
        for (int i = 0; i <= 20; i++) {
            out[i] = a.lerp(b, i / 20.0);
            in[i] = out[i].add(w);
        }
        k.strip(in, out, Vec3.ZERO);
    }

    /**
     * (r116, seen in the pictures of all the techniques: a cage of flat white rings round whoever gathered his strength, white boards on the ground before him, white kites in the air: the old plates, over everything else)
     * What is about to be struck, told in the same light as the blow: a lane between two threads with crescents that run along it, the edge of a sweep, the wave of a circle, the art's own circle where it will fall; and in his
     * hand a star that grows while sparks come to it from all about.
     */
    static void ready(Strike k, Vec3 cp, net.minecraft.world.entity.Entity ent, jp.oror.reborn.relic.RelicV9.Tech t, float f, float partial, long now) {
        com.google.gson.JsonObject o = t.tele;
        String kind = o.has("k") ? o.get("k").getAsString() : "self";
        double r = o.has("r") ? o.get("r").getAsDouble() : 4, time = now + partial, go = Math.min(1, f * 1.5);
        Vec3 pos = ent.getPosition(partial), c = pos.subtract(cp).add(0, 0.06, 0), d = flat(ent.getViewVector(partial)), x = new Vec3(1, 0, 0), z = new Vec3(0, 0, 1), right = new Vec3(-d.z, 0, d.x);
        int col = t.color, warn = t.slot == 2 ? 0xFF5038 : col;
        long seed = Math.floorMod(t.id.hashCode(), 97);
        float beat = 0.85F + 0.15F * (float) Math.sin(time * 0.5);
        switch (kind) {
            case "line" -> {
                double w = o.has("w") ? o.get("w").getAsDouble() : 2.5, len = Math.max(1, r * go);
                for (int s = -1; s <= 1; s += 2) {
                    k.of(Strike.CUT, 0.17F, seed + s, warn, 0.9F * beat, 1F);
                    thread(k, c.add(right.scale(s * w * 0.5)), c.add(right.scale(s * w * 0.5)).add(d.scale(len)), right.scale(-s * Math.min(0.6, 0.12 + w * 0.12)));
                }
                for (int i = 0; i < 3; i++) {
                    double at = (time * 0.055 + i / 3.0) % 1.0;
                    k.of(Strike.CRESCENT, 0.4F, seed + i, warn, 0.8F * (float) Math.sin(at * Math.PI), 1F).cut(c.add(d.scale(at * len - w * 0.4)), d, right, w * 0.52, Math.min(1.2, w * 0.24), -0.95, 0.95, 0.02);
                }
            }
            case "cone" -> {
                double half = Math.toRadians(o.has("a") ? o.get("a").getAsDouble() : 110) / 2, base = Math.atan2(d.z, d.x), far = Math.max(1, r * go), wide = Math.min(1.8, far * 0.34);
                Vec3[] in = new Vec3[37], out = new Vec3[37];
                for (int i = 0; i <= 36; i++) {
                    double a = base - half + 2 * half * i / 36;
                    Vec3 w = new Vec3(Math.cos(a), 0, Math.sin(a));
                    in[i] = c.add(w.scale(far - wide));
                    out[i] = c.add(w.scale(far));
                }
                k.of(Strike.CUT, 0.18F, seed, warn, 0.95F * beat, 1F).strip(in, out, Vec3.ZERO);
                for (int s = -1; s <= 1; s += 2) {
                    double a = base + s * half;
                    Vec3 w = new Vec3(Math.cos(a), 0, Math.sin(a));
                    k.of(Strike.CUT, 0.17F, seed + s, warn, 0.7F * beat, 0.9F);
                    thread(k, c.add(w.scale(0.7)), c.add(w.scale(far)), new Vec3(Math.sin(a) * s, 0, -Math.cos(a) * s).scale(0.32));
                }
            }
            case "circle" -> {
                double far = Math.max(1, r * Math.min(1, f * 1.3));
                k.of(Strike.SHOCK, 0.12F + 0.05F * beat, seed, warn, 0.9F, 0.8F).ring(c, x, z, far, Math.min(1.5, far * 0.4));
                if (t.slot == 2) {
                    k.of(Strike.CIRCLE, Math.min(0.5F, 0.05F + f * 0.45F), seed, warn, 0.9F, 0.9F).plate(c, x, z, far * 0.96);
                }
            }
            case "target" -> {
                double ar = o.has("ar") ? o.get("ar").getAsDouble() : 3;
                Vec3 at = RelicClient.lookPoint(ent, r).subtract(cp).add(0, 0.06, 0);
                k.of(Strike.CIRCLE, Math.min(0.6F, 0.05F + f * 0.55F), seed, warn, 1F, 1F).plate(at, x, z, ar);
                k.of(Strike.SHOCK, 0.14F, seed + 1, warn, 0.8F, 0.8F).ring(at.add(0, 0.01, 0), x, z, ar * (1 - f) + 0.4, 0.6);
            }
            default -> k.of(Strike.CIRCLE, Math.min(0.6F, 0.05F + f * 0.55F), seed, col, 0.8F, 0.8F).plate(c, x, z, Mth.clamp(r, 1.2, 3.2));
        }
        Vec3 hand = pos.add(0, ent.getBbHeight() * 0.64, 0).add(d.scale(0.55)).add(right.scale(0.42)).subtract(cp);
        double orb = (0.2 + 0.5 * f) * (t.slot == 2 ? 1.5 : 1.0);
        var mc = Minecraft.getInstance();
        if (ent == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson()) {      // (out of his own eyes: small and low, so that he sees whom he strikes)
            hand = ent.getEyePosition(partial).add(ent.getViewVector(partial).scale(1.5)).add(right.scale(0.75)).add(0, -0.62, 0).subtract(cp);
            orb *= 0.4;
        }
        k.of(Strike.STAR, 0.13F + 0.02F * (float) Math.sin(time * 0.9), seed, col, 0.35F + 0.6F * f, 0.9F).facing(hand, orb * 1.45);
        for (int i = 0; i < 8; i++) {
            double at = (time * 0.045 + i / 8.0) % 1.0, a = hash(seed, i) * Math.PI * 2, e = (hash(seed, i + 20) - 0.5) * 2.4;
            Vec3 w = new Vec3(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e));
            k.of(Strike.STAR, 0.2F, seed + i, col, (float) (0.9 * at), 0.9F).facing(hand.add(w.scale(0.3 + (0.8 + orb) * (1 - at) * 1.5)), 0.1 + 0.16 * at);
        }
    }

    /** What stands about him for a while: a crystal of three crossed panes that turns over its small circle; a field: the art's circle over all its ground. */
    static void thing(Strike k, Vec3 cp, String kind, int col, Vec3 at, float radius, float age, float hp) {
        Vec3 c = at.subtract(cp), x = new Vec3(1, 0, 0), z = new Vec3(0, 0, 1);
        long seed = Math.floorMod(kind.hashCode() * 7L + (long) (at.x * 3) + (long) (at.z * 5), 97);
        float come = Math.min(0.32F, 0.02F + age * 0.02F);
        if (kind.startsWith("field:")) {
            k.of(Strike.CIRCLE, come, seed, col, 0.8F, 0.75F).plate(c.add(0, 0.07, 0), x, z, radius);
            if (kind.equals("field:canopy")) {
                k.of(Strike.CIRCLE, come, seed + 5, col, 0.5F, 0.6F).plate(c.add(0, radius * 0.5 + 2, 0), x, z, radius * 0.8);
            }
            return;
        }
        double spin = age * 0.06, bob = Math.sin(age * 0.15) * 0.12;
        Vec3 mid = c.add(0, 0.95 + bob, 0), up = new Vec3(0, 0.72, 0);
        float a = 0.5F + 0.45F * hp;
        int hi = blend(col, 0xFFFFFF, 0.6F);
        for (int i = 0; i < 3; i++) {
            double w = spin + i * Math.PI / 3;
            Vec3 s = new Vec3(Math.cos(w) * 0.3, 0, Math.sin(w) * 0.3);
            k.of(Strike.GLASS, 0.25F, seed + i, i == 1 ? hi : col, a, 0.9F).quad(mid.subtract(up.scale(0.8)), 0, 0, mid.add(s), 1, 0, mid.add(up), 1, 1, mid.subtract(s), 0, 1);
        }
        k.of(Strike.STAR, 0.15F, seed, col, a, 0.7F).facing(mid, 0.55);
        k.of(Strike.CIRCLE, come, seed, col, 0.8F, 0.7F).plate(c.add(0, 0.06, 0), x, z, 0.9);
        if (kind.equals("vine")) {
            k.of(Strike.CIRCLE, come, seed + 3, 0x80FF80, 0.6F, 0.45F).plate(c.add(0, 0.09, 0), x, z, 3.5);
        }
    }

    private static int blend(int c, int o, float f) {
        int r = (int) Mth.lerp(f, c >> 16 & 255, o >> 16 & 255), g = (int) Mth.lerp(f, c >> 8 & 255, o >> 8 & 255), b = (int) Mth.lerp(f, c & 255, o & 255);
        return r << 16 | g << 8 | b;
    }

    static boolean draw(Strike k, Vec3 cp, RelicClient.Shape s, float age) {
        float t = Mth.clamp(age / s.life, 0F, 1F);
        Vec3 c = s.at.subtract(cp), d = s.dir.lengthSqr() < 1.0E-6 ? new Vec3(0, 0, 1) : s.dir.normalize(), up = new Vec3(0, 1, 0), x = new Vec3(1, 0, 0), z = new Vec3(0, 0, 1);
        int col = s.colour;
        switch (s.kind) {
            case 0 -> cut(k, c, d, Math.toRadians(s.a) + (hash(s.seed, 1) - 0.5) * 0.25, Math.max(1.6F, s.size), t, s.seed, col, 1F);
            case 1 -> {                                                 // a crescent sent out along its way, level or upright
                double w = 1.9 + s.size * 0.09, go = s.size * Math.min(1, t * 1.25), tilt = Math.toRadians(s.a) + (hash(s.seed, 1) - 0.5) * 0.7;
                Vec3 sd = side(d), u2 = sd.cross(d).normalize(), across = sd.scale(Math.cos(tilt)).add(u2.scale(Math.sin(tilt)));
                k.of(Strike.CRESCENT, t, s.seed, col, 1F, 1.1F).cut(c.add(d.scale(go - w)), d, across, w * 1.5, w * 0.95, -1.15, 1.15, 0.45);
                k.of(Strike.BEAM, Math.min(1F, 0.3F + t * 0.7F), s.seed, col, 0.35F * (1 - t), 0.6F).beam(c.add(d.scale(Math.max(0, go - 7))), c.add(d.scale(go)), 0.7);
            }
            case 2 -> {
                double w = Math.max(0.35, s.a > 0 ? s.a : 0.4) * 5.2;
                Vec3 b = c.add(d.scale(s.size));
                k.of(Strike.BEAM, t, s.seed, col, 1F, 1.15F).beam(c, b, w);
                k.of(Strike.STAR, Math.min(1F, 0.1F + t * 0.7F), s.seed, col, 0.9F, 1F).facing(c, w * 0.75);
                k.of(Strike.STAR, Math.min(1F, 0.1F + t * 0.6F), s.seed + 5, col, 1F, 1.1F).facing(b, w * 1.1);
            }
            case 3 -> {
                double r = 0.4 + (s.size - 0.4) * (1 - Math.pow(1 - Math.min(1, t * 1.15), 2.4));
                k.of(Strike.SHOCK, t, s.seed, col, 1F, 1F).ring(c.add(0, 0.09, 0), x, z, r, Math.max(1.0, r * 0.55));
            }
            case 5 -> {
                double h = s.h > 0 ? s.h : 12, r = s.size * (0.6 + 0.4 * Math.min(1, age / 4F));
                k.of(Strike.BEAM, t, s.seed, col, 1F, 1.2F).beam(c.add(0, -0.4, 0), c.add(0, h, 0), r * 4.6);
                k.of(Strike.SHOCK, Math.min(1F, t * 1.3F), s.seed, col, 1F, 1F).ring(c.add(0, 0.1, 0), x, z, r * (1.4 + 2.6 * Math.min(1, t * 2)), r * 1.6);
            }
            case 6 -> {                                                 // splinters that stand up out of the ground
                int n = (int) Math.min(26, 5 + s.size * 1.3);
                boolean round = Math.abs(d.y) > 0.9 || s.size < 2.5;
                Vec3 f = flat(d), sd = side(d);
                for (int i = 0; i < n; i++) {
                    double rise = Mth.clamp(age * 1.6 - i * 0.55, 0, 1);
                    if (rise <= 0) {
                        continue;
                    }
                    rise = 1 - (1 - rise) * (1 - rise);
                    double ang = i * 2.39996, rr = s.size * Math.sqrt((i + 0.5) / n), h = (1.3 + hash(s.seed, i + 99) * 2.1) * rise, w = 0.24 + 0.2 * hash(s.seed, i + 3);
                    Vec3 base = round ? c.add(Math.cos(ang) * rr, 0, Math.sin(ang) * rr) : c.add(f.scale(s.size * (i + 0.5) / n)).add(sd.scale((hash(s.seed, i) - 0.5) * 2.4)).add(0, -1.2, 0);
                    Vec3 lean = new Vec3((hash(s.seed, i + 7) - 0.5) * 0.7, 1, (hash(s.seed, i + 11) - 0.5) * 0.7).normalize(), tip = base.add(lean.scale(h)), mid = base.add(lean.scale(h * 0.35));
                    for (int q = 0; q < 2; q++) {
                        Vec3 a = new Vec3(Math.cos(ang + q * 1.57), 0, Math.sin(ang + q * 1.57)).scale(w);
                        k.of(Strike.GLASS, t * t, s.seed + i, col, 1F, 1.1F).quad(base, 0, 0, mid.add(a), 1, 0, tip, 1, 1, mid.subtract(a), 0, 1);
                    }
                }
            }
            case 7 -> {
                int n = (int) Math.min(34, 8 + s.size * 3);
                for (int i = 0; i < n; i++) {
                    double ph = (age * 0.13 + hash(s.seed, i)) % 1.0, ang = hash(s.seed, i + 3) * Math.PI * 2, rr = s.size * Math.sqrt(hash(s.seed, i + 5));
                    Vec3 g = c.add(Math.cos(ang) * rr, 0, Math.sin(ang) * rr);
                    k.of(Strike.BEAM, 0.35F, s.seed + i, col, (1 - t) * 0.95F, 1F).beam(g.add(0, 15 * (1 - ph), 0), g.add(0, 15 * (1 - ph) + 3.4, 0), 0.55);
                    if (ph > 0.86) {
                        k.of(Strike.SHOCK, (float) ((ph - 0.86) / 0.14), s.seed + i, col, 0.9F, 0.9F).ring(g.add(0, 0.1, 0), x, z, 0.4 + (ph - 0.86) * 9, 0.8);
                    }
                }
            }
            case 8 -> {
                Vec3 b = c.add(s.dir), prev = c;
                int n = 11;
                for (int i = 1; i <= n; i++) {
                    Vec3 q = c.add(b.subtract(c).scale(i / (double) n));
                    if (i < n) {
                        int step = (int) (age * 0.9);
                        q = q.add((hash(s.seed + step, i) - 0.5) * 0.95, (hash(s.seed + step, i + 40) - 0.5) * 0.95, (hash(s.seed + step, i + 80) - 0.5) * 0.95);
                    }
                    k.of(Strike.BEAM, t * 0.8F + 0.1F, s.seed + i, col, 1F, 1.1F).beam(prev, q, 0.5);
                    prev = q;
                }
            }
            case 11 -> {
                double r = s.size * (1.5 - 0.6 * t);
                k.of(Strike.STAR, 0.22F + 0.05F * Mth.sin(age * 0.9F), s.seed, col, Math.min(1, age / 4F) * Math.min(1, (s.life - age) / 3F), 1F).facing(c, r);
                for (int i = 0; i < 3; i++) {
                    Vec3 a = new Vec3(Math.cos(age * 0.35 + i * 2.1), 0.5 * Math.sin(age * 0.2 + i), Math.sin(age * 0.35 + i * 2.1)).normalize(), b = a.cross(new Vec3(0.3, 1, 0.2)).normalize();
                    k.of(Strike.CRESCENT, 0.3F + 0.4F * t, s.seed + i, col, 0.8F, 0.9F).cut(c, a, b, r * 0.9, r * 0.25, -1.4, 1.4, 0.3);
                }
            }
            case 12 -> {
                k.of(Strike.STAR, t, s.seed, col, 1F, 1.25F).facing(c, Math.min(8.0, 0.9 + s.size * 1.35));
                if (s.size >= 2) {
                    k.shards(c, Math.min(7, s.size * 1.5), (int) Math.min(26, 6 + s.size * 4), t, s.seed, col, 1F);
                }
            }
            case 4 -> {                                                 // a circle of the art, flat or upright as it was asked for
                boolean stands = s.a >= 1 && Math.abs(d.y) < 0.9;
                Vec3 u = stands ? side(d) : x, w = stands ? u.cross(d).normalize() : z;
                k.of(Strike.CIRCLE, t, s.seed, col, 1F, 1F).plate(stands ? c.add(flat(d).scale(1.2)) : c.add(0, 0.05, 0), u, w, Math.max(0.6, s.size));
                if (s.size >= 5 && !stands) {                           // a great one has a lesser over it, the other way round
                    k.of(Strike.CIRCLE, t, s.seed + 11, col, 0.6F, 0.9F).plate(c.add(0, 0.5 + 0.9 * Math.min(1, t * 5), 0), u, w, s.size * 0.62);
                }
            }
            case 9 -> {                                                 // a dome of panes, that rises from the ground up and at its end flies apart
                double q = s.size * (1 - Math.pow(1 - Math.min(1, age / 6), 3)), end = t < 0.8F ? 0 : (t - 0.8) / 0.2;
                for (int row = 0; row < 5; row++) {
                    double lat = (row * 19 + 7) * Math.PI / 180;
                    int n = Math.max(3, (int) Math.round(11 * Math.cos(lat)));
                    for (int i = 0; i < n; i++) {
                        double late = age - row * 1.1 - hash(s.seed, row * 20 + i) * 2.5;
                        if (late < 0) {
                            continue;
                        }
                        double lon = (i + (row & 1) * 0.5) * Math.PI * 2 / n + age * 0.006 * ((row & 1) == 0 ? 1 : -1);
                        Vec3 o = new Vec3(Math.cos(lon) * Math.cos(lat), Math.sin(lat), Math.sin(lon) * Math.cos(lat)), u = new Vec3(-Math.sin(lon), 0, Math.cos(lon)), w = u.cross(o);
                        double part = q * (1 + end * (0.25 + 0.5 * hash(s.seed, row * 20 + i + 7))), big = q * 0.185 * Math.min(1, late / 3);
                        k.of(Strike.GLASS, end > 0 ? (float) (0.4 + 0.6 * end) : 0.2F, s.seed + row * 20 + i, col, 0.62F, late < 4 ? 1.6F : 1F).plate(c.add(o.scale(part)), u, w, big);
                    }
                }
                k.of(Strike.SHOCK, Math.min(0.95F, t * 0.5F + (float) end * 0.4F), s.seed, col, 0.8F, 1F).ring(c.add(0, 0.05, 0), x, z, q * 1.03, Math.min(1.2, q * 0.35));
            }
            case 14 -> limb(k, c, up, s.size * 0.95, 0, age, t, s.seed, col);
            case 13 -> {                                                // two wings of nine blades of light, that open, stand and fall away
                double open = 1 - Math.pow(1 - Math.min(1, age / 9), 3), beat = 0.03 * Math.sin(age * 0.28);
                float at = t < 0.72F ? Math.min(0.2F, age * 0.03F) : 0.2F + (t - 0.72F) / 0.28F * 0.8F;
                Vec3 f = flat(d), sd = side(d), back = c.subtract(f.scale(0.45)).add(0, 0.3, 0);
                for (int g = -1; g <= 1; g += 2) {
                    for (int i = 0; i < 9; i++) {
                        double ang = (0.33 - 0.066 * i + beat) * Math.PI * open + (0.42 - 0.03 * i) * Math.PI * (1 - open), len = Math.min(7.5, s.size * (2.05 - 0.17 * i)) * (0.35 + 0.65 * open);        // (the uppermost the longest)
                        Vec3 way = sd.scale(g * Math.cos(ang)).add(up.scale(Math.sin(ang))).add(f.scale(-0.22)).normalize(), edge = sd.scale(-g * Math.sin(ang)).add(up.scale(Math.cos(ang)));
                        Vec3[] in = new Vec3[13], out = new Vec3[13];
                        for (int q = 0; q <= 12; q++) {
                            double b = q / 12.0;
                            Vec3 p = back.add(sd.scale(g * 0.10 * (8 - i) * open)).add(up.scale(0.05 * (4 - i))).add(way.scale(0.3 + len * b)).subtract(edge.scale(len * 0.36 * b * b - len * 0.10 * b));
                            in[q] = p.subtract(edge.scale(0.30 + 0.05 * len));
                            out[q] = p.add(edge.scale(0.22));
                        }
                        k.of(Strike.CUT, at, s.seed + i * 3 + g, i % 3 == 1 ? 0xFFFFFF : col, 0.9F, 0.8F).strip(in, out, Vec3.ZERO);
                    }
                }
            }
            case 15 -> k.rewind(c.add(0, 1.3, 0), Math.max(1.4, s.size), t, s.seed, col, 1F);
            case 16 -> {                                                // a blow that goes through the air: rings one behind the other, a star at its head
                double go = s.size * Math.min(1, t * 1.6), h = 0.9 + s.size * 0.09;
                Vec3 sd = side(d), u2 = sd.cross(d).normalize();
                for (int i = 0; i < 3; i++) {
                    double at = go - i * 1.5;
                    if (at > 0) {
                        k.of(Strike.SHOCK, Math.min(1F, t * 0.9F + i * 0.1F), s.seed + i, col, 1F - i * 0.2F, 1.1F).ring(c.add(d.scale(at)), sd, u2, h * (1.7 + i * 0.7 + t * 2), h * 1.1);
                    }
                }
                k.of(Strike.STAR, Math.min(1F, t * 0.8F), s.seed, col, 1F, 1.2F).facing(c.add(d.scale(go)), h * 2.4);
                k.of(Strike.BEAM, Math.min(1F, 0.25F + t * 0.75F), s.seed, col, 0.7F, 0.9F).beam(c.add(d.scale(Math.max(0, go - 5))), c.add(d.scale(go)), h * 1.3);
            }
            case 17 -> {
                Vec3 sd = side(d);
                for (int i = -1; i <= 1; i++) {
                    Vec3 a = c.add(sd.scale(i * 0.8));
                    double head = s.size * Math.min(1, t * 2.0);
                    k.of(Strike.BEAM, Math.min(1F, 0.2F + t * 0.8F), s.seed + i, col, 1F, 1.1F).beam(a.add(d.scale(Math.max(0, head - 7))), a.add(d.scale(head)), 0.7);
                    k.of(Strike.STAR, 0.2F + 0.6F * t, s.seed + i, col, 1F, 1F).facing(a.add(d.scale(head)), 0.8);
                }
            }
            case 18, 19 -> {
            }
            case 20 -> {                                                // the air itself is cut: so long, along dir
                double w = Math.min(4.2, s.a > 0 ? s.a : s.size * 0.2);
                Vec3 half = d.scale(s.size * 0.5);
                k.of(Strike.TEAR, t, s.seed, col, 1F, 1.15F).tear(c.subtract(half), c.add(half), w);
            }
            case 21 -> {
                k.shards(c, s.size, (int) Math.min(90, 30 + s.size * 4), t, s.seed, col, 1F);
                k.of(Strike.STAR, t, s.seed, col, 1F, 1.4F).facing(c, s.size * 0.8);
                k.of(Strike.SHOCK, t, s.seed, col, 1F, 1.2F).ring(c.add(0, -0.6, 0), x, z, s.size * 1.3 * (1 - Math.pow(1 - t, 2.4)), s.size * 0.6);
            }
            case 22 -> {                                                // cuts from every side about one place, one upon the other
                int n = (int) Mth.clamp(s.life / 1.6F, 6, 22);
                for (int i = 0; i < n; i++) {
                    float own = (age - i * s.life * 0.72F / n) / 9F;
                    if (own <= 0 || own >= 1) {
                        continue;
                    }
                    double a = hash(s.seed, i) * Math.PI * 2, e = (hash(s.seed, i + 50) - 0.5) * 1.5;
                    Vec3 way = new Vec3(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)), off = new Vec3(hash(s.seed, i + 9) - 0.5, hash(s.seed, i + 19) - 0.5, hash(s.seed, i + 29) - 0.5).scale(s.size * 0.7);
                    if (i % 3 == 2) {
                        k.of(Strike.TEAR, own, s.seed + i, col, 1F, 1F).tear(c.add(off).subtract(way.scale(s.size)), c.add(off).add(way.scale(s.size)), s.size * 0.16);
                    } else {
                        cut(k, c.add(off).subtract(way.scale(s.size * 0.5)), way, hash(s.seed, i + 70) * 3.1, (float) (s.size * (0.8 + 0.5 * hash(s.seed, i + 60))), own, s.seed + i, col, 1.1F);
                    }
                }
            }
            default -> {
                return false;
            }
        }
        return true;
    }
}
