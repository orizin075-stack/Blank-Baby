package jp.oror.reborn.waza.client;

import jp.oror.reborn.waza.Waza;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;

/**
 * (r113, the user: "技とかも調べてみ") What makes a boss's blow fair to read, by the rules the good fights keep (a longer warning
 * for a heavier blow, which the 984 have; one sign for one answer, shown at the same beat each time; an opening after the
 * great ones): <ul>
 * <li>the glint: seven ticks before a technique goes off its caster flashes in the colour of the answer, with its own note:
 * gold, it can be met with shield or blade; red, get out of the way; violet, a curse or a binding, keep off or cleanse;
 * green, a healing, a calling or a building, stop it;</li>
 * <li>the great techniques' (大技, 必殺) name, answer and a bar that runs out as it goes off, below the boss bars;</li>
 * <li>the opening: while a great technique's caster recovers, a broken ring stands over it (WazaEngine.opening: blows of
 * players weigh a fifth more).</li></ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class WazaCues {
    static final int GUARD = 0xFFD860, DODGE = 0xFF4A3A, CURSE = 0xC070FF, STOP = 0x70F0A0;
    private static final int GLINT = 7;

    private static Waza shown;
    private static int caster;
    private static long start, seen;

    private WazaCues() {
    }

    static int colour(Waza w) {
        return switch (w.behaviour()) {
            case MELEE, PROJECTILE -> GUARD;
            case BEAM, FIELD, GROWTH, SONG, MOVE -> DODGE;
            case CURSE, CONTROL, STATUS -> CURSE;
            default -> STOP;
        };
    }

    static String answer(Waza w) {
        return switch (w.behaviour()) {
            case MELEE, PROJECTILE -> "受け流せる";
            case BEAM -> "射線を外せ";
            case FIELD, GROWTH, SONG -> "範囲から離れろ";
            case MOVE -> "身をかわせ";
            case CURSE, CONTROL, STATUS -> "近づくな";
            case SUMMON, BUILD -> "呼び出しを止めろ";
            case HEAL, REWIND -> "回復を止めろ";
            case GUARD, ADAPT -> "守りの構え";
            default -> "備えろ";
        };
    }

    /** One tick of a technique on its caster (WazaClient.playTick). */
    static void tick(ClientLevel l, Entity e, WazaClient.Play p, int t) {
        Waza w = p.w();
        int wu = w.windup(), end = wu + w.activeLength();
        long now = l.getGameTime();
        float h = e.getBbHeight();
        Vec3 head = e.position().add(0, h * 0.82, 0);
        if (wu >= GLINT + 2 && t == wu - GLINT) {
            int c = colour(w);
            WazaVisuals.flash(now, head, c, 0.7F + 0.5F * w.tier() + h * 0.08F);
            WazaVisuals.ring(now, head, 0.2F, 1.2F + w.tier() * 0.8F + h * 0.15F, 7, c, 0xFFFFFF, 0.12F);
            SoundEvent s = c == GUARD ? SoundEvents.TRIDENT_RETURN : c == DODGE ? SoundEvents.NOTE_BLOCK_BIT.value() : c == CURSE ? SoundEvents.ILLUSIONER_PREPARE_MIRROR : SoundEvents.AMETHYST_BLOCK_CHIME;
            l.playLocalSound(e.getX(), e.getY(), e.getZ(), s, SoundSource.HOSTILE, 0.8F + 0.4F * w.tier(), c == DODGE ? 1.8F : 1.4F, false);
        }
        var mc = Minecraft.getInstance();
        // (the word of it comes a tick or two after it began)
        if (w.tier() >= 2 && t < wu && !(shown == w && caster == e.getId() && start == p.start()) && mc.player != null && (p.target() == mc.player.getId() || e.distanceToSqr(mc.player) < 30 * 30)) {
            // the nearer one's, the heavier one's
            if (shown == null || now - seen > 3 || w.tier() >= shown.tier() || caster == e.getId()) {
                shown = w;
                caster = e.getId();
                start = p.start();
            }
        }
        if (shown == w && caster == e.getId()) {
            seen = now;
        }
        if (w.tier() >= 2 && t >= end) {
            int a = t - end;
            if (a == 0) {
                l.playLocalSound(e.getX(), e.getY(), e.getZ(), SoundEvents.SHIELD_BREAK, SoundSource.HOSTILE, 0.7F, 1.5F, false);
            }
            // the broken ring over it: five shards turning slowly down
            if (a % 3 == 0) {
                for (int i = 0; i < 5; i++) {
                    double q = i * Mth.TWO_PI / 5 + a * 0.08, r = 0.45 + e.getBbWidth() * 0.35;
                    WazaVisuals.put(l, i % 2 == 0 ? ParticleTypes.ELECTRIC_SPARK : ParticleTypes.CRIT, e.getX() + Math.cos(q) * r, e.getY() + h + 0.45, e.getZ() + Math.sin(q) * r, 0, -0.02, 0);
                }
            }
        }
    }

    @SubscribeEvent
    public static void layers(RegisterGuiLayersEvent e) {
        e.registerAboveAll(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "waza_cue"), WazaCues::draw);
    }

    private static void draw(GuiGraphics g, DeltaTracker d) {
        Minecraft mc = Minecraft.getInstance();
        Waza w = shown;
        if (w == null || mc.level == null || mc.options.hideGui || mc.screen != null) {
            return;
        }
        long now = mc.level.getGameTime();
        float t = now - start + d.getGameTimeDeltaPartialTick(false);
        int wu = w.windup(), end = wu + w.activeLength(), len = w.length();
        if (now - seen > 3 || t > len) {
            shown = null;
            return;
        }
        boolean open = t >= end;
        int c = open ? 0xFFFFFF : colour(w);
        float in = Mth.clamp(Math.min(t / 4F, (len - t) / 4F), 0, 1);
        int a = (int) (in * 255);
        if (a < 8) {
            return;
        }
        int x = g.guiWidth() / 2, y = 62, half = 74;
        g.pose().pushPose();
        String name = "【" + Waza.TIER_NAMES[Math.min(3, w.tier())] + "】" + w.name();
        // (r113) a dim band behind, dying away to either side: against a bright sky the gold and the white were weak
        int wide = Math.max(half, mc.font.width(name) / 2) + 14;
        for (int k = 0; k < 6; k++) {
            int cut = wide * k / 9;
            g.fill(x - wide + cut, y - 4, x + wide - cut, y + 29, a / 17 << 24);
        }
        g.drawCenteredString(mc.font, name, x, y, a << 24 | 0xF4ECE0);
        String say = open ? "隙あり――いまだ" : answer(w);
        g.drawCenteredString(mc.font, say, x, y + 17, a << 24 | c);
        // the time left: from both ends to the middle, as it goes off; then the opening's
        float u = open ? 1F - (t - end) / Math.max(1F, len - end) : t < wu ? 1F - t / wu : 0F;
        int wd = (int) (half * u);
        g.fill(x - half, y + 12, x + half, y + 14, a / 3 << 24);
        g.fill(x - wd, y + 12, x + wd, y + 14, a << 24 | c);
        g.pose().popPose();
    }
}
