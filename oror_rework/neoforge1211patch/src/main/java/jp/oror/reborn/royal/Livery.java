package jp.oror.reborn.royal;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;

/**
 * (r114, the user: "街並みや文化も装備も") The clothes of a castle's man, by his country. What he wears at his feet is a slip of paper that says which: equipment is what the game tells the clients of anyway, and it is drawn by nobody.
 * Looks only: his armour, health and blows are as they were.
 */
public final class Livery {
    private static final String KEY = "OrorCountry";
    private static final List<String> COUNTRIES = List.of("folk_wa", "folk_heian", "folk_kara", "folk_sand", "folk_terra", "folk_snow", "folk_jungle", "folk_end", "folk_night");
    private static final Map<String, ResourceLocation> SKINS = new HashMap<>();

    private Livery() {
    }

    /** The realm of the west has the clothes they always had. */
    public static void put(Mob m, String country) {
        if (!(m instanceof RoyalMob r) || r.role() != RoyalRole.GUARD || !COUNTRIES.contains(country) || !m.getItemBySlot(EquipmentSlot.FEET).isEmpty()) {
            return;
        }
        ItemStack s = new ItemStack(Items.PAPER);
        CompoundTag t = new CompoundTag();
        t.putString(KEY, country);
        s.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
        m.setItemSlot(EquipmentSlot.FEET, s);
        m.setDropChance(EquipmentSlot.FEET, 0F);
    }

    /** "" for one in the realm's own clothes. */
    static String of(LivingEntity m) {
        ItemStack s = m.getItemBySlot(EquipmentSlot.FEET);
        if (!s.is(Items.PAPER)) {
            return "";
        }
        CustomData d = s.get(DataComponents.CUSTOM_DATA);
        String c = d == null ? "" : d.copyTag().getString(KEY);
        return COUNTRIES.contains(c) ? c : "";
    }

    static ResourceLocation skin(String country) {
        return SKINS.computeIfAbsent(country, c -> ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "textures/entity/royal/guard_" + c + ".png"));
    }
}
