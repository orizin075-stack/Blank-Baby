package jp.oror.reborn.people;

import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/** (r113) Each of the people an entity type of its own (/summon oror_supreme_bosses:hanaen) and an egg. */
@EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
public final class PeopleRegistry {
    public static final Map<String, EntityType<PersonEntity>> TYPES = new LinkedHashMap<>();
    public static final Map<String, Item> EGGS = new LinkedHashMap<>();

    private PeopleRegistry() {
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path);
    }

    @SubscribeEvent
    public static void register(RegisterEvent e) {
        e.register(Registries.ENTITY_TYPE, h -> {
            for (Folk f : Folk.ALL.values()) {
                EntityType<PersonEntity> t = EntityType.Builder.<PersonEntity>of((type, level) -> new PersonEntity(type, level, f.id()), MobCategory.MISC)
                    .sized(0.6F, f.tall()).eyeHeight(f.tall() * 0.88F).clientTrackingRange(8).updateInterval(3).build("oror_supreme_bosses:" + f.id());
                TYPES.put(f.id(), t);
                h.register(rl(f.id()), t);
            }
        });
        e.register(Registries.ITEM, h -> {
            for (Folk f : Folk.ALL.values()) {
                int c = f.id().hashCode() & 0xFFFFFF, d = f.work().hashCode() * 31 & 0xFFFFFF;
                Item i = new DeferredSpawnEggItem(() -> TYPES.get(f.id()), c, d, new Item.Properties());
                EGGS.put(f.id(), i);
                h.register(rl(f.id() + "_spawn_egg"), i);
            }
        });
    }

    @SubscribeEvent
    public static void attributes(EntityAttributeCreationEvent e) {
        TYPES.values().forEach(t -> e.put(t, PersonEntity.attributes().build()));
    }

    @SubscribeEvent
    public static void tab(BuildCreativeModeTabContentsEvent e) {
        if (e.getTabKey().location().equals(rl("supreme_entities"))) {
            EGGS.values().forEach(e::accept);
        }
    }
}
