package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r94 debug: VILLAGER-HEAL {"health":150,"max":503,"mods":"[profession_health=0.5, mind_growth=3.53]","age":4}) A mob's
 * growth (AdaptiveCombat.growth: its strength as a share more health, damage and speed) raised its health without
 * filling it: every grown mob stood at a fraction of its health from its first ticks, and a villager among them healed
 * and backed off from its first foe instead of fighting (the GameTest's rifleman, half its runs). The growth now keeps
 * the mob as full as it was.
 */
@Mixin(targets = "jp.oror.reborn.AdaptiveCombat", remap = false)
public abstract class MindGrowthHealthMixin {
    @Inject(method = "growth", at = @At("HEAD"), remap = false, require = 0)
    private static void oror$before(Mob m, CallbackInfo ci) {
        jp.oror.reborn.village.VillagerRegen.RATIO.set(new float[]{m.getMaxHealth() > 0F ? m.getHealth() / m.getMaxHealth() : 1F, m.getMaxHealth()});
    }

    @Inject(method = "growth", at = @At("TAIL"), remap = false, require = 0)
    private static void oror$after(Mob m, CallbackInfo ci) {
        float[] r = jp.oror.reborn.village.VillagerRegen.RATIO.get();
        jp.oror.reborn.village.VillagerRegen.RATIO.remove();
        if (r != null && m.isAlive() && m.getMaxHealth() > r[1] + 0.01F) {
            m.setHealth(Math.max(m.getHealth(), Math.min(m.getMaxHealth(), r[0] * m.getMaxHealth())));
            jp.oror.reborn.village.VillagerRegen.grown++;
        }
    }
}
