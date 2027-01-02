package jp.oror.reborn.metro.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.MeshData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.model.data.ModelData;
import org.joml.Matrix4f;

/**
 * (r118, the user: "ラスベガス参考にして作り直して") The great avenue is never empty: cabs, long white cars and all the others, of the same blocks as those that are parked, up the one side, round the tower, and down the other, three lanes of them.
 * And behind the houses of the east side three trains go to and fro on their beam from halt to halt.
 * Shown where one looks on and nowhere else (the world's clock says where each of them is); they stop for whoever stands in their way, and nobody is run over.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class VegasTraffic {
    private static final ResourceLocation CITY = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "jackpot");
    // (tools/capitals/jackpot.py: the lanes' middles; the ring of 152 about the tower; where they turn. Looked over block by block: nothing stands there)
    private static final double[] LANE = {6, 10.5, 15.5}, RING = {148.5, 154, 159}, PACE = {.40, .47, .34};
    private static final double SOUTH = 1084, NORTH = -856;
    private static final int GAP = 38, FAR = 176;

    private static final class Lane {
        final double d, r, f, c, a, up, down, turn, all, pace;
        final double[] late, was;

        Lane(int i) {
            this.d = LANE[i];
            this.r = RING[i];
            this.pace = PACE[i];
            this.f = Math.asin(this.d / this.r);
            this.c = this.r * Math.cos(this.f);
            this.a = (Math.PI - 2 * this.f) * this.r;
            this.up = SOUTH - this.c;
            this.down = -this.c - NORTH;
            this.turn = Math.PI * this.d;
            this.all = 2 * (this.up + this.a + this.down + this.turn);
            this.late = new double[(int) (this.all / GAP)];
            this.was = new double[this.late.length];
        }

        /** Where a car is that has gone so far round, and which way it looks: x, z, and its heading x, z. */
        void at(double s, double[] o) {
            s = ((s % this.all) + this.all) % this.all;
            double half = this.up + this.a + this.down + this.turn;
            if (s < half) {
                if (s < this.up) {
                    set(o, this.d, SOUTH - s, 0, -1);
                } else if ((s -= this.up) < this.a) {
                    double q = this.f + s / this.r;
                    set(o, this.r * Math.sin(q), this.r * Math.cos(q), Math.cos(q), -Math.sin(q));
                } else if ((s -= this.a) < this.down) {
                    set(o, this.d, -this.c - s, 0, -1);
                } else {
                    double q = (s - this.down) / this.d;
                    set(o, this.d * Math.cos(q), NORTH - this.d * Math.sin(q), -Math.sin(q), -Math.cos(q));
                }
                return;
            }
            s -= half;
            if (s < this.down) {
                set(o, -this.d, NORTH + s, 0, 1);
            } else if ((s -= this.down) < this.a) {
                double q = this.f + s / this.r;
                set(o, -this.r * Math.sin(q), -this.r * Math.cos(q), -Math.cos(q), Math.sin(q));
            } else if ((s -= this.a) < this.up) {
                set(o, -this.d, this.c + s, 0, 1);
            } else {
                double q = (s - this.up) / this.d;
                set(o, -this.d * Math.cos(q), SOUTH + this.d * Math.sin(q), Math.sin(q), Math.cos(q));
            }
        }

        private static void set(double[] o, double x, double z, double hx, double hz) {
            o[0] = x + .5;
            o[1] = z + .5;
            o[2] = hx;
            o[3] = hz;
        }

        double on(int i, double time) {
            return (double) i * this.all / this.late.length + (i * 7919 % 13 - 6) * .8 + this.pace * time;
        }
    }

    /** The line on its beam (jackpot.py: 362, halts at 980, 432, 90 and -476): between which places each train goes; how fast; how long it waits. */
    private static final double RAIL = 362.5;
    private static final int[][] RUNS = {{980, 460}, {404, 118}, {62, -476}};
    private static final int WAITS = 170, TRAIN = 100;

    /** Where a train's middle is. */
    private static double train(int i, double time) {
        double a = RUNS[i][0], b = RUNS[i][1], go = Math.abs(a - b) / .62, t = (time + i * 700) % (2 * (go + WAITS));
        boolean back = t > go + WAITS;
        t -= back ? go + WAITS : 0;
        double u = Mth.clamp(t / go, 0, 1), e = .12, s = u < e ? u * u / (2 * e) : u > 1 - e ? 1 - e - (1 - u) * (1 - u) / (2 * e) + 0 : u - e / 2;   // (it starts and stops gently)
        s = Mth.clamp(s / (1 - e), 0, 1);
        return back ? b + (a - b) * s : a + (b - a) * s;
    }

    private static final Lane[] LANES = {new Lane(0), new Lane(1), new Lane(2)};
    /** A car of each kind, in the card's memory; they look along x. */
    private static final Map<Integer, VertexBuffer> CARS = new HashMap<>();
    private static final Block[] PAINT = {Blocks.RED_CONCRETE, Blocks.WHITE_CONCRETE, Blocks.BLUE_CONCRETE, Blocks.LIGHT_GRAY_CONCRETE, Blocks.BLACK_CONCRETE, Blocks.ORANGE_CONCRETE, Blocks.CYAN_CONCRETE, Blocks.LIME_CONCRETE};

    private VegasTraffic() {
    }

    private static boolean here(ClientLevel l) {
        return l != null && l.dimension().location().equals(CITY);
    }

    /** 0-7 a car of that colour, 8 a cab, 9 a long white one. */
    private static int kind(int lane, int i) {
        int h = Math.floorMod((i * 2654435 + lane * 97531) >> 4, 20);
        return h < 6 ? 8 : h < 7 ? 9 : h % 8;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (!here(mc.level) || p == null || mc.isPaused()) {
            return;
        }
        double now = mc.level.getGameTime();
        double[] o = new double[4];
        for (Lane n : LANES) {
            int m = n.late.length;
            for (int i = 0; i < m; i++) {
                n.was[i] = n.late[i];
                double s = n.on(i, now) - n.late[i];
                n.at(s, o);
                double dx = p.getX() - o[0], dz = p.getZ() - o[1];
                boolean wait = false;
                if (dx * dx + dz * dz < 20 * 20 && p.getY() < 101 && p.getY() > 95) {
                    double ahead = dx * o[2] + dz * o[3], side = Math.abs(dx * o[3] - dz * o[2]);
                    wait = ahead > 1 && ahead < 12 && side < 2.9;
                }
                if (!wait && n.late[i] < n.late[(i + 1) % m] + 1000) {  // (he before him stands: so does he)
                    int k = (i + 1) % m;
                    double room = n.on(k, now) + (k == 0 ? n.all : 0) - n.late[k] - s;
                    wait = room < 11;
                }
                n.late[i] = wait ? n.late[i] + n.pace : Math.max(0, n.late[i] - n.pace * .4);
            }
        }
    }

    @SubscribeEvent
    public static void draw(RenderLevelStageEvent e) {
        Minecraft mc = Minecraft.getInstance();
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || !here(mc.level)) {
            return;
        }
        Vec3 eye = e.getCamera().getPosition();
        if (eye.y > 330 || eye.y < 90) {
            return;
        }
        float part = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        double now = mc.level.getGameTime() + (mc.isPaused() ? 0 : part);
        int far = Math.min(FAR, mc.options.getEffectiveRenderDistance() * 16 - 8);
        RenderType rt = RenderType.cutoutMipped();
        ShaderInstance sh = null;
        double[] o = new double[4];
        for (int a = 0; a < LANES.length + 1; a++) {
            boolean rail = a == LANES.length;
            if (rail ? Math.abs(eye.x - RAIL) > FAR : Math.abs(eye.x) > FAR + 170) {
                continue;
            }
            Lane n = rail ? null : LANES[a];
            for (int i = 0; i < (rail ? RUNS.length : n.late.length); i++) {
                if (rail) {
                    Lane.set(o, RAIL - .5, train(i, now), 1, 0);
                } else {
                    n.at(n.on(i, now) - Mth.lerp(part, n.was[i], n.late[i]), o);
                }
                double dx = o[0] - eye.x, dz = o[1] - eye.z;
                if (dx * dx + dz * dz > far * far || !mc.level.getChunkSource().hasChunk((int) Math.floor(o[0]) >> 4, (int) Math.floor(o[1]) >> 4)
                    || !e.getFrustum().isVisible(rail ? new AABB(o[0] - 4, 108, o[1] - 28, o[0] + 4, 116, o[1] + 28) : new AABB(o[0] - 5, 96, o[1] - 5, o[0] + 5, 101, o[1] + 5))) {
                    continue;
                }
                VertexBuffer car = CARS.computeIfAbsent(rail ? TRAIN : kind(a, i), VegasTraffic::bake);
                if (sh == null) {
                    rt.setupRenderState();
                    sh = RenderSystem.getShader();
                    if (sh == null || sh.MODEL_VIEW_MATRIX == null) {
                        rt.clearRenderState();
                        return;
                    }
                    if (sh.CHUNK_OFFSET != null) {
                        sh.CHUNK_OFFSET.set(0F, 0F, 0F);
                    }
                    sh.setDefaultUniforms(VertexFormat.Mode.QUADS, e.getModelViewMatrix(), e.getProjectionMatrix(), mc.getWindow());
                    sh.apply();
                }
                sh.MODEL_VIEW_MATRIX.set(new Matrix4f(e.getModelViewMatrix()).translate((float) dx, (float) (96 - eye.y), (float) dz).rotateY((float) Math.atan2(-o[3], o[2])));
                sh.MODEL_VIEW_MATRIX.upload();
                car.bind();
                car.draw();
            }
        }
        if (sh != null) {
            VertexBuffer.unbind();
            sh.clear();
            rt.clearRenderState();
        }
    }

    /** One of them laid into the card's memory: five by three (a long one nine), as vegas_kit.car draws those that stand. */
    private static VertexBuffer bake(int kind) {
        if (kind == TRAIN) {                                            // (as it is drawn in the city's own plan)
            jp.oror.reborn.metro.MetroPlan p = jp.oror.reborn.metro.MetroPlan.of("jackpot");
            var g = p.drawing("train");
            BlockState[][][] at = new BlockState[g == null ? 1 : g.h()][g == null ? 1 : g.d()][g == null ? 1 : g.w()];
            at[0][0][0] = Blocks.WHITE_CONCRETE.defaultBlockState();
            for (int i = 0; g != null && i < g.cells().length; i++) {
                BlockState s = g.cells()[i] == 0 ? null : p.state(0, g.cells()[i] - 1);
                at[i / g.w() / g.d()][i / g.w() % g.d()][i % g.w()] = s == null ? null : s.is(Blocks.BLACK_STAINED_GLASS) ? Blocks.BLACK_CONCRETE.defaultBlockState() : s;
            }
            return lay(at, g == null ? 0 : g.low()[0] - .5, g == null ? 0 : g.low()[1], g == null ? 0 : g.low()[2] - .5);
        }
        int half = kind == 9 ? 4 : 2, w = 2 * half + 1;
        BlockState body = (kind == 8 ? Blocks.YELLOW_CONCRETE : kind == 9 ? Blocks.WHITE_CONCRETE : PAINT[kind]).defaultBlockState(), pane = (kind == 4 ? Blocks.GRAY_CONCRETE : Blocks.BLACK_CONCRETE).defaultBlockState();
        BlockState[][][] at = new BlockState[3][3][w];
        for (int x = -half; x <= half; x++) {
            for (int z = -1; z <= 1; z++) {
                at[0][z + 1][x + half] = z != 0 && x == half ? Blocks.SEA_LANTERN.defaultBlockState() : z != 0 && x == -half ? Blocks.REDSTONE_BLOCK.defaultBlockState() : body;
                if (Math.abs(x) < half) {
                    at[1][z + 1][x + half] = z != 0 || kind != 8 && Math.abs(x) == half - 1 ? pane : body;
                }
            }
        }
        if (kind == 8) {
            at[2][1][half] = Blocks.OCHRE_FROGLIGHT.defaultBlockState();
        }
        return lay(at, -half - .5, 1, -1.5);
    }

    /** Blocks by y, z, x, from that corner. */
    private static VertexBuffer lay(BlockState[][][] at, double x0, double y0, double z0) {
        int h = at.length, d = at[0].length, w = at[0][0].length;
        Minecraft mc = Minecraft.getInstance();
        ByteBufferBuilder mem = new ByteBufferBuilder(1 << 16);
        BufferBuilder b = new BufferBuilder(mem, VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        PoseStack ps = new PoseStack();
        RandomSource rnd = RandomSource.create(42);
        for (int y = 0; y < h; y++) {
            for (int z = 0; z < d; z++) {
                for (int x = 0; x < w; x++) {
                    BlockState s = at[y][z][x];
                    if (s == null) {
                        continue;
                    }
                    boolean lamp = s.getLightEmission() > 7 || s.is(Blocks.REDSTONE_BLOCK);
                    int light = lamp ? LightTexture.FULL_BRIGHT : LightTexture.pack(y == 0 ? 11 : 12, 0);
                    BakedModel m = mc.getBlockRenderer().getBlockModel(s);
                    ps.pushPose();
                    ps.translate(x + x0, y + y0, z + z0);
                    for (Direction f : Direction.values()) {
                        int i = x + f.getStepX(), j = y + f.getStepY(), k = z + f.getStepZ();
                        if (i >= 0 && j >= 0 && k >= 0 && i < w && j < h && k < d && at[j][k][i] != null) {
                            continue;
                        }
                        rnd.setSeed(42L);
                        for (BakedQuad q : m.getQuads(s, f, rnd, ModelData.EMPTY, null)) {
                            float q1 = mc.level.getShade(q.getDirection(), q.isShade());
                            b.putBulkData(ps.last(), q, new float[] {q1, q1, q1, q1}, 1F, 1F, 1F, 1F, new int[] {light, light, light, light}, OverlayTexture.NO_OVERLAY, true);
                        }
                    }
                    ps.popPose();
                }
            }
        }
        MeshData all = b.buildOrThrow();
        VertexBuffer v = new VertexBuffer(VertexBuffer.Usage.STATIC);
        v.bind();
        v.upload(all);
        VertexBuffer.unbind();
        mem.close();
        return v;
    }

    /** New pictures of the blocks: the cars are laid anew. */
    @EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
    public static final class Kept {
        private Kept() {
        }

        @SubscribeEvent
        public static void reload(net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent e) {
            e.registerReloadListener((net.minecraft.server.packs.resources.ResourceManagerReloadListener) m -> RenderSystem.recordRenderCall(() -> {
                CARS.values().forEach(VertexBuffer::close);
                CARS.clear();
            }));
        }
    }
}
