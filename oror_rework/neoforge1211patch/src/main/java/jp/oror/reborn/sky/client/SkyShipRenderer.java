package jp.oror.reborn.sky.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.math.Axis;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.sky.ShipPlan;
import jp.oror.reborn.sky.SkyShip;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix4f;

/**
 * (r116) The sky battleship as it is seen. Its six thousand blocks are gone through once: the faces nobody can see are left out, the corners darkened as the world's own are, the lamps' light put into it, and
 * the whole laid into two buffers of the graphics card. From then on a ship is two draws, whatever it is made of; its wheels are turned beside it.
 */
public final class SkyShipRenderer extends EntityRenderer<SkyShip> {
    private record Baked(VertexBuffer solid, VertexBuffer glass, int faces) {
        void close() {
            solid.close();
            if (glass != null) {
                glass.close();
            }
        }
    }

    private static final Map<String, Baked> BAKED = new HashMap<>();

    public SkyShipRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(SkyShip e) {
        return InventoryMenu.BLOCK_ATLAS;
    }

    @Override
    public boolean shouldRender(SkyShip e, Frustum f, double x, double y, double z) {
        return e.shouldRenderAtSqrDistance(e.distanceToSqr(x, y, z)) && f.isVisible(e.getBoundingBoxForCulling());
    }

    @Override
    public void render(SkyShip e, float yaw, float partial, PoseStack ps, MultiBufferSource buf, int light) {
        ShipPlan p = e.plan();
        if (p == null || Minecraft.getInstance().level == null) {
            return;
        }
        float t = e.tickCount + partial, turn = Mth.rotLerp(partial, e.yRotO, e.getYRot());
        ps.pushPose();
        ps.translate(0, Math.sin(t * 0.035) * 0.35, 0);
        ps.mulPose(Axis.YP.rotationDegrees(-turn));
        ps.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partial, e.rollO, e.roll)));
        ps.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partial, e.pitchO, e.pitch)));
        body(p, ps);
        wheels(p, ps, buf, light, e.dark(), e.order() == SkyShip.Order.MOOR && !e.moves() ? 0 : t);
        ps.popPose();
        super.render(e, yaw, partial, ps, buf, light);
    }

    /** Her blocks, as they were laid once into the card's memory. */
    static void body(ShipPlan p, PoseStack ps) {
        Baked b = BAKED.computeIfAbsent(p.style, k -> bake(p));
        ps.pushPose();
        ps.translate(-p.mid.x, -p.mid.y, -p.mid.z);
        Matrix4f at = new Matrix4f(RenderSystem.getModelViewMatrix()).mul(ps.last().pose());
        draw(b.solid, RenderType.cutoutMipped(), at);
        if (b.glass != null) {
            draw(b.glass, RenderType.translucentMovingBlock(), at);
        }
        ps.popPose();
    }

    /** What turns on her; t: 0, and it stands. */
    static void wheels(ShipPlan p, PoseStack ps, MultiBufferSource buf, int light, boolean dark, float t) {
        BlockRenderDispatcher blocks = Minecraft.getInstance().getBlockRenderer();
        BlockState blade = (dark ? Blocks.DARK_OAK_PLANKS : Blocks.SPRUCE_PLANKS).defaultBlockState(), hub = Blocks.WAXED_CUT_COPPER.defaultBlockState();
        for (ShipPlan.Wheel w : p.wheels) {
            Vec3 c = w.at();
            ps.pushPose();
            ps.translate(c.x, c.y, c.z);
            if (w.axis() != 'z') {
                ps.mulPose(w.axis() == 'x' ? Axis.YP.rotationDegrees(90F) : Axis.XP.rotationDegrees(-90F));
            }
            boolean paddle = w.axis() == 'x';
            ps.mulPose(Axis.ZP.rotationDegrees(t * (paddle ? 7F : 26F) * w.side()));
            ps.pushPose();
            ps.scale(.9F, .9F, .9F);
            ps.translate(-.5, -.5, -.5);
            blocks.renderSingleBlock(hub, ps, buf, light, OverlayTexture.NO_OVERLAY, ModelData.EMPTY, null);
            ps.popPose();
            for (int i = 0; i < w.blades(); i++) {
                ps.pushPose();
                ps.mulPose(Axis.ZP.rotationDegrees(360F * i / w.blades()));
                ps.translate(0, w.r() * .55, 0);
                ps.mulPose(Axis.YP.rotationDegrees(paddle ? 90F : 28F));
                ps.scale(paddle ? 2.4F : 1.1F, w.r() * .95F, .16F);
                ps.translate(-.5, -.5, -.5);
                blocks.renderSingleBlock(blade, ps, buf, light, OverlayTexture.NO_OVERLAY, ModelData.EMPTY, null);
                ps.popPose();
            }
            ps.popPose();
        }
    }

    private static void draw(VertexBuffer vb, RenderType rt, Matrix4f at) {
        rt.setupRenderState();
        ShaderInstance sh = RenderSystem.getShader();
        if (sh != null) {
            if (sh.CHUNK_OFFSET != null) {
                sh.CHUNK_OFFSET.set(0F, 0F, 0F);
            }
            vb.bind();
            vb.drawWithShader(at, RenderSystem.getProjectionMatrix(), sh);
            VertexBuffer.unbind();
        }
        rt.clearRenderState();
    }

    // ------------------------------------------------------------------------------------- once, for each country
    private static final class Grid {
        final int w, h, d;
        final BlockState[] at;
        final byte[] lamp;

        Grid(ShipPlan p) {
            this.w = p.w;
            this.h = p.h;
            this.d = p.d;
            this.at = new BlockState[w * h * d];
            this.lamp = new byte[at.length];
        }

        int i(int x, int y, int z) {
            return x < 0 || y < 0 || z < 0 || x >= w || y >= h || z >= d ? -1 : (y * d + z) * w + x;
        }

        BlockState get(int x, int y, int z) {
            int i = i(x, y, z);
            return i < 0 ? null : at[i];
        }

        boolean full(int x, int y, int z) {
            BlockState s = get(x, y, z);
            return s != null && s.canOcclude() && s.isCollisionShapeFullBlock(Minecraft.getInstance().level, BlockPos.ZERO);
        }
    }

    private static Baked bake(ShipPlan p) {
        Minecraft mc = Minecraft.getInstance();
        Grid g = new Grid(p);
        p.blocks(mc.level.registryAccess().lookupOrThrow(Registries.BLOCK), (x, y, z, s) -> g.at[g.i(x, y, z)] = s);
        lamps(g);
        ByteBufferBuilder a = new ByteBufferBuilder(1 << 21), c = new ByteBufferBuilder(1 << 17);
        BufferBuilder solid = new BufferBuilder(a, VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK), glass = new BufferBuilder(c, VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        RandomSource rnd = RandomSource.create(42);
        PoseStack ps = new PoseStack();
        BlockPos sky = mc.player == null ? BlockPos.ZERO : mc.player.blockPosition();
        int faces = 0;
        for (int y = 0; y < g.h; y++) {
            for (int z = 0; z < g.d; z++) {
                for (int x = 0; x < g.w; x++) {
                    BlockState s = g.get(x, y, z);
                    if (s == null || s.getRenderShape() != RenderShape.MODEL) {
                        continue;
                    }
                    BakedModel m = mc.getBlockRenderer().getBlockModel(s);
                    boolean clear = m.getRenderTypes(s, rnd, ModelData.EMPTY).contains(RenderType.translucent());
                    ps.pushPose();
                    ps.translate(x, y, z);
                    for (int k = 0; k <= 6; k++) {
                        Direction f = k == 6 ? null : Direction.from3DDataValue(k);
                        if (f != null) {
                            BlockState n = g.get(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ());
                            if (g.full(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ()) || n != null && s.skipRendering(n, f)) {
                                continue;
                            }
                        }
                        rnd.setSeed(s.getSeed(new BlockPos(x, y, z)));
                        for (BakedQuad q : m.getQuads(s, f, rnd, ModelData.EMPTY, null)) {
                            float r = 1, gr = 1, bl = 1;
                            if (q.isTinted()) {
                                int col = mc.getBlockColors().getColor(s, mc.level, sky, q.getTintIndex());
                                r = (col >> 16 & 255) / 255F;
                                gr = (col >> 8 & 255) / 255F;
                                bl = (col & 255) / 255F;
                            }
                            (clear ? glass : solid).putBulkData(ps.last(), q, corners(g, x, y, z, q, mc.level.getShade(q.getDirection(), q.isShade())), r, gr, bl, 1F, light(g, x, y, z, q.getDirection(), s), OverlayTexture.NO_OVERLAY, true);
                            faces++;
                        }
                    }
                    ps.popPose();
                }
            }
        }
        Baked b = new Baked(up(solid), up(glass), faces);
        a.close();
        c.close();
        org.slf4j.LoggerFactory.getLogger("OROR Fleet").info("SKYSHIP-PICTURE {\"style\":\"{}\",\"faces\":{}}", p.style, faces);
        return b;
    }

    private static VertexBuffer up(BufferBuilder of) {
        MeshData m = of.build();
        if (m == null) {
            return null;
        }
        VertexBuffer v = new VertexBuffer(VertexBuffer.Usage.STATIC);
        v.bind();
        v.upload(m);
        VertexBuffer.unbind();
        return v;
    }

    /** The light of its lanterns, spread through the open air of the ship. */
    private static void lamps(Grid g) {
        ArrayDeque<int[]> todo = new ArrayDeque<>();
        for (int y = 0; y < g.h; y++) {
            for (int z = 0; z < g.d; z++) {
                for (int x = 0; x < g.w; x++) {
                    BlockState s = g.get(x, y, z);
                    int e = s == null ? 0 : s.getLightEmission();
                    if (e > 0) {
                        g.lamp[g.i(x, y, z)] = (byte) e;
                        todo.add(new int[] {x, y, z});
                    }
                }
            }
        }
        while (!todo.isEmpty()) {
            int[] c = todo.poll();
            int n = g.lamp[g.i(c[0], c[1], c[2])] - 1;
            for (Direction f : Direction.values()) {
                int x = c[0] + f.getStepX(), y = c[1] + f.getStepY(), z = c[2] + f.getStepZ(), i = g.i(x, y, z);
                if (n > 0 && i >= 0 && g.lamp[i] < n && !g.full(x, y, z)) {
                    g.lamp[i] = (byte) n;
                    todo.add(new int[] {x, y, z});
                }
            }
        }
    }

    private static int[] light(Grid g, int x, int y, int z, Direction f, BlockState s) {
        int i = g.i(x + f.getStepX(), y + f.getStepY(), z + f.getStepZ()), j = g.i(x, y, z);
        int lamp = Math.max(s.getLightEmission(), Math.max(i < 0 ? 0 : g.lamp[i], g.full(x, y, z) ? 0 : g.lamp[j]));
        int l = LightTexture.pack(lamp, 15);
        return new int[] {l, l, l, l};
    }

    /** What the corner of a face loses of its light by what stands beside it (the world's own rule: three neighbours). */
    private static float[] corners(Grid g, int x, int y, int z, BakedQuad q, float shade) {
        float[] out = {shade, shade, shade, shade};
        Direction f = q.getDirection();
        int[] v = q.getVertices();
        int size = v.length / 4;
        for (int k = 0; k < 4; k++) {
            float px = Float.intBitsToFloat(v[k * size]) - .5F, py = Float.intBitsToFloat(v[k * size + 1]) - .5F, pz = Float.intBitsToFloat(v[k * size + 2]) - .5F;
            int sx = f.getAxis() == Direction.Axis.X ? 0 : px > 0 ? 1 : -1, sy = f.getAxis() == Direction.Axis.Y ? 0 : py > 0 ? 1 : -1, sz = f.getAxis() == Direction.Axis.Z ? 0 : pz > 0 ? 1 : -1;
            int ox = x + f.getStepX(), oy = y + f.getStepY(), oz = z + f.getStepZ();
            boolean a, b;
            if (sx == 0) {
                a = g.full(ox, oy + sy, oz);
                b = g.full(ox, oy, oz + sz);
            } else if (sy == 0) {
                a = g.full(ox + sx, oy, oz);
                b = g.full(ox, oy, oz + sz);
            } else {
                a = g.full(ox + sx, oy, oz);
                b = g.full(ox, oy + sy, oz);
            }
            int n = a && b ? 3 : (a ? 1 : 0) + (b ? 1 : 0) + (g.full(ox + sx, oy + sy, oz + sz) ? 1 : 0);
            out[k] = shade * (1F - 0.17F * n);
        }
        return out;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void renderers(EntityRenderersEvent.RegisterRenderers e) {
            e.registerEntityRenderer(SkyShip.TYPE, SkyShipRenderer::new);
            e.registerEntityRenderer(jp.oror.reborn.sky.SkyPlane.TYPE, SkyPlaneRenderer::new);
            e.registerEntityRenderer(jp.oror.reborn.sky.CastleWard.TYPE, net.minecraft.client.renderer.entity.NoopRenderer::new);
        }

        /** Other pictures of the blocks: the ships are laid anew. */
        @SubscribeEvent
        public static void reload(RegisterClientReloadListenersEvent e) {
            e.registerReloadListener((net.minecraft.server.packs.resources.ResourceManagerReloadListener) m -> RenderSystem.recordRenderCall(() -> {
                BAKED.values().forEach(Baked::close);
                BAKED.clear();
            }));
        }
    }
}
