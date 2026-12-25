package jp.oror.reborn.mixin;

import jp.oror.reborn.VillagerLife;
import jp.oror.reborn.realm.Realms;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.npc.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r114) A tree that grew against a house made the house's posts part of it, and the villagers felled their own homes: what is a log in a building of a growing place is no tree. */
@Mixin(value = VillagerLife.class, remap = false)
public abstract class VillagerAxeGuardMixin {
    @Inject(method = "editable", at = @At("HEAD"), cancellable = true, remap = false)
    private static void oror$post(Villager v, ServerLevel l, BlockPos p, CallbackInfoReturnable<Boolean> cir) {
        if (l.getBlockState(p).is(BlockTags.LOGS) && Realms.built(l, p)) {
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "naturalTree", at = @At("HEAD"), cancellable = true, remap = false)
    private static void oror$house(ServerLevel l, BlockPos p, CallbackInfoReturnable<Boolean> cir) {
        if (Realms.built(l, p) || l.getBlockState(p).is(BlockTags.LOGS) && Realms.leans(l, p)) {
            cir.setReturnValue(false);
        }
    }
}
