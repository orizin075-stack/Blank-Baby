package jp.oror.reborn.mixin;

import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;
import net.minecraft.world.level.levelgen.structure.structures.MineshaftStructure;
import net.minecraft.world.level.levelgen.structure.structures.OceanMonumentStructure;
import net.minecraft.world.level.levelgen.structure.structures.RuinedPortalStructure;
import net.minecraft.world.level.levelgen.structure.structures.ShipwreckStructure;
import org.spongepowered.asm.mixin.Mixin;

/** (r120) Nothing of its own: once Alex's Caves has changed these, CompatibilityMixinPlugin leads its question for its own caves near by through {@link jp.oror.reborn.worldgen.NearCaves}. */
@Mixin(value = {JigsawStructure.class, MineshaftStructure.class, OceanMonumentStructure.class, RuinedPortalStructure.class, ShipwreckStructure.class}, priority = 2000)
public abstract class NearCavesMixin {
}
