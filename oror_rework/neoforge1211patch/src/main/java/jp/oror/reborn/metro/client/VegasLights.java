package jp.oror.reborn.metro.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.joml.Vector3f;

/**
 * (r118, the user: "ラスベガス参考にして作り直して") What moves in the City that Never Sleeps, made where it is seen and nowhere else (nothing of it goes over the net): the water that dances on the lake before the long house, to music, every
 * forty seconds; the mountain that burns; the light that runs round the great wheel. By the world's own clock, so that all who stand there see the same.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT)
public final class VegasLights {
    private static final ResourceLocation CITY = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "jackpot");
    // (tools/capitals/jackpot.py: parts)
    private static final double LX = -117.5, LY = 96.9, LZ = 432.5, FX = -215.5, FY = 124, FZ = -9.5, WX = 236.5, WY = 170, WZ = 14.5, WR = 62;
    /** The show's tune: steps of five ticks over F sharp, 0 a rest; three voices to a line. */
    private static final int[] AIR = {13, 0, 17, 0, 20, 0, 25, 0, 24, 0, 20, 0, 17, 0, 20, 0, 18, 0, 22, 0, 25, 0, 22, 0, 20, 0, 17, 0, 13, 0, 8, 0, 13, 0, 17, 0, 20, 0, 25, 0, 24, 0, 25, 0, 20, 0, 0, 0, 18, 0, 17, 0, 15, 0, 12, 0, 13, 0, 0, 0, 0, 0, 0, 0},
        BASS = {1, 8, 13, 8, 1, 8, 13, 8, 5, 8, 12, 8, 5, 8, 12, 8, 6, 10, 13, 10, 6, 10, 13, 10, 8, 12, 15, 12, 1, 8, 13, 8};

    private VegasLights() {
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post e) {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel l = mc.level;
        LocalPlayer p = mc.player;
        if (l == null || p == null || mc.isPaused() || !l.dimension().location().equals(CITY)) {
            return;
        }
        long now = l.getGameTime();
        double lake = p.distanceToSqr(LX, LY, LZ), fire = p.distanceToSqr(FX, FY, FZ), wheel = p.distanceToSqr(WX, WY, WZ);
        if (lake < 230 * 230) {
            water(l, p, now, lake > 130 * 130 ? 2 : 1);
        }
        if (fire < 200 * 200) {
            fire(l, now);
        }
        if (wheel < 220 * 220) {
            wheel(l, now);
        }
    }

    private static void sound(ClientLevel l, double x, double y, double z, SoundEvent s, float loud, float pitch) {
        l.playLocalSound(x, y, z, s, SoundSource.RECORDS, loud, pitch, false);
    }

    // ---- the lake

    /** 800 ticks: 640 of dancing, then the water lies still and dark. */
    private static void water(ClientLevel l, LocalPlayer p, long now, int thin) {
        int t = (int) (now % 800);
        if (t >= 640) {
            return;
        }
        if (t % 5 == 0) {
            int step = t / 5 % 64;
            double x = (p.getX() + LX) / 2, z = (p.getZ() + LZ) / 2;
            if (AIR[step] > 0) {
                float f = (float) Math.pow(2, (AIR[step] - 13) / 12.0);
                sound(l, x, p.getY(), z, SoundEvents.NOTE_BLOCK_HARP.value(), 1.1F, f);
                if (t >= 320) {
                    sound(l, x, p.getY(), z, SoundEvents.NOTE_BLOCK_CHIME.value(), .5F, f);
                }
            }
            sound(l, x, p.getY(), z, SoundEvents.NOTE_BLOCK_BASS.value(), .6F, (float) Math.pow(2, (BASS[step % 32] - 13) / 12.0));
        }
        RandomSource r = l.random;
        double s = t / 20.0;
        int act = t / 80;
        float in = Math.min(1, Math.min(t % 80, 80 - t % 80) / 12F);
        for (int i = 0; i < 48; i++) {                                  // the long bow of jets before the house
            if ((i + t) % thin != 0) {
                continue;
            }
            double a = Math.toRadians(118 + i * 124.0 / 47), x = LX + 58 + 96 * Math.cos(a), z = LZ + 82 * Math.sin(a), h = in * switch (act) {
                case 0 -> 6 + 5 * Math.sin(i * .5 + s * 3);
                case 1 -> 9 + 8 * Math.sin(s * 2.4 - Math.abs(i - 23.5) * .3);
                case 2 -> i % 4 == (int) (s * 3) % 4 ? 22 : 4;
                case 3 -> 5 + 16 * Math.exp(-Math.pow((i - 23.5) - 22 * Math.sin(s * 1.6), 2) / 30);
                case 4 -> 12 + 10 * Math.sin(i * .26 + s * 4);
                case 5 -> 7 + 7 * Math.sin(i * 1.05 + s * 5);
                case 6 -> 18 + 8 * Math.cos((i - 23.5) * .14) + 4 * Math.sin(s * 6);
                default -> 30 * Math.cos((i - 23.5) * .055);
            };
            jet(l, r, x, z, h, act == 3 ? Math.sin(s * 3) * .12 : 0, 0, thin);
        }
        double[][] rings = {{-14, 34, 11}, {0, 0, 17}, {-14, -34, 11}};
        for (int k = 0; k < 3; k++) {                                   // and three rings
            for (int i = 0; i < 14; i++) {
                if ((i + t + k) % thin != 0) {
                    continue;
                }
                double a = i * Math.PI / 7 + (act % 2 == 0 ? s * .5 : 0), rr = rings[k][2], h = in * (act < 2 ? 4 + 3 * Math.sin(s * 4 + k) : act < 5 ? 9 + 7 * Math.sin(s * 3 + k * 2 + i * .45) : k == 1 ? 26 : 14 + 6 * Math.sin(s * 5 + k * 3)), lean = act == 2 || act == 5 ? -.16 : act == 4 ? .14 * Math.sin(s * 2) : 0;
                jet(l, r, LX + rings[k][0] + rr * Math.cos(a), LZ + rings[k][1] + rr * Math.sin(a), h, lean * Math.cos(a), lean * Math.sin(a), thin);
            }
        }
        if (act >= 6 && t % 10 == 0) {                                  // the shots: straight up, and a clap
            double z = LZ + (r.nextInt(5) - 2) * 22;
            for (int i = 0; i < 26; i++) {
                l.addAlwaysVisibleParticle(ParticleTypes.CLOUD, true, LX - 6 + r.nextGaussian() * .3, LY + i * 1.7, z + r.nextGaussian() * .3, 0, .35, 0);
            }
            sound(l, LX, LY, z, SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, 2.2F, .7F);
        }
        if (t % 12 == 0) {
            sound(l, LX, LY, LZ, SoundEvents.PLAYER_SPLASH, 1.2F, .5F + r.nextFloat() * .3F);
        }
    }

    /** A column of water h high, bending by lx, lz for every block of its rise. */
    private static void jet(ClientLevel l, RandomSource r, double x, double z, double h, double lx, double lz, int thin) {
        if (h < 1) {
            return;
        }
        int n = h > 16 ? 3 : 2;
        for (int i = 0; i < n; i++) {
            double y = h * (1 - r.nextDouble() * r.nextDouble()), w = .08 + y * .012;
            l.addAlwaysVisibleParticle(ParticleTypes.CLOUD, true, x + lx * y + r.nextGaussian() * w, LY + y, z + lz * y + r.nextGaussian() * w, lx * .1, y > h * .8 ? -.05 : .12, lz * .1);
        }
        if (r.nextInt(6) == 0) {
            l.addAlwaysVisibleParticle(ParticleTypes.END_ROD, true, x, LY + .4, z, lx * .3, Math.min(1.1, .16 * Math.sqrt(h * 2)), lz * .3);
        }
        l.addParticle(ParticleTypes.SPLASH, x + r.nextGaussian() * .6, LY + .1, z + r.nextGaussian() * .6, 0, .1, 0);
    }

    // ---- the mountain

    private static void fire(ClientLevel l, long now) {
        RandomSource r = l.random;
        int t = (int) (now % 1200);
        if (now % 6 == 0) {
            l.addAlwaysVisibleParticle(ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, true, FX + r.nextGaussian(), FY, FZ + r.nextGaussian(), 0, .08, 0);
        }
        if (t > 300) {
            return;
        }
        if (t % 40 == 0) {
            sound(l, FX, FY, FZ, SoundEvents.GENERIC_EXPLODE.value(), 3.4F, .5F + r.nextFloat() * .15F);
        }
        double push = .5 + .5 * Math.sin(t * .16);
        for (int i = 0; i < 7; i++) {
            double a = r.nextDouble() * Math.PI * 2, w = r.nextDouble() * .16 * (1 + push);
            l.addAlwaysVisibleParticle(ParticleTypes.FLAME, true, FX + r.nextGaussian() * 1.4, FY + r.nextDouble() * 6 * push, FZ + r.nextGaussian() * 1.4, Math.cos(a) * w, .28 + .5 * push * r.nextDouble(), Math.sin(a) * w);
        }
        l.addAlwaysVisibleParticle(ParticleTypes.LAVA, true, FX + r.nextGaussian() * 2, FY + 1, FZ + r.nextGaussian() * 2, 0, 0, 0);
        l.addAlwaysVisibleParticle(ParticleTypes.LAVA, true, FX + r.nextGaussian() * 2, FY + 2 + 6 * push, FZ + r.nextGaussian() * 2, 0, 0, 0);
        double a = r.nextDouble() * Math.PI * 2, d = 5 + r.nextDouble() * 22;   // it runs down into the lagoon
        l.addAlwaysVisibleParticle(d > 24 ? ParticleTypes.CLOUD : ParticleTypes.FLAME, true, FX + Math.cos(a) * d, Math.max(97, FY - d * .95), FZ + Math.sin(a) * d, 0, .04, 0);
    }

    // ---- the wheel

    private static final float[][] HUE = {{1F, .2F, .8F}, {.55F, .3F, 1F}, {.2F, .6F, 1F}, {.2F, 1F, .9F}, {1F, .85F, .2F}, {1F, .4F, .2F}};

    private static void wheel(ClientLevel l, long now) {
        double turn = now * .012;
        for (int i = 0; i < 28; i++) {
            if ((i + now) % 2 != 0) {
                continue;
            }
            double a = i * Math.PI / 14 + turn;
            float[] c = HUE[(int) ((i / 4 + now / 60) % 6)];
            ParticleOptions d = new DustParticleOptions(new Vector3f(c[0], c[1], c[2]), 3.4F);
            for (int s = -1; s <= 1; s += 2) {
                l.addAlwaysVisibleParticle(d, true, WX + s * 4.4, WY + WR * Math.sin(a), WZ + WR * Math.cos(a), 0, 0, 0);
            }
        }
    }
}
