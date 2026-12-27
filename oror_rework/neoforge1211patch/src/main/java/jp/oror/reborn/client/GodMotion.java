package jp.oror.reborn.client;

import java.lang.reflect.Field;
import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.SupremeEntity;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/**
 * (r94, the user: "なんか変 動きが" - "剣の振り方が不自然", "ナイトフォールの動きじゃない", "歩き・立ち方が変") The gods built on the
 * player's body move by EpicFight Nightfall's own animations, as the kingdom's people do (EfMotion): standing, walking
 * and running in their weapon's stance, a blow the next of its combo, a technique one of its weapon's attacks (an auto,
 * the dash, the air slash) stretched over the technique's length, a blow taken a stagger. The animation's joints are
 * laid on the rig's own bones, which hang one from another (the head and arms from the torso, the forearms and shins
 * from the arms and thighs): each bone is given its joint's turn less its parent's.
 */
public final class GodMotion {
    /**
     * A way of fighting: where its standing, walking and running are (the prefix and "idle", "walk", "run"), and its
     * attacks (a combo, the dash, the air slash). A style without attacks (the casters') only stands and walks so: their
     * blows and techniques keep their own spell-casting poses.
     */
    record Style(String living, String[] moves) {
    }

    private static Style nf(String folder, String prefix, int autos) {
        String b = "efn:biped/" + folder + "/" + prefix + "_";
        String[] m = new String[autos + 2];
        for (int i = 0; i < autos; i++) {
            m[i] = b + "auto" + (i + 1);
        }
        m[autos] = b + "dash";
        m[autos + 1] = b + "airslash";
        return new Style(b, m);
    }

    private static final Style TACHI = nf("nf_tachi", "nf_tachi", 5);
    private static final Style SWORD = nf("nf_sword", "nf_sword", 4);
    private static final Style GREAT = nf("ng_greatsword", "ng_great", 3);
    private static final Style POLE = nf("nf_meen", "nf_meen", 4);
    private static final Style CLAW = nf("nf_claw", "nf_claw", 3);
    private static final Style CAST = new Style("epicfight:biped/living/", new String[0]);

    /** (r94, "全員") every god on the player's body, by what it holds: the blade, the hammer, the staff, the claws, or none. */
    static final Map<String, Style> STYLE = Map.ofEntries(
        Map.entry("kokuhaku", TACHI), Map.entry("fallen_savior", SWORD), Map.entry("valeria", CLAW),
        Map.entry("elseria", CAST), Map.entry("huang_linghua", POLE),
        Map.entry("gokuka", CLAW), Map.entry("hakyoku", CLAW), Map.entry("shinra", CLAW), Map.entry("taika", CLAW), Map.entry("brutality", CLAW),
        Map.entry("riha", CAST), Map.entry("tenki", CAST), Map.entry("berit", CAST), Map.entry("ferdinand", CAST), Map.entry("nortia", CAST),
        Map.entry("lucifara", CAST), Map.entry("mary_sue", CAST), Map.entry("savior", CAST), Map.entry("merlinus", CAST), Map.entry("arcana", CAST),
        Map.entry("ain_sof_aur", CAST), Map.entry("angra_mainyu", CAST), Map.entry("magna_mater", CAST), Map.entry("ouroboros", CAST),
        Map.entry("miyohime", CAST), Map.entry("innocence", CAST), Map.entry("cursed_love", CAST), Map.entry("relentless_research", CAST),
        Map.entry("sweet_pact", CAST));

    /** (r117, the user: "別に武器は持たせなくてもいいのよ", "設定的に必要な子は持たせたいけど") whose own text puts a weapon into their hands: the sword she has honed for ages, in its scabbard until she draws it; the sacred sword; the slender staff; the short one with the crystal. All others have their hands free. */
    private static final java.util.Set<String> ARMED = java.util.Set.of("kokuhaku", "fallen_savior", "huang_linghua", "merlinus");

    private static Field partsField;
    private static boolean looked;
    private static final Map<Integer, float[]> SWING = new HashMap<>();
    private static final Map<Integer, Object[]> BLOW = new HashMap<>();

    private GodMotion() {
    }

    @SuppressWarnings("unchecked")
    static Map<String, ModelPart> parts(RigModel<?> m) {
        try {
            if (!looked) {
                looked = true;
                partsField = RigModel.class.getDeclaredField("parts");
                partsField.setAccessible(true);
            }
            return partsField == null ? null : (Map<String, ModelPart>) partsField.get(m);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            partsField = null;
            return null;
        }
    }

    /** (r113) The stance of one drawn by its rig alone (the people of the realm). */
    public static void stand(RigModel<?> m, String key, net.minecraft.world.entity.Entity e, float age, float moving) {
        Map<String, ModelPart> p = parts(m);
        Stance.near(p, e, 20);
        Stance.apply(p, key, age, moving, e.getId());
    }

    private static EfMotion.Clip clip(String id) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        return r == null ? null : EfMotion.clip(r);
    }

    /**
     * (r94, the user: "装飾と威圧感が足りない") each god's presence: a faint aura of its own colour drifting up about it,
     * once a tick, small motes (the user found big effect particles too much); the dark gods trail a little smoke too.
     */
    private static final Map<String, Integer> AURA = Map.ofEntries(
        Map.entry("kokuhaku", 0x7fd6ff), Map.entry("riha", 0xb49cf0), Map.entry("tenki", 0xffd76a), Map.entry("berit", 0xe0b050),
        Map.entry("elseria", 0x8fe0ff), Map.entry("valeria", 0xffb050), Map.entry("huang_linghua", 0xffd040), Map.entry("ferdinand", 0x8cc8ff),
        Map.entry("nortia", 0xff8ad0), Map.entry("lucifara", 0xd02040), Map.entry("taika", 0xe03020), Map.entry("mary_sue", 0x7ad0ff),
        Map.entry("savior", 0xfff0b0), Map.entry("gokuka", 0x9a6ae0), Map.entry("merlinus", 0x60f0e0), Map.entry("arcana", 0xffe9a0),
        Map.entry("hakyoku", 0x9a5aff), Map.entry("shinra", 0xc02a5a), Map.entry("ain_sof_aur", 0xa0c8ff), Map.entry("angra_mainyu", 0xa01020),
        Map.entry("magna_mater", 0xb0f070), Map.entry("ouroboros", 0xffd76a), Map.entry("miyohime", 0xf0d0ff), Map.entry("innocence", 0xd0b0ff),
        Map.entry("brutality", 0xe85130), Map.entry("cursed_love", 0xc0203a), Map.entry("relentless_research", 0x8bdbc7),
        Map.entry("fallen_savior", 0xd9d589), Map.entry("sweet_pact", 0xffd080), Map.entry("nun", 0xa070f0));
    private static final java.util.Set<String> DARK = java.util.Set.of("gokuka", "angra_mainyu", "lucifara", "hakyoku", "cursed_love", "nun", "brutality");
    private static final Map<Integer, Integer> AURA_TICK = new HashMap<>();

    private static void aura(CharacterModel m, SupremeEntity e) {
        Integer c = AURA.get(m.key);
        if (c == null || !e.level().isClientSide() || !e.isAlive()) {
            return;
        }
        Integer last = AURA_TICK.put(e.getId(), e.tickCount);
        if (last != null && last == e.tickCount) {
            return;
        }
        if (AURA_TICK.size() > 512) {
            AURA_TICK.clear();
        }
        net.minecraft.util.RandomSource rnd = e.getRandom();
        double w = e.getBbWidth() * 0.9, h = e.getBbHeight();
        double a = rnd.nextDouble() * Math.PI * 2, rr = w * (0.6 + 0.5 * rnd.nextDouble());
        double x = e.getX() + Math.cos(a) * rr, y = e.getY() + rnd.nextDouble() * h * 0.9, z = e.getZ() + Math.sin(a) * rr;
        org.joml.Vector3f col = new org.joml.Vector3f(((c >> 16) & 255) / 255F, ((c >> 8) & 255) / 255F, (c & 255) / 255F);
        e.level().addParticle(new net.minecraft.core.particles.DustParticleOptions(col, 0.6F), x, y, z, 0, 0.03, 0);
        if (DARK.contains(m.key) && rnd.nextInt(3) == 0) {
            e.level().addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, x, e.getY() + 0.1, z, 0, 0.02, 0);
        } else if (!DARK.contains(m.key) && rnd.nextInt(4) == 0) {
            e.level().addParticle(new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(1F, 1F, 0.96F), 0.45F), x, y, z, 0, 0.015, 0);        // (r113) a small spark: the end rod's white ball hid the face
        }
    }

    static void apply(CharacterModel m, SupremeEntity e, float amount, float age) {
        Hold.none(m);
        ModelPart saya = parts(m) == null ? null : parts(m).get("saya");
        if (saya != null) {
            saya.yScale = 1.75F;                                        // (r117) as long as the blade it is to hold
        }
        if (jp.oror.reborn.movie.client.stage.Film.posed(m, e, parts(m))) {
            return;
        }
        if (!ARMED.contains(m.key)) {
            Hold.bare(m, -1);
        }
        aura(m, e);
        Stance.near(parts(m), e, 28);
        if ("mels".equals(m.key)) {
            Map<String, ModelPart> body = parts(m);                // (r94, r113) its limbs only for the instant of a blow
            if (body != null) {
                MelsShape.apply(body, e, age);
            }
        }
        // (r94) the great beasts' size: BigGodScaleMixin, in the renderer
        Style style = STYLE.get(m.key);
        if (style == null) {
            if (calm(e, amount) && jp.oror.reborn.waza.client.WazaClient.playing(e.getId()) == null) {
                Stance.apply(parts(m), m.key, age, amount * 2.6F, e.getId());         // the World Tree's girl, Nun, the sorcery without
                Stance.hold(m, parts(m), m.key, e, amount * 2.6F);
            }
            return;
        }
        boolean armed = style.moves().length > 0;
        Map<String, ModelPart> P = parts(m);
        if (P == null || !P.containsKey("torso") || !P.containsKey("arm_r") || !P.containsKey("leg_r")) {
            return;
        }
        float partial = age - (float) ((int) age);
        long now = e.level().getGameTime();
        EfMotion.Clip c = null;
        float t = 0F;
        // a technique: one of the weapon's attacks, stretched over the technique's own length
        jp.oror.reborn.waza.client.WazaClient.Play w = jp.oror.reborn.waza.client.WazaClient.playing(e.getId());
        if (w != null) {
            float time = now - w.start() + partial;
            int len = Math.max(1, w.w().length());
            if (time >= 0 && time <= len) {
                if (!armed) {
                    return;
                }
                String[] moves = style.moves();
                c = clip(moves[Math.floorMod(w.w().index(), moves.length)]);
                if (c != null) {
                    t = Math.min(c.length(), time / len * c.length());
                }
            }
        }
        int id = e.getId();
        // a guard's moment or a big move's own dance (TechniqueShow): its keyed pose, as CharacterModel laid it
        if (c == null && (shown(jp.oror.reborn.show.TechniqueShow.REACT.get(id), now, partial)
            || shown(jp.oror.reborn.show.TechniqueShow.ACTIVE.get(id), now, partial))) {
            return;
        }
        // a blow: the next of the combo, while the last is still playing out or just over
        if (c == null) {
            float[] seen = SWING.computeIfAbsent(id, k -> new float[]{0F, 0F, -1000F});
            boolean swinging = e.swinging;
            int autos = style.moves().length - 2;
            if (swinging && seen[0] == 0F && autos > 0) {
                seen[1] = age - seen[2] < 30F ? (seen[1] + 1F) % autos : 0F;
                seen[2] = age;
                BLOW.put(id, new Object[]{style.moves()[(int) seen[1]], age});
            }
            if (!armed && (swinging || e.motion() != 0)) {
                return;
            }
            seen[0] = swinging ? 1F : 0F;
            if (e.hurtTime == e.hurtDuration - 1 && e.hurtTime > 0) {
                BLOW.put(id, new Object[]{(id & 1) == 0 ? "efn:biped/yamato/biped_hit_ground_l0" : "efn:biped/yamato/biped_hit_ground_r0", age});
            }
            Object[] b = BLOW.get(id);
            if (b != null) {
                EfMotion.Clip bc = clip((String) b[0]);
                float bt = (age - (Float) b[1]) / 20F;
                if (bc != null && bt <= bc.length()) {
                    c = bc;
                    t = bt;
                } else {
                    BLOW.remove(id);
                }
            }
        }
        // standing, walking, running in the weapon's stance
        if (c == null) {
            // (r113) nothing to fight: they stand as each of them does, not in the weapon's stance
            if (calm(e, amount)) {
                Stance.apply(P, m.key, age, amount * 2.6F, id);            // faded out by the pace at which the walk takes over
                Stance.hold(m, P, m.key, e, amount * 2.6F);
                return;
            }
            String living = amount > 0.75F ? "run" : amount > 0.12F ? "walk" : "idle";
            c = clip(style.living() + living);
            if (c == null) {
                return;
            }
            float len = Math.max(0.05F, c.length());
            float speed = "idle".equals(living) ? 1F : 0.6F + amount;
            t = (age / 20F * speed) % len;
        }
        Map<String, Matrix4f> moves = EfMotion.moves(c, t);
        if (moves != null) {
            EfMotion.Pose p = new EfMotion.Pose(moves, 1F, null);
            rig(p, P);
            wrist(m, p, P);
        }
    }

    /** (r117) What it holds, turned as Epic Fight turns its hand's tool joint (the block arm is aimed at the wrist: what is left of the turn is the weapon's), as the kingdom's own have it (EfMotion.biped). */
    private static void wrist(CharacterModel m, EfMotion.Pose p, Map<String, ModelPart> P) {
        for (int i = 0; i < 2; i++) {
            Quaternionf t = turn(p.get(i == 0 ? "Tool_R" : "Tool_L"));
            if (t != null) {
                Hold.turn(m, i == 1, Hold.forearm(P, i == 1).conjugate().mul(t));
            }
        }
    }

    /** (r113) Standing about with nobody to fight. */
    private static boolean calm(SupremeEntity e, float amount) {
        return amount <= 0.12F && !e.isAggressive() && e.hurtTime == 0 && e.action() == 0 && e.motion() == 0;
    }

    private static boolean shown(jp.oror.reborn.show.TechniqueShow.Active a, long now, float partial) {
        if (a == null) {
            return false;
        }
        float time = now - a.start() + partial;
        return time >= 0 && time <= a.length();
    }

    private static Quaternionf turn(Matrix4f m) {
        return m == null ? null : EfMotion.modelTurn(m.getNormalizedRotation(new Quaternionf()));
    }

    /** The joints' turns on the rig's bones, each less its parent's. */
    static void rig(EfMotion.Pose p, Map<String, ModelPart> P) {
        ModelPart torso = P.get("torso"), head = P.get("head");
        // the legs hang from the hips, which do not turn: their turns are the joints' own; the shins less the thighs'
        String[][] legs = {{"leg_r", "shin_r", "Thigh_R", "Leg_R"}, {"leg_l", "shin_l", "Thigh_L", "Leg_L"}};
        for (String[] l : legs) {
            ModelPart thigh = P.get(l[0]), shin = P.get(l[1]);
            Quaternionf qt = turn(p.get(l[2])), qk = turn(p.get(l[3]));
            if (thigh != null && qt != null) {
                EfMotion.setTurn(thigh, qt);
                if (shin != null && qk != null) {
                    EfMotion.setTurn(shin, new Quaternionf(qt).conjugate().mul(qk));
                }
            }
        }
        Quaternionf qb = turn(EfMotion.mix(p.get("Torso"), p.get("Chest"), 0.5F));
        if (qb == null) {
            qb = new Quaternionf();
        }
        EfMotion.setTurn(torso, qb);
        Quaternionf inv = new Quaternionf(qb).conjugate();
        Quaternionf qh = turn(p.get("Head"));
        if (head != null && qh != null) {
            EfMotion.setTurn(head, new Quaternionf(inv).mul(qh));
        }
        String[][] arms = {{"arm_r", "fore_r", "Arm_R", "Hand_R", "Tool_R"}, {"arm_l", "fore_l", "Arm_L", "Hand_L", "Tool_L"}};
        for (String[] a : arms) {
            ModelPart arm = P.get(a[0]), fore = P.get(a[1]);
            Quaternionf q = EfMotion.armTurn(p, a[2], a[3], a[4]);
            if (arm == null || q == null) {
                continue;
            }
            // the block arm aimed from shoulder to wrist, as EfMotion aims the kingdom's: the forearm straight along it
            EfMotion.setTurn(arm, new Quaternionf(inv).mul(EfMotion.modelTurn(q)));
            if (fore != null) {
                fore.xRot = 0F;
                fore.yRot = 0F;
                fore.zRot = 0F;
            }
        }
    }
}
