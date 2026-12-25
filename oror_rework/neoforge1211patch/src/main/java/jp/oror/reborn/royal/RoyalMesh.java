package jp.oror.reborn.royal;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * (r113, the user: "モブのテクスチャも見直して ちょいダサい") The court's roles in relief (tools/mc/royals3d.py): helms, hoods, plates,
 * folds and beards as shapes, not painted on boxes. A mesh hangs on the parts of RoyalModel, in their order there, so every
 * motion the royals have moves it. Drawn within a distance only (RoyalRenderer); farther off the boxes with the old skins stay.
 */
final class RoyalMesh {
    /** The bones of royals3d.BONES. */
    static final int HEAD = 0, BODY = 1, CAPE = 2, RIGHT_ARM = 3, LEFT_ARM = 4, RIGHT_LEG = 5, LEFT_LEG = 6, CREST = 7;
    private static final Map<RoyalRole, RoyalMesh> ALL = new EnumMap<>(RoyalRole.class);
    final ResourceLocation texture, glow;
    private final float[][] verts = new float[8][];
    private final int[][] quads = new int[8][], bright = new int[8][];
    final boolean shines;
    private static float[] out = new float[0];

    private static final java.util.Map<String, RoyalMesh> COUNTRIES = new java.util.HashMap<>();

    /** (r114) The castle's men as they are clad in their country (tools/mc/royals3d.py, guard_&lt;country&gt;); null where it has none of its own. */
    static RoyalMesh guard(String country) {
        return COUNTRIES.computeIfAbsent(country, c -> {
            try {
                return new RoyalMesh("royal_guard_" + c);
            } catch (IOException | RuntimeException ex) {
                System.err.println("[oror_supreme_bosses] the guards' mesh " + c + ": " + ex);
                return RoyalMesh.of(RoyalRole.GUARD);
            }
        });
    }

    /** null for a role without one (the king has his own rigs). */
    static RoyalMesh of(RoyalRole role) {
        if (ALL.isEmpty()) {
            for (RoyalRole r : RoyalRole.values()) {
                RoyalMesh m = null;
                if (r != RoyalRole.KING) {
                    try {
                        m = new RoyalMesh("royal_" + r.id);
                    } catch (IOException | RuntimeException ex) {
                        System.err.println("[oror_supreme_bosses] the royals' mesh " + r.id + ": " + ex);
                    }
                }
                ALL.put(r, m);
            }
        }
        return ALL.get(role);
    }

    private RoyalMesh(String name) throws IOException {
        this.texture = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "textures/entity/" + name + ".png");
        this.glow = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "textures/entity/" + name + "_glow.png");
        int lit = 0;
        try (InputStream raw = jp.oror.reborn.client.MeshPack.open(RoyalMesh.class.getResourceAsStream("/assets/oror_supreme_bosses/meshes/" + name + ".bin"))) {
            if (raw == null) {
                throw new IOException("missing");
            }
            DataInputStream in = new DataInputStream(new BufferedInputStream(raw));
            if (in.readInt() != 0x4F524D33 || in.readInt() != 8) {
                throw new IOException("not a mesh of eight parts");
            }
            for (int b = 0; b < 8; b++) {
                int n = in.readInt();
                float[] v = this.verts[b] = new float[n * 8];
                this.quads[b] = this.bright[b] = new int[0];
                if (n == 0) {
                    continue;
                }
                for (int i = 0; i < n; i++) {
                    int o = i * 8;
                    for (int k = 0; k < 3; k++) {
                        v[o + k] = in.readShort() / 512F;
                    }
                    v[o + 3] = in.readChar() / 65535F;
                    v[o + 4] = in.readChar() / 65535F;
                    for (int k = 5; k < 8; k++) {
                        v[o + k] = in.readByte() / 127F;
                    }
                }
                this.quads[b] = read(in);
                this.bright[b] = read(in);
                lit += this.bright[b].length;
            }
        }
        this.shines = lit > 0;
    }

    private static int[] read(DataInputStream in) throws IOException {
        int[] q = new int[in.readInt() * 4];
        for (int i = 0; i < q.length; i++) {
            q[i] = in.readChar();
        }
        return q;
    }

    /** One part, at the pose the stack stands at. */
    void draw(int part, PoseStack.Pose pose, VertexConsumer c, int light, int overlay, int color, boolean glowing) {
        int[] quads = glowing ? this.bright[part] : this.quads[part];
        if (quads.length == 0) {
            return;
        }
        Matrix4f m = pose.pose();
        Matrix3f nm = pose.normal();
        float[] d = this.verts[part];
        int count = d.length / 8;
        if (out.length < count * 6) {
            out = new float[count * 6];
        }
        Vector3f t = new Vector3f();
        for (int i = 0; i < count; i++) {
            int k = i * 8, o = i * 6;
            m.transformPosition(d[k], d[k + 1], d[k + 2], t);
            out[o] = t.x;
            out[o + 1] = t.y;
            out[o + 2] = t.z;
            nm.transform(d[k + 5], d[k + 6], d[k + 7], t).normalize();
            out[o + 3] = t.x;
            out[o + 4] = t.y;
            out[o + 5] = t.z;
        }
        for (int q : quads) {
            int k = q * 8, o = q * 6;
            c.addVertex(out[o], out[o + 1], out[o + 2]).setColor(color).setUv(d[k + 3], d[k + 4]).setOverlay(overlay).setLight(light).setNormal(out[o + 3], out[o + 4], out[o + 5]);
        }
    }

    /** A part and those that hang on it. */
    void hang(int part, ModelPart p, PoseStack pose, VertexConsumer c, int light, int overlay, int color, boolean glowing, int child, ModelPart q) {
        pose.pushPose();
        p.translateAndRotate(pose);
        this.draw(part, pose.last(), c, light, overlay, color, glowing);
        if (q != null) {
            pose.pushPose();
            q.translateAndRotate(pose);
            this.draw(child, pose.last(), c, light, overlay, color, glowing);
            pose.popPose();
        }
        pose.popPose();
    }
}
