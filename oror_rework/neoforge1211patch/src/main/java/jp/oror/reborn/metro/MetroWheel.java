package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;

/** (r118) The great wheel of the City that Never Sleeps turns: twenty-eight cabins of glass, one turn in three minutes, while anybody is near enough to see it; and one may get in, and see the whole city from its top. */
final class MetroWheel {
    // (tools/capitals: VS.wheel stands at 236, 96, 14; its middle is 74 over the street)
    private static final double X = 236.5, Y = 169.4, Z = 14.5, R = 66;
    private static final int N = 28, TURN = 3600, STEP = 10;
    private static final List<Entity[]> CABINS = new ArrayList<>();
    /** Who rides, on what, since when. */
    private static final Map<UUID, Seat> SEATS = new HashMap<>();

    private record Seat(Entity on, int cabin, long since) {
    }

    private MetroWheel() {
    }

    private static double angle(int i, long now) {
        return i * Math.PI * 2 / N + now % TURN * Math.PI * 2 / TURN;
    }

    static void tick(ServerLevel l, Metro m) {
        long now = l.getGameTime();
        if (m != Metro.JACKPOT || now % STEP != 0) {
            return;
        }
        boolean near = l.players().stream().anyMatch(p -> p.distanceToSqr(X, Y, Z) < 200 * 200);
        CABINS.removeIf(c -> {
            boolean gone = c[0].isRemoved() || c[1].isRemoved();
            if (gone) {
                for (Entity e : c) {
                    e.discard();
                }
            }
            return gone;
        });
        if (!near || CABINS.size() != 0 && CABINS.size() < N) {
            CABINS.forEach(c -> {
                for (Entity e : c) {
                    e.discard();
                }
            });
            CABINS.clear();
        }
        if (near && CABINS.isEmpty() && l.isLoaded(net.minecraft.core.BlockPos.containing(X, 100, Z))) {
            for (int i = 0; i < N; i++) {
                double a = angle(i, now), y = Y + R * Math.sin(a), z = Z + R * Math.cos(a);
                CABINS.add(new Entity[] {cabin(l, i % 2 == 0 ? "light_blue_stained_glass" : "magenta_stained_glass", -2.2F, -2.2F, -2.2F, 4.4F, 4.2F, 4.4F, y, z), cabin(l, "white_concrete", -2.4F, -2.5F, -2.4F, 4.8F, .3F, 4.8F, y, z), cabin(l, "sea_lantern", -1.2F, 1.9F, -1.2F, 2.4F, .4F, 2.4F, y, z)});
            }
        }
        for (int i = 0; i < CABINS.size(); i++) {                       // (where it will be by the time the client has drawn it there)
            double a = angle(i, now + STEP), y = Y + R * Math.sin(a), z = Z + R * Math.cos(a);
            for (Entity e : CABINS.get(i)) {
                e.setPos(X, y, z);
            }
        }
        SEATS.entrySet().removeIf(s -> {
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(s.getKey());
            Seat q = s.getValue();
            boolean over = p == null || p.getVehicle() != q.on || now - q.since >= TURN;
            if (over) {
                q.on.discard();
                if (p != null && p.level() == l) {
                    p.stopRiding();
                    if (now - q.since >= TURN) {
                        p.teleportTo(X - 22, 97.1, Z);
                        p.displayClientMessage(Component.literal("§d一周、おつかれさまでした"), true);
                    } else {
                        p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 400, 0, false, false));
                    }
                    p.fallDistance = 0;
                }
                return true;
            }
            double a = angle(q.cabin, now + STEP);
            q.on.setPos(X, Y - 2.1 + R * Math.sin(a), Z + R * Math.cos(a));
            if (now - q.since == TURN / 2 / STEP * STEP) {
                p.displayClientMessage(Component.literal("§dいちばん高いところ――不夜賭都が、すべて足もとに"), true);
                l.playSound(null, p.blockPosition(), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, 1F, 1.2F);
            }
            return false;
        });
    }

    private static Entity cabin(ServerLevel l, String block, float x, float y, float z, float w, float h, float d, double at, double az) {
        return MetroTaboo.show(l, MetroTaboo.block(block, x, y, z, w, h, d, 4).replace("teleport_duration:20", "teleport_duration:" + STEP), X, at, az);
    }

    /** Into the cabin that comes to the foot of the wheel next. */
    static void board(ServerPlayer p, ServerLevel l) {
        if (p.isPassenger() || CABINS.isEmpty()) {
            return;
        }
        long now = l.getGameTime();
        int best = 0;
        double low = 9;
        for (int i = 0; i < N; i++) {
            double s = Math.sin(angle(i, now + STEP));
            if (s < low && Math.cos(angle(i, now + STEP)) <= .02) {
                low = s;
                best = i;
            }
        }
        double a = angle(best, now + STEP);
        Entity seat = MetroTaboo.show(l, "{id:\"minecraft:item_display\",teleport_duration:" + STEP + ",view_range:0f}", X, Y - 2.1 + R * Math.sin(a), Z + R * Math.cos(a));
        if (seat != null && p.startRiding(seat, true)) {
            SEATS.put(p.getUUID(), new Seat(seat, best, now / STEP * STEP));
            p.displayClientMessage(Component.literal("§d大観覧車、一周3分　§7しゃがむと途中で降りられます（ゆっくり落ちます）"), true);
            l.playSound(null, p.blockPosition(), SoundEvents.IRON_DOOR_CLOSE, SoundSource.PLAYERS, 1F, 1.2F);
        }
    }
}
