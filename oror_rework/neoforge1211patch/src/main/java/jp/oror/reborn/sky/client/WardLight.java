package jp.oror.reborn.sky.client;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.fx.client.Strike;
import jp.oror.reborn.sky.Ward;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/**
 * (r117, the user: "バリアも") The ward round a ship or over a castle as it is seen: nothing, until something touches it. Then panes of light stand about the place, the nearest first, and fade from the middle outward; when it
 * breaks they are all there for a moment and fly apart; when it stands again they climb from below. Drawn by the same light as the weapons' (fx/client/Strike).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class WardLight {
    private static final List<Ward.Bearer> LIT = new ArrayList<>();

    private WardLight() {
    }

    /** Four times a second: whose ward has anything to show. */
    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        var l = Minecraft.getInstance().level;
        if (l == null) {
            LIT.clear();
            return;
        }
        if (l.getGameTime() % 5 != 0) {
            return;
        }
        LIT.clear();
        for (Entity x : l.entitiesForRendering()) {
            if (x instanceof Ward.Bearer b) {
                LIT.add(b);
            }
        }
    }

    @SubscribeEvent
    public static void render(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || LIT.isEmpty() || !Strike.ready()) {
            return;
        }
        var l = Minecraft.getInstance().level;
        if (l == null) {
            return;
        }
        long now = l.getGameTime();
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        Vec3 cp = e.getCamera().getPosition();
        Strike k = null;
        for (Ward.Bearer b : LIT) {
            Ward w = b.ward();
            if (b.self().isRemoved() || !w.lit(now) || b.self().distanceToSqr(cp) > 260 * 260) {
                continue;
            }
            k = k == null ? Strike.begin() : k;
            for (Ward.Blow x : List.copyOf(w.blows)) {
                float age = now - x.born() + partial;
                switch (x.kind()) {
                    case Ward.HIT -> hit(k, b, w, x, age, cp);
                    case Ward.BREAK -> all(k, b, w, x, age / 34F, cp, true);
                    default -> all(k, b, w, x, age / 30F, cp, false);
                }
            }
        }
        if (k != null) {
            k.end(e.getPoseStack().last().pose(), Strike.clock(partial));
        }
    }

    /** Where it was struck: a pane, six round it, twelve round those; a ring that runs outward, a star in the middle. */
    private static void hit(Strike k, Ward.Bearer b, Ward w, Ward.Blow x, float age, Vec3 cp) {
        Vec3 n = w.normal(x.at()), u = n.cross(Math.abs(n.y) > .9 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize(), v = n.cross(u).normalize();
        double step = Mth.clamp(Math.min(w.a, w.b) * .3, 2.2, 6.4);
        for (int ring = 0; ring < 3; ring++) {
            int m = ring == 0 ? 1 : 6 * ring;
            for (int i = 0; i < m; i++) {
                float own = (age - ring * 1.6F) / 11F;
                if (own <= 0 || own >= 1) {
                    continue;
                }
                double a = Math.PI * 2 * i / m + (ring & 1) * .26;
                Vec3 at = w.on(x.at().add(u.scale(Math.cos(a) * ring * step)).add(v.scale(Math.sin(a) * ring * step)));
                pane(k, b, w, at, step * .56, own < .3F ? .12F : .12F + (own - .3F) * 1.2F, x.seed() + ring * 20 + i, (1F - ring * .24F) * (1F - own * .6F), cp);
            }
        }
        float t = age / 16F;
        Vec3 c = b.out(x.at()).subtract(cp), cu = turned(b, x.at(), u), cv = turned(b, x.at(), v);
        k.of(Strike.SHOCK, Math.min(1F, t), x.seed(), w.colour, .8F, 1F).ring(c, cu, cv, step * (.6 + 2.6 * (1 - Math.pow(1 - Math.min(1, t), 2))), step * .9);
        if (t < .5F) {
            k.of(Strike.STAR, t * 2F, x.seed(), w.colour, .9F, 1.1F).facing(c, step * 1.1);
        }
    }

    private static Vec3 turned(Ward.Bearer b, Vec3 at, Vec3 way) {
        return b.out(at.add(way)).subtract(b.out(at)).normalize();
    }

    private static void pane(Strike k, Ward.Bearer b, Ward w, Vec3 at, double r, float age, long seed, float alpha, Vec3 cp) {
        Vec3 n = w.normal(at), u = n.cross(Math.abs(n.y) > .9 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize(), v = n.cross(u).normalize();
        Vec3 d1 = turned(b, at, u.add(v)), d2 = turned(b, at, v.subtract(u));
        k.of(Strike.GLASS, age, seed, w.colour, alpha, 1F).plate(b.out(at).subtract(cp), d1, d2, r);
    }

    /** The whole of it: at its breaking, and when it stands up again. */
    private static void all(Strike k, Ward.Bearer b, Ward w, Ward.Blow x, float t, Vec3 cp, boolean breaks) {
        if (t < 0 || t >= 1) {
            return;
        }
        double big = Math.max(w.a, Math.max(w.b, w.c)), step = Math.max(3.2, big * .17);
        int rows = Mth.clamp((int) (w.b * 2 / step), 4, 11);
        for (int r = 0; r <= rows; r++) {
            double lat = -Math.PI / 2 + Math.PI * (r + .5) / (rows + 1), h = Math.sin(lat);
            int m = Math.max(4, (int) Math.round(Math.PI * 2 * Math.cos(lat) * big * .8 / step));
            for (int i = 0; i < m; i++) {
                double a = Math.PI * 2 * (i + (r & 1) * .5) / m, j = ((x.seed() * 31L + r * 17 + i * 7) & 63) / 63.0;
                Vec3 at = w.on(w.mid.add(Math.cos(a) * Math.cos(lat) * w.a, h * w.b, Math.sin(a) * Math.cos(lat) * w.c));
                if (breaks) {                                             // there for a breath, then outward and down
                    double go = Math.max(0, t - .1 - j * .12);
                    Vec3 o = w.normal(at);
                    pane(k, b, w, at.add(o.scale(go * go * 34)).add(0, -go * go * 26, 0), step * (.5 - .25 * go), t < .14F ? .1F : (float) Math.min(1, .3 + go * .9), x.seed() + r * 40 + i, (float) (1 - go), cp);
                } else {
                    double own = (t * 1.6 - (h + 1) * .3 - j * .08) / .6;
                    if (own > 0 && own < 1) {
                        pane(k, b, w, at, step * .5 * Math.min(1, own * 4), (float) (.15 + own * .8), x.seed() + r * 40 + i, (float) (.8 * Math.sin(own * Math.PI)), cp);
                    }
                }
            }
        }
        if (breaks && t < .5F) {
            k.of(Strike.STAR, t * 2, x.seed(), w.colour, 1F, 1.4F).facing(b.out(w.mid).subtract(cp), big * .9);
        }
    }
}
