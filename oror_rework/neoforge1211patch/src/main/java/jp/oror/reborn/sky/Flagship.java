package jp.oror.reborn.sky;

import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.vehicle.Sbw;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/** (r116, after the flying fortress of the video the user gave: "これらの動画参考に") The capital's own: the villager king's flagship, a fortress on a ball with four wheels, keeps her watch over the great city from the first day; if she is lost another comes after three days. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Flagship {
    private static final long AGAIN = 72000;

    private Flagship() {
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel l = e.getServer().overworld();
        long now = l.getGameTime();
        if (now % 100 != 37 || !Sbw.present()) {
            return;
        }
        for (ServerPlayer p : l.players()) {
            if (p.isSpectator() || !BuildingGuard.inCapital(p.blockPosition(), 32)) {
                continue;
            }
            CitadelSites.Site site = CitadelSites.nearest(p.blockPosition(), 0);
            BlockPos c = site == null ? null : site.center();
            if (c == null || Math.hypot(c.getX() - p.getX(), c.getZ() - p.getZ()) > 260) {
                continue;
            }
            Book b = Book.of(l);
            long next = b.next.getOrDefault(key(c), 0L);
            BlockPos at = p.blockPosition();
            if (next < 0 || now < next || !l.isPositionEntityTicking(at)) {
                continue;
            }
            // she comes over the roofs where he is who sees her first, and takes her round about the middle of the city
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX(), at.getZ());
            SkyShip s = SkyFleet.launch(l, ShipPlan.ROYAL, new Vec3(at.getX() + .5, y + 96, at.getZ() + .5), l.random.nextFloat() * 360, c.atY(Math.max(c.getY(), 64)), null);
            if (s == null) {
                continue;
            }
            s.royal(c);
            b.next.put(key(c), -1L);
            b.setDirty();
            if (next > 0) {
                p.sendSystemMessage(Component.literal("§6【王国】§e新しい空中要塞が王都の空へ上がりました"));
            }
            ShipPlan.LOG.info("SKYSHIP-FLAG {\"at\":\"{}\",\"capital\":\"{}\"}", s.blockPosition().toShortString(), c.toShortString());
        }
    }

    static void lost(ServerLevel l, BlockPos capital) {
        Book b = Book.of(l);
        b.next.put(key(capital), l.getGameTime() + AGAIN);
        b.setDirty();
        for (ServerPlayer p : l.players()) {
            if (p.blockPosition().closerThan(capital, 400)) {
                p.sendSystemMessage(Component.literal("§6【王国】§c王都の空中要塞が落とされました！"));
            }
        }
    }

    private static long key(BlockPos c) {
        return BlockPos.asLong(c.getX(), 0, c.getZ());
    }

    /** For each capital: -1 while her ship is afloat, else when the next comes. */
    static final class Book extends SavedData {
        static final Factory<Book> FACTORY = new Factory<>(Book::new, Book::load, null);
        final Map<Long, Long> next = new HashMap<>();

        static Book of(ServerLevel l) {
            return l.getDataStorage().computeIfAbsent(FACTORY, "oror_flagship");
        }

        static Book load(CompoundTag t, HolderLookup.Provider p) {
            Book b = new Book();
            long[] a = t.getLongArray("Of"), n = t.getLongArray("Next");
            for (int i = 0; i < a.length && i < n.length; i++) {
                b.next.put(a[i], n[i]);
            }
            return b;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            long[] a = new long[next.size()], n = new long[next.size()];
            int i = 0;
            for (var x : next.entrySet()) {
                a[i] = x.getKey();
                n[i++] = x.getValue();
            }
            t.putLongArray("Of", a);
            t.putLongArray("Next", n);
            return t;
        }
    }
}
