package jp.oror.reborn.mixin;

import net.minecraft.world.entity.MobCategory;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r102, the user: "むしろ上げてほしい") the cap of hostile mobs about the players goes from vanilla's 70 to 105, half as
 * many again. The cap scales with the chunks about the players as in vanilla (105 for one player's 289 chunks), and the
 * per-player share does too; the other kinds keep their caps.
 */
@Mixin(MobCategory.class)
public abstract class MonsterCapMixin {
    @Unique
    private static final int OROR$MONSTERS = 105;

    @Shadow
    @Final
    @Mutable
    private int max;

    @Inject(method = "<clinit>", at = @At("TAIL"), remap = false)
    private static void oror$raise(CallbackInfo ci) {
        ((MonsterCapMixin) (Object) MobCategory.MONSTER).max = OROR$MONSTERS;
        LoggerFactory.getLogger("OROR Perf").info("MONSTER-CAP hostile mobs about the players capped at {} (vanilla 70)", MobCategory.MONSTER.getMaxInstancesPerChunk());
    }
}
