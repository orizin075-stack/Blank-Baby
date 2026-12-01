package jp.oror.reborn.mixin;

import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r84, the user: "重い") A villager no player is within 40 blocks of thinks (its brain: where to work, sleep, gather,
 * whom to fear; its trades' restock and level-up) on one tick in three instead of every tick. The capital keeps 150 and
 * more villagers about its streets (the tour's capital stop: 152 within 160 blocks, the server's tick 62 ms there), and
 * a villager's brain is the largest part of its tick. It still walks every tick; its brain's timings are kept in the
 * world's time, so its day goes as before, a little later. Every tick as before: a villager trading, hurt or frightened
 * in the last five seconds, with a target, riding, or near a player; one short of health (its retreat and its heal go
 * by what its brain senses: the GameTest's armed villager, low and backing off from a husk, never sensed it and never
 * healed), with a hostile in its senses, or fleeing.
 */
@Mixin(Villager.class)
public abstract class VillagerBrainThrottleMixin {
    @Inject(method = "customServerAiStep", at = @At("HEAD"), cancellable = true)
    private void oror$thinkLessFarAway(CallbackInfo ci) {
        Villager self = (Villager) (Object) this;
        if ((self.tickCount + self.getId()) % 3 == 0 || self.isTrading() || self.isPassenger() || self.getTarget() != null
            || self.getLastHurtByMob() != null && self.tickCount - self.getLastHurtByMobTimestamp() < 100
            || self.hurtTime > 0 || self.getHealth() < self.getMaxHealth()
            || self.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.NEAREST_HOSTILE).isPresent()
            || jp.oror.reborn.VillageAI.fleeing(self)
            || self.level().getNearestPlayer(self, 40.0) != null) {
            return;
        }
        jp.oror.reborn.perf.VillagerThrottle.skipped++;
        ci.cancel();
    }
}
