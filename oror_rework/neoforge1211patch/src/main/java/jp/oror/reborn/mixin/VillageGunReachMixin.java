package jp.oror.reborn.mixin;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * (r113, the user: "村人に銃持たせる処理とかどうなったん") A villager who stands his ground took no foe farther than sixteen blocks from where he stands, a swordsman's reach, whatever he had in his hand:
 * the check's townsmen drew the guns they had made and fired none, the bastions having the husks down before one came so near. With a gun of his own he looks and fights out to thirty-two.
 * <p>And whatever his trade: only the smiths, the butchers, the masons and their like stood their ground (VillageAI.strong); a farmer or a librarian with a gun drew it and ran with it in his hand.</p>
 */
@Mixin(targets = "jp.oror.reborn.VillageAI", remap = false)
public abstract class VillageGunReachMixin {
    @ModifyConstant(method = "foe", constant = @Constant(doubleValue = 16.0), remap = false)
    private static double oror$sees(double reach, Villager v, ServerLevel level, CompoundTag data) {
        return jp.oror.reborn.RealmBridge.fights(v) ? 32.0 : reach;
    }

    @ModifyConstant(method = "stand", constant = @Constant(doubleValue = 16.0), remap = false)
    private static double oror$stands(double reach, Villager v, ServerLevel level, CompoundTag data, long now) {
        return jp.oror.reborn.RealmBridge.fights(v) ? 32.0 : reach;
    }

    @Redirect(method = "tick", at = @At(value = "INVOKE", target = "Ljp/oror/reborn/VillageAI;strong(Lnet/minecraft/world/entity/Mob;)Z"), remap = false)
    private static boolean oror$armedStand(Mob mob) {
        return jp.oror.reborn.VillageAI.strong(mob) || mob instanceof Villager v && jp.oror.reborn.RealmBridge.fights(v);
    }
}
