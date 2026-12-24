package jp.oror.reborn.mixin;

import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r84, the user: "重い") A villager no player is within 32 blocks of thinks (its brain: where to work, sleep, gather,
 * whom to fear; its trades' restock and level-up) on one tick in three instead of every tick. The capital keeps 150 and
 * more villagers about its streets (the tour's capital stop: 152 within 160 blocks, the server's tick 62 ms there), and
 * a villager's brain is the largest part of its tick. It still walks every tick; its brain's timings are kept in the
 * world's time, so its day goes as before, a little later. Every tick as before: a villager trading, hurt or frightened
 * in the last ten seconds, with a target, riding, or near a player; one under a third of its health (its retreat and its heal go
 * by what its brain senses: the GameTest's armed villager, low and backing off from a husk, never sensed it and never
 * healed), with a hostile in its senses, or fleeing.
 */
@Mixin(Villager.class)
public abstract class VillagerBrainThrottleMixin {
    @Inject(method = "customServerAiStep", at = @At("HEAD"), cancellable = true)
    private void oror$thinkLessFarAway(CallbackInfo ci) {
        Villager self = (Villager) (Object) this;
        // (r113) while the seven are at a kingdom, a villager far from them and from every player thinks on one tick in six, frightened or not: four hundred of them were two fifths of the tick
        if ((self.tickCount + self.getId()) % 6 != 0 && !self.isTrading() && !self.isPassenger() && jp.oror.reborn.raid.AllOut.away(self)) {
            jp.oror.reborn.perf.VillagerThrottle.skipped++;
            ci.cancel();
            return;
        }
        int why = (self.tickCount + self.getId()) % 3 == 0 ? 0
            : self.isTrading() ? 1
            : self.isPassenger() ? 2
            : self.getTarget() != null ? 3
            : self.hurtTime > 0 || self.getLastHurtByMob() != null && self.tickCount - self.getLastHurtByMobTimestamp() < 200 ? 4
            // (the heal's own line: under a third of its health it heals and backs off. Not every villager short of health:
            // a villager does not heal of itself and its trade's share raises its health without filling it, so most of
            // a village is short for good: the second tour's count, 85 of every 100 kept ticks kept for that alone)
            : self.getHealth() < self.getMaxHealth() * 0.35F ? 5
            : self.getBrain().getMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.NEAREST_HOSTILE).isPresent() ? 6
            : jp.oror.reborn.VillageAI.fleeing(self) ? 7
            : self.level().getNearestPlayer(self, 32.0) != null ? 8 : -1;
        if (why >= 0) {
            jp.oror.reborn.perf.VillagerThrottle.KEPT[why]++;
            return;
        }
        jp.oror.reborn.perf.VillagerThrottle.skipped++;
        ci.cancel();
    }
}
