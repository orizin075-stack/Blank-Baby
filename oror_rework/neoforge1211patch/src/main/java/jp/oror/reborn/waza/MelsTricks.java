package jp.oror.reborn.waza;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;

/**
 * (r113, the user: "一気に剣複数生やして無差別斬撃とか槍の時間差連続刺突とか色々ね ほかにもびっくりギミックいっぱいに") What Mels's own surprises
 * (waza_extra.json, mels_25 to mels_36) do with its body while they run; their shapes are client/MelsShape's, their blows the
 * book's own (WazaActs.meleeSweep), of the same strength as its other techniques of their tier.
 */
final class MelsTricks {
    static final int SAW = 29, HAMMER = 32, DECOYS = 34;

    private MelsTricks() {
    }

    static void during(WazaEngine.Cast c, int a) {
        if (!c.w.character().equals("mels") || c.w.n() <= 24) {
            return;
        }
        Mob b = c.b;
        LivingEntity t = c.target;
        switch (c.w.n()) {
            case SAW -> {
                // it runs along the ground as a saw, turning on its enemy again after each pass
                if (a % 5 == 0 && t != null && t.isAlive()) {
                    Vec3 d = t.position().subtract(b.position()).multiply(1, 0, 1);
                    if (d.lengthSqr() > 0.6) {
                        c.dir = d.normalize();
                    }
                }
                Vec3 to = b.position().add(c.dir.scale(0.8));
                if (WazaActs.valid(b, to) != null) {
                    b.setDeltaMovement(c.dir.x * 0.62, Math.min(0.1, b.getDeltaMovement().y), c.dir.z * 0.62);
                    b.hurtMarked = true;
                }
            }
            case HAMMER -> {
                // up over its enemy, and down with all its weight as the hammer lands
                int land = c.w.hits()[0];
                if (a == 0) {
                    Vec3 d = t == null ? Vec3.ZERO : t.position().subtract(b.position()).multiply(1, 0, 1);
                    double far = Math.min(d.length(), 6);
                    Vec3 v = d.lengthSqr() < 1e-4 ? Vec3.ZERO : d.normalize().scale(far / land * 0.9);
                    b.setDeltaMovement(v.x, 0.72, v.z);
                    b.hurtMarked = true;
                } else if (a == land - 2) {
                    b.setDeltaMovement(b.getDeltaMovement().x * 0.3, -1.4, b.getDeltaMovement().z * 0.3);
                    b.hurtMarked = true;
                    b.fallDistance = 0;
                }
            }
            case DECOYS -> {
                // while the eye is on the false ones, the true one (the one with a core) is behind its enemy
                if (a == 0 && t != null && t.isAlive()) {
                    Vec3 look = t.getLookAngle().multiply(1, 0, 1);
                    Vec3 back = t.position().subtract((look.lengthSqr() < 1e-4 ? c.dir : look.normalize()).scale(1.6 + b.getBbWidth()));
                    Vec3 ok = WazaActs.valid(b, back);
                    if (ok != null && b.position().distanceTo(ok) < 16) {
                        b.teleportTo(ok.x, ok.y, ok.z);
                        ((ServerLevel) b.level()).playSound(null, ok.x, ok.y, ok.z, SoundEvents.ILLUSIONER_MIRROR_MOVE, SoundSource.HOSTILE, 1F, 1.4F);
                    }
                }
            }
            default -> {
            }
        }
    }
}
