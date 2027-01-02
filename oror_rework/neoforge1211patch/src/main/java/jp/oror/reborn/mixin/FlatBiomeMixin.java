package jp.oror.reborn.mixin;

import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import org.spongepowered.asm.mixin.Mixin;

/** (r120) Nothing of its own: once all mods have changed the biome source, CompatibilityMixinPlugin leads Biolith's search there through {@link jp.oror.reborn.worldgen.FlatClimate}, which finds the same kind of land in a shorter way. */
@Mixin(value = MultiNoiseBiomeSource.class, priority = 2000)
public abstract class FlatBiomeMixin {
}
