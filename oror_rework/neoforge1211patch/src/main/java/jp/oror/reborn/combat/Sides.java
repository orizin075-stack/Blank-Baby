package jp.oror.reborn.combat;

import java.util.UUID;
import jp.oror.reborn.king.RebelPact;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.Brain;
import net.minecraft.world.entity.ai.behavior.EntityTracker;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.MemoryStatus;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r79, the r78 audit: "全AIで共通の敵対判定を使用する", "敵対記憶・移動目標・攻撃対象を同期する") One answer to "are these
 * two on the same side", for every AI of OROR's and any other mod's that sets a mob's target: a team (vanilla's and any mod's
 * isAlliedTo, both ways), an owner and what it owns (a tamed beast, a summon, a contracted ally), the village's folk among
 * themselves, the kingdom's people and the village's, a caster and its summons (Casters.summoner), and the rebels' allies with
 * one another and with the friend they serve. The rebels' allies are one band: two players' hired allies stand together, as
 * both stand against the king.
 * <p>
 * With it: no mob is given one of its own side for a target (whatever gave it), unless a player of its own side has just
 * struck it; and twice a second a mob whose target has come to be on its side (a pact made in the fight, an owner changed)
 * lets it go, with its brain's anger, attack and walk memories of it (a piglin's ANGRY_AT stayed ten minutes before).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Sides {
    private Sides() {
    }

    public static boolean friends(LivingEntity a, LivingEntity b) {
        return why(a, b) != null;
    }

    /** Why the two are on one side (for the log), or null. */
    /** For the traces: why the two are one side, or null. */
    public static String reason(LivingEntity a, LivingEntity b) {
        return why(a, b);
    }

    static String why(LivingEntity a, LivingEntity b) {
        if (a == null || b == null) {
            return null;
        }
        if (a == b) {
            return "self";
        }
        if (jp.oror.reborn.metro.MetroLife.watchman(a) || jp.oror.reborn.metro.MetroLife.watchman(b)) {     // (r118) the watch of the great cities: of the guards' make, but neither the kingdom's nor its friends'
            return jp.oror.reborn.metro.MetroLife.citizen(a) && jp.oror.reborn.metro.MetroLife.citizen(b) ? "city" : null;
        }
        if (a.isAlliedTo(b) || b.isAlliedTo(a)) {
            return "allied";
        }
        if (owns(a, b) || owns(b, a)) {
            return "owned";
        }
        if (b instanceof Mob mb && MobDodge.friendly(a, mb) || a instanceof Mob ma && MobDodge.friendly(b, ma)) {
            return "folk";
        }
        // a caster and what it summoned (Casters.ally's own wider answer, "not his foe" for Azazel and the gods, is no
        // friendship: it would take from Azazel the target he was set on, and the rebels' lord the king)
        if (jp.oror.reborn.waza.Casters.summoner(b) == a.getId() || jp.oror.reborn.waza.Casters.summoner(a) == b.getId()) {
            return "summoned";
        }
        if (caravan(a, b)) {
            return "caravan";
        }
        if (a instanceof jp.oror.reborn.royal.RoyalMob && village(b) || b instanceof jp.oror.reborn.royal.RoyalMob && village(a)) {
            return "kingdom";
        }
        boolean ra = a.getPersistentData().getBoolean(RebelPact.ALLY), rb = b.getPersistentData().getBoolean(RebelPact.ALLY);
        if (ra && rb && !feuding(a, b)) {
            return "rebels";
        }
        return ra && serves(a, b) || rb && serves(b, a) ? "serves" : null;
    }

    private static int logged, loggedFolk;

    private static void log(String what, Mob m, LivingEntity t) {
        boolean folk = m instanceof net.minecraft.world.entity.npc.AbstractVillager;
        if (folk ? loggedFolk++ < 300 : logged++ < 60) {
            System.out.println("[OROR_SIDES] " + what + " " + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()) + " -> "
                + net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(t.getType()) + ": " + why(m, t) + " ids " + m.getId() + "/" + t.getId()
                + " t=" + m.level().getGameTime());
        }
    }

    /**
     * (r80, the r78 audit: "異なる契約者の反乱軍を一律に味方扱い") Two players' hired allies stand together against the king, as
     * their friends do, unless those two players are at each other (one struck the other in the last thirty seconds):
     * then each band fights for its own.
     */
    static boolean feuding(LivingEntity a, LivingEntity b) {
        UUID oa = RebelPact.ownerOf(a), ob = RebelPact.ownerOf(b);
        if (oa == null || ob == null || oa.equals(ob)) {
            return false;
        }
        Player pa = a.level().getPlayerByUUID(oa), pb = a.level().getPlayerByUUID(ob);
        return pa != null && pb != null && (struck(pa, pb) || struck(pb, pa));
    }

    private static boolean struck(Player victim, Player by) {
        return victim.getLastHurtByMob() == by && victim.tickCount - victim.getLastHurtByMobTimestamp() < 600;
    }

    /** (r118, the events' check: a llama's spit meant for another struck a guard, and all six guards were after their own llamas instead of the one who had struck the merchant) Merchants, guards and beasts of one caravan. */
    private static boolean caravan(LivingEntity a, LivingEntity b) {
        return (a instanceof net.minecraft.world.entity.animal.horse.Llama || b instanceof net.minecraft.world.entity.animal.horse.Llama || village(a) && village(b))
            && a.getPersistentData().hasUUID("OrorCaravan") && b.getPersistentData().hasUUID("OrorCaravan") && a.getPersistentData().getUUID("OrorCaravan").equals(b.getPersistentData().getUUID("OrorCaravan"));
    }

    private static boolean village(LivingEntity e) {
        return e instanceof net.minecraft.world.entity.npc.AbstractVillager || e instanceof net.minecraft.world.entity.animal.IronGolem;
    }

    private static boolean owns(LivingEntity owner, LivingEntity owned) {
        if (owned instanceof OwnableEntity o && o.getOwnerUUID() != null && o.getOwnerUUID().equals(owner.getUUID())) {
            return true;
        }
        UUID rebelOwner = RebelPact.ownerOf(owned);
        return rebelOwner != null && rebelOwner.equals(owner.getUUID());
    }

    private static boolean serves(LivingEntity ally, LivingEntity other) {
        return other instanceof Player p && (other.getUUID().equals(RebelPact.ownerOf(ally)) || RebelPact.friend(p));
    }

    /** A player of the mob's own side who has just struck it may be answered. */
    private static boolean provoked(Mob m, LivingEntity t) {
        return t instanceof Player && m.getLastHurtByMob() == t && m.tickCount - m.getLastHurtByMobTimestamp() < 100;
    }

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void target(LivingChangeTargetEvent e) {
        LivingEntity t = e.getNewAboutToBeSetTarget();
        if (t == null || e.isCanceled() || !(e.getEntity() instanceof Mob m) || m.level().isClientSide) {
            return;
        }
        if (friends(m, t) && !provoked(m, t)) {
            e.setCanceled(true);
            COUNT[0]++;
            log("refused", m, t);
        }
    }

    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof Mob m) || m.level().isClientSide || (m.tickCount + m.getId()) % 10 != 0) {
            return;
        }
        LivingEntity t = m.getTarget();
        if (t != null && friends(m, t) && !provoked(m, t)) {
            forget(m, t);
            COUNT[1]++;
            log("let go", m, t);
        }
    }

    /** The mob lets go of t: its target, and its brain's anger at, attack on and walk to it; it stops where it was going. */
    public static void forget(Mob m, LivingEntity t) {
        if (m.getTarget() == t) {
            m.setTarget(null);
        }
        Brain<?> b = m.getBrain();
        if (b.checkMemory(MemoryModuleType.ANGRY_AT, MemoryStatus.REGISTERED)
            && b.getMemory(MemoryModuleType.ANGRY_AT).map(u -> u.equals(t.getUUID())).orElse(false)) {
            b.eraseMemory(MemoryModuleType.ANGRY_AT);
        }
        if (b.checkMemory(MemoryModuleType.ATTACK_TARGET, MemoryStatus.REGISTERED)
            && b.getMemory(MemoryModuleType.ATTACK_TARGET).map(x -> x == t).orElse(false)) {
            b.eraseMemory(MemoryModuleType.ATTACK_TARGET);
        }
        if (b.checkMemory(MemoryModuleType.WALK_TARGET, MemoryStatus.REGISTERED)
            && b.getMemory(MemoryModuleType.WALK_TARGET).map(w -> w.getTarget() instanceof EntityTracker et && et.getEntity() == t).orElse(false)) {
            b.eraseMemory(MemoryModuleType.WALK_TARGET);
            m.getNavigation().stop();
        }
    }

    /** For the checks: targets turned away, targets let go. */
    public static final int[] COUNT = new int[2];
}
