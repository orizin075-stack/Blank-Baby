package jp.oror.reborn.mixin;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.biome.Biome;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * (r95, the user: FPS) Each client tick the game picks 667 blocks about the player for their ambient particles
 * (ClientLevel.doAnimateTick) and for each open one asks its biome afresh (the biome zoom's fiddled distances): 5% of the
 * render thread in a world (the r95 tour). The biome of a 4-block cell is kept here instead, for a minute or until the
 * level changes; at a biome's edge a block may take its cell's biome, for its ambient particles alone.
 */
@Mixin(ClientLevel.class)
public abstract class AmbientBiomeCacheMixin {
    @Unique
    private final Long2ObjectOpenHashMap<Holder<Biome>> oror$biomes = new Long2ObjectOpenHashMap<>();

    @Unique
    private long oror$biomesSince;

    @Redirect(method = "doAnimateTick", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/client/multiplayer/ClientLevel;getBiome(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/core/Holder;"), require = 0)
    private Holder<Biome> oror$cachedBiome(ClientLevel level, BlockPos pos) {
        return oror$cell(level, pos);
    }

    @Redirect(method = "doAnimateTick", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/world/level/LevelReader;getBiome(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/core/Holder;"), require = 0)
    private Holder<Biome> oror$cachedBiomeReader(LevelReader level, BlockPos pos) {
        return oror$cell((ClientLevel) level, pos);
    }

    @Unique
    private Holder<Biome> oror$cell(ClientLevel level, BlockPos pos) {
        long now = level.getGameTime();
        if (now - oror$biomesSince > 1200 || now < oror$biomesSince || oror$biomes.size() > 16384) {
            oror$biomes.clear();
            oror$biomesSince = now;
        }
        long key = BlockPos.asLong(pos.getX() >> 2, pos.getY() >> 2, pos.getZ() >> 2);
        Holder<Biome> b = oror$biomes.get(key);
        if (b == null) {
            b = level.getBiome(pos);
            oror$biomes.put(key, b);
        }
        return b;
    }
}
