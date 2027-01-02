package jp.oror.reborn.mixin;

import java.util.concurrent.CompletableFuture;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkResult;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** (r119) Whether a piece of land is there, and the ordering of one, without waiting for it (perf.StartsReady). */
@Mixin(ServerChunkCache.class)
public interface ChunkPeek {
    @Invoker("getVisibleChunkIfPresent")
    ChunkHolder oror$visible(long at);

    @Invoker("getChunkFutureMainThread")
    CompletableFuture<ChunkResult<ChunkAccess>> oror$order(int x, int z, ChunkStatus status, boolean make);
}
