package jp.oror.reborn.mixin;

import net.minecraft.world.entity.ai.goal.RemoveBlockGoal;
import net.minecraft.world.level.block.Block;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** (r119) What such a creature looks for to trample it (BlockSearchMixin). */
@Mixin(RemoveBlockGoal.class)
public interface RemoveBlockAccess {
    @Accessor("blockToRemove")
    Block oror$block();
}
