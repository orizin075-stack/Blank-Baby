package jp.oror.reborn.combat;

import com.atsuishio.superbwarfare.data.gun.GunData;
import com.atsuishio.superbwarfare.data.gun.GunProp;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;

/**
 * (r108, debug) A monster HostileGuns armed (a loaded Superb Warfare gun and three spare magazines, not dropped) ran dry in
 * a long fight and then stood about: Epic Fight's melee is taken from a mob holding a gun (GunHolders), and an empty gun
 * fires nothing (BehaveTest's gun lanes, guns without rounds: no shot and no blow in 300 ticks, no goal running). Its spare
 * rounds come back as a skeleton's arrows never run out; it still reloads, magazine by magazine. Only for the guns
 * HostileGuns gave (tagged, never dropped), so no gun with endless rounds reaches a player.
 */
final class HostileGunAmmo {
    static final String TAG = "OrorHostileGun";
    static int refilled;

    private HostileGunAmmo() {
    }

    static void keep(Mob m, ItemStack held) {
        if (!m.getTags().contains(TAG)) {
            return;
        }
        try {
            GunData gun = GunData.from(held);
            int magazine = Math.max(1, (Integer) gun.get(GunProp.MAGAZINE));
            if (gun.virtualAmmo.get() < magazine) {
                gun.virtualAmmo.set(magazine * 3);
                refilled++;
            }
        } catch (RuntimeException | LinkageError ignored) {
            // not a gun Superb Warfare can read: left as it is
        }
    }
}
