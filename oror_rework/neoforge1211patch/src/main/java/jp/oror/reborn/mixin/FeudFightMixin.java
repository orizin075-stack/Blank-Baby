package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r113) Expeditions at feud fight it out (FeudFight). */
@Mixin(targets = "jp.oror.reborn.VillageFeuds", remap = false)
public abstract class FeudFightMixin {
    @Inject(method = "wander(Lnet/minecraft/world/entity/npc/Villager;Lnet/minecraft/server/level/ServerLevel;)Z", at = @At("RETURN"), cancellable = true, remap = false, require = 0)
    private static void oror$fight(Villager v, ServerLevel level, CallbackInfoReturnable<Boolean> cir) {
        if (jp.oror.reborn.FeudFight.second(v, level)) {
            cir.setReturnValue(true);
        }
    }
}
