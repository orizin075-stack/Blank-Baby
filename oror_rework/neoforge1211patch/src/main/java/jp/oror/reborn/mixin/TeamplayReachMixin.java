package jp.oror.reborn.mixin;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * (r80, the r78 audit) OROR's group fighting (Teamplay): word of a foe goes to the friends within 24 blocks, sixteen of
 * them (it was 16 blocks and eight: "敵情報の共有対象が最大8体", "味方の探索範囲が16ブロック"); and a flanker goes round the
 * side of the foe it is already on, not the side its entity id's evenness gave it ("左右への回り込みをエンティティIDの偶奇で
 * 決定": half the flankers crossed in front of the foe to reach theirs).
 */
@Mixin(targets = "jp.oror.reborn.Teamplay", remap = false)
public abstract class TeamplayReachMixin {
    @ModifyConstant(method = "coordinate", constant = @Constant(doubleValue = 16.0), remap = false, require = 0)
    private static double oror$reach(double was) {
        return 24.0;
    }

    @ModifyConstant(method = "coordinate", constant = @Constant(longValue = 8L), remap = false, require = 0)
    private static long oror$many(long was) {
        return 16L;
    }

    @Redirect(method = "formation", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Mob;getId()I"), remap = false, require = 0)
    private static int oror$side(Mob m, Mob self, LivingEntity t, double distance) {
        if (t == null) {
            return m.getId();
        }
        Vec3 look = t.getLookAngle();
        Vec3 to = m.position().subtract(t.position());
        // Teamplay.formation sets it beside the foe at (-d.z, d.x) times +1 for an even id, -1 for an odd (d: from the mob
        // to the foe). (r80 debug: worked through, the r80 choice was the wrong way round: a mob on the foe's right was sent
        // to its left, across its face) +1 lies on the mob's own side when look x to is below zero
        return look.x * to.z - look.z * to.x < 0 ? 0 : 1;
    }
}
