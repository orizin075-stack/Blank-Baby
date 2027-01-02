package jp.oror.reborn.mixin;

import java.util.Set;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** (r120) Which players see that one. */
@Mixin(targets = "net.minecraft.server.level.ChunkMap$TrackedEntity")
public interface SeenByAccess {
    @Accessor("seenBy")
    Set<?> oror$seenBy();
}
