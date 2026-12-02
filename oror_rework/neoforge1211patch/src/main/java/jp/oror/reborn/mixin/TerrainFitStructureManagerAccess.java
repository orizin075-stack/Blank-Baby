package jp.oror.reborn.mixin;

import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.StructureManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** (r85) The level (the world-generation region) a StructureManager reads, for TerrainFit. */
@Mixin(StructureManager.class)
public interface TerrainFitStructureManagerAccess {
    @Accessor("level")
    LevelAccessor oror$level();
}
