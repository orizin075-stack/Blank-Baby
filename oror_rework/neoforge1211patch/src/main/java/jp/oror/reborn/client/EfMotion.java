package jp.oror.reborn.client;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TridentItem;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r64, the user: "ナイトフォールクラフトの動きとパリイ ... このバージョンに合うように作り直して あと村人王や衛兵や村人もそれらのモーションを行えるように")
 * Epic Fight's own animations (1.21.1: Epic Fight, EpicFight Nightfall, Epic Fight Extra) played on OROR's own models, the
 * kingdom's people and the armed villagers, who have no Epic Fight body (an Epic Fight body draws its own mesh, and the
 * royals' capes, crowns and pauldrons and the villagers' robes broke under it: r62).
 * <p>
 * An animation is read from its file (assets/&lt;ns&gt;/animmodels/animations/&lt;path&gt;.json: per joint, its times and its
 * local 4x4, row by row), its joints posed by their parents (the biped's tree and resting pose from
 * epicfight:animmodels/entity/biped.json), and each joint's move from its resting pose (Epic Fight's space: x to the right,
 * y forward, z up, in blocks from the feet) carried into the model's (pixels, x to the left, y down from the neck, z back):
 * the head by the Head joint, the body by the Chest, the arms by their hands' turn about their shoulders, the legs by the
 * thighs. The step forward an attack takes (its Root's) is left out: the mob moves itself.
 * <p>
 * Which animation: a swing starts the next of its weapon's combo, which ends in its skill (a dash, Flash Block, Rushing
 * Tempo, Grasping Spire, as the pack's own mobs use them); OROR's dodge Epic Fight Nightfall's step to that side (Nightfall's sword, Epic Fight's axe, longsword, tachi,
 * Epic Fight Extra's greatsword, spear, dagger, fists), OROR's guard moments (TechniqueShow) Epic Fight's guard, parry,
 * guarded blow, broken guard and parried stagger, a blow taken its short stagger. Blended in and out over a tenth of a
 * second; an animation a pack does not have is skipped and the model keeps its own pose.
 */
public final class EfMotion {
    private static final Logger LOG = LoggerFactory.getLogger("OROR EF Motion");
    private static final String[] TREE = {"Root", null, "Thigh_R", "Root", "Leg_R", "Thigh_R", "Thigh_L", "Root", "Leg_L", "Thigh_L",
        "Torso", "Root", "Chest", "Torso", "Head", "Chest", "Shoulder_R", "Chest", "Arm_R", "Shoulder_R", "Hand_R", "Arm_R",
        "Shoulder_L", "Chest", "Arm_L", "Shoulder_L", "Hand_L", "Arm_L", "Tool_R", "Hand_R", "Tool_L", "Hand_L"};
    private static final Map<String, String> PARENT = new HashMap<>();
    static {
        for (int i = 0; i < TREE.length; i += 2) {
            PARENT.put(TREE[i], TREE[i + 1]);
        }
    }

    /**
     * (r65, the user: "現物と見比べると若干の違和感が多い") Epic Fight's own reading of an animation, not this class's: read from the
     * files directly, the joints came out turned otherwise than Epic Fight turns them (the player's own body, set beside
     * them, showed it: the chest's twist and the thigh's lift the other way about). The pose is Epic Fight's
     * (StaticAnimation.getRawPose), the joints' places Epic Fight's armature's (the biped's, getBoundTransformFor), and the
     * axes of its space found from its own resting pose (the head is up, the right arm to the right).
     */
    record Clip(ResourceLocation id, float length) {
    }

    private static final Map<ResourceLocation, Optional<Clip>> CLIPS = new ConcurrentHashMap<>();
    private static Map<String, Matrix4f> bindWorld;
    private static boolean bindTried;
    private static yesman.epicfight.model.armature.HumanoidArmature armature;
    private static final java.util.Set<ResourceLocation> TOLD = ConcurrentHashMap.newKeySet();

    private static yesman.epicfight.api.animation.types.StaticAnimation anim(ResourceLocation id) {
        try {
            yesman.epicfight.api.animation.AnimationManager.AnimationAccessor<yesman.epicfight.api.animation.types.StaticAnimation> acc =
                yesman.epicfight.api.animation.AnimationManager.byKey(id);
            return acc == null ? null : acc.get();
        } catch (Throwable t) {
            return null;
        }
    }

    static Clip clip(ResourceLocation id) {
        Optional<Clip> have = CLIPS.get(id);
        if (have != null) {
            return have.orElse(null);
        }
        yesman.epicfight.api.animation.types.StaticAnimation a = anim(id);
        if (a == null) {
            if (TOLD.add(id)) {
                LOG.info("EF-MOTION {\"missing\":\"{}\"}", id);
            }
            return null;
        }
        Clip c = new Clip(id, a.getTotalTime());
        CLIPS.put(id, Optional.of(c));
        return c;
    }

    private static Matrix4f joml(yesman.epicfight.api.utils.math.OpenMatrix4f o, boolean transpose) {
        Matrix4f m = new Matrix4f(o.m00, o.m01, o.m02, o.m03, o.m10, o.m11, o.m12, o.m13, o.m20, o.m21, o.m22, o.m23, o.m30, o.m31, o.m32, o.m33);
        return transpose ? m.transpose() : m;
    }

    private static boolean transposed;
    // the axes of Epic Fight's space, found from its resting pose
    private static Vector3f up = new Vector3f(0, 0, 1), right = new Vector3f(1, 0, 0), forward = new Vector3f(0, 1, 0);
    private static Matrix3f A = new Matrix3f(-1, 0, 0, 0, 0, -1, 0, -1, 0);

    private static Vector3f axisOf(Vector3f v, Vector3f not) {
        float[] c = {Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)};
        if (not != null) {
            if (Math.abs(not.x) > 0.5F) c[0] = -1;
            if (Math.abs(not.y) > 0.5F) c[1] = -1;
            if (Math.abs(not.z) > 0.5F) c[2] = -1;
        }
        int i = c[0] >= c[1] && c[0] >= c[2] ? 0 : c[1] >= c[2] ? 1 : 2;
        float s = Math.signum(i == 0 ? v.x : i == 1 ? v.y : v.z);
        return new Vector3f(i == 0 ? s : 0, i == 1 ? s : 0, i == 2 ? s : 0);
    }

    /** The biped's resting pose, joint by joint, in Epic Fight's space; and that space's axes. */
    private static Map<String, Matrix4f> bind() {
        if (bindTried) {
            return bindWorld;
        }
        bindTried = true;
        try {
            armature = yesman.epicfight.gameasset.Armatures.BIPED.get();
            yesman.epicfight.api.animation.Pose empty = new yesman.epicfight.api.animation.Pose();
            yesman.epicfight.api.animation.Joint head = armature.searchJointByName("Head");
            yesman.epicfight.api.utils.math.OpenMatrix4f h = armature.getBoundTransformFor(empty, head);
            Vector3f ht = joml(h, false).getTranslation(new Vector3f());
            if (ht.length() < 0.3F && new Vector3f(h.m03, h.m13, h.m23).length() > 0.3F) {
                transposed = true;
            }
            Map<String, Matrix4f> w = new HashMap<>();
            for (String j : PARENT.keySet()) {
                yesman.epicfight.api.animation.Joint jt = armature.searchJointByName(j);
                if (jt != null) {
                    w.put(j, joml(armature.getBoundTransformFor(empty, jt), transposed));
                }
            }
            Vector3f headAt = w.get("Head").getTranslation(new Vector3f());
            Vector3f armAt = w.get("Arm_R").getTranslation(new Vector3f());
            up = axisOf(headAt, null);
            right = axisOf(armAt, up);
            forward = new Vector3f(up).cross(right);
            A = new Matrix3f().setRow(0, new Vector3f(right).negate()).setRow(1, new Vector3f(up).negate()).setRow(2, new Vector3f(forward).negate());
            bindWorld = w;
            LOG.info("EF-MOTION {\"bind\":{},\"transposed\":{},\"up\":\"{}\",\"right\":\"{}\",\"forward\":\"{}\",\"head\":\"{}\",\"armR\":\"{}\"}",
                w.size(), transposed, up, right, forward, headAt, armAt);
        } catch (Throwable t) {
            LOG.info("EF-MOTION {\"bind\":\"{}\"}", String.valueOf(t).replace('"', '\''));
            bindWorld = null;
        }
        return bindWorld;
    }

    /** Each joint's move from rest at time t, in Epic Fight's space (Epic Fight's own drawing matrices). */
    static Map<String, Matrix4f> moves(Clip c, float t) {
        Map<String, Matrix4f> rest = bind();
        yesman.epicfight.api.animation.types.StaticAnimation a = anim(c.id());
        if (rest == null || a == null || armature == null) {
            return null;
        }
        yesman.epicfight.api.animation.Pose pose;
        try {
            pose = a.getRawPose(t);
        } catch (Throwable ex) {
            return null;
        }
        Map<String, Matrix4f> now = new HashMap<>();
        for (String j : rest.keySet()) {
            yesman.epicfight.api.animation.Joint jt = armature.searchJointByName(j);
            if (jt != null) {
                now.put(j, joml(armature.getBoundTransformFor(pose, jt), transposed));
            }
        }
        // (r65, look 'motion' run 5) the Root's turn is kept: Epic Fight's drawing matrices (getPoseAsTransformMatrix) are
        // exactly these, the Root's turn and drop included, and its player bends and turns its whole body by them; a roll is
        // nothing but the Root's turn. (Run 4 took it out, misled by the player's pose a few ticks behind the models'.)
        Map<String, Matrix4f> out = new HashMap<>();
        for (Map.Entry<String, Matrix4f> en : now.entrySet()) {
            Matrix4f b = rest.get(en.getKey());
            if (b != null) {
                out.put(en.getKey(), new Matrix4f(en.getValue()).mul(new Matrix4f(b).invert()));
            }
        }
        return out;
    }

    /** (look 'motion') Epic Fight's own pose of an animation at time t, joint by joint (local translation and turn). */
    static String rawPose(ResourceLocation id, float t, String... joints) {
        yesman.epicfight.api.animation.types.StaticAnimation a = anim(id);
        if (a == null) {
            return "no animation";
        }
        StringBuilder b = new StringBuilder();
        yesman.epicfight.api.animation.Pose pose = a.getRawPose(t);
        for (String j : joints) {
            yesman.epicfight.api.animation.JointTransform jt = pose.get(j);
            if (jt == null) {
                continue;
            }
            Quaternionf q = jt.rotation();
            b.append(String.format(java.util.Locale.ROOT, "%s t(%.2f,%.2f,%.2f) q(%.2f,%.2f,%.2f,%.2f) ", j, jt.translation().x, jt.translation().y,
                jt.translation().z, q.x, q.y, q.z, q.w));
        }
        return b.toString();
    }

    static final float AMP = 1.0F;

    /** Between two joints' moves (the body hinged between its waist and its chest, so its hips stay on its legs). */
    public static Matrix4f mix(Matrix4f a, Matrix4f b, float u) {
        if (a == null || b == null) {
            return a == null ? b : a;
        }
        Quaternionf qa = a.getNormalizedRotation(new Quaternionf()), qb = b.getNormalizedRotation(new Quaternionf());
        Vector3f ta = a.getTranslation(new Vector3f()), tb = b.getTranslation(new Vector3f());
        return new Matrix4f().translationRotate(ta.lerp(tb, u), qa.slerp(qb, u));
    }

    // Epic Fight's space to the model's (pixels; x to the model's left, y down from the neck, z back): A's rows are -right,
    // -up and -forward
    private static Vector3f toEf(float x, float y, float z) {
        return new Vector3f(right).mul(-x / 16F).add(new Vector3f(up).mul((24F - y) / 16F)).add(new Vector3f(forward).mul(-z / 16F));
    }

    private static Vector3f toModel(Vector3f e) {
        return new Vector3f(-e.dot(right) * 16F, 24F - e.dot(up) * 16F, -e.dot(forward) * 16F);
    }

    /** Poses one part by a joint's move, blended over its own pose by w; the rotation from 'turn' (a joint) if given. */
    public static void pose(ModelPart part, Matrix4f move, Matrix4f turn, float w) {
        if (part == null || move == null || w <= 0) {
            return;
        }
        poseRot(part, move, (turn == null ? move : turn).getNormalizedRotation(new Quaternionf()), w);
    }

    /** Poses one part: its pivot carried by 'move', turned by 'rot' (Epic Fight's space), blended over its own pose by w. */
    static void poseRot(ModelPart part, Matrix4f move, Quaternionf rot, float w) {
        if (part == null || move == null || rot == null || w <= 0) {
            return;
        }
        Vector3f pivot = toEf(part.x, part.y, part.z);
        Vector3f moved = move.transformPosition(pivot, new Vector3f());
        // (look run 5) the whole of every turn and shift: these are Epic Fight's own drawing matrices now, and the player
        // beside the models is drawn by them in full
        moved = new Vector3f(pivot).lerp(moved, AMP);
        Vector3f at = toModel(moved);
        Matrix3f r = new Matrix3f().rotation(rot);
        // the turn in the model's axes: A r A^T (A is its own inverse's transpose)
        Matrix3f rm = new Matrix3f(A).mul(r).mul(new Matrix3f(A).transpose());
        Quaternionf q = new Quaternionf().slerp(new Quaternionf().setFromNormalized(rm), AMP);
        Vector3f eul = zyx(q);
        part.x = Mth.lerp(w, part.x, at.x);
        part.y = Mth.lerp(w, part.y, at.y);
        part.z = Mth.lerp(w, part.z, at.z);
        part.xRot = Mth.lerp(w, part.xRot, eul.x);
        part.yRot = Mth.lerp(w, part.yRot, eul.y);
        part.zRot = Mth.lerp(w, part.zRot, eul.z);
    }

    /**
     * (r65, the user: "パリイのモーション壊れてない？ 腕とか おかしいよ") An arm of a block model is one straight block from shoulder to
     * hand; Epic Fight's bends at the elbow and turns at the wrist, and the block set by the forearm alone (a parry's sharp
     * bend and turn) pointed wherever the forearm did. It is aimed from the shoulder to the wrist instead (so the hand, and
     * what it holds, is where Epic Fight puts it), with only the forearm's own twist about that line.
     */
    public static void arm(ModelPart part, Pose p, String arm, String hand, String tool, float w) {
        Quaternionf q = armTurn(p, arm, hand, tool);
        if (q == null) {
            pose(part, p.get(arm), p.get(hand), w);
            return;
        }
        poseRot(part, p.get(arm), q, w);
    }

    /** The arm's turn (Epic Fight's space): aimed from shoulder to wrist, with the forearm's own twist; null if unknown. */
    static Quaternionf armTurn(Pose p, String arm, String hand, String tool) {
        Map<String, Matrix4f> rest = bind();
        Matrix4f ma = p.get(arm), mh = p.get(hand), mt = p.get(tool);
        if (rest == null || ma == null || mh == null || mt == null || !rest.containsKey(arm) || !rest.containsKey(tool)) {
            return mh == null ? null : mh.getNormalizedRotation(new Quaternionf());
        }
        Vector3f shoulder0 = rest.get(arm).getTranslation(new Vector3f()), wrist0 = rest.get(tool).getTranslation(new Vector3f());
        Vector3f shoulder = ma.transformPosition(new Vector3f(shoulder0)), wrist = mt.transformPosition(new Vector3f(wrist0));
        Vector3f d0 = new Vector3f(wrist0).sub(shoulder0), d = new Vector3f(wrist).sub(shoulder);
        if (d0.lengthSquared() < 1e-6F || d.lengthSquared() < 1e-6F) {
            return mh.getNormalizedRotation(new Quaternionf());
        }
        d0.normalize();
        d.normalize();
        Quaternionf aim = new Quaternionf().rotationTo(d0, d);
        // the forearm's twist about the arm's own line (swing and twist apart)
        Quaternionf rest2 = new Quaternionf(aim).conjugate().mul(mh.getNormalizedRotation(new Quaternionf()));
        Vector3f v = new Vector3f(rest2.x, rest2.y, rest2.z);
        float along = v.dot(d0);
        Quaternionf twist = new Quaternionf(d0.x * along, d0.y * along, d0.z * along, rest2.w);
        if (twist.lengthSquared() < 1e-8F) {
            twist.identity();
        } else {
            twist.normalize();
        }
        return new Quaternionf(aim).mul(twist);
    }

    /** A turn of Epic Fight's space as a turn of the model's, three quarters of it. */
    private static Quaternionf modelTurn(Quaternionf ef) {
        Matrix3f r = new Matrix3f().rotation(ef);
        Matrix3f rm = new Matrix3f(A).mul(r).mul(new Matrix3f(A).transpose());
        return new Quaternionf().slerp(new Quaternionf().setFromNormalized(rm), AMP);
    }

    /**
     * (r65, look run 6) A turn as a model part's angles (ModelPart turns by rotationZYX(zRot, yRot, xRot)). JOML 1.10.5's
     * own getEulerAnglesZYX, as Minecraft ships it, gives other angles (a 96-degree turn with a tilt came back as a plain
     * quarter turn, a small one a third short about x): the bodies lay down or tipped toward the eye. Read off the matrix.
     */
    static Vector3f zyx(Quaternionf q) {
        Matrix3f m = new Matrix3f().rotation(q);
        float s = -m.m02();
        if (s > 0.9999F || s < -0.9999F) {
            return new Vector3f((float) Math.atan2(-m.m21(), m.m11()), s > 0 ? Mth.HALF_PI : -Mth.HALF_PI, 0F);
        }
        return new Vector3f((float) Math.atan2(m.m12(), m.m22()), (float) Math.asin(s), (float) Math.atan2(m.m01(), m.m00()));
    }

    private static Quaternionf turnOf(ModelPart part) {
        return new Quaternionf().rotationZYX(part.zRot, part.yRot, part.xRot);
    }

    private static void setTurn(ModelPart part, Quaternionf q) {
        Vector3f eul = zyx(q);
        part.xRot = eul.x;
        part.yRot = eul.y;
        part.zRot = eul.z;
    }

    /**
     * (r65, the user: "腕が体から離れてるんすけど") The whole body at once, joined: each part placed by its own joint drifted from
     * the others (the body alone was blended between waist and chest and brought to three quarters, so the shoulders the
     * arms followed were not the body's), and the arms stood off from it. Now the legs go first; the body sets its hips
     * on theirs and turns about them; the head sits on the body's neck and the arms on its shoulders, each turning there
     * by its own joint. Nothing parts from anything.
     */
    public static void biped(Pose p, ModelPart head, ModelPart body, ModelPart rightArm, ModelPart leftArm, ModelPart rightLeg,
                             ModelPart leftLeg, float w) {
        if (p == null || body == null || w <= 0) {
            return;
        }
        Vector3f bodyRest = new Vector3f(body.x, body.y, body.z);
        Vector3f headRest = head == null ? null : new Vector3f(head.x, head.y, head.z);
        Vector3f rArmRest = rightArm == null ? null : new Vector3f(rightArm.x, rightArm.y, rightArm.z);
        Vector3f lArmRest = leftArm == null ? null : new Vector3f(leftArm.x, leftArm.y, leftArm.z);
        Vector3f rLegRest = new Vector3f(rightLeg.x, rightLeg.y, rightLeg.z), lLegRest = new Vector3f(leftLeg.x, leftLeg.y, leftLeg.z);
        // the legs
        pose(rightLeg, p.get("Thigh_R"), null, w);
        pose(leftLeg, p.get("Thigh_L"), null, w);
        Vector3f hipRest = new Vector3f(rLegRest).add(lLegRest).mul(0.5F);
        Vector3f hip = new Vector3f(rightLeg.x, rightLeg.y, rightLeg.z).add(leftLeg.x, leftLeg.y, leftLeg.z).mul(0.5F);
        // the body: turned about its hips, which sit on the legs'
        Matrix4f bm = mix(p.get("Torso"), p.get("Chest"), 0.5F);
        Quaternionf qb = turnOf(body);
        if (bm != null) {
            qb.slerp(modelTurn(bm.getNormalizedRotation(new Quaternionf())), w);
        }
        Vector3f neck = qb.transform(new Vector3f(bodyRest).sub(hipRest)).add(hip);
        body.x = neck.x;
        body.y = neck.y;
        body.z = neck.z;
        setTurn(body, qb);
        // the head on the neck
        if (head != null) {
            Vector3f at = qb.transform(new Vector3f(headRest).sub(bodyRest)).add(neck);
            head.x = at.x;
            head.y = at.y;
            head.z = at.z;
            Matrix4f hm = p.get("Head");
            if (hm != null) {
                setTurn(head, turnOf(head).slerp(modelTurn(hm.getNormalizedRotation(new Quaternionf())), w));
            }
        }
        // the arms on the shoulders
        Object[][] arms = {{rightArm, rArmRest, "Arm_R", "Hand_R", "Tool_R"}, {leftArm, lArmRest, "Arm_L", "Hand_L", "Tool_L"}};
        for (Object[] a : arms) {
            ModelPart part = (ModelPart) a[0];
            if (part == null) {
                continue;
            }
            Vector3f at = qb.transform(new Vector3f((Vector3f) a[1]).sub(bodyRest)).add(neck);
            part.x = at.x;
            part.y = at.y;
            part.z = at.z;
            Quaternionf q = armTurn(p, (String) a[2], (String) a[3], (String) a[4]);
            if (q != null) {
                setTurn(part, turnOf(part).slerp(modelTurn(q), w));
                // what it holds turned as Epic Fight turns its hand's tool joint, about the grip (the block arm points at
                // the wrist; the forearm's bend, which a straight block has not, is the weapon's)
                Matrix4f mt = p.get((String) a[4]);
                if (mt != null) {
                    Quaternionf now = turnOf(part);
                    Quaternionf target = new Quaternionf(now).slerp(modelTurn(mt.getNormalizedRotation(new Quaternionf())), w);
                    GRIP.put(part, new Quaternionf(now).conjugate().mul(target));
                }
            }
        }
    }

    /** The turn of what each arm holds, about its grip, beyond the arm's own (render thread only: set in setupAnim). */
    private static final Map<ModelPart, Quaternionf> GRIP = new java.util.IdentityHashMap<>();

    /** No grip turn on these arms (a model drawn without Epic Fight's motion, or another mob on the same model). */
    public static void noGrip(ModelPart... arms) {
        for (ModelPart a : arms) {
            GRIP.remove(a);
        }
    }

    /** After the arm's own translateAndRotate: what it holds turned to Epic Fight's tool joint, about the hand. */
    public static void grip(ModelPart arm, com.mojang.blaze3d.vertex.PoseStack pose) {
        Quaternionf c = GRIP.get(arm);
        if (c == null) {
            return;
        }
        pose.translate(0F, 0.625F, 0F);
        pose.mulPose(c);
        pose.translate(0F, -0.625F, 0F);
    }

    // ---- which animation, per mob ----
    record Active(ResourceLocation id, float start, float speed, boolean hold) {
    }

    static final Map<Integer, Active> ACTIVE = new ConcurrentHashMap<>();
    private static final Map<Integer, int[]> SEEN = new ConcurrentHashMap<>();
    private static int sincePrune;
    private static Object prunedLevel;

    /**
     * (r80, the r78 audit: "モーション履歴をエンティティIDで管理", "SEENの削除処理が確認できない", "ワールド切り替え時のモーション
     * 情報初期化") What is kept by entity id is let go of: all of it when the client's world changes, and every few hundred
     * frames that of any entity no longer in it (an id is given anew to another entity after).
     */
    private static void prune() {
        net.minecraft.client.multiplayer.ClientLevel lv = net.minecraft.client.Minecraft.getInstance().level;
        if (lv != prunedLevel) {
            prunedLevel = lv;
            ACTIVE.clear();
            SEEN.clear();
            return;
        }
        if (++sincePrune < 400 || lv == null) {
            return;
        }
        sincePrune = 0;
        SEEN.keySet().removeIf(id -> lv.getEntity(id) == null);
        ACTIVE.keySet().removeIf(id -> lv.getEntity(id) == null);
    }

    static String kind(ItemStack s) {
        if (s.isEmpty()) {
            return "fist";
        }
        String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).getPath();
        if (id.contains("greatsword") || id.contains("claymore") || id.contains("colossal")) {
            return "greatsword";
        }
        if (id.contains("tachi") || id.contains("katana") || id.contains("uchigatana")) {
            return "tachi";
        }
        if (id.contains("longsword") || id.contains("long_sword")) {
            return "longsword";
        }
        if (id.contains("scythe") || id.contains("sickle")) {
            return "scythe";
        }
        if (id.contains("dagger") || id.contains("knife") || id.contains("shortsword") || id.contains("short_sword")) {
            return "dagger";
        }
        if (id.contains("spear") || id.contains("halberd") || id.contains("glaive") || s.getItem() instanceof TridentItem) {
            return "spear";
        }
        if (s.getItem() instanceof AxeItem || id.contains("axe")) {
            return "axe";
        }
        if (s.getItem() instanceof SwordItem || id.contains("sword") || id.contains("blade") || id.contains("saber")) {
            return "sword";
        }
        return null;
    }

    /**
     * A weapon's plain combo: its auto attacks only (r80, the r78 audit: "通常攻撃の候補にダッシュ攻撃が混在", "通常コンボに特殊技
     * flashblock1が混在": the dash attacks and the skills are not a plain swing's). Nightfall's where it is installed, else
     * Epic Fight's own (FALLBACK; the audit: "剣のコンボ6種類がすべてNightfall依存", "大剣・槍・短剣などの代替モーションが不十分").
     */
    private static final Map<String, String[]> COMBOS = Map.of(
        // (r93, the user: "ナイトフォールのモーション持ってきて全部適用") every weapon's plain combo Nightfall's own: the sword's,
        // the broadblade's for the axe, Sekiro's Kusabimaru for the longsword, the tachi's, the great sword's, the Meen
        // spear's, the shortsword's for the dagger, the claw's for bare hands, the scythe's
        "sword", new String[]{"efn:biped/nf_sword/nf_sword_auto1", "efn:biped/nf_sword/nf_sword_auto2", "efn:biped/nf_sword/nf_sword_auto3",
            "efn:biped/nf_sword/nf_sword_auto4"},
        "axe", new String[]{"efn:biped/broadblade/broadblade_auto1", "efn:biped/broadblade/broadblade_auto2", "efn:biped/broadblade/broadblade_auto3",
            "efn:biped/broadblade/broadblade_auto4"},
        "longsword", new String[]{"efn:biped/sekiro/kusabimaru/kusabimaru_auto1", "efn:biped/sekiro/kusabimaru/kusabimaru_auto2",
            "efn:biped/sekiro/kusabimaru/kusabimaru_auto3", "efn:biped/sekiro/kusabimaru/kusabimaru_auto4", "efn:biped/sekiro/kusabimaru/kusabimaru_auto5"},
        "tachi", new String[]{"efn:biped/nf_tachi/nf_tachi_auto1", "efn:biped/nf_tachi/nf_tachi_auto2", "efn:biped/nf_tachi/nf_tachi_auto3",
            "efn:biped/nf_tachi/nf_tachi_auto4", "efn:biped/nf_tachi/nf_tachi_auto5"},
        "greatsword", new String[]{"efn:biped/ng_greatsword/ng_great_auto1", "efn:biped/ng_greatsword/ng_great_auto2", "efn:biped/ng_greatsword/ng_great_auto3"},
        "spear", new String[]{"efn:biped/nf_meen/nf_meen_auto1", "efn:biped/nf_meen/nf_meen_auto2", "efn:biped/nf_meen/nf_meen_auto3",
            "efn:biped/nf_meen/nf_meen_auto4"},
        "dagger", new String[]{"efn:biped/nf_shortsword/nf_shortsword_auto1", "efn:biped/nf_shortsword/nf_shortsword_auto2",
            "efn:biped/nf_shortsword/nf_shortsword_auto3", "efn:biped/nf_shortsword/nf_shortsword_auto4", "efn:biped/nf_shortsword/nf_shortsword_auto5",
            "efn:biped/nf_shortsword/nf_shortsword_auto6"},
        "fist", new String[]{"efn:biped/nf_claw/nf_claw_auto1", "efn:biped/nf_claw/nf_claw_auto2", "efn:biped/nf_claw/nf_claw_auto3"},
        "scythe", new String[]{"efn:biped/scythe/combat/scythe_auto1", "efn:biped/scythe/combat/scythe_auto2", "efn:biped/scythe/combat/scythe_auto3",
            "efn:biped/scythe/combat/scythe_auto4", "efn:biped/scythe/combat/scythe_auto5"});

    /** (r80) Epic Fight's own autos, where a combo's own are not installed (Nightfall's, Epic Fight's extras). */
    private static final Map<String, String[]> FALLBACK = Map.of(
        "sword", new String[]{"epicfight:biped/combat/sword_auto1", "epicfight:biped/combat/sword_auto2", "epicfight:biped/combat/sword_auto3"},
        "axe", new String[]{"epicfight:biped/combat/sword_auto1", "epicfight:biped/combat/sword_auto2"},
        "longsword", new String[]{"epicfight:biped/combat/sword_auto1", "epicfight:biped/combat/sword_auto2", "epicfight:biped/combat/sword_auto3"},
        "tachi", new String[]{"epicfight:biped/combat/longsword_auto1", "epicfight:biped/combat/longsword_auto2", "epicfight:biped/combat/sword_auto1"},
        "greatsword", new String[]{"epicfight:biped/combat/greatsword_auto1", "epicfight:biped/combat/greatsword_auto2", "epicfight:biped/combat/longsword_auto1",
            "epicfight:biped/combat/longsword_auto2"},
        "spear", new String[]{"epicfight:biped/combat/spear_twohand_auto1", "epicfight:biped/combat/spear_twohand_auto2", "epicfight:biped/combat/spear_onehand_auto",
            "epicfight:biped/combat/longsword_auto1"},
        "dagger", new String[]{"epicfight:biped/combat/dagger_auto1", "epicfight:biped/combat/dagger_auto2", "epicfight:biped/combat/dagger_auto3",
            "epicfight:biped/combat/sword_auto1", "epicfight:biped/combat/sword_auto2"},
        "fist", new String[]{"epicfight:biped/combat/fist_auto1", "epicfight:biped/combat/fist_auto2", "epicfight:biped/combat/fist_auto3"},
        "scythe", new String[]{"epicfight:biped/combat/spear_twohand_auto1", "epicfight:biped/combat/spear_twohand_auto2", "epicfight:biped/combat/longsword_auto1"});

    /** The next of a weapon's combo: its own autos where installed, Epic Fight's own otherwise. */
    private static ResourceLocation combo(String kind, int index) {
        String[] own = COMBOS.get(kind);
        ResourceLocation r = own == null ? null : pick(own, index);
        if (r == null && FALLBACK.containsKey(kind)) {
            r = pick(FALLBACK.get(kind), index);
        }
        return r;
    }

    private static ResourceLocation pick(String[] ids, int index) {
        List<ResourceLocation> have = new ArrayList<>();
        for (String s : ids) {
            ResourceLocation r = ResourceLocation.tryParse(s);
            if (r != null && clip(r) != null) {
                have.add(r);
            }
        }
        return have.isEmpty() ? null : have.get(Math.floorMod(index, have.size()));
    }

    private static ResourceLocation first(String... ids) {
        return pick(ids, 0);
    }

    /**
     * (r65, look 'motion') What this reads of an animation at time t, joint by joint (its local translation and its local
     * turn as a quaternion), for comparing with Epic Fight's own pose of the same moment.
     */
    public static String debugLocals(String id, float t, String... joints) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        return r == null ? "no id" : rawPose(r, t, joints);
    }

    /**
     * (r65, look 'motion') Epic Fight's drawing matrices (getPoseAsTransformMatrix, what its mesh is skinned by) beside
     * this class's own move of each joint, and the joints' places, in Epic Fight's space; for finding where they part.
     */
    public static String debugRender(String id, float t, String... joints) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        yesman.epicfight.api.animation.types.StaticAnimation a = r == null ? null : anim(r);
        Map<String, Matrix4f> rest = bind();
        if (a == null || rest == null || armature == null) {
            return "none";
        }
        StringBuilder b = new StringBuilder();
        try {
            yesman.epicfight.api.animation.Pose pose = a.getRawPose(t);
            yesman.epicfight.api.utils.math.OpenMatrix4f[] on = armature.getPoseAsTransformMatrix(pose, true);
            yesman.epicfight.api.utils.math.OpenMatrix4f[] off = armature.getPoseAsTransformMatrix(pose, false);
            for (String j : joints) {
                yesman.epicfight.api.animation.Joint jt = armature.searchJointByName(j);
                if (jt == null || !rest.containsKey(j)) {
                    continue;
                }
                Matrix4f now = joml(armature.getBoundTransformFor(pose, jt), transposed);
                Matrix4f mine = new Matrix4f(now).mul(new Matrix4f(rest.get(j)).invert());
                b.append(j).append(" rest").append(v(rest.get(j).getTranslation(new Vector3f()))).append(" now").append(v(now.getTranslation(new Vector3f())))
                    .append(" mine").append(m(mine));
                int i = jt.getId();
                if (on != null && i < on.length) {
                    b.append(" drawT").append(m(joml(on[i], false)));
                }
                if (off != null && i < off.length) {
                    b.append(" drawF").append(m(joml(off[i], false)));
                }
                b.append(" | ");
            }
        } catch (Throwable ex) {
            b.append("error ").append(ex);
        }
        return b.toString();
    }

    private static String v(Vector3f x) {
        return String.format(java.util.Locale.ROOT, "(%.3f,%.3f,%.3f)", x.x, x.y, x.z);
    }

    private static String m(Matrix4f x) {
        Quaternionf q = x.getNormalizedRotation(new Quaternionf());
        return String.format(java.util.Locale.ROOT, "[q(%.2f,%.2f,%.2f,%.2f) t%s r0(%.2f,%.2f,%.2f)]", q.x, q.y, q.z, q.w, v(x.getTranslation(new Vector3f())),
            x.m00(), x.m01(), x.m02());
    }

    /** The mob's animation and its time now (seconds), or null. */
    public static String nowAt(LivingEntity e, float partial) {
        Active a = ACTIVE.get(e.getId());
        return a == null ? null : a.id() + "@" + String.format(java.util.Locale.ROOT, "%.3f", (e.tickCount + partial - a.start()) / 20F * a.speed());
    }

    /** (r65) Starts an animation on a mob outright (the look check's side by side with Epic Fight's own); whether it could. */
    public static boolean start(LivingEntity e, String id) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        if (r == null || clip(r) == null) {
            return false;
        }
        ACTIVE.put(e.getId(), new Active(r, e.tickCount, 1F, false));
        return true;
    }

    /** What the mob does now, decided from what the client sees of it; then its pose. Returns false if nothing plays. */
    public static boolean update(LivingEntity mob, float age) {
        prune();
        int id = mob.getId();
        int[] seen = SEEN.computeIfAbsent(id, k -> new int[]{0, 0, -1000});
        float now = age;
        // OROR's guard moments first
        jp.oror.reborn.show.TechniqueShow.Active show = jp.oror.reborn.show.TechniqueShow.REACT.get(id);
        ResourceLocation want = null;
        boolean hold = false;
        float startAt = now;
        if (show != null) {
            float into = mob.level().getGameTime() - show.start();
            String k0 = kind(mob.getMainHandItem());
            boolean armedEf = k0 != null && !"fist".equals(k0);
            boolean dodge = show.mechanic().startsWith("DODGE");
            if (into >= 0 && into <= show.length() && (armedEf || dodge || "PARRIED".equals(show.mechanic()) || "BROKEN".equals(show.mechanic()))) {
                String k = k0;
                boolean big = "greatsword".equals(k) || "spear".equals(k) || "longsword".equals(k) || "tachi".equals(k) || "axe".equals(k) || "scythe".equals(k);
                switch (show.mechanic()) {
                    // (r93) Nightfall's own guard, parry (its Flash Block), guarded blow, broken guard and parried stagger,
                    // Epic Fight's where Nightfall is not installed
                    case "GUARD" -> {
                        want = big ? first("efn:biped/broadblade/broadblade_guard", "efn:biped/nf_sword/nf_sword_guard", "epicfight:biped/skill/guard_longsword",
                            "epicfight:biped/skill/guard_sword")
                            : first("efn:biped/nf_sword/nf_sword_guard", "efn:biped/falchion/falchion_guard", "epicfight:biped/skill/guard_sword");
                        hold = true;
                    }
                    case "PARRY" -> {
                        want = pick(new String[]{"efn:biped/nf_skill/biped_flashblock1", "efn:biped/nf_skill/biped_flashblock2",
                            "efn:biped/nf_skill/biped_flashblock3"}, (int) (show.start() % 3));
                        if (want == null) {
                            want = pick(new String[]{big ? "epicfight:biped/skill/guard_longsword_hit_active1" : "epicfight:biped/skill/guard_sword_hit_active1",
                                big ? "epicfight:biped/skill/guard_longsword_hit_active2" : "epicfight:biped/skill/guard_sword_hit_active2"}, (int) (show.start() & 1));
                        }
                    }
                    case "BLOCK" -> want = first(big ? "efn:biped/broadblade/broadblade_guard_hit" : "efn:biped/nf_skill/biped_flashblock1",
                        big ? "epicfight:biped/skill/guard_longsword_hit" : "epicfight:biped/skill/guard_sword_hit", "epicfight:biped/skill/guard_sword_hit");
                    case "BROKEN" -> want = first("efn:biped/yamato/biped_hitdown_0", "epicfightx:biped/skill/guard_break1", "epicfight:biped/skill/guard_break",
                        "epicfight:biped/combat/hit_long");
                    // (the guard look) Nightfall's hitback is a launch, heels over head: a parried blow staggers on the ground
                    case "PARRIED" -> want = first((show.start() & 1) == 0 ? "efn:biped/yamato/biped_hit_ground_l0" : "efn:biped/yamato/biped_hit_ground_r0",
                        "epicfight:biped/combat/hit_long", "epicfight:biped/combat/hit_short");
                    // (r65) OROR's dodge: Epic Fight Nightfall's step to that side
                    case "DODGE_L" -> want = show.seq() == 1 ? first("efn:biped/dodge_mob/dodge_b", "efn:biped/dodge/dodge_b", "epicfight:biped/skill/roll_backward")
                        : first("efn:biped/dodge_mob/step_l", "efn:biped/dodge/step_l", "epicfight:biped/skill/step_left");
                    case "DODGE_R" -> want = show.seq() == 1 ? first("efn:biped/dodge_mob/dodge_b", "efn:biped/dodge/dodge_b", "epicfight:biped/skill/roll_backward")
                        : first("efn:biped/dodge_mob/step_r", "efn:biped/dodge/step_r", "epicfight:biped/skill/step_right");
                    default -> {
                    }
                }
                startAt = now - into;
            }
        }
        // a new swing: the next of its weapon's combo
        boolean swinging = mob.swinging;
        if (want == null && swinging && seen[0] == 0) {
            String k = kind(mob.getMainHandItem());
            if (k != null) {
                // (r80, the audit: "攻撃間隔40tickを基準にコンボ番号を決定") the combo goes on while the last swing's motion is
                // still playing out or just over (its length and half a second), and starts again after
                Active last = ACTIVE.get(id);
                Clip lc = last == null ? null : clip(last.id());
                float window = lc == null ? 40F : Math.max(20F, lc.length() * 20F + 10F);
                seen[1] = now - seen[2] < window ? seen[1] + 1 : 0;
                seen[2] = (int) now;
                want = combo(k, seen[1]);
            }
        }
        seen[0] = swinging ? 1 : 0;
        if (want == null && mob.hurtTime == mob.hurtDuration - 1 && mob.hurtTime > 0) {
            // (r93) Nightfall's stagger to the side the blow came from, Epic Fight's short one otherwise
            want = (mob.getId() & 1) == 0 ? first("efn:biped/yamato/biped_hit_ground_l0", "epicfight:biped/combat/hit_short")
                : first("efn:biped/yamato/biped_hit_ground_r0", "epicfight:biped/combat/hit_short");
        }
        Active cur = ACTIVE.get(id);
        if (want != null && (cur == null || !cur.id().equals(want) || !cur.hold())) {
            if (cur == null || !cur.id().equals(want) || startAt - cur.start() > 2) {
                cur = new Active(want, startAt, 1F, hold);
                ACTIVE.put(id, cur);
            }
        }
        if (cur == null) {
            return false;
        }
        Clip c = clip(cur.id());
        if (c == null) {
            ACTIVE.remove(id);
            return false;
        }
        float t = (now - cur.start()) / 20F * cur.speed();
        boolean held = cur.hold() && show != null && "GUARD".equals(show.mechanic());
        if (!held && t > c.length() + 0.1F) {
            ACTIVE.remove(id);
            return false;
        }
        return true;
    }

    /** The blend weight and the joints' moves of the mob's animation now (null when nothing plays). */
    public static Pose now(LivingEntity mob, float age) {
        Active cur = ACTIVE.get(mob.getId());
        if (cur == null) {
            return null;
        }
        Clip c = clip(cur.id());
        if (c == null) {
            return null;
        }
        float t = (age - cur.start()) / 20F * cur.speed();
        float len = Math.max(0.05F, c.length());
        float w = cur.hold() ? Mth.clamp(t / 0.1F, 0F, 1F) : Math.min(Mth.clamp(t / 0.1F, 0F, 1F), Mth.clamp((len + 0.1F - t) / 0.1F, 0F, 1F));
        Map<String, Matrix4f> m = moves(c, cur.hold() ? Math.min(t, len) : Math.min(t, len));
        return m == null ? null : new Pose(m, w * w * (3F - 2F * w), cur.id());
    }

    public record Pose(Map<String, Matrix4f> moves, float weight, ResourceLocation id) {
        public Matrix4f get(String joint) {
            return moves.get(joint);
        }
    }
}
