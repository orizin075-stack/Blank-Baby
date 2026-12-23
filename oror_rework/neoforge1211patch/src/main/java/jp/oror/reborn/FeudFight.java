package jp.oror.reborn;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.npc.Villager;

/**
 * (r113, the events' check: "争い始めた！" and in a minute not one blow, the two parties standing twenty blocks apart) Two
 * expeditions at feud carry it out. VillageFeuds looks for the rival within eighteen blocks only and leaves the rest to the
 * fighting AI, which lets a villager go for want of a grudge: the parties had met, said so, and stood. Once a second each
 * looks for the nearest of the rival party within forty blocks, goes for him, and at arm's length strikes; those with a
 * gun use it on the way as they would on anyone.
 */
public final class FeudFight {
    private static final double SEE = 40, ARM = 2.8;

    private FeudFight() {
    }

    /** After VillageFeuds.wander, once a second. True if this second was the feud's. */
    public static boolean second(Villager v, ServerLevel level) {
        CompoundTag root = v.getPersistentData();
        if (!root.hasUUID("OrorRival") || root.hasUUID("OrorEngaged") || root.getBoolean("OrorFleeing") || v.isSleeping()) {
            return false;
        }
        java.util.UUID rival = root.getUUID("OrorRival");
        Villager foe = null;
        double best = SEE * SEE;
        for (Villager x : level.getEntitiesOfClass(Villager.class, v.getBoundingBox().inflate(SEE, 12, SEE), Villager::isAlive)) {
            CompoundTag r = x.getPersistentData();
            java.util.UUID party = r.hasUUID("OrorParty") ? r.getUUID("OrorParty") : r.hasUUID("OrorVillage") ? r.getUUID("OrorVillage") : null;
            double d = v.distanceToSqr(x);
            if (rival.equals(party) && d < best) {
                best = d;
                foe = x;
            }
        }
        if (foe == null) {
            return false;
        }
        if (v.getTarget() != foe) {
            v.setTarget(foe);
        }
        VillagerLife.data(v).putString("Task", "遠征隊同士の争い");
        if (best > ARM * ARM) {
            v.getNavigation().moveTo(foe, 0.75);
            return true;
        }
        v.getLookControl().setLookAt(foe, 60F, 60F);
        v.swing(InteractionHand.MAIN_HAND, true);
        var a = v.getAttribute(Attributes.ATTACK_DAMAGE);
        float damage = (float) Math.max(4.0, a == null ? 0 : a.getValue());
        DamageSource by = level.damageSources().mobAttack(v);
        if (foe.hurt(by, damage + level.random.nextFloat() * 3F)) {
            foe.knockback(0.35, v.getX() - foe.getX(), v.getZ() - foe.getZ());
        }
        return true;
    }
}
