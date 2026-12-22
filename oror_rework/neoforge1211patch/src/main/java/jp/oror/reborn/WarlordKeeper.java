package jp.oror.reborn;

import java.util.Comparator;
import java.util.List;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Vindicator;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113) The commander of an illager city or fortress. The headquarters' army tells the village "kill its commander and
 * the invasion stops" (VillageRaids.start, warlordFallen), but the mark it looks for (OrorWarlord) was only in the first,
 * small city and fortress: the great ones the world has built since (royal033) have none, so the hordes could not be
 * stopped at their source. When a player first sets foot in a headquarters, one of its vindicators, the nearest its
 * middle, is made its commander (one is sent for if there is none); once for each headquarters, also in worlds already
 * made. Killed, no other takes its place.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WarlordKeeper {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Village");
    private static final TagKey<Structure> HEADQUARTERS =
        TagKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "illager_headquarters"));

    private WarlordKeeper() {
    }

    /** The headquarters (their first chunk) that have had their commander. */
    static final class Seen extends SavedData {
        final LongOpenHashSet done = new LongOpenHashSet();

        static Seen get(ServerLevel l) {
            return l.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Seen::new, Seen::load, null), "oror_warlords");
        }

        static Seen load(CompoundTag t, HolderLookup.Provider p) {
            Seen s = new Seen();
            for (long k : t.getLongArray("Done")) {
                s.done.add(k);
            }
            return s;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            t.putLongArray("Done", this.done.toLongArray());
            return t;
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 100 != 61) {
            return;
        }
        ServerLevel l = e.getServer().overworld();
        for (ServerPlayer p : List.copyOf(l.players())) {
            if (!p.isSpectator()) {
                visit(l, p);
            }
        }
    }

    static void visit(ServerLevel l, ServerPlayer p) {
        BlockPos at = p.blockPosition();
        if (!l.isLoaded(at)) {
            return;
        }
        StructureStart st = l.structureManager().getStructureWithPieceAt(at, HEADQUARTERS);
        if (st == null || !st.isValid()) {
            return;
        }
        Seen seen = Seen.get(l);
        long key = st.getChunkPos().toLong();
        if (seen.done.contains(key)) {
            return;
        }
        BoundingBox bb = st.getBoundingBox();
        boolean city = bb.getXSpan() > 160;
        BlockPos mid = bb.getCenter();
        AABB box = AABB.of(bb);
        // the old, small headquarters have theirs from the template
        Vindicator w = l.getEntitiesOfClass(Vindicator.class, box, x -> x.isAlive() && x.getPersistentData().getBoolean("OrorWarlord")).stream().findFirst().orElse(null);
        boolean had = w != null;
        if (w == null) {
            // Azazel's general already commands a fortress (RebelLord.court): it is he, as he is
            w = l.getEntitiesOfClass(Vindicator.class, box, x -> x.isAlive() && x.getPersistentData().getBoolean("OrorRebelGeneral")).stream().findFirst().orElse(null);
            if (w != null) {
                w.getPersistentData().putBoolean("OrorWarlord", true);
                had = true;
            }
        }
        if (w == null) {
            w = l.getEntitiesOfClass(Vindicator.class, box, x -> x.isAlive() && !x.isPassenger() && !x.getPersistentData().hasUUID("OrorHorde")).stream()
                .min(Comparator.comparingDouble(x -> x.distanceToSqr(mid.getX(), x.getY(), mid.getZ()))).orElse(null);
        }
        if (w == null) {
            if (!l.isLoaded(mid)) {
                // its middle is not there yet: at the next look
                return;
            }
            w = EntityType.VINDICATOR.create(l);
            if (w == null) {
                return;
            }
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, mid.getX(), mid.getZ());
            w.moveTo(mid.getX() + 0.5, y, mid.getZ() + 0.5, 0F, 0F);
            if (!l.addFreshEntity(w)) {
                return;
            }
        }
        if (!had) {
            w.getPersistentData().putBoolean("OrorWarlord", true);
            MobLevels.set(w, 5);
            w.setCustomName(Component.literal(city ? "§4邪悪な都の将軍" : "§4要塞の隊長"));
            w.setCustomNameVisible(true);
            w.setPersistenceRequired();
            arm(l, w, city);
            w.setHealth(w.getMaxHealth());
        }
        seen.done.add(key);
        seen.setDirty();
        LOG.info("WARLORD {\"city\":{},\"at\":\"{}\",\"appointed\":{}}", city, w.blockPosition().toShortString(), !had);
        Component line = Component.literal("§4この" + (city ? "都" : "砦") + "を率いる将がいる。§c討てば、周りの村々への大軍の侵攻は止まる");
        for (ServerPlayer q : l.players()) {
            if (box.inflate(32).contains(q.position())) {
                q.displayClientMessage(line, false);
            }
        }
    }

    /** As the first headquarters' commanders were armed (tools/mc/structgen.py): a netherite axe, diamond or iron armour. */
    private static void arm(ServerLevel l, Vindicator w, boolean city) {
        var ench = l.registryAccess().registryOrThrow(Registries.ENCHANTMENT);
        ItemStack axe = new ItemStack(Items.NETHERITE_AXE);
        axe.enchant(ench.getHolderOrThrow(Enchantments.SHARPNESS), city ? 6 : 5);
        axe.enchant(ench.getHolderOrThrow(Enchantments.FIRE_ASPECT), 2);
        if (city) {
            axe.enchant(ench.getHolderOrThrow(Enchantments.KNOCKBACK), 1);
        }
        w.setItemSlot(EquipmentSlot.MAINHAND, axe);
        w.setItemSlot(EquipmentSlot.HEAD, new ItemStack(city ? Items.DIAMOND_HELMET : Items.IRON_HELMET));
        w.setItemSlot(EquipmentSlot.CHEST, new ItemStack(city ? Items.DIAMOND_CHESTPLATE : Items.IRON_CHESTPLATE));
        w.setItemSlot(EquipmentSlot.LEGS, new ItemStack(city ? Items.DIAMOND_LEGGINGS : Items.IRON_LEGGINGS));
        w.setItemSlot(EquipmentSlot.FEET, new ItemStack(city ? Items.DIAMOND_BOOTS : Items.IRON_BOOTS));
    }
}
