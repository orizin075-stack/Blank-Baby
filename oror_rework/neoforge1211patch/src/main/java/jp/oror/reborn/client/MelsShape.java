package jp.oror.reborn.client;

import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.show.TechniqueShow;
import jp.oror.reborn.waza.Waza;
import jp.oror.reborn.waza.client.WazaClient;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/**
 * (r113, the user: "メルスはスライムだから普段は球体で一瞬だけそれらの触手や武器をはやして攻撃してくる感じに") Mels is a clear ball. What it
 * strikes with - a fist, four palms, a staff, a spear, a blade, tentacles, a hundred small fists, a wall of itself, two more
 * bodies - shoots out of its skin in the three ticks before a hit lands and has sunk back nine ticks after. Which one, is each
 * technique's own text. Before a blow the ball gathers itself (the sign to dodge by), and it stretches after its own arm.
 */
final class MelsShape {
    private static final float OUT = 3F, HOLD = 2.5F, BACK = 6F;
    /** The techniques 1-24: what each hit is struck with, one group a hit (the last again when there are more hits); + joins. */
    private static final String[] FORMS = {
        "fist_r", "palm1+palm4,palm2+palm3,palm1+palm2+palm3+palm4", "staff", "spear", "", "shield,palm1+fist_l", "lash3", "",
        "fist_r,lash1,palm1+palm2,spear", "shield,lash4+lash5", "lash1+lash2", "lash1+lash2+lash3+lash4+lash5", "palm3+palm4,fist_l", "burst1+burst3,burst2+burst4", "palm1+palm2+palm3+palm4+lash1+lash2",
        "fist_r+fist_l", "palm1+palm2", "burst1,burst2,burst3,burst4", "spear,staff,fist_r,lash1+lash2", "twin1+twin2", "lash1+lash2+lash3+lash4+lash5",
        "sword,glaive,spear,staff,burst1+burst2,fist_r+fist_l,lash1+lash2+lash3", "drop", "burst1+burst2+burst3+burst4+glaive+spear"};
    /** A plain blow, one after another. */
    private static final String[] BLOWS = {"fist_r", "fist_l", "sword", "lash1", "spear", "palm1+palm2", "staff"};
    /** Rushes with its own body: flat as a film, or pressed down and sprung. */
    private static final int FILM = 5, STAMP = 8, SOFT = 16;
    private static final Map<Integer, float[]> SEEN = new HashMap<>();

    private MelsShape() {
    }

    static void apply(Map<String, ModelPart> parts, SupremeEntity e, float age) {
        for (Map.Entry<String, ModelPart> p : parts.entrySet()) {
            if (p.getKey().startsWith("pod_")) {
                size(p.getValue(), 0F, 1F);
            }
        }
        long now = e.level().getGameTime();
        float partial = age - (float) ((int) age);
        float gather = 0F, strike = 0F, flat = 0F, press = 0F;
        WazaClient.Play w = WazaClient.playing(e.getId());
        TechniqueShow.Active show = TechniqueShow.ACTIVE.get(e.getId()), react = TechniqueShow.REACT.get(e.getId());
        if (react != null && now - react.start() + partial <= react.length() && now >= react.start() && !react.mechanic().equals("WINDED")) {
            strike = Math.max(strike, grow(parts, "shield", 1F, now - react.start() + partial - 3F, react.length() * 0.6F, e, 1F));
        }
        if (w != null && now - w.start() + partial <= w.w().length() && now >= w.start()) {
            Waza z = w.w();
            float t = now - w.start() + partial;
            int wu = z.windup();
            gather = t < wu ? Mth.clamp(t / Math.max(1F, wu - OUT), 0F, 1F) : 0F;
            if (z.n() > FORMS.length) {
                strike = surprise(parts, e, z, t, age);
                body(parts.get("body"), age, gather, strike, 0F, 0F);
                return;
            }
            String[] form = z.n() >= 1 && z.n() <= FORMS.length ? FORMS[z.n() - 1].split(",") : new String[]{"fist_r"};
            int[] hits = z.hits().length > 0 ? z.hits() : new int[]{0};
            // no more hits than forms: the forms still follow one another through the active window
            int beats = Math.max(hits.length, form.length);
            for (int i = 0; i < beats; i++) {
                float at = wu + (hits.length >= beats ? hits[i] : hits[0] + (float) i * Math.max(3F, (z.activeLength() - hits[0]) / (float) beats));
                String f = form[Math.min(i, form.length - 1)];
                float hold = z.hits().length == 0 && beats == 1 ? z.activeLength() * 0.7F : HOLD;
                strike = Math.max(strike, grow(parts, f, z.range(), t - at, hold, e, (i & 1) == 0 ? 1F : -1F));
            }
            float a = (t - wu) / Math.max(1F, z.activeLength());
            float wave = a > 0F && a < 1F ? Mth.sin(a * Mth.PI) : 0F;
            if (z.n() == FILM) {
                flat = wave;
            } else if (z.n() == STAMP || z.n() == SOFT) {
                press = t < wu ? gather : -wave;
            }
        } else if (show != null && now - show.start() + partial <= show.length() && now >= show.start()) {
            float t = now - show.start() + partial;
            gather = t < show.windup() ? Mth.clamp(t / Math.max(1F, show.windup() - OUT), 0F, 1F) : 0F;
            strike = grow(parts, BLOWS[Math.floorMod(show.seq(), BLOWS.length)], 5F, t - show.windup(), HOLD, e, 1F);
        } else {
            float[] s = SEEN.computeIfAbsent(e.getId(), k -> new float[]{0F, -100F, 0F});
            if (SEEN.size() > 256) {
                SEEN.clear();
            }
            boolean hitting = e.swinging || e.motion() != 0;
            if (hitting && s[2] == 0F) {
                s[0] = (s[0] + 1F) % BLOWS.length;
                s[1] = age;
            }
            s[2] = hitting ? 1F : 0F;
            strike = grow(parts, BLOWS[(int) s[0]], 3.4F, age - s[1] - OUT, HOLD, e, ((int) s[0] & 1) == 0 ? 1F : -1F);
        }
        body(parts.get("body"), age, gather, strike, flat, press);
    }

    /** The ball itself: gathering, stretching after its arm, thin as a film, pressed down (or, below nothing, sprung up). */
    private static void body(ModelPart body, float age, float gather, float strike, float flat, float press) {
        if (body == null) {
            return;
        }
        float shake = gather > 0.05F ? Mth.sin(age * 1.9F) * 0.02F * gather : 0F;
        float g = gather * 0.12F;
        body.yScale *= (1F - g - shake) * (1F - 0.78F * flat) * (1F - 0.45F * press);
        body.xScale *= (1F + g * 0.7F + shake) * (1F + 0.7F * flat) * (1F + 0.28F * press) * (1F - 0.08F * strike);
        body.zScale *= (1F + g * 0.7F) * (1F + 0.7F * flat) * (1F + 0.28F * press) * (1F + 0.12F * strike);
        body.y += 7F * (flat + Math.max(0F, press) * 0.5F) - Math.max(0F, -press) * 9F;
    }

    /** Between a and b (ticks) out, held, and back over the last few. */
    private static float span(float t, float a, float b, float in, float out) {
        return t <= a || t >= b + out ? 0F : t < a + in ? outBack((t - a) / in) : t < b ? 1F : 1F - smooth((t - b) / out);
    }

    private static ModelPart show(Map<String, ModelPart> parts, String name, float k, float along) {
        ModelPart p = parts.get("pod_" + name);
        if (p != null) {
            size(p, Math.max(0F, k), along);
        }
        return p;
    }

    private static void turn(ModelPart p, float x, float y, float z) {
        if (p != null) {
            p.xRot += x;
            p.yRot += y;
            p.zRot += z;
        }
    }

    /**
     * (the user: "一気に剣複数生やして無差別斬撃とか槍の時間差連続刺突とか...ほかにもびっくりギミックいっぱいに") The techniques past the
     * twenty-four, each its own little show; the times are those of the blows (waza_extra.json).
     */
    private static float surprise(Map<String, ModelPart> parts, SupremeEntity e, Waza z, float t, float age) {
        float wu = z.windup(), end = wu + z.activeLength(), block = Math.max(0.2F, e.getBbHeight()) / 17F;
        int[] h = z.hits();
        ModelPart body = parts.get("body");
        switch (z.n()) {
            case 25 -> {      // twelve swords at once, in three wheels that turn against one another
                float r = Mth.clamp(z.range() * 0.8F / (48F * block), 1F, 3F);
                turn(show(parts, "blades_a", span(t, wu - 8F, end, 4F, 6F) * r, 1F), 0F, (t - wu) * 0.95F, 0F);
                turn(show(parts, "blades_b", span(t, wu - 2F, end, 4F, 6F) * r, 1F), 0F, (t - wu) * -0.7F, 0.6F);
                turn(show(parts, "blades_c", span(t, wu + 4F, end, 4F, 6F) * r, 1F), (t - wu) * 0.8F, 0.4F, -0.5F);
                return 0F;
            }
            case 26 -> {      // seven spears drawn, loosed one after another; the last waits, and comes when nobody looks for it
                float r = Mth.clamp(z.range() * 0.8F / (68F * block), 1F, 2.6F), best = 0F;
                for (int i = 0; i < 7; i++) {
                    float at = wu + h[Math.min(i, h.length - 1)], d = t - at;
                    float ready = Mth.clamp((t - (4F + i * 1.6F)) / 4F, 0F, 1F) * 0.32F;
                    float k = d < -2F ? ready : d < 0F ? ready + (1F - ready) * outBack((d + 2F) / 2F) : d < 1.5F ? 1F : 1F - smooth((d - 1.5F) / 4F);
                    show(parts, "spear" + (i + 1), Math.min(1F, k * 1.6F), k * r);
                    best = Math.max(best, d > -2F ? k : 0F);
                }
                return best;
            }
            case 27 -> {      // it swells, and is all needles
                float k = span(t, wu + h[0] - 2F, end + 3F, 2F, 6F), r = Mth.clamp(z.range() * 0.8F / (24F * block), 1F, 3F);
                show(parts, "urchin", k * r, 1F);
                if (body != null && t < wu) {
                    float s = 1F - 0.22F * smooth(t / wu);
                    body.xScale *= s;
                    body.yScale *= s;
                    body.zScale *= s;
                }
                return 0F;
            }
            case 28 -> {      // its arms go down into the ground; what they do there comes up elsewhere
                float k = span(t, wu * 0.4F, end, 8F, 8F);
                turn(show(parts, "roots", k, 1F), 0F, t * 0.12F, 0F);
                return 0F;
            }
            case 29 -> {      // a saw standing on its edge
                float k = span(t, wu * 0.45F, end, 6F, 6F), r = Mth.clamp(z.range() * 0.9F / (15F * block), 1F, 2.4F);
                turn(show(parts, "saw", k * r, 1F), t * 1.3F, 0F, 0F);
                if (body != null) {
                    body.xScale *= 1F - 0.62F * k;
                    body.y -= 4F * k * r;
                }
                return 0F;
            }
            case 30 -> {      // it only looks puzzled... then the glove on its spring
                float q = span(t, 6F, wu - 3F, 4F, 2F), x = span(t, wu - 2F, end, 2F, 4F), r = Mth.clamp(z.range() * 0.85F / (52F * block), 1F, 4F);
                turn(show(parts, "mark_q", q, 1F), 0F, 0F, Mth.sin(t * 0.35F) * 0.25F);
                show(parts, "mark_e", x * 1.3F, 1F);
                float d = t - (wu + h[0]);
                float k = d < -2F ? 0F : d < 0F ? outBack((d + 2F) / 2F) : 1F - smooth((d - 5F) / 8F);
                show(parts, "jack", Math.min(1.8F, k * Math.min(r, 1.8F)), k <= 0F ? 1F : (r / Math.min(r, 1.8F)) * (1F + 0.12F * Mth.sin(d * 2.2F) * Math.max(0F, 1F - d / 8F)));
                if (body != null && t < wu) {
                    body.zRot += Mth.sin(t * 0.22F) * 0.35F;
                }
                return Math.max(0F, k);
            }
            case 31 -> {      // the ball opens, and is all mouth
                float d = t - (wu + h[0]), k = span(t, 4F, end, 8F, 6F), r = Mth.clamp(z.range() * 0.9F / (30F * block), 1F, 3F);
                float open = d < -2F ? smooth((t - 6F) / Math.max(1F, wu - 6F)) : d < 0F ? 1F - (d + 2F) / 2F : 0F;
                turn(show(parts, "jaw_up", k * r, 1F), -0.95F * open, 0F, 0F);
                turn(show(parts, "jaw_lo", k * r, 1F), 0.55F * open, 0F, 0F);
                return 0F;
            }
            case 32 -> {      // up it goes, a hammer; down it comes
                float d = t - (wu + h[0]), k = span(t, wu * 0.5F, end, 8F, 7F), r = Mth.clamp(z.range() * 0.7F / (40F * block), 1F, 2.6F);
                float swing = d < -5F ? -2.3F : d < 0F ? -2.3F + 3.0F * ((d + 5F) / 5F) * ((d + 5F) / 5F) : 0.7F;
                turn(show(parts, "hammer", k * r, 1F), swing, 0F, 0F);
                return 0F;
            }
            case 33 -> {      // two blades from either side, meeting in the middle
                float d = t - (wu + h[0]), k = span(t, 5F, end, 7F, 6F), r = Mth.clamp(z.range() * 0.85F / (56F * block), 1F, 2.8F);
                float open = d < -2F ? 1F : d < 1F ? 1F - (d + 2F) / 3F : 0F;
                turn(show(parts, "shear_r", k * r, 1F), 0F, 1.15F * open, 0F);
                turn(show(parts, "shear_l", k * r, 1F), 0F, -1.15F * open, 0F);
                return 0F;
            }
            case 34 -> {      // four more of it, circling; only the true one has a core
                float k = span(t, 6F, end - 2F, 6F, 5F), out = 17F / 0.5F * (t < wu ? smooth(t / wu) * 1.6F : 1.6F - 1.2F * smooth((t - wu) / Math.max(1F, z.activeLength())));
                for (int i = 0; i < 4; i++) {
                    ModelPart p = show(parts, "decoy" + (i + 1), k, 1F);
                    float a = t * 0.24F + i * Mth.HALF_PI;
                    if (p != null) {
                        p.x += Mth.cos(a) * out;
                        p.z += Mth.sin(a) * out;
                        p.y += Mth.sin(t * 0.5F + i * 1.7F) * 3F;
                    }
                }
                float best = 0F;
                for (int i = 0; i < h.length; i++) {
                    best = Math.max(best, grow(parts, i % 3 == 0 ? "burst1+burst3" : i % 3 == 1 ? "glaive" : "burst2+burst4", z.range(), t - wu - h[i], HOLD, e, 1F));
                }
                return best;
            }
            case 35 -> {      // an umbrella, opened with a snap and spun
                float k = span(t, wu - 4F, end, 3F, 6F);
                turn(show(parts, "parasol", k * 1.5F, 1F), 0F, 0F, t * 0.45F);
                return 0F;
            }
            default -> {      // everything it has, one thing after another, and then all of it
                String[] all = {"spear", "blades_a", "sword", "hammer", "fist_r+fist_l", "lash1+lash2", "shield", "glaive", "palm1+palm2+palm3+palm4", "burst1+burst2+burst3+burst4+blades_b"};
                float best = 0F;
                turn(show(parts, "mark_e", span(t, wu - 12F, wu, 3F, 3F), 1F), 0F, 0F, 0F);
                for (int i = 0; i < h.length; i++) {
                    float d = t - wu - h[i];
                    String f = all[i % all.length];
                    best = Math.max(best, grow(parts, f, z.range(), d, i == h.length - 1 ? 6F : HOLD, e, (i & 1) == 0 ? 1F : -1F));
                    if (f.equals("hammer") && d > -OUT && d < HOLD + BACK) {
                        turn(parts.get("pod_hammer"), d < 0F ? -1.6F + 2.2F * (d + OUT) / OUT : 0.6F, 0F, 0F);
                    } else if (f.contains("blades") && d > -OUT && d < 6F + BACK) {
                        turn(parts.get(f.startsWith("blades") ? "pod_blades_a" : "pod_blades_b"), 0F, d * 0.9F, 0F);
                    }
                }
                return best;
            }
        }
    }

    /** The parts named, d ticks from their hit (before it: negative); how far out they are now, 0 to 1. */
    private static float grow(Map<String, ModelPart> parts, String names, float range, float d, float hold, SupremeEntity e, float side) {
        if (names.isEmpty() || d <= -OUT || d >= hold + BACK) {
            return 0F;
        }
        float k = d < 0F ? outBack(1F + d / OUT) : d < hold ? 1F : 1F - smooth((d - hold) / BACK);
        float block = Math.max(0.2F, e.getBbHeight()) / 17F;      // a model unit, in blocks
        int i = 0;
        for (String n : names.split("\\+")) {
            ModelPart p = parts.get("pod_" + n);
            i++;
            if (p == null || k <= 0.02F) {
                continue;
            }
            float len = switch (n) {
                case "spear", "staff" -> 68F;
                case "sword" -> 60F;
                case "lash1", "lash2", "lash3", "lash4", "lash5" -> 56F;
                case "drop" -> 48F;
                case "glaive" -> 58F;
                case "blades_a", "blades_b" -> 48F;
                case "hammer" -> 40F;
                case "fist_r", "fist_l" -> 36F;
                case "shield" -> 200F;
                default -> 28F;
            };
            float reach = Mth.clamp(range * 0.72F / (len * block), 1F, 2.6F);
            size(p, k * (0.6F + 0.4F * reach), reach / (0.6F + 0.4F * reach));
            float sweep = Mth.clamp((d + OUT) / (OUT + hold + 1.5F), 0F, 1F);
            float swing = smooth(sweep) * 2F - 1F;
            switch (n) {
                case "staff", "sword" -> {
                    p.yRot += side * swing * -1.15F;
                    p.zRot += side * 0.35F;
                }
                case "glaive" -> p.yRot += side * (d + OUT) * 0.75F;
                case "lash1", "lash2", "lash4", "lash5" -> p.yRot += (i % 2 == 0 ? -1F : 1F) * swing * 0.7F;
                case "lash3" -> {
                    p.yRot += side * swing * 1.2F;
                    p.xRot += 0.22F;
                }
                case "burst1", "burst2", "burst3", "burst4" -> p.zRot += 0.35F * swing;
                default -> {
                }
            }
        }
        return Mth.clamp(k, 0F, 1F);
    }

    private static void size(ModelPart p, float k, float along) {
        p.visible = k > 0.02F;
        p.xScale = k;
        p.yScale = k;
        p.zScale = k * along;
    }

    private static float smooth(float u) {
        u = Mth.clamp(u, 0F, 1F);
        return u * u * (3F - 2F * u);
    }

    /** Out fast, past the mark, back to it. */
    private static float outBack(float u) {
        u = Mth.clamp(u, 0F, 1F) - 1F;
        return 1F + 2.9F * u * u * u + 1.9F * u * u;
    }
}
