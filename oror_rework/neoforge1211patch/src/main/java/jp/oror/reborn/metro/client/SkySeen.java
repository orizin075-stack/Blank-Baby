package jp.oror.reborn.metro.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL33;

/**
 * (r120; measured: on the casino's floor the city beyond its walls took a fifth of every picture, and nobody saw any of it) Whether any of the sky is to be seen at all. When the land and the houses are drawn, a sheet that nobody sees is laid at the
 * very end of sight, and the graphics card counts whether one point of it is left uncovered. Its answer comes a picture or two later; until there is one, and as soon as there is a single point, the far city is drawn.
 */
final class SkySeen {
    private static final int RING = 4;
    /** So many pictures in a row without a point of sky, before the city is left out. */
    private static final int SURE = 3;
    private static int[] asked;
    private static final boolean[] waits = new boolean[RING];
    private static int next, without;
    private static VertexBuffer sheet;
    /** For the trials: how often the city was left out. */
    public static long left;

    private SkySeen() {
    }

    static boolean hidden() {
        if (asked == null) {
            return false;
        }
        boolean heard = false;
        for (int i = 0; i < RING; i++) {
            int q = (next + i) % RING;                                  // (the oldest first)
            if (waits[q] && GL15.glGetQueryObjecti(asked[q], GL15.GL_QUERY_RESULT_AVAILABLE) != 0) {
                waits[q] = false;
                heard = true;
                without = GL15.glGetQueryObjecti(asked[q], GL15.GL_QUERY_RESULT) == 0 ? without + 1 : 0;
            }
        }
        if (!heard && waits[next]) {
            without = 0;                                                // (no word for four pictures: as if it were seen)
        }
        if (without >= SURE) {
            left++;
            return true;
        }
        return false;
    }

    static void ask() {
        if (asked == null) {
            asked = new int[RING];
            GL15.glGenQueries(asked);
            BufferBuilder b = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION);
            b.addVertex(-1, -1, 1);
            b.addVertex(1, -1, 1);
            b.addVertex(1, 1, 1);
            b.addVertex(-1, 1, 1);
            sheet = new VertexBuffer(VertexBuffer.Usage.STATIC);
            sheet.bind();
            sheet.upload(b.buildOrThrow());
            VertexBuffer.unbind();
        }
        if (waits[next]) {
            return;
        }
        RenderSystem.colorMask(false, false, false, false);
        RenderSystem.depthMask(false);
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.disableCull();
        RenderSystem.disableBlend();
        GL15.glBeginQuery(GL33.GL_ANY_SAMPLES_PASSED, asked[next]);
        sheet.bind();
        sheet.drawWithShader(new Matrix4f(), new Matrix4f(), GameRenderer.getPositionShader());
        VertexBuffer.unbind();
        GL15.glEndQuery(GL33.GL_ANY_SAMPLES_PASSED);
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.colorMask(true, true, true, true);
        waits[next] = true;
        next = (next + 1) % RING;
    }
}
