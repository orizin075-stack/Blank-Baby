package jp.oror.reborn.raid;

import java.util.HashMap;
import java.util.Map;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

/**
 * (r113, the wild raid on the capital: with six dragons over the town not one guard, gunner or pilot aimed at them) Ice and Fire's dragons are "animals" to the
 * game, no monsters, so the kingdom took them for cattle until they bit. A wild one that is over the capital, that hunts a person or has just hurt one is a foe
 * now (RoyalSovereign.hostile, which the guards, the gun crews and the pilots all ask); a tamed one, a young one or one asleep on its hoard is let be.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class WildFoe {
    private static final Map<EntityType<?>, Boolean> KIND = new HashMap<>();

    private WildFoe() {
    }

    public static boolean dragon(EntityType<?> t) {
        Boolean b = KIND.get(t);
        if (b == null) {
            ResourceLocation id = BuiltInRegistries.ENTITY_TYPE.getKey(t);
            b = id.getNamespace().equals("iceandfire") && id.getPath().endsWith("_dragon");
            synchronized (KIND) {
                KIND.put(t, b);
            }
        }
        return b;
    }

    public static boolean foe(LivingEntity e) {
        if (!dragon(e.getType()) || e.getHealth() <= 0F || !(e instanceof Mob m)) {
            return false;
        }
        if (m.getTags().contains("oror_wildraid")) {
            return true;
        }
        if (m instanceof TamableAnimal t && t.isTame() || m.isBaby()) {
            return false;
        }
        LivingEntity prey = m.getTarget(), bitten = m.getLastHurtMob();
        return prey != null && (prey instanceof Player || RoyalMob.civilian(prey)) || bitten != null && RoyalMob.civilian(bitten) && m.tickCount - m.getLastHurtMobTimestamp() < 200
            || !m.onGround() && BuildingGuard.inCapital(m.blockPosition(), 8);
    }

    /** A slain dragon lies where it fell and still says it is alive: those who fought it turn to the next (they shot at the body for ever). */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void slain(LivingDeathEvent e) {
        if (e.getEntity().level() instanceof ServerLevel l && dragon(e.getEntity().getType())) {
            LivingEntity body = e.getEntity();
            l.getServer().tell(new net.minecraft.server.TickTask(l.getServer().getTickCount() + 1, () -> {
                for (Mob m : l.getEntitiesOfClass(Mob.class, new AABB(body.blockPosition()).inflate(160), x -> x.getTarget() == body)) {
                    m.setTarget(null);
                }
            }));
        }
    }
}
