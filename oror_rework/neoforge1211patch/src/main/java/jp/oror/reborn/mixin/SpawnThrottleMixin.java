package jp.oror.reborn.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.chunk.LevelChunk;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r97, the user: "まだかなり重い", "モブの動きが遅れる") the natural spawner tries a spot in every chunk about the player
 * on every tick for each kind of mob still under its cap (vanilla), each try reading block after block: in the r97
 * standing profile 15% of the server thread, at night on the ground. Here each chunk tries on every other tick (the
 * chunks alternate, so half of them try each tick): the caps fill as before, at half the pace, and the cost is halved.
 * Animals (tried once in 400 ticks) and the misc kind are left alone.
 */
@Mixin(NaturalSpawner.class)
public abstract class SpawnThrottleMixin {
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");

    @Unique
    private static volatile boolean oror$told;

    @Inject(method = "spawnCategoryForChunk", at = @At("HEAD"), cancellable = true)
    private static void oror$everyOtherTick(MobCategory category, ServerLevel level, LevelChunk chunk, NaturalSpawner.SpawnPredicate filter,
                                            NaturalSpawner.AfterSpawnCallback callback, CallbackInfo ci) {
        if (category == MobCategory.CREATURE || category == MobCategory.MISC) {
            return;
        }
        int x = chunk.getPos().x, z = chunk.getPos().z;
        if (((x + z + level.getGameTime()) & 1L) != 0) {
            ci.cancel();
            if (!oror$told) {
                oror$told = true;
                OROR$LOG.info("SPAWN-THROTTLE natural spawning tried in each chunk on every other tick (half the cost)");
            }
        }
    }
}
