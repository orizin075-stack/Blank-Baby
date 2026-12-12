package jp.oror.reborn.combat;

import jp.oror.reborn.VillageArms;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.AbstractIllager;
import net.minecraft.world.entity.monster.Pillager;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;

/**
 * (r95, the user: TACZ, TACZ Bandits, Suppression, JEG and the two pillager gun mods "全部 Superb Warfare で代用して") The
 * hostile gunmen those mods made, armed now with Superb Warfare's guns (made as a village gunsmith makes them: loaded,
 * three spare magazines): a pillager two times in five, as Pillager's Gun armed them (a pistol, a submachine gun or a
 * rifle, with the raid's wave or the world's difficulty), and a zombie of the night one time in twenty a pistol, as JEG's
 * "night of the undead" gave them. Not dropped (as the pillager gun mods), once per mob, and only as it first comes into
 * the world (not when its chunk is loaded again). OROR's own combat fires them (MobEquipmentUse: a gun is a gun).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class HostileGuns {
    private static final String TAG = "OrorHostileGun";
    public static int armed;

    private HostileGuns() {
    }

    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() || !(e.getLevel() instanceof ServerLevel sl) || !(e.getEntity() instanceof Mob m) || m.isNoAi()
            || m.getTags().contains(TAG)) {
            return;
        }
        int tier;
        if (m instanceof Pillager) {
            if (sl.random.nextFloat() >= 0.4F) {
                return;
            }
            int hard = sl.getDifficulty().getId();
            tier = Math.min(2, sl.random.nextInt(2) + (hard >= 3 || ((AbstractIllager) m).getCurrentRaid() != null ? 1 : 0));
        } else if (m instanceof Zombie z && !z.isBaby() && sl.isNight() && z.getType() != net.minecraft.world.entity.EntityType.ZOMBIFIED_PIGLIN) {
            if (sl.random.nextFloat() >= 0.05F) {
                return;
            }
            tier = 0;
        } else {
            return;
        }
        m.addTag(TAG);
        ItemStack gun = VillageArms.villageGun(sl, tier);
        if (gun.isEmpty()) {
            return;
        }
        m.setItemSlot(EquipmentSlot.MAINHAND, gun);
        m.setDropChance(EquipmentSlot.MAINHAND, 0F);
        armed++;
    }
}
