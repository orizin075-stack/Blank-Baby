package jp.oror.reborn.mixin;

import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import net.minecraft.server.level.ChunkMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** (r120) Whom the players see. */
@Mixin(ChunkMap.class)
public interface TrackedAccess {
    @Accessor("entityMap")
    Int2ObjectMap<?> oror$tracked();
}
