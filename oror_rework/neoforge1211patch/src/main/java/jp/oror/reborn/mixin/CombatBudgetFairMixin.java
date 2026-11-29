package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r80, the r78 audit: "戦闘していない生存モブもグループ分けに影響", "家畜が増えても戦闘判断が遅延し得る", "処理順序によって判断
 * 機会が偏る", "公平な待ち行列がない") OROR's fighting AI's budget per tick (COMBAT_BUDGET decisions a tick): the mobs are
 * split into turns by those that are fighting (a target set, a mob of a kind that fights), not by every living mob (a
 * herd of cows put every fighter's turn further off); and a mob refused for the tick's budget being spent goes first in
 * the next tick (its turn is not lost to the order mobs tick in).
 */
@Mixin(targets = "jp.oror.reborn.CombatBudget", remap = false)
public abstract class CombatBudgetFairMixin {
    @Inject(method = "take", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$fair(Mob m, ServerLevel level, CallbackInfoReturnable<Boolean> cir) {
        // (the logic outside the mixin package: a class nested in a mixin cannot be loaded, CI crashed at the first tick)
        cir.setReturnValue(jp.oror.reborn.combat.BudgetFair.take(m, level));
    }
}
