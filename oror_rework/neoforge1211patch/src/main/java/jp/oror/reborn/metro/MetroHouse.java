package jp.oror.reborn.metro;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;

/** (r121) A house of the city in its own measure, as it was drawn: its front to the south, its middle at nought. The plan tells one place of it and which way it was turned; from there every other place is known. */
record MetroHouse(int turn, int x, int y, int z) {
    /** That mark of the plan is the house's own place lx, ly, lz. */
    static MetroHouse of(MetroPlan plan, String mark, int lx, int ly, int lz) {
        int[] m = plan.mark(mark);
        if (m == null) {
            return null;
        }
        double[] q = turned(lx, lz, m[0]);
        return new MetroHouse(m[0], m[1] - (int) q[0], m[2] - ly, m[3] - (int) q[1]);
    }

    private static double[] turned(double x, double z, int t) {
        return switch (t & 3) {
            case 1 -> new double[] {-z, x};
            case 2 -> new double[] {-x, -z};
            case 3 -> new double[] {z, -x};
            default -> new double[] {x, z};
        };
    }

    /** From the house's measure (0 the middle of its middle block) into the world. */
    Vec3 out(double lx, double ly, double lz) {
        double[] q = turned(lx, lz, this.turn);
        return new Vec3(this.x + .5 + q[0], this.y + ly, this.z + .5 + q[1]);
    }

    BlockPos block(int lx, int ly, int lz) {
        return BlockPos.containing(out(lx, ly + .5, lz));
    }

    /** And from the world into the house's measure. */
    Vec3 in(Vec3 p) {
        double a = p.x - this.x - .5, b = p.z - this.z - .5;
        double[] q = turned(a, b, 4 - this.turn & 3);
        return new Vec3(q[0], p.y - this.y, q[1]);
    }

    /** Which way one looks who looks to the house's own north. */
    float north() {
        return 180 + this.turn * 90;
    }

    // ---- what every game of the city does

    static MetroPlan plan(ServerLevel l) {
        return l.getChunkSource().getGenerator() instanceof MetroGenerator g ? g.plan() : null;
    }

    static ServerPlayer guest(ServerLevel l, java.util.UUID id) {
        ServerPlayer p = l.getServer().getPlayerList().getPlayer(id);
        return p == null || p.level() != l || !p.isAlive() ? null : p;
    }

    static CompoundTag file(ServerLevel l, java.util.UUID id) {
        return MetroLaw.of(l).file(id);
    }

    static CompoundTag city(ServerLevel l) {
        return MetroLaw.of(l).file(MetroLife.CITY);
    }

    static void kept(ServerLevel l) {
        MetroLaw.of(l).setDirty();
    }

    static void bar(ServerPlayer p, String s) {
        if (p != null) {
            p.displayClientMessage(Component.literal(s), true);
        }
    }

    static void say(ServerPlayer p, String s) {
        if (p != null) {
            p.sendSystemMessage(Component.literal(s));
        }
    }

    static void all(ServerLevel l, String s) {
        l.players().forEach(p -> p.sendSystemMessage(Component.literal(s)));
    }

    static void title(ServerPlayer p, String big, String small, int stays) {
        if (p != null) {
            p.connection.send(new ClientboundSetTitlesAnimationPacket(4, stays, 10));
            p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
            p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
        }
    }

    static void sound(ServerLevel l, Vec3 at, SoundEvent e, float loud, float pitch) {
        l.playSound(null, at.x, at.y, at.z, e, SoundSource.PLAYERS, loud, pitch);
    }

    static void sound(ServerPlayer p, SoundEvent e, float pitch) {
        if (p != null) {
            p.serverLevel().playSound(null, p.blockPosition(), e, SoundSource.PLAYERS, .8F, pitch);
        }
    }

    static void sparks(ServerLevel l, ParticleOptions k, Vec3 at, int n, double wide, double fast) {
        l.sendParticles(k, at.x, at.y, at.z, n, wide, wide, wide, fast);
    }

    static String time(long ticks) {
        return String.format(java.util.Locale.ROOT, "%d:%02d", Math.max(0, ticks) / 1200, Math.max(0, ticks) / 20 % 60);
    }

    /** Six different days of the city fill an hour: what changes from time to time changes with this. */
    static int shift(ServerLevel l) {
        return (int) (l.getGameTime() / 12000);
    }

    static int day(ServerLevel l) {
        return (int) (l.getServer().overworld().getGameTime() / 24000) + 1;
    }

    /** One more of that today; false when so many have been had already. */
    static boolean daily(ServerLevel l, java.util.UUID id, String what, int most) {
        CompoundTag f = file(l, id);
        int d = day(l), n = f.getInt(what + "Day") == d ? f.getInt(what + "Had") : 0;
        if (n >= most) {
            return false;
        }
        f.putInt(what + "Day", d);
        f.putInt(what + "Had", n + 1);
        kept(l);
        return true;
    }
}
