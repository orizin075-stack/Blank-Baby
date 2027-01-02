package jp.oror.reborn.mixin;

import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.MultiNoiseBiomeSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** (r120) The list of the kinds of land a world is made of, with what the mods have added. */
@Mixin(MultiNoiseBiomeSource.class)
public interface BiomeListAccess {
    @Invoker("parameters")
    Climate.ParameterList<Holder<Biome>> oror$parameters();
}
