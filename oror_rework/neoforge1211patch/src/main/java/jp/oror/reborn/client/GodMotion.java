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
final class GodMotion {
    /** The gods moved this way, and the Nightfall style each fights in. */
    static final Map<String, String> STYLE = Map.of("kokuhaku", "nf_tachi");

    private static Field partsField;
    private static boolean looked;
    private static final Map<Integer, float[]> SWING = new HashMap<>();
    private static final Map<Integer, Object[]> BLOW = new HashMap<>();

    private GodMotion() {
    }

    @SuppressWarnings("unchecked")
    private static Map<String, ModelPart> parts(RigModel<?> m) {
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

    private static EfMotion.Clip clip(String id) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        return r == null ? null : EfMotion.clip(r);
    }

    static void apply(CharacterModel m, SupremeEntity e, float amount, float age) {
        String style = STYLE.get(m.key);
        if (style == null) {
            return;
        }
        Map<String, ModelPart> P = parts(m);
        if (P == null || !P.containsKey("torso") || !P.containsKey("arm_r") || !P.containsKey("leg_r")) {
            return;
        }
        String base = "efn:biped/" + style + "/" + style + "_";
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
                String[] moves = {"auto1", "auto2", "auto3", "auto4", "auto5", "dash", "airslash"};
                c = clip(base + moves[Math.floorMod(w.w().index(), moves.length)]);
                if (c != null) {
                    t = Math.min(c.length(), time / len * c.length());
                }
            }
        }
        // a blow: the next of the combo, while the last is still playing out or just over
        int id = e.getId();
        if (c == null) {
            float[] seen = SWING.computeIfAbsent(id, k -> new float[]{0F, 0F, -1000F});
            boolean swinging = e.swinging;
            if (swinging && seen[0] == 0F) {
                seen[1] = age - seen[2] < 30F ? (seen[1] + 1F) % 5F : 0F;
                seen[2] = age;
                BLOW.put(id, new Object[]{base + "auto" + ((int) seen[1] + 1), age});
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
            String living = amount > 0.75F ? "run" : amount > 0.12F ? "walk" : "idle";
            c = clip(base + living);
            if (c == null) {
                return;
            }
            float len = Math.max(0.05F, c.length());
            float speed = "idle".equals(living) ? 1F : 0.6F + amount;
            t = (age / 20F * speed) % len;
        }
        Map<String, Matrix4f> moves = EfMotion.moves(c, t);
        if (moves != null) {
            rig(new EfMotion.Pose(moves, 1F, null), P);
        }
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
