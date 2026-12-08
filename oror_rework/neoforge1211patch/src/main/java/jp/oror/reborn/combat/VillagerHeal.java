package jp.oror.reborn.combat;

import jp.oror.reborn.MobMind;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * (r66) An armed villager low on health in a fight heals, as every OROR fighter does (AdaptiveCombat: a fifth of its health
 * or twelve times its strength, whichever is less, then not again for eight seconds, with a hop back from its foe). Its
 * heal sits in AdaptiveCombat after the turn the village's fighters take elsewhere (VillageAI) and the one for a mob with
 * a goal of its own for its weapon, so a fighting villager never reached it: it backed off but never healed (GameTest
 * low_health_mob_retreats_during_healing, failing since 052: health 12.0 of 45.3 before and after, healing 0). Same rule,
 * same timer (NextHeal), so a villager the old way reaches is never healed twice.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class VillagerHeal {
    private static int HEAL_LINES;
    private VillagerHeal() {
    }

    private static boolean weapon(net.minecraft.world.item.ItemStack h) {
        if (h.isEmpty()) {
            return false;
        }
        net.minecraft.world.item.Item i = h.getItem();
        if (i instanceof net.minecraft.world.item.SwordItem || i instanceof net.minecraft.world.item.AxeItem
            || i instanceof net.minecraft.world.item.ProjectileWeaponItem || i instanceof net.minecraft.world.item.TridentItem
            || i instanceof net.minecraft.world.item.MaceItem) {
            return true;
        }
        String kind = jp.oror.reborn.MobEquipmentUse.kind(h);
        return kind != null && !kind.isEmpty();
    }

    private static final boolean CI = !System.getProperty("oror.ci", "").isBlank();
    private static int told;

    /** On the CI's server: why a villager low on health was not healed (three times each at most). */
    private static void why(Villager v, String reason) {
        int mine = MobMind.data(v).getInt("OrorNoHealTold");
        if (CI && told < 300 && mine < 3 && v.getHealth() < v.getMaxHealth() * 0.35F) {
            told++;
            MobMind.data(v).putInt("OrorNoHealTold", mine + 1);
            System.out.println("[OROR_TRACE] no-heal id=" + v.getId() + " t=" + v.level().getGameTime() + " " + reason + " hand=" + v.getMainHandItem().getItem()
                + " target=" + (v.getTarget() == null ? "-" : v.getTarget().getType().toShortString()));
        }
    }

    private static final java.util.Map<Villager, LivingEntity> FOE = new java.util.WeakHashMap<>();
    private static final java.util.Map<Villager, Long> FOE_AT = new java.util.WeakHashMap<>();

    /**
     * (r84) Its foe is kept on every tick it has one, before its tick: an armed villager low on health gives its target
     * up to its brain's panic in the first tick it has it, before the look on every fifth tick ever saw it, and backs
     * off past its senses' reach (the GameTest's villager, 10 to 12 blocks off within a second: "no foe", never healed;
     * passing or not as the look's tick fell).
     */
    @SubscribeEvent
    public static void foe(EntityTickEvent.Pre e) {
        if (e.getEntity() instanceof Villager v && v.level() instanceof ServerLevel sl) {
            LivingEntity held = v.getTarget();
            if (held != null && held.isAlive()) {
                FOE.put(v, held);
                FOE_AT.put(v, sl.getGameTime());
            }
        }
    }

    @SubscribeEvent
    public static void tick(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof Villager v) || !(v.level() instanceof ServerLevel sl) || (v.tickCount + v.getId()) % 5 != 0
            || !v.isAlive() || v.isBaby() || !jp.oror.reborn.RebornConfig.SMART_MOBS.get()) {
            return;
        }
        // (r80) one seen with a weapon in hand is armed once, whoever armed it (the village's gear marks only its own: the
        // GameTest's villager, armed by AdaptiveCombat, put its weapon away as it backed off before it was ever seen low and
        // in a fight, and never healed: 12.0 of 45.3 all through)
        if (weapon(v.getMainHandItem())) {
            MobMind.data(v).putBoolean("OrorArmedOnce", true);
        }
        if (// a fighter: armed now, or one of the village's fighters, or armed once (its weapon put away as it backs off)
            v.getMainHandItem().isEmpty() && !jp.oror.reborn.VillageAI.strong(v) && !MobMind.data(v).getBoolean("VillageGeared")
                && !MobMind.data(v).getBoolean("OrorArmedOnce")
            // (r80, the r78 audit) no healing and backing off while it is down: it kneels where it fell
            || MobDown.isDown(v)) {
            why(v, MobDown.isDown(v) ? "down" : "unarmed");
            return;
        }
        // its foe: the one it fights, or the one that just struck it, or the hostile its senses hold (an armed villager
        // that backs off from a husk has given up its target to the panic its brain runs: the GameTest's villager)
        LivingEntity t = v.getTarget();
        if (t == null || !t.isAlive()) {
            t = v.getLastHurtByMob() != null && v.tickCount - v.getLastHurtByMobTimestamp() < 200 ? v.getLastHurtByMob() : null;
        }
        if (t == null || !t.isAlive()) {
            t = v.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.NEAREST_HOSTILE).orElse(null);
        }
        // (r68) or the foe it last had, for ten seconds: a villager that has backed off past its senses' reach (a husk is
        // sensed at eight blocks) still knows whom it backs off from (the GameTest's villager, at 10.1 blocks, never healed)
        long now0 = sl.getGameTime();
        if (t != null && t.isAlive()) {
            FOE.put(v, t);
            FOE_AT.put(v, now0);
        } else if (FOE.get(v) != null && now0 - FOE_AT.getOrDefault(v, 0L) < 200L) {
            t = FOE.get(v);
        }
        if (t == null || !t.isAlive() || t.level() != sl || v.distanceToSqr(t) > 32 * 32) {
            why(v, t == null ? "no foe" : "foe gone or far");
            return;
        }
        CompoundTag n = MobMind.data(v);
        long now = sl.getGameTime();
        double share = MobMind.stance(v).equals("defensive") ? 0.6 : 0.35;
        if (n.getLong("NextHeal") > now || v.getHealth() >= v.getMaxHealth() * share) {
            if (n.getLong("NextHeal") <= now) {
                why(v, "health " + v.getHealth() + " over " + share);
            }
            return;
        }
        if (HEAL_LINES < 20) {
            // (r94 debug) why a villager is short when it heals: its health, its maximum and that maximum's base, its age
            HEAL_LINES++;
            var hp = v.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
            org.slf4j.LoggerFactory.getLogger("OROR Villagers").info("VILLAGER-HEAL {\"health\":{},\"max\":{},\"base\":{},\"mods\":\"{}\",\"age\":{},\"lastHurtBy\":\"{}\",\"foe\":\"{}\"}",
                v.getHealth(), v.getMaxHealth(), hp == null ? -1 : hp.getBaseValue(),
                hp == null ? "" : hp.getModifiers().stream().map(m -> m.id().getPath() + "=" + m.amount() + "/" + m.operation()).toList(),
                v.tickCount, v.getLastHurtByMob() == null ? "-" : v.getLastHurtByMob().getType().toShortString() + "@" + (v.tickCount - v.getLastHurtByMobTimestamp()),
                t.getType().toShortString());
        }
        v.heal((float) Math.min(v.getMaxHealth() * 0.2, 12.0 * MobMind.strength(v)));
        MobMind.practice(v, "healing", 2);
        n.putLong("NextHeal", now + 160L);
        if (v.onGround()) {
            Vec3 away = v.position().subtract(t.position());
            Vec3 hop = new Vec3(away.x, 0, away.z);
            hop = hop.lengthSqr() < 1.0E-4 ? Vec3.ZERO : hop.normalize().scale(0.45);
            v.setDeltaMovement(new Vec3(hop.x, 0.32, hop.z));
        }
        n.putLong("RetreatUntil", now + 32L);
    }
}
