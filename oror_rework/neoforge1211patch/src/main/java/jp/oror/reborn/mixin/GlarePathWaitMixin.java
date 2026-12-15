package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.PathBudget;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.behavior.BlockPosTracker;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.behavior.MoveToTargetSink;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r103, the user: "デバッグ") A Friends and Foes glare whose flying search found no way at all to where it wants to go
 * (a dark spot or a stroll's end behind rock) waits half a second before it searches again, by the cooldown the
 * walking behaviour already has. Without it the glare's brain sets the same unreachable place again on the next tick
 * and the search, which wanders through every node it may before it gives up, runs twenty times a second: fourteen
 * glares in the caves under the stand spent a fiftieth of the server's tick so. A way found, even a partial one, is
 * taken at once as before, and other mobs are as they were.
 * (r103, by the CI's look) Most such searches did find a way, a partial one ending short of the place: the glare flew
 * to its end, stopped there, and on the next tick searched the same place again. A glare that stops short of where it
 * wants to go (a place, not a player or mob it follows) waits half a second likewise; one that got there, or that
 * follows someone, goes on at once.
 */
@Mixin(MoveToTargetSink.class)
public abstract class GlarePathWaitMixin {
    @Shadow
    private int remainingCooldown;

    @Shadow
    private boolean reachedTarget(Mob mob, WalkTarget target) {
        throw new AssertionError();
    }

    @Unique
    private static long oror$waits;

    @Unique
    private void oror$hold(String why) {
        this.remainingCooldown = Math.max(this.remainingCooldown, 10);
        long n = ++oror$waits;
        if (n == 1 || n == 100 || n == 1000 || n == 10000 || n == 100000) {
            LoggerFactory.getLogger("OROR Perf").info("GLARE-PATH-WAIT a glare that {} waits half a second to look again ({} so far)", why, n);
        }
    }

    @Inject(method = "stop(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/Mob;J)V", at = @At("TAIL"), remap = false, require = 0)
    private void oror$short(ServerLevel level, Mob mob, long time, CallbackInfo ci) {
        if (mob.getType() != PathBudget.glare()) {
            return;
        }
        WalkTarget target = mob.getBrain().getMemory(MemoryModuleType.WALK_TARGET).orElse(null);
        if (target != null && target.getTarget() instanceof BlockPosTracker && !this.reachedTarget(mob, target)) {
            this.oror$hold("stopped short of where it wanted to go");
        }
    }

    @Inject(method = "tryComputePath(Lnet/minecraft/world/entity/Mob;Lnet/minecraft/world/entity/ai/memory/WalkTarget;J)Z", at = @At("RETURN"), remap = false, require = 0)
    private void oror$wait(Mob mob, WalkTarget target, long time, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValueZ() || mob.level().isClientSide() || mob.getType() != PathBudget.glare()) {
            return;
        }
        this.oror$hold("found no way");
    }
}
