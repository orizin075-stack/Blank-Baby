package jp.oror.reborn.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.npc.WanderingTrader;
import net.minecraft.world.level.pathfinder.Path;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * (r113, the events' check: 120 rolls, not one theft) A thieving trader makes for a village chest only if it finds a way to
 * it, and a mob looks for a way no further than its follow range, sixteen blocks: one who came to the village's edge, where
 * his one roll of the day is made, never found any. He looks as far as the village reaches.
 */
@Mixin(targets = "jp.oror.reborn.WanderingTraders", remap = false)
public abstract class ThiefPathMixin {
    @Redirect(method = "thief(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/npc/WanderingTrader;Lnet/minecraft/nbt/CompoundTag;)V",
        at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/ai/navigation/PathNavigation;createPath(Lnet/minecraft/core/BlockPos;I)Lnet/minecraft/world/level/pathfinder/Path;"),
        remap = false, require = 0)
    private static Path oror$far(PathNavigation nav, BlockPos to, int near, ServerLevel level, WanderingTrader t, CompoundTag root) {
        AttributeInstance range = t.getAttribute(Attributes.FOLLOW_RANGE);
        if (range == null) {
            return nav.createPath(to, near);
        }
        double was = range.getBaseValue();
        try {
            range.setBaseValue(Math.max(was, 72));
            nav.setMaxVisitedNodesMultiplier(4F);
            return nav.createPath(to, near);
        } finally {
            range.setBaseValue(was);
            nav.resetMaxVisitedNodesMultiplier();
        }
    }
}
