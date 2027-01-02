package jp.oror.reborn.mixin;

import net.minecraft.util.thread.ProcessorMailbox;
import net.minecraft.world.level.chunk.storage.EntityStorage;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** (r119) Where the creatures read from the save wait to be brought into the world (perf.EntityLoads). */
@Mixin(EntityStorage.class)
public interface EntityStorageAccess {
    @Accessor("entityDeserializerQueue")
    ProcessorMailbox<Runnable> oror$waiting();
}
