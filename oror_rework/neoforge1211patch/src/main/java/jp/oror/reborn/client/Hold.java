package jp.oror.reborn.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import java.util.IdentityHashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * (r117, the user: "なんか刀の持ち方おかしくね") How a sword lies in the hand. It was fixed at a right angle to the forearm whatever the arm did: standing, its point stood up into the air; in a stroke the wrist never turned.
 * Now the wrist turns: by Epic Fight's own tool joint in a fight, and where one stands or acts, to where the pose says the blade points (`aim`) and its edge looks. And a sword may be in its scabbard, or half out of it.
 * All of it is of the model that is being drawn just now (render thread only).
 */
public final class Hold {
    /** Whither the point of a thing looks from the fist, and its edge, when nothing is said: by the way its model is laid into a hand. */
    private static final Map<net.minecraft.world.item.Item, Vector3f[]> LIES = new IdentityHashMap<>();

    private static Vector3f[] lies(LivingEntity e, boolean left) {
        ItemStack s = left ? e.getOffhandItem() : e.getMainHandItem();
        return LIES.computeIfAbsent(s.getItem(), k -> {
            PoseStack ps = new PoseStack();
            ps.mulPose(Axis.XP.rotationDegrees(-90));
            ps.mulPose(Axis.YP.rotationDegrees(180));
            Minecraft.getInstance().getItemRenderer().getModel(s, e.level(), e, 0).applyTransform(left ? ItemDisplayContext.THIRD_PERSON_LEFT_HAND : ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, ps, left);
            Quaternionf q = ps.last().pose().getNormalizedRotation(new Quaternionf());
            return new Vector3f[] {q.transform(new Vector3f(0, 1, 0)), q.transform(new Vector3f(-1, 0, 0))};
        });
    }
    private static final Map<Object, Quaternionf[]> TURN = new IdentityHashMap<>();
    /** How much of the blade is seen: 1 all of it; between, that part from the guard on; below 0: it is in the scabbard, and not in the hand. */
    private static final Map<Object, Float> BARE = new IdentityHashMap<>();

    private Hold() {
    }

    public static void none(Object model) {
        TURN.remove(model);
        BARE.remove(model);
    }

    public static void turn(Object model, boolean left, Quaternionf q) {
        TURN.computeIfAbsent(model, k -> new Quaternionf[2])[left ? 1 : 0] = q;
    }

    public static void bare(Object model, float much) {
        BARE.put(model, much);
    }

    public static float bare(Object model) {
        return BARE.getOrDefault(model, 1F);
    }

    /** After the way to the fist (RigModel.translateToHand). */
    public static void apply(Object model, PoseStack ps, boolean left) {
        Quaternionf[] q = TURN.get(model);
        if (q != null && q[left ? 1 : 0] != null) {
            ps.mulPose(q[left ? 1 : 0]);
        }
    }

    private static Matrix3f frame(Vector3f d, Vector3f e) {
        Vector3f a = new Vector3f(d).normalize(), b = new Vector3f(e);
        b.sub(new Vector3f(a).mul(a.dot(b))).normalize();
        Vector3f c = new Vector3f(a).cross(b);
        return new Matrix3f(a, b, c);
    }

    private static final String[] WAY = {"root", "hips", "torso"};

    /** The turn of the body as far as that forearm. */
    static Quaternionf forearm(Map<String, ModelPart> p, boolean left) {
        Quaternionf q = new Quaternionf();
        for (String s : WAY) {
            if (p.get(s) != null) {
                q.mul(EfMotion.turnOf(p.get(s)));
            }
        }
        for (String s : left ? new String[] {"arm_l", "fore_l"} : new String[] {"arm_r", "fore_r"}) {
            if (p.get(s) != null) {
                q.mul(EfMotion.turnOf(p.get(s)));
            }
        }
        return q;
    }

    /** The wrist's turn that brings the blade from a to b (each x y z of the point, x y z of the edge; the film's axes: x to the right of who faces him, y up, z the way he looks; null: as it lies). */
    public static Quaternionf aim(LivingEntity who, Map<String, ModelPart> p, boolean left, float[] a, float[] b, float u) {
        Quaternionf hand = forearm(p, left), back = new Quaternionf(hand).conjugate();
        Vector3f[] lie = lies(who, left), x = of(a, hand, lie), y = of(b, hand, lie);
        Vector3f d = new Vector3f(x[0]).normalize().lerp(new Vector3f(y[0]).normalize(), u), e = new Vector3f(x[1]).normalize().lerp(new Vector3f(y[1]).normalize(), u);
        if (d.lengthSquared() < 1e-4F) {
            d.set(y[0]);
        }
        return new Quaternionf().setFromNormalized(frame(back.transform(d), back.transform(e)).mul(frame(lie[0], lie[1]).transpose()));
    }

    private static Vector3f[] of(float[] v, Quaternionf hand, Vector3f[] lie) {
        return v == null ? new Vector3f[] {hand.transform(new Vector3f(lie[0])), hand.transform(new Vector3f(lie[1]))} : new Vector3f[] {new Vector3f(v[0], -v[1], -v[2]), new Vector3f(v[3], -v[4], -v[5])};
    }

    // ------------------------------------------------------------------------------------- the sword that is not whole in the hand
    private static final float GUARD = .98F;

    /** Draws of the thing's model what is below that height of it (the grip is at a half, the guard just below one). */
    private static void part(ItemStack s, BakedModel m, float below, PoseStack ps, MultiBufferSource buf, int light) {
        RandomSource r = RandomSource.create(42);
        for (BakedModel pass : m.getRenderPasses(s, true)) {
            for (RenderType t : pass.getRenderTypes(s, true)) {
                VertexConsumer to = buf.getBuffer(t);
                for (int k = 0; k <= 6; k++) {
                    r.setSeed(42);
                    for (BakedQuad q : pass.getQuads(null, k == 6 ? null : Direction.from3DDataValue(k), r, ModelData.EMPTY, null)) {
                        int[] v = q.getVertices();
                        float low = 99;
                        for (int i = 0; i < 4; i++) {
                            low = Math.min(low, Float.intBitsToFloat(v[i * (v.length / 4) + 1]));
                        }
                        if (low <= below) {
                            to.putBulkData(ps.last(), q, 1F, 1F, 1F, 1F, light, OverlayTexture.NO_OVERLAY);
                        }
                    }
                }
            }
        }
    }

    /** Instead of the held thing, when it is not whole in the hand. True: it is done. */
    public static boolean instead(RigModel<?> model, LivingEntity e, PoseStack ps, MultiBufferSource buf, int light) {
        float much = bare(model);
        ItemStack s = e.getMainHandItem();
        if (much >= 1 || s.isEmpty()) {
            return false;
        }
        BakedModel m = Minecraft.getInstance().getItemRenderer().getModel(s, e.level(), e, 0);
        ps.pushPose();
        if (much >= 0) {
            model.translateToHand(ps, false);
            ps.mulPose(Axis.XP.rotationDegrees(-90));
            ps.mulPose(Axis.YP.rotationDegrees(180));
            ps.translate(0, .05, 0);
            m = m.applyTransform(ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, ps, false);
            ps.translate(-.5F, -.5F, -.5F);
            part(s, m, GUARD + much * 2.8F, ps, buf, light);
        } else {
            Map<String, ModelPart> p = GodMotion.parts(model);
            ModelPart saya = p == null ? null : p.get("saya");
            if (saya != null && net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).getPath().equals("kokuhaku_weapon")) {      // (another has a scabbard too, and a book for a weapon: the book was put into it)
                for (String b : new String[] {"root", "hips"}) {
                    if (p.get(b) != null) {
                        p.get(b).translateAndRotate(ps);
                    }
                }
                float y = saya.yScale;
                saya.yScale = 1;
                saya.translateAndRotate(ps);
                saya.yScale = y;
                ps.mulPose(new Quaternionf().setFromNormalized(frame(new Vector3f(0, 1, 0), new Vector3f(0, 0, -1)).mul(frame(new Vector3f(0, 1, 0), new Vector3f(-1, 0, 0)).transpose())));
                PoseStack none = new PoseStack();
                m = m.applyTransform(ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, none, false);
                Vector3f sc = none.last().pose().getScale(new Vector3f());
                ps.scale(sc.x, sc.y, sc.z);
                ps.translate(-.5F, -1.02F, -.5F);
                part(s, m, GUARD, ps, buf, light);
            }
        }
        ps.popPose();
        return true;
    }
}
