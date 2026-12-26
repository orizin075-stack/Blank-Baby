package jp.oror.reborn.mixin;

import jp.oror.reborn.VillagerIndustry;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (053) The villagers' miners dig only underground, and never where the capital stands (BuildingGuard). */
@Mixin(value = VillagerIndustry.class, remap = false)
public abstract class MinerGuardMixin {
    @Inject(method = "excavate", at = @At("HEAD"), cancellable = true, remap = false)
    private static void oror$underground(Villager v, BlockPos p, SimpleContainer c, ServerLevel sl, ItemStack tool, CallbackInfoReturnable<Boolean> cir) {
        if (!BuildingGuard.minerMay(sl, p)) {
            jp.oror.reborn.realm.Realms.refused(sl, v, p);
            cir.setReturnValue(false);
        } else if (v.distanceToSqr(net.minecraft.world.phys.Vec3.atCenterOf(p)) <= 12.25 && jp.oror.reborn.realm.Realms.drift(sl, p)) {
            cir.setReturnValue(true);
        } else {
            jp.oror.reborn.realm.Realms.plug(sl, p);
        }
    }

    /** (r114) Down to a mine and up from it by its stair (Mine.toward). */
    @org.spongepowered.asm.mixin.injection.ModifyVariable(method = "walk", at = @At("HEAD"), argsOnly = true, remap = false)
    private static net.minecraft.core.BlockPos oror$stair(net.minecraft.core.BlockPos to, Villager v, net.minecraft.core.BlockPos same, float speed, int near) {
        return v.level() instanceof ServerLevel l ? jp.oror.reborn.realm.Realms.toward(l, v, to) : to;
    }

    /** (r114) What he cannot get through to he leaves for a while (Mine.refused). */
    @Inject(method = "excavate", at = @At("RETURN"), remap = false)
    private static void oror$refused(Villager v, BlockPos p, SimpleContainer c, ServerLevel sl, ItemStack tool, CallbackInfoReturnable<Boolean> cir) {
        if (!cir.getReturnValueZ() && !sl.getBlockState(p).isAir()) {
            jp.oror.reborn.realm.Realms.why(sl, v, p, tool);
            jp.oror.reborn.realm.Realms.refused(sl, v, p);
        }
    }

    @Inject(method = "scan", at = @At("RETURN"), cancellable = true, remap = false)
    private static void oror$other(Villager v, ServerLevel sl, CallbackInfoReturnable<BlockPos> cir) {
        if (cir.getReturnValue() != null && jp.oror.reborn.realm.Realms.left(sl, v, cir.getReturnValue())) {
            cir.setReturnValue(jp.oror.reborn.realm.Realms.other(sl, v));
        }
    }
}
