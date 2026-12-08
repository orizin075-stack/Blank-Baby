package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r94 debug) A villager's trade share (VillagerRoles.refresh: a mason's +40%, an armourer's...) raised its health without
 * filling it: most of a village stood under a third of its health for good, and so healed and hopped back from every
 * fight every eight seconds (VillagerHeal), its blows and shots broken off. The share now keeps the villager as full as it
 * was before it.
 */
@Mixin(targets = "jp.oror.reborn.VillagerRoles", remap = false)
public abstract class VillagerRoleHealthMixin {
    @Inject(method = "refresh", at = @At("HEAD"), remap = false, require = 0)
    private static void oror$before(Mob m, CallbackInfo ci) {
        jp.oror.reborn.village.VillagerRegen.RATIO.set(new float[]{m.getMaxHealth() > 0F ? m.getHealth() / m.getMaxHealth() : 1F, m.getMaxHealth()});
    }

    @Inject(method = "refresh", at = @At("TAIL"), remap = false, require = 0)
    private static void oror$after(Mob m, CallbackInfo ci) {
        float[] r = jp.oror.reborn.village.VillagerRegen.RATIO.get();
        jp.oror.reborn.village.VillagerRegen.RATIO.remove();
        if (!jp.oror.reborn.village.VillagerRegen.told) {
            jp.oror.reborn.village.VillagerRegen.told = true;
            org.slf4j.LoggerFactory.getLogger("OROR Villagers").info("VILLAGER-ROLE-HEALTH {\"ratio\":{},\"maxBefore\":{},\"maxAfter\":{},\"health\":{}}",
                r == null ? -1 : r[0], r == null ? -1 : r[1], m.getMaxHealth(), m.getHealth());
        }
        if (r != null && m.isAlive() && m.getMaxHealth() > r[1] + 0.01F) {
            m.setHealth(Math.max(m.getHealth(), Math.min(m.getMaxHealth(), r[0] * m.getMaxHealth())));
        }
    }
}
