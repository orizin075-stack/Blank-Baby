package jp.oror.reborn.perf;

import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r110, lighter) OROR's 38 entity tick handlers of the patch, called from one listener per priority instead of
 * each as its own {@code @SubscribeEvent}: the event bus asked every such listener's annotation (a reflective proxy, a map
 * lookup) whether it takes cancelled events, at every call, for every entity, every tick. Same handlers, same priorities,
 * same order within one; a Pre handler that cancels the tick stops the ones after it, as the bus did.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
public final class EntityTickHub {
    private static boolean registered;

    private EntityTickHub() {
    }

    @SubscribeEvent
    public static void setup(FMLCommonSetupEvent ev) {
        ev.enqueueWork(EntityTickHub::register);
    }

    static synchronized void register() {
        if (registered) {
            return;
        }
        registered = true;
        NeoForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, EntityTickEvent.Post.class, EntityTickHub::postNormal);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, false, EntityTickEvent.Post.class, EntityTickHub::postLow);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, EntityTickEvent.Post.class, EntityTickHub::postLowest);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, EntityTickEvent.Pre.class, EntityTickHub::preHighest);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, false, EntityTickEvent.Pre.class, EntityTickHub::preHigh);
        NeoForge.EVENT_BUS.addListener(EventPriority.NORMAL, false, EntityTickEvent.Pre.class, EntityTickHub::preNormal);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, EntityTickEvent.Pre.class, jp.oror.reborn.village.BuildingGuard::flies);
    }

    private static void postNormal(EntityTickEvent.Post e) {
        jp.oror.reborn.GuardGuns.tick(e);
        jp.oror.reborn.GodStrength.tick(e);
        jp.oror.reborn.combat.GunFlank.tick(e);
        jp.oror.reborn.combat.Sides.tick(e);
        jp.oror.reborn.combat.MobStamina.tick(e);
        jp.oror.reborn.combat.MobGuard.tick(e);
        jp.oror.reborn.combat.Sidearm.tick(e);
        jp.oror.reborn.combat.GunHolders.tick(e);
        jp.oror.reborn.combat.Exhaustion.mobTick(e);
        jp.oror.reborn.combat.BrainTargets.close(e);
        jp.oror.reborn.combat.VillagerHeal.tick(e);
        jp.oror.reborn.combat.ChaseNudge.tick(e);
        jp.oror.reborn.combat.MobDodge.tick(e);
        jp.oror.reborn.combat.EfWatch.tick(e);
        jp.oror.reborn.war.HundredWar.afterTick(e);
        jp.oror.reborn.king.KingCinema.tick(e);
        jp.oror.reborn.king.RebelLord.lordTick(e);
        jp.oror.reborn.king.RebelPact.tick(e);
        jp.oror.reborn.king.AzazelArts.tick(e);
        jp.oror.reborn.king.GodSlayer.lift(e);
        jp.oror.reborn.village.VillagerRegen.tick(e);
        jp.oror.reborn.citadel.ThroneSeat.sit(e);
        jp.oror.reborn.vehicle.RoyalPilots.tick(e);
        jp.oror.reborn.vehicle.RoyalPilots.motorPool(e);
        jp.oror.reborn.vehicle.SiegeMounts.tick(e);
        jp.oror.reborn.vehicle.SiegeGunners.tick(e);
        jp.oror.reborn.show.TechniqueShow.Watch.tick(e);
        jp.oror.reborn.raid.Raid.tick(e);
        jp.oror.reborn.combat.CaravanGuards.tick(e);
        jp.oror.reborn.movie.Domains.casters(e);
        jp.oror.reborn.movie.Movies.gods(e);
    }

    private static void postLow(EntityTickEvent.Post e) {
        jp.oror.reborn.waza.WazaEngine.after(e);
    }

    private static void postLowest(EntityTickEvent.Post e) {
        jp.oror.reborn.waza.MelsCastle.unarmed(e);
        jp.oror.reborn.citadel.CapitalLoadTest.entityAfter(e);
    }

    private static void preHighest(EntityTickEvent.Pre e) {
        jp.oror.reborn.raid.KingStand.free(e);
        jp.oror.reborn.waza.MelsCastle.unarmedBefore(e);
        if (e.isCanceled()) {
            return;
        }
        jp.oror.reborn.safety.OwnerlessSwords.tick(e);
        if (e.isCanceled()) {
            return;
        }
        jp.oror.reborn.citadel.CapitalLoadTest.entityBefore(e);
        if (e.isCanceled()) {
            return;
        }
    }

    private static void preHigh(EntityTickEvent.Pre e) {
        jp.oror.reborn.waza.WazaEngine.tick(e);
        if (e.isCanceled()) {
            return;
        }
    }

    private static void preNormal(EntityTickEvent.Pre e) {
        jp.oror.reborn.combat.VillagerHeal.foe(e);
        if (e.isCanceled()) {
            return;
        }
        jp.oror.reborn.combat.ChaseNudge.closeIn(e);
        if (e.isCanceled()) {
            return;
        }
        jp.oror.reborn.war.HundredWar.beforeTick(e);
        if (e.isCanceled()) {
            return;
        }
    }
}
