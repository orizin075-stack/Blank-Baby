package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.behavior.AcquirePoi;
import net.minecraft.world.entity.npc.Villager;
import org.apache.commons.lang3.mutable.MutableLong;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r113, the user: "重い") A villager without a bed, a workplace or a meeting place looks for one through every section within 48 blocks, and for a way to the five nearest, every second or two,
 * each of its searches by itself: where a town has more people than beds that never ends (the capital: near a tenth of the server's tick). Out of every player's sight it looks every six to ten
 * seconds instead. One in sight looks as often as ever.
 * <p>(AcquirePoiThrottleMixin and AcquirePoiBackoffMixin put off the finding of a way to what was found; this, the looking itself, which was what was left.)</p>
 */
@Mixin(AcquirePoi.class)
public abstract class PoiSearchRestMixin {
    @Inject(method = "lambda$create$6", at = @At("RETURN"), require = 0)
    private static void oror$rest(CallbackInfoReturnable<Boolean> cir, @Local(argsOnly = true) MutableLong next, @Local(argsOnly = true) PathfinderMob mob, @Local(argsOnly = true) ServerLevel level) {
        if (cir.getReturnValueZ() && mob instanceof Villager && level.getNearestPlayer(mob, 48) == null) {
            next.add(100 + mob.getRandom().nextInt(60));
            jp.oror.reborn.perf.VillagerThrottle.rested++;
        }
    }
}
