package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.PathBudget;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.behavior.MoveToTargetSink;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r103, the user: "デバッグ") A Friends and Foes glare whose flying search found no way at all to where it wants to go
 * (a dark spot or a stroll's end behind rock) waits half a second before it searches again, by the cooldown the
 * walking behaviour already has. Without it the glare's brain sets the same unreachable place again on the next tick
 * and the search, which wanders through every node it may before it gives up, runs twenty times a second: fourteen
 * glares in the caves under the stand spent a fiftieth of the server's tick so. A way found, even a partial one, is
 * taken at once as before, and other mobs are as they were.
 */
@Mixin(MoveToTargetSink.class)
public abstract class GlarePathWaitMixin {
    @Shadow
    private int remainingCooldown;

    @Unique
    private static long oror$waits;

    @Inject(method = "tryComputePath", at = @At("RETURN"), remap = false, require = 0)
    private void oror$wait(Mob mob, WalkTarget target, long time, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValueZ() || mob.level().isClientSide() || mob.getType() != PathBudget.glare()) {
            return;
        }
        this.remainingCooldown = 10;
        long n = ++oror$waits;
        if (n == 1 || n == 100 || n == 1000 || n == 10000 || n == 100000) {
            LoggerFactory.getLogger("OROR Perf").info("GLARE-PATH-WAIT a glare that found no way waits half a second to look again ({} so far)", n);
        }
    }
}
