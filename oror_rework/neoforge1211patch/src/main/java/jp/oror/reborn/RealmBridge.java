package jp.oror.reborn;

import java.util.Collection;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** (r113) What the growing places (realm/Realms) need of the villages' own books, which are this package's. */
public final class RealmBridge {
    private RealmBridge() {
    }

    public static Collection<VillageLedger.Village> villages(ServerLevel level) {
        return VillageLedger.get(level).villages.values();
    }

    public static VillageLedger.Village village(ServerLevel level, UUID id) {
        return id == null ? null : VillageLedger.get(level).villages.get(id);
    }

    public static UUID register(ServerLevel level, BlockPos center) {
        return VillageLedger.get(level).register(center).id;
    }

    public static UUID villageOf(Villager v) {
        VillageLedger.Village own = VillageLedger.of(v);
        return own == null ? null : own.id;
    }

    /** A village the world made as a kingdom already. */
    public static boolean madeKingdom(ServerLevel level, UUID id) {
        VillageLedger.Village v = village(level, id);
        return v != null && VillageProgress.get(level).of(v).kingdom;
    }

    public static String name(ServerLevel level, UUID id) {
        VillageLedger.Village v = village(level, id);
        return v == null ? "名もない村" : VillageProgress.get(level).of(v).name();
    }

    public static void tell(ServerLevel level, UUID id, String text, boolean everyone) {
        VillageLedger.Village v = village(level, id);
        if (v != null) {
            VillageProgress.announce(level, v, text, everyone);
        }
    }

    /** The village's development (its expeditions, guns, vehicles go by it) follows what it has built. */
    public static void stage(ServerLevel level, UUID id, int stage, boolean kingdom) {
        VillageLedger.Village v = village(level, id);
        if (v == null) {
            return;
        }
        VillageProgress db = VillageProgress.get(level);
        VillageProgress.Record r = db.of(v);
        r.stage = Math.max(r.stage, stage);
        r.kingdom |= kingdom;
        db.setDirty();
    }

    /** The gunsmiths' house stands: guns are made here from now on. */
    public static void gunsmiths(ServerLevel level, UUID id) {
        VillageLedger.Village v = village(level, id);
        if (v != null && VillageArms.present()) {
            VillageProgress db = VillageProgress.get(level);
            db.of(v).guns = true;
            db.setDirty();
        }
    }

    public static int gunsMade(ServerLevel level, UUID id) {
        VillageLedger.Village v = village(level, id);
        return v == null ? 0 : VillageProgress.get(level).of(v).gunsMade;
    }

    /** Whether he has a gun, in his hand or in his pocket; and how many rounds he has fired. */
    public static boolean hasGun(Villager v) {
        return VillageArms.armed(v);
    }

    /**
     * (VillageGunReachMixin) He has a gun and nothing else to see to: one called to the village's tank, its aircraft or its caravan goes there and does not stop for every shot on the way.
     * Asked every tick, his pockets are gone through every two seconds.
     */
    public static boolean fights(Villager v) {
        net.minecraft.nbt.CompoundTag d = VillagerLife.data(v);
        if ((v.tickCount + v.getId()) % 40 == 0 || !d.contains("Gunner")) {
            d.putBoolean("Gunner", !v.isBaby() && (hasGun(v) || v.getPersistentData().contains("OrorHolsteredGun")));    // (in his hand, his pocket, or at his belt while he has a blade out: Sidearm)
        }
        return d.getBoolean("Gunner") && !d.contains("Sortie") && !d.contains("Flight") && !d.contains("Trip");
    }

    /** For the checks: his trade, what he is about, and how he stands to a foe. */
    public static String about(Villager v, net.minecraft.world.entity.Entity foe) {
        net.minecraft.nbt.CompoundTag d = VillagerLife.data(v), m = MobMind.data(v);
        return v.getVillagerData().getProfession().name() + (VillageAI.strong(v) ? "*" : "") + " " + net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(v.getMainHandItem().getItem()).getPath() + " fights=" + fights(v)
            + " target=" + (v.getTarget() == null ? "-" : v.getTarget().getType().toShortString()) + (foe == null ? "" : " off " + (int) v.distanceTo(foe) + (v.hasLineOfSight(foe) ? " seen" : " unseen"))
            + " hp " + (int) v.getHealth() + "/" + (int) v.getMaxHealth() + " task " + d.getString("Task") + (VillageAI.fleeing(v) ? " fleeing" : "") + (m.getString("EquipmentError").isEmpty() ? "" : " error " + m.getString("EquipmentError"))
            + " shots " + shots(v);
    }

    public static int shots(Villager v) {
        return MobMind.data(v).getInt("GunShots");
    }

    /** (r113) A gun made in the gunsmiths' own house, for a grown villager of the village without one: its name, or null. */
    public static String smith(ServerLevel level, UUID id, BlockPos at, String[] kinds) {
        VillageLedger.Village v = village(level, id);
        if (v == null || !VillageArms.present()) {
            return null;
        }
        Villager who = level.getEntitiesOfClass(Villager.class, new net.minecraft.world.phys.AABB(at).inflate(96, 32, 96),
                x -> x.isAlive() && !x.isBaby() && VillageLedger.of(x) == v && !VillageArms.armed(x) && !x.getPersistentData().getBoolean("OrorWanderer"))
            .stream().max(java.util.Comparator.comparingInt((Villager x) -> VillageAI.strong(x) ? 1 : 0).thenComparingInt(VillageExpeditions::power)).orElse(null);
        ItemStack gun = who == null ? ItemStack.EMPTY : gun(level, kinds);
        if (gun.isEmpty()) {
            return null;
        }
        String name = gun.getHoverName().getString();
        VillageProgress db = VillageProgress.get(level);
        VillageProgress.Record r = db.of(v);
        ItemStack rest = who.getInventory().addItem(gun);
        if (!rest.isEmpty()) {
            db.deliver(r, List.of(rest), level.registryAccess());
        }
        r.guns = true;
        r.gunsMade++;
        db.setDirty();
        VillageProgress.announce(level, v, "銃工房で「" + name + "」を製作し、" + who.getName().getString() + "に持たせました", false);
        return name;
    }

    public static void deliver(ServerLevel level, UUID id, List<ItemStack> goods) {
        VillageLedger.Village v = village(level, id);
        if (v != null) {
            VillageProgress db = VillageProgress.get(level);
            db.deliver(db.of(v), goods, level.registryAccess());
        }
    }

    public static ItemStack gun(ServerLevel level, String id, int rounds) {
        return VillageArms.gun(id, rounds);
    }

    /** One of those, of them that there are; else any of the common ones. */
    public static ItemStack gun(ServerLevel level, String[] kinds) {
        if (!VillageArms.present()) {
            return ItemStack.EMPTY;
        }
        ItemStack g = VillageArms.of(level, kinds);
        return g.isEmpty() ? VillageArms.gun(level, 2) : g;
    }

    public static ItemStack gun(ServerLevel level, int tier) {
        return VillageArms.present() ? VillageArms.gun(level, tier) : ItemStack.EMPTY;
    }

    /** Stone and wood lying in the village's chests beyond a stack and a half go to the builders; returns what they are worth in blocks. */
    public static int surplus(ServerLevel level, UUID id) {
        VillageWork.Survey s = id == null ? null : VillageWork.cached(id);
        if (s == null || village(level, id) == null) {
            return 0;
        }
        int have = 0;
        List<Container> boxes = VillageExpeditions.chests(level, s);
        for (Container c : boxes) {
            for (int i = 0; i < c.getContainerSize(); i++) {
                have += worth(c.getItem(i)) > 0 ? c.getItem(i).getCount() : 0;
            }
        }
        int take = Math.min(64, have - 96), got = 0;
        for (Container c : boxes) {
            for (int i = 0; i < c.getContainerSize() && take > 0; i++) {
                ItemStack st = c.getItem(i);
                int w = worth(st);
                if (w > 0) {
                    int n = Math.min(take, st.getCount());
                    st.shrink(n);
                    take -= n;
                    got += n * w;
                    c.setChanged();
                }
            }
        }
        return got;
    }

    private static int worth(ItemStack st) {
        return st.isEmpty() ? 0 : st.is(ItemTags.LOGS) ? 4 : st.is(ItemTags.PLANKS) || st.is(ItemTags.STONE_CRAFTING_MATERIALS) || st.is(ItemTags.STONE_BRICKS)
            || st.is(Items.STONE) || st.is(Items.ANDESITE) || st.is(Items.DIORITE) || st.is(Items.GRANITE) || st.is(Items.TUFF) || st.is(Items.BRICKS) ? 1 : 0;
    }
}
