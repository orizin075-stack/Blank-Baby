package jp.oror.reborn.movie.client;

import com.mojang.blaze3d.vertex.PoseStack;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import jp.oror.reborn.movie.Cast;
import jp.oror.reborn.movie.MovieNet;
import jp.oror.reborn.movie.client.stage.Film;
import jp.oror.reborn.waza.client.WazaVisuals;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.MovementInputUpdateEvent;
import net.neoforged.neoforge.client.event.RegisterClientCommandsEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * (r113) The films on the screen: where the camera flies (MovieCameraMixin sets it), the bars, the words, the name. Five ways
 * a god's coming is shot, by its Role; every one ends close on it with its name. Jump or sneak held half a second skips;
 * /orormovie off keeps the names and leaves the camera alone for good.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class MovieClient {
    /** Where the camera is, whither it looks, how it leans, how wide it sees. */
    public record Pose(Vec3 at, float yaw, float pitch, float roll, float fov) {
    }

    private static MovieNet.Play now;
    private static int age, held;
    private static MovieNet.Play card;
    private static int cardAge;
    private static float jolt;
    private static Boolean camera;
    private static Pose last;
    /** (r117) The film played with real things, if this one has it (movie/client/stage). */
    private static Film film;

    private MovieClient() {
    }

    // ------------------------------------------------------------------------------------- the switch
    private static Path file() {
        return FMLPaths.CONFIGDIR.get().resolve("oror_movies.txt");
    }

    public static boolean cameraOn() {
        if (camera == null) {
            try {
                camera = !Files.exists(file()) || !Files.readString(file()).contains("camera=off");
            } catch (IOException ex) {
                camera = true;
            }
        }
        return camera;
    }

    @SubscribeEvent
    public static void commands(RegisterClientCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("orormovie")
            .then(Commands.literal("on").executes(c -> set(true)))
            .then(Commands.literal("off").executes(c -> set(false))));
    }

    private static int set(boolean on) {
        camera = on;
        try {
            Files.writeString(file(), "camera=" + (on ? "on" : "off") + "\n");
        } catch (IOException ex) {
            // it holds for this session at least
        }
        if (Minecraft.getInstance().player != null) {
            Minecraft.getInstance().player.displayClientMessage(Component.literal(on ? "ムービーのカメラを使います" : "ムービーのカメラを使いません（名前の表示だけ残ります）"), false);
        }
        return 1;
    }

    // ------------------------------------------------------------------------------------- (r117) the act under the great skies (fx/client/Cosmos)
    /** The crowning art: 0 the stance; ART_SKY its sky; ART_CUT the cut, at which the sky breaks; ART_BREAK all breaks. (RelicUltimate has the same.) */
    private static final int ART_SKY = 8, ART_CUT = 60, ART_BREAK = 84;
    /** A god's coming begins with its sky. */
    private static final int LEAD = 62;

    private static int lead(MovieNet.Play p) {
        return film == null && jp.oror.reborn.fx.client.Cosmos.has(one(p)) && p.kind().equals("intro") && p.length() >= 200 ? LEAD : 0;
    }

    /** (r117) Whose crowning art is just being played to him who sits here: that one's sign opens about him (stage/Emblem). */
    public static String art() {
        MovieNet.Play p = now;
        return p != null && p.kind().equals("art") ? one(p) : null;
    }

    private static String one(MovieNet.Play p) {
        int i = p.who().indexOf('|');
        return i < 0 ? p.who() : p.who().substring(0, i);
    }

    /** What stands before the whole picture at this moment, or null. */
    public static jp.oror.reborn.fx.client.Cosmos.Shot shot(float partial) {
        MovieNet.Play p = now;
        if (p == null || film != null || !jp.oror.reborn.fx.client.Cosmos.has(one(p))) {
            return null;
        }
        float t = age + partial;
        switch (p.kind()) {
            case "art" -> {
                if (t >= ART_SKY && t < ART_CUT + 11) {
                    return new jp.oror.reborn.fx.client.Cosmos.Shot(one(p), (t - ART_SKY) / (ART_CUT - ART_SKY), Mth.clamp((t - ART_SKY) / 7F, 0, 1), Mth.clamp((t - ART_CUT) / 11F, 0, 1), white(t, ART_CUT), 1);
                }
            }
            case "intro" -> {
                if (lead(p) > 0 && t < LEAD + 11) {
                    return new jp.oror.reborn.fx.client.Cosmos.Shot(one(p), t / LEAD, 1, Mth.clamp((t - LEAD) / 11F, 0, 1), white(t, LEAD), 1);
                }
            }
            case "fall" -> {
                if (t >= 58 && p.length() >= 130) {
                    return new jp.oror.reborn.fx.client.Cosmos.Shot(one(p), 0.18F + 0.60F * (t - 58) / (p.length() - 58), 1, 0, Mth.clamp(1 - (t - 58) / 16F, 0, 1), Mth.clamp((p.length() - t) / 14F, 0, 1));
                }
            }
            default -> {
            }
        }
        return null;
    }

    /** The light that swallows all just before the cut, and what is left of it on the pieces. */
    private static float white(float t, int cut) {
        return t < cut ? (float) Math.pow(Mth.clamp((t - cut + 6) / 6F, 0, 1), 2) : 0.55F * Mth.clamp(1 - (t - cut) / 5F, 0, 1);
    }

    // ------------------------------------------------------------------------------------- begin and end
    public static void play(MovieNet.Play p) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            return;
        }
        if (p.kind().equals("sky")) {                                    // (r117) nothing but the sky over them
            jp.oror.reborn.fx.client.Cosmos.heaven(p.who(), 0, p.length(), p.yaw());
            return;
        }
        if (p.kind().equals("card") || p.kind().equals("awake")) {
            card = p;
            cardAge = 0;
            if (p.kind().equals("awake")) {
                jolt = 1;
                jp.oror.reborn.fx.client.Cosmos.heaven(p.who(), 2, 240, yawTo(p));
                var g = new Vec3(p.x(), p.y() + p.tall() * 0.6, p.z());
                float near = jp.oror.reborn.fx.client.Screen.near(g, 60);
                jp.oror.reborn.fx.client.Screen.ink(near, 4, 0, g);
                jp.oror.reborn.fx.client.Screen.split(near, 16, 4, g);
                jp.oror.reborn.fx.client.Screen.lines(near, 14, 4, g);
                jp.oror.reborn.fx.client.Screen.kick(0.16F * near, 14, 4);
                sound(SoundEvents.LIGHTNING_BOLT_THUNDER, 0.7F, 0.7F);
            }
            return;
        }
        if (!cameraOn() && p.kind().equals("art")) {
            PacketDistributor.sendToServer(new MovieNet.Skip(p.entity()));
            return;
        }
        if (!cameraOn()) {
            card = new MovieNet.Play("card", p.who(), p.entity(), p.x(), p.y(), p.z(), p.yaw(), p.tall(), p.wide(), 70);
            cardAge = 0;
            PacketDistributor.sendToServer(new MovieNet.Skip(p.entity()));
            return;
        }
        now = p;
        view(true);
        age = 0;
        held = 0;
        last = null;
        card = null;
        film = Film.open(p);
        if (film != null) {
            film.sound(0);
            return;
        }
        switch (p.kind()) {
            case "intro" -> {
                sound(SoundEvents.WARDEN_AMBIENT, 1F, 0.5F);
                if (lead(p) > 0) {
                    sound(SoundEvents.CONDUIT_ACTIVATE, 1F, 0.5F);
                    sound(SoundEvents.BEACON_AMBIENT, 1F, 0.5F);
                    jp.oror.reborn.fx.client.Cosmos.heaven(p.who(), LEAD - 6, p.length() - LEAD + 120, p.yaw() + 180);
                }
            }
            case "fall" -> sound(SoundEvents.WITHER_DEATH, 0.6F, 0.6F);
            case "gate" -> sound(SoundEvents.END_PORTAL_FRAME_FILL, 1F, 0.5F);
            case "domain" -> sound(SoundEvents.RESPAWN_ANCHOR_CHARGE, 1F, 0.5F);
            case "art" -> {
                sound(SoundEvents.WARDEN_HEARTBEAT, 1.2F, 0.6F);
                jp.oror.reborn.fx.client.Cosmos.heaven(one(p), ART_CUT, 150, p.yaw());
            }
            default -> {
            }
        }
    }

    /** From the one who watches to it: there its sky stands. */
    private static float yawTo(MovieNet.Play p) {
        var me = Minecraft.getInstance().player;
        return me == null ? p.yaw() : (float) Math.toDegrees(Math.atan2(-(p.x() - me.getX()), p.z() - me.getZ()));
    }

    private static net.minecraft.client.CameraType was;

    /** While a film plays the view is not the first person's: nothing draws the player's own hands then (Epic Fight has its own way of drawing them, past RenderHandEvent). */
    private static void view(boolean film) {
        var o = Minecraft.getInstance().options;
        if (film && was == null) {
            was = o.getCameraType();
            o.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        } else if (!film && was != null) {
            o.setCameraType(was);
            was = null;
        }
    }

    public static boolean active() {
        return now != null;
    }

    /** How far the film is that is played with real things; below 0: none is. */
    public static double time(float partial) {
        return now == null || film == null ? -1 : age + partial;
    }

    /** Its picture is the player's no longer. */
    private static void shut() {
        if (film != null) {
            film = null;
            Film.close();
        }
    }

    private static void end(boolean skipped) {
        if (now != null && skipped) {
            PacketDistributor.sendToServer(new MovieNet.Skip(now.entity()));
        }
        now = null;
        last = null;
        shut();
        view(false);
    }

    @SubscribeEvent
    public static void left(ClientPlayerNetworkEvent.LoggingOut e) {
        view(false);
        shut();
        now = null;
        card = null;
        last = null;
        jp.oror.reborn.fx.client.Cosmos.clear();
        DomainClient.clear();
    }

    private static void sound(SoundEvent s, float volume, float pitch) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(s, pitch, volume));
    }

    private static void sound(net.minecraft.core.Holder<SoundEvent> s, float volume, float pitch) {
        sound(s.value(), volume, pitch);
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            view(false);
            shut();
            now = null;
            card = null;
            return;
        }
        if (mc.isPaused()) {
            return;
        }
        jolt = Math.max(0, jolt - 0.06F);
        if (card != null && ++cardAge > card.length()) {
            card = null;
        }
        if (now == null) {
            return;
        }
        age++;
        if (film != null) {
            film.sound(age);
        } else {
            if (age >= lead(now)) {
                light(mc.level, now, age - lead(now));
            }
            beat(now, age);
        }
        held = mc.options.keyJump.isDown() || mc.options.keyShift.isDown() ? held + 1 : 0;
        if (held >= 10 && age > 8) {
            end(true);
        } else if (age >= now.length()) {
            end(false);
        }
    }

    private static void beat(MovieNet.Play p, int t) {
        if (p.kind().equals("intro")) {
            int[] c = cuts(way(p));
            if (lead(p) > 0) {
                switch (t) {
                    case 14 -> sound(SoundEvents.BELL_RESONATE, 0.8F, 0.6F);
                    case 34 -> sound(SoundEvents.WARDEN_SONIC_CHARGE, 0.9F, 0.55F);
                    case LEAD -> shatter();
                    default -> {
                    }
                }
                t -= LEAD;
            }
            if (t == c[0]) {
                sound(SoundEvents.TRIDENT_THUNDER, 0.5F, 0.6F);
                jolt = 0.5F;
            } else if (t == c[1]) {
                sound(SoundEvents.BELL_BLOCK, 1F, 0.5F);
                sound(SoundEvents.ENDER_DRAGON_GROWL, 0.35F, 0.6F);
                jolt = 0.8F;
            }
        } else if (p.kind().equals("fall") && t == 55) {
            sound(SoundEvents.END_PORTAL_SPAWN, 0.6F, 1.3F);
            jolt = 1;
        } else if (p.kind().equals("art")) {                            // still; it gathers; one cut; nothing; and it breaks
            switch (t) {
                case 10 -> sound(SoundEvents.WARDEN_HEARTBEAT, 1.2F, 0.65F);
                case 14 -> {
                    sound(SoundEvents.BELL_RESONATE, 0.9F, 1.4F);
                    sound(SoundEvents.CONDUIT_ACTIVATE, 1F, 0.5F);
                }
                case 26 -> sound(SoundEvents.BEACON_POWER_SELECT, 0.9F, 0.5F);
                case 40 -> sound(SoundEvents.WARDEN_SONIC_CHARGE, 0.9F, 0.7F);
                case ART_CUT -> {
                    shatter();
                    sound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.4F, 0.55F);
                    sound(SoundEvents.TRIDENT_RETURN, 1.4F, 1.8F);
                }
                case ART_BREAK -> {
                    sound(SoundEvents.GLASS_BREAK, 1.4F, 0.5F);
                    sound(SoundEvents.GLASS_BREAK, 1.2F, 0.8F);
                    sound(SoundEvents.TRIDENT_THUNDER, 0.8F, 0.7F);
                    jolt = 1;
                }
                default -> {
                }
            }
        } else if (p.kind().equals("domain")) {
            if (t == 20) {
                sound(SoundEvents.WARDEN_SONIC_CHARGE, 0.8F, 0.6F);
            } else if (t == 44) {
                sound(SoundEvents.WARDEN_SONIC_BOOM, 0.8F, 0.5F);
                sound(SoundEvents.BELL_RESONATE, 1F, 0.5F);
                jolt = 1;
            }
        }
    }

    /** The sky breaks. */
    private static void shatter() {
        sound(SoundEvents.GLASS_BREAK, 1.3F, 0.55F);
        sound(SoundEvents.AMETHYST_BLOCK_BREAK, 1.4F, 0.5F);
        sound(SoundEvents.WARDEN_SONIC_BOOM, 0.55F, 1.3F);
        jolt = Math.max(jolt, 0.8F);
    }

    // ------------------------------------------------------------------------------------- light
    private static WazaVisuals.Theme theme(Cast.Role r) {
        return switch (r == null ? "" : r.law()) {
            case "slash" -> WazaVisuals.Theme.SLASH;
            case "burn" -> WazaVisuals.Theme.FIRE;
            case "drown" -> WazaVisuals.Theme.WATER;
            case "freeze" -> WazaVisuals.Theme.FROST;
            case "curse", "drain" -> WazaVisuals.Theme.DARK;
            case "bind", "charm" -> WazaVisuals.Theme.NATURE;
            case "judge", "erase", "mute" -> WazaVisuals.Theme.HOLY;
            case "gravity" -> WazaVisuals.Theme.EARTH;
            case "shells" -> WazaVisuals.Theme.SPARK;
            default -> WazaVisuals.Theme.MAGIC;
        };
    }

    private static void light(ClientLevel l, MovieNet.Play p, int t) {
        if (p.kind().equals("art")) {
            return;                                                     // (its light is the technique's own)
        }
        Cast.Role r = Cast.of(p.who());
        int c0 = r == null ? 0xFFE0A0 : r.c0(), c1 = r == null ? 0xFFFFFF : r.c1();
        Vec3 at = new Vec3(p.x(), p.y(), p.z());
        long g = l.getGameTime();
        var rnd = l.random;
        float s = size(p);
        if (p.kind().equals("intro") || p.kind().startsWith("king")) {
            for (int i = 0; i < 3; i++) {
                double a = rnd.nextDouble() * Math.PI * 2, d = 2 + rnd.nextDouble() * 9 * s;
                WazaVisuals.put(l, WazaVisuals.mote(theme(r), rnd.nextInt(64)), at.x + Math.cos(a) * d, at.y + rnd.nextDouble() * 5 * s, at.z + Math.sin(a) * d, -Math.cos(a) * 0.03, 0.05, -Math.sin(a) * 0.03);
            }
            int[] c = cuts(way(p));
            if (t == c[0] || t == c[1]) {
                WazaVisuals.ring(g, at.add(0, 0.15, 0), 1, 16 * s, 26, c0, c1, 0.7F);
                WazaVisuals.flash(g, at.add(0, p.tall() * 0.6, 0), c1, 3 * s);
            }
        } else if (p.kind().equals("fall")) {
            for (int i = 0; i < 6; i++) {
                double a = rnd.nextDouble() * Math.PI * 2, d = rnd.nextDouble() * 1.4 * s;
                WazaVisuals.put(l, WazaVisuals.mote(WazaVisuals.Theme.HOLY, rnd.nextInt(64)), at.x + Math.cos(a) * d, at.y + rnd.nextDouble() * p.tall(), at.z + Math.sin(a) * d, 0, 0.12 + rnd.nextDouble() * 0.2, 0);
            }
            if (t == 55) {
                WazaVisuals.ring(g, at.add(0, 0.2, 0), 1, 28, 40, c0, c1, 1.2F);
                WazaVisuals.flash(g, at.add(0, p.tall() * 0.6, 0), 0xFFFFFF, 8);
            }
        } else if (p.kind().equals("gate") && t % 6 == 0) {
            WazaVisuals.ring(g, at, 1, 5 + t * 0.1F, 20, c0, c1, 0.3F);
        }
    }

    // ------------------------------------------------------------------------------------- the camera
    private static float size(MovieNet.Play p) {
        return Mth.clamp(Math.max(p.tall() * 0.5F, p.wide() * 0.75F), 1F, 9F);
    }

    private static int way(MovieNet.Play p) {
        Cast.Role r = Cast.of(p.who());
        return r == null ? 0 : r.way();
    }

    private static int[] cuts(int way) {
        return switch (way) {
            case 1 -> new int[] {60, 104};
            case 2, 3 -> new int[] {58, 108};
            default -> new int[] {56, 106};
        };
    }

    private static double ease(double u) {
        u = Mth.clamp(u, 0, 1);
        return u * u * (3 - 2 * u);
    }

    private static Vec3 mix(Vec3 a, Vec3 b, double u) {
        return a.add(b.subtract(a).scale(u));
    }

    /** Where the camera is at this moment; null when no film has it. */
    public static Pose pose(float partial) {
        MovieNet.Play p = now;
        Minecraft mc = Minecraft.getInstance();
        if (p == null || mc.level == null) {
            return null;
        }
        if (film != null) {
            last = film.pose(age + partial);
            return last;
        }
        float t = Math.max(0, age + partial - lead(p));
        float s = size(p);
        Vec3 base = new Vec3(p.x(), p.y(), p.z());
        Entity who = p.entity() < 0 ? null : mc.level.getEntity(p.entity());
        if (who != null) {
            base = who.getPosition(partial);
        }
        double y = Math.toRadians(p.yaw());
        Vec3 f = new Vec3(-Math.sin(y), 0, Math.cos(y)), r = new Vec3(f.z, 0, -f.x), up = new Vec3(0, 1, 0);
        Vec3 eye = base.add(0, p.tall() * 0.86, 0), mid = base.add(0, p.tall() * 0.55, 0), at, to;
        float roll = 0, fov = 60;
        // close on its face, a little to one side, for the name
        double k;
        switch (p.kind()) {
            case "art" -> {
                Vec3 foe = base.add(f.scale(p.wide()));
                if (t < 20) {                                           // low before him, up to his face
                    k = ease(t / 20);
                    at = base.add(f.scale(3.4 - 1.1 * k)).add(r.scale(1.7 - 0.9 * k)).add(0, 0.45 + 0.5 * k, 0);
                    to = base.add(0, p.tall() * (0.7 + 0.1 * k), 0);
                    roll = (float) (-7 * (1 - k));
                    fov = 46;
                } else if (t < ART_CUT) {                               // round him to his back: there is what he will strike (the sky stands before it)
                    k = ease((t - 20) / (ART_CUT - 20));
                    double a = Math.toRadians(38 + 142 * k), d = 4.2 + 3.4 * k;
                    at = base.add(f.scale(Math.cos(a) * d)).add(r.scale(Math.sin(a) * d)).add(0, 0.8 + 2.4 * k, 0);
                    to = mix(mid, mix(mid, foe.add(0, 1.4, 0), 0.5), k);
                    fov = (float) (58 + 8 * k);
                } else if (t < ART_BREAK) {                             // from the side, wide: the line of the cut, and nothing moves
                    k = (t - ART_CUT) / (ART_BREAK - ART_CUT);
                    double far = p.wide() * 0.75 + 8 - 1.6 * k;
                    at = base.add(f.scale(p.wide() * 0.6)).add(r.scale(far)).add(0, 1.5, 0);
                    to = base.add(f.scale(p.wide() * 0.6)).add(0, 1.9, 0);
                    fov = 52;
                } else {                                                // behind him; it breaks
                    k = ease((t - ART_BREAK) / 28);
                    at = base.subtract(f.scale(3.2 + 1.8 * k)).add(r.scale(1.3)).add(0, 1.3 + 0.9 * k, 0);
                    to = mix(foe.add(0, 1.6, 0), eye.add(f.scale(6)), k);
                    fov = 68;
                }
            }
            case "intro" -> {
                int[] c = cuts(way(p));
                if (t < c[0]) {
                    k = ease(t / c[0]);
                    switch (way(p)) {
                        case 1 -> {
                            double a = Math.toRadians(210 - 150 * k), d = (7 - 3 * k) * s + 4;
                            at = base.add(f.scale(Math.cos(a) * d)).add(r.scale(Math.sin(a) * d)).add(0, (4.5 - 3 * k) * s + 0.5, 0);
                            to = mid;
                        }
                        case 2 -> {
                            at = base.add(f.scale(1.5 + 3 * k)).add(0, 58 - (56 - 6 * s) * k, 0);
                            to = base.add(0, p.tall() * 0.4, 0);
                            roll = (float) (40 * (1 - k));
                            fov = 78;
                        }
                        case 3 -> {
                            at = base.add(f.scale(24 - (17 - 2 * s) * k)).add(r.scale(1.2)).add(0, 0.45, 0);
                            to = mix(mid, eye, k);
                            fov = 52;
                        }
                        case 4 -> {
                            at = base.subtract(f.scale(25 - 10 * k)).add(0, 45 - 17 * k, 0).add(r.scale(9 * (1 - k)));
                            to = base;
                            fov = 70;
                        }
                        default -> {
                            at = base.add(f.scale(15 - 2 * k)).add(0, 0.7, 0).add(r.scale(1.5 - 3 * k));
                            to = mix(base.subtract(f.scale(21)).add(0, 42, 0), eye, k);
                            fov = 72;
                        }
                    }
                } else if (t < c[1]) {
                    k = ease((t - c[0]) / (c[1] - c[0]));
                    switch (way(p)) {
                        case 3 -> {
                            at = base.subtract(f.scale(2.6 * s + 1.5)).add(0, p.tall() + 0.8 * s, 0).add(r.scale(1.3 * s * (1 - 0.6 * k)));
                            to = base.add(f.scale(18)).add(0, 1, 0);
                        }
                        case 4 -> {
                            at = mix(base.add(f.scale(9 * s)).add(0, 5 * s, 0), eye.add(f.scale(2.4 * s + 1)), k);
                            to = eye;
                            fov = 64;
                        }
                        case 2 -> {
                            at = base.add(f.scale(2.4 * s + 1.8)).add(r.scale(0.6 * s)).add(0, 0.4 + (p.tall() * 0.9 - 0.4) * k, 0);
                            to = mix(base.add(0, 0.3, 0), eye, k);
                            fov = 50;
                        }
                        default -> {
                            at = base.add(f.scale(2.6 * s + 2.4 - k)).add(r.scale((2.6 - 4 * k) * s)).add(0, 0.35 + 0.25 * s, 0);
                            to = eye;
                            fov = 58;
                            roll = (float) (-5 + 9 * k);
                        }
                    }
                } else {
                    k = ease((t - c[1]) / (p.length() - lead(p) - c[1]));
                    at = eye.add(f.scale(1.35 * s + 1.1 + 0.5 * k)).add(r.scale(0.85 * s + 0.2)).add(0, -0.12 * s, 0);
                    to = eye.add(r.scale(0.75 * s)).add(0, -0.05 * s, 0);
                    fov = 48;
                    if (s > 2.2F) {                                    // the great ones: the whole of them, not a wing
                        at = base.add(f.scale(2.7 * s + 3.5 - k)).add(r.scale(1.3 * s)).add(0, p.tall() * 0.42 + 0.6, 0);
                        to = base.add(0, p.tall() * 0.62, 0).add(r.scale(0.9 * s));
                        fov = 58;
                    }
                    roll = way(p) == 4 ? 7 : 0;
                }
            }
            case "fall" -> {
                k = ease(t / 100);
                double a = Math.toRadians(20 + 80 * k), d = 4.5 * s + 3 + 2 * k;
                at = base.add(f.scale(Math.cos(a) * d)).add(r.scale(Math.sin(a) * d)).add(0, 1.2 * s + 2.2 * k, 0);
                to = mid.add(0, t > 55 ? ease((t - 55) / 45) * 5 : 0, 0);
                fov = 58;
            }
            case "gate" -> {
                if (t < 52) {
                    k = ease(t / 52);
                    at = base.add(f.scale(21 - 9 * k)).add(0, -12 + 8.5 * k, 0).add(r.scale(1.5));
                    to = base.add(0, 1.5 * k, 0);
                    fov = 64;
                } else {
                    k = ease((t - 52) / (p.length() - 52));
                    at = base.add(f.scale(7 - 5 * k)).add(0, 0.6, 0);
                    to = base.subtract(f.scale(44)).add(0, 12 + 20 * k, 0);
                    fov = 72;
                }
            }
            case "domain" -> {
                if (t < 21) {
                    k = ease(t / 21);
                    at = eye.add(f.scale((s > 2.2F ? 2.5 : 1.5) * s + 0.9 - 0.4 * k)).add(r.scale(0.35 * s)).add(0, -0.25 * s, 0);
                    to = eye;
                    fov = (float) (44 - 10 * k);
                    roll = (float) (6 * k);
                } else if (t < 46) {
                    k = ease((t - 21) / 25);
                    at = base.add(f.scale(36 + 5 * k)).add(0, 21 + 4 * k, 0).add(r.scale(14));
                    to = base.add(0, 4, 0);
                    fov = 66;
                } else {
                    k = ease((t - 46) / Math.max(1, p.length() - 46));
                    at = base.add(f.scale(Math.min(17, 9 * Math.max(1, s * 0.6)) - 1.5 * k)).add(0, 0.9, 0);      // (within the barrier)
                    to = eye.add(0, 3 + 2 * k, 0);
                    fov = 82;
                }
            }
            default -> {                                               // the king's returns
                k = ease(t / p.length());
                double a = Math.toRadians(-35 + 70 * k), d = 6.5 - 2.5 * k;
                at = base.add(f.scale(Math.cos(a) * d)).add(r.scale(Math.sin(a) * d)).add(0, 0.6 + 0.8 * k, 0);
                to = eye;
                fov = 60;
            }
        }
        // the one who watches does not stand before the one who is watched
        if (mc.player != null) {
            // (measured to its face, wherever the camera is turned: it comes to the face in the end)
            Vec3 line = (p.kind().equals("gate") ? to : eye).subtract(at), me = mc.player.getPosition(partial).add(0, 1.1, 0).subtract(at), n = line.normalize();
            double along = me.dot(n), off = me.subtract(n.scale(along)).length();
            if (along > 0 && along < line.length() - 0.5 && off < 2.6) {
                Vec3 by = r.scale((2.6 - off) * line.length() / Math.max(1.5, line.length() - along));
                at = at.add(by.length() > 9 ? by.normalize().scale(9) : by);
            }
        }
        // not through a wall: pulled in to what it looks at
        if (mc.player != null && !p.kind().equals("domain") && !p.kind().equals("gate")) {
            BlockHitResult hit = mc.level.clip(new ClipContext(to, at, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, mc.player));
            if (hit.getType() != HitResult.Type.MISS && hit.getLocation().distanceToSqr(to) > 2.2) {
                at = hit.getLocation().add(to.subtract(at).normalize().scale(0.45));
            }
        }
        Vec3 d = to.subtract(at);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)), pitch = (float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z)));
        float j = jolt * jolt * 2.2F;
        yaw += Mth.sin(t * 2.9F) * j;
        pitch += Mth.cos(t * 3.7F) * j;
        last = new Pose(at, yaw, Mth.clamp(pitch, -89, 89), roll + Mth.sin(t * 2.1F) * j, fov);
        return last;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void angles(ViewportEvent.ComputeCameraAngles e) {
        if (now != null && last != null) {
            e.setYaw(last.yaw);
            e.setPitch(last.pitch);
            e.setRoll(last.roll);
        } else if (jolt > 0) {
            float t = Minecraft.getInstance().level == null ? 0 : Minecraft.getInstance().level.getGameTime() + (float) e.getPartialTick(), j = jolt * jolt * 1.8F;
            e.setYaw(e.getYaw() + Mth.sin(t * 2.9F) * j);
            e.setPitch(e.getPitch() + Mth.cos(t * 3.7F) * j);
            e.setRoll(e.getRoll() + Mth.sin(t * 2.1F) * j);
        }
    }

    public static void shake(float by) {
        jolt = Math.max(jolt, by);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void fov(ViewportEvent.ComputeFov e) {
        if (now != null && last != null) {
            e.setFOV(last.fov);
        }
    }

    // ------------------------------------------------------------------------------------- the hands off
    @SubscribeEvent
    public static void hand(RenderHandEvent e) {
        if (now != null) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void input(MovementInputUpdateEvent e) {
        if (now != null) {
            var i = e.getInput();
            i.forwardImpulse = 0;
            i.leftImpulse = 0;
            i.jumping = false;
            i.shiftKeyDown = false;
            i.up = i.down = i.left = i.right = false;
        }
    }

    @SubscribeEvent
    public static void keys(InputEvent.InteractionKeyMappingTriggered e) {
        if (now != null) {
            e.setCanceled(true);
            e.setSwingHand(false);
        }
    }

    // ------------------------------------------------------------------------------------- the words
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void gui(RenderGuiEvent.Pre e) {
        GuiGraphics g = e.getGuiGraphics();
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        if (now != null) {
            screen(g, now, age + partial);
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void over(RenderGuiEvent.Post e) {
        float partial = e.getPartialTick().getGameTimeDeltaPartialTick(false);
        if (card != null) {
            banner(e.getGuiGraphics(), card, cardAge + partial);
        }
    }

    static int argb(float a, int rgb) {
        return (int) (Mth.clamp(a, 0, 1) * 255) << 24 | rgb & 0xFFFFFF;
    }

    /** Its name in two: what it is called before the blank, and the name. */
    private static String[] name(String who) {
        String n = Component.translatable("entity.oror_supreme_bosses." + who).getString();
        int i = n.indexOf(' ');
        return i < 0 ? new String[] {"", n} : new String[] {n.substring(0, i), n.substring(i + 1)};
    }

    /** (r117) The films' own letters: Shippori Mincho, only those that are written (tools/fx/filmfont.py). */
    private static final net.minecraft.resources.ResourceLocation LETTERS = net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "film");

    private static Component said(String s) {
        return Component.literal(s).withStyle(x -> x.withFont(LETTERS));
    }

    private static float wide(String s, float gap) {
        return Minecraft.getInstance().font.width(said(s)) + gap * Math.max(0, s.length() - 1);
    }

    private static void text(GuiGraphics g, String s, float x, float y, float scale, int argb, boolean centred) {
        if ((argb >>> 24) < 8 || s.isEmpty()) {
            return;
        }
        Font f = Minecraft.getInstance().font;
        Component c = said(s);
        PoseStack ps = g.pose();
        ps.pushPose();
        ps.translate(x, y, 0);
        ps.scale(scale, scale, 1);
        g.drawString(f, c, centred ? -f.width(c) / 2 : 0, 0, argb, true);
        ps.popPose();
    }

    /** A title of a film: letter by letter out of the dark, each settling into its place, with light about them; the gaps go on widening while it stands. t: ticks since it began; a: how much of it is there. */
    private static void title(GuiGraphics g, String s, float x, float y, float scale, int rgb, int glow, float t, float a) {
        if (s.isEmpty() || a <= 0.02F) {
            return;
        }
        Font f = Minecraft.getInstance().font;
        float gap = 1.2F + Math.min(3F, t * 0.03F), at = x - wide(s, gap) * scale / 2;
        PoseStack ps = g.pose();
        for (int i = 0; i < s.length(); i++) {
            Component c = said(s.substring(i, i + 1));
            float in = (float) ease((t - i * Math.min(1.6F, 14F / s.length())) / 9F), w = f.width(c), al = a * in, k = scale * (1 + 0.55F * (1 - in));
            if (al > 0.03F) {
                ps.pushPose();
                ps.translate(at + w * scale / 2, y, 0);
                ps.scale(k, k, 1);
                for (int q = 0; q < 8 && al * 0.17F > 0.02F; q++) {     // its light (r117, seen: the game writes letters all but transparent as if they were solid, and a word came as one thick blot)
                    double an = q * Math.PI / 4;
                    ps.pushPose();
                    ps.translate(Math.cos(an) * (0.5 + 1.6 * (1 - in)), Math.sin(an) * (0.5 + 1.6 * (1 - in)), 0);
                    g.drawString(f, c, -f.width(c) / 2, 0, argb(al * 0.17F, glow), false);
                    ps.popPose();
                }
                g.drawString(f, c, -f.width(c) / 2, 0, argb(al, rgb), false);
                ps.popPose();
            }
            at += (w + gap) * scale;
        }
    }

    /** A hair's line from the middle outward, thinner at its ends. */
    private static void line(GuiGraphics g, float x, float y, float half, int rgb, float a) {
        for (int i = 0; i < 12; i++) {
            float k0 = i / 12F, k1 = (i + 1) / 12F, al = a * (1 - k0) * (1 - k0 * 0.4F);
            if (al > 0.03F && half * k1 >= 1) {
                g.fill((int) (x + half * k0), (int) y, (int) (x + half * k1), (int) y + 1, argb(al, rgb));
                g.fill((int) (x - half * k1), (int) y, (int) (x - half * k0), (int) y + 1, argb(al, rgb));
            }
        }
    }

    private static void words(GuiGraphics g, String s, int w, int h, int bar, float t, float from, float to) {
        float a = Mth.clamp(Math.min((t - from) / 8F, (to - t) / 8F), 0, 1);
        text(g, s, w / 2F, h - bar + Math.max(3, bar * 0.30F), 1.2F, argb(a, 0xF4F0E8), true);
    }

    private static void skip(GuiGraphics g, int w) {
        String s = held > 0 ? "スキップ " + "●".repeat(Math.min(5, held / 2 + 1)) : "ジャンプ長押しでスキップ";
        PoseStack ps = g.pose();
        ps.pushPose();
        ps.translate(w - Minecraft.getInstance().font.width(s) * 0.8F - 6, 5, 0);
        ps.scale(0.8F, 0.8F, 1);
        g.drawString(Minecraft.getInstance().font, s, 0, 0, argb(held > 0 ? 1 : 0.5F, 0xD0D0D0), true);
        ps.popPose();
    }

    private static void screen(GuiGraphics g, MovieNet.Play p, float whole) {
        int w = g.guiWidth(), h = g.guiHeight(), lead = lead(p);
        float t = whole - lead, end = p.length() - lead;
        String[] of = p.who().split("\\|", 2);
        Cast.Role r = Cast.of(of[0]);
        int c0 = r == null ? 0xFFE0A0 : r.c0(), c1 = r == null ? 0xFFFFFF : r.c1();
        float in = Mth.clamp(Math.min(whole / 10F, (end - t) / 8F), 0, 1);
        int bar = (int) (h * 0.12F * (float) ease(in));
        if (film != null) {
            real(g, p, r, whole, w, h, bar, c0, in);
            return;
        }
        // the cuts: a breath of black
        float dark = Math.max(1 - whole / 8F, 1 - (end - t) / 7F);
        if (p.kind().equals("intro")) {
            for (int c : cuts(way(p))) {
                dark = Math.max(dark, 1 - Math.abs(t - c) / 3F);
            }
        } else if (p.kind().equals("art")) {
            dark = Math.max(1 - (end - t) / 7F, r == null ? 1 - Math.abs(t - ART_CUT + 0.5F) / 1.6F : 0);
        } else if (p.kind().equals("domain")) {
            dark = Math.max(dark, Math.max(1 - Math.abs(t - 21) / 2F, 1 - Math.abs(t - 46) / 3F));
        }
        if (dark > 0) {
            g.fill(0, 0, w, h, argb(dark, 0));
        }
        boolean sky = shot(whole - age) != null;
        float flash = p.kind().equals("fall") && !sky ? 1 - Math.abs(t - 57) / 9F : 0;
        if (flash > 0) {
            g.fill(0, 0, w, h, argb(flash * 0.95F, 0xFFFFFF));
        }
        g.fill(0, 0, w, bar, 0xFF000000);
        g.fill(0, h - bar, w, h, 0xFF000000);
        String[] n = name(of[0]);
        switch (p.kind()) {
            case "art" -> {
                if (r != null) {
                    words(g, "「" + r.line() + "」", w, h, bar, t, 3, ART_SKY + 26);
                }
                String title = of.length > 1 ? of[1] : "";
                float a = Mth.clamp(Math.min((t - ART_SKY - 14) / 5F, (ART_CUT - 3 - t) / 4F), 0, 1), since = t - ART_SKY - 14;
                float big = Mth.clamp(w * 0.62F / Math.max(1, wide(title, 3)), 1.6F, 5.2F), y = h * 0.5F - big * 5;
                text(g, "極　致", w / 2F, y - 17, 1.7F, argb(a, c0), true);
                title(g, title, w / 2F, y, big, 0xFFFFFF, c0, since, a);
                line(g, w / 2F, y + big * 12, w * 0.30F * (float) ease((since - 6) / 22F), c0, a);
            }
            case "intro" -> {
                int[] c = cuts(way(p));
                if (r != null) {
                    words(g, "「" + r.line() + "」", w, h, bar, whole, lead > 0 ? 12 : 14, lead > 0 ? lead - 2 : c[1] - 4);
                }
                float a = Mth.clamp((t - c[1] - 6) / 8F, 0, 1), since = t - c[1] - 6;
                float big = Mth.clamp(w * 0.44F / Math.max(1, wide(n[1], 3)), 1.8F, 5F), y = h * 0.62F, half = wide(n[1], 3) * big / 2, x = w * 0.07F + half;
                text(g, n[0], w * 0.07F, y - 16, 1.6F, argb(a, c0), false);
                title(g, n[1], x, y, big, 0xFFFFFF, c0, since, a);
                line(g, x, y + big * 12, (half + w * 0.05F) * (float) ease((since - 4) / 18F), c0, a);
            }
            case "fall" -> {
                float a = Mth.clamp(Math.min((t - 66) / 8F, (p.length() - t) / 10F), 0, 1), since = t - 66;
                text(g, n[0] + "　" + n[1], w / 2F, h * 0.40F - 4, 1.6F, argb(a, c0), true);
                title(g, "討滅", w / 2F, h * 0.40F + 16, 4.6F, 0xFFFFFF, c0, since, a);
                line(g, w / 2F, h * 0.40F + 16 + 4.6F * 12, w * 0.24F * (float) ease(since / 20F), c0, a);
            }
            case "gate" -> {
                float a = Mth.clamp(Math.min((t - 54) / 8F, (p.length() - t) / 8F), 0, 1);
                text(g, "三つの試練を越えし者へ", w / 2F, h * 0.66F, 1.3F, argb(a, c0), true);
                title(g, "神域開門", w / 2F, h * 0.66F + 16, 3.6F, 0xFFFFFF, c0, t - 54, a);
            }
            case "domain" -> {
                if (r != null) {
                    float a = Mth.clamp((t - 7) / 4F, 0, 1) * Mth.clamp((22 - t) / 3F, 0, 1), b = Mth.clamp((t - 48) / 5F, 0, 1);
                    title(g, "領域展開", w / 2F, h * 0.40F, 5F, 0xFFFFFF, c0, (t - 7) * 1.6F, a);
                    float big = Mth.clamp(w * 0.6F / Math.max(1, wide(r.domain(), 3)), 2F, 6.4F);
                    title(g, r.domain(), w / 2F, h * 0.28F, big, c1, c0, (t - 48) * 1.6F, b);
                    line(g, w / 2F, h * 0.28F + big * 12, w * 0.34F * (float) ease((t - 48) / 12F), c0, b);
                }
            }
            default -> {
            }
        }
        if (whole > 16 && in > 0.9F) {
            skip(g, w);
        }
    }

    /** (r117) The words over a film played with real things: what he says, and in the end his name. */
    private static void real(GuiGraphics g, MovieNet.Play p, Cast.Role r, float t, int w, int h, int bar, int c0, float in) {
        float dark = Math.max(1 - t / 6F, 1 - (p.length() - t) / 6F);
        if (dark > 0) {
            g.fill(0, 0, w, h, argb(dark, 0));
        }
        g.fill(0, 0, w, bar, 0xFF000000);
        g.fill(0, h - bar, w, h, 0xFF000000);
        if (r != null) {
            words(g, "「" + r.line() + "」", w, h, bar, t, (float) film.say[0], (float) film.say[1]);
        }
        String[] n = name(one(p));
        float since = t - (float) film.name, a = Mth.clamp(since / 8F, 0, 1), big = Mth.clamp(w * 0.40F / Math.max(1, wide(n[1], 3)), 1.8F, 5F), y = h * 0.60F, half = wide(n[1], 3) * big / 2, x = w * 0.07F + half;
        text(g, n[0], w * 0.07F, y - 16, 1.6F, argb(a, c0), false);
        title(g, n[1], x, y, big, 0xFFFFFF, c0, since, a);
        line(g, x, y + big * 12, (half + w * 0.05F) * (float) ease((since - 4) / 18F), c0, a);
        if (t > 16 && in > 0.9F) {
            skip(g, w);
        }
    }

    /** The name alone, over the play. */
    private static void banner(GuiGraphics g, MovieNet.Play p, float t) {
        int w = g.guiWidth(), h = g.guiHeight();
        Cast.Role r = Cast.of(p.who());
        int c0 = r == null ? 0xFFE0A0 : r.c0();
        String[] n = name(p.who());
        float a = Mth.clamp(Math.min(t / 8F, (p.length() - t) / 12F), 0, 1);
        float y = h * 0.20F;
        boolean awake = p.kind().equals("awake");
        text(g, awake ? "――　覚　醒　――" : n[0], w / 2F, y - 13, 1.2F, argb(a, c0), true);
        title(g, n[1], w / 2F, y, 2.6F, 0xFFFFFF, c0, t * 1.5F, a);
        int len = (int) (w * 0.22F * ease(t / 14F));
        line(g, w / 2F, y + 31, len, c0, a);
        if (awake && t < 8) {
            g.fill(0, 0, w, h, argb((1 - t / 8F) * 0.4F, c0));
        }
    }
}
