package jp.oror.reborn.realm;

import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/**
 * (r116, the user: "どういうもの作って動かすかも調整お願い") What has come against a place of late, out of the air and over the ground: a kingdom that dragons have been at makes what flies and what shoots upward, one that armies have been
 * at makes tanks. Half of it is forgotten in a day.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class Needs {
    private Needs() {
    }

    @SubscribeEvent
    public static void hurt(LivingDamageEvent.Post e) {
        LivingEntity x = e.getEntity();
        if (!(x.level() instanceof ServerLevel l) || !(e.getSource().getEntity() instanceof LivingEntity by) || by == x || by instanceof Player) {
            return;
        }
        boolean folk = RoyalMob.civilian(x) || x.getPersistentData().hasUUID(Realms.KEY) || x instanceof Raider;
        if (!folk) {
            return;
        }
        Realm r = Realms.get(l).at(x.blockPosition());
        if (r == null || r.dark != x instanceof Raider || by.getPersistentData().hasUUID(Realms.KEY) && by.getPersistentData().getUUID(Realms.KEY).equals(r.id)) {
            return;
        }
        double n = Math.min(4, 0.5 + e.getNewDamage() / 20);
        if (flies(l, by)) {
            r.sky = Math.min(200, r.sky + n);
        } else {
            r.ground = Math.min(200, r.ground + n);
        }
    }

    static boolean flies(ServerLevel l, LivingEntity x) {
        return !x.onGround() && x.getY() > l.getHeight(Heightmap.Types.MOTION_BLOCKING, x.getBlockX(), x.getBlockZ()) + 4;
    }

    /** Once a second. */
    static void fade(Realm r) {
        r.sky *= 0.99942;                                               // (half in twenty minutes)
        r.ground *= 0.99942;
    }

    /** Whether the next machine is one that flies: what is shortest of its number, the more so the more has come that way. */
    static boolean air(Realm r, long ground, long air) {
        double all = r.sky + r.ground + 8, s = 0.3 + r.sky / all, g = 0.4 + r.ground / all;
        double a = air >= helis(r) ? -1 : (1 - air / (double) helis(r)) * s, t = ground >= tanks(r) ? -1 : (1 - ground / (double) tanks(r)) * g;
        return a > t;
    }

    /** One more than they would have in peace, of what they are pressed by. */
    static int tanks(Realm r) {
        return Arsenal.tanks(r) + (r.ground > 60 && r.stage() >= 4 ? 1 : 0);
    }

    static int helis(Realm r) {
        return Arsenal.helis(r) + (r.sky > 60 && r.stage() >= 4 && !r.dark ? 1 : 0);
    }
}
