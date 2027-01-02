package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import jp.oror.reborn.worldgen.TerrainFit;
import jp.oror.reborn.worldgen.TerrainFitBeard;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.levelgen.Beardifier;
import net.minecraft.world.level.levelgen.DensityFunction;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r85) The terrain round OROR's surface buildings shaped as it is made (TerrainFit): the pieces near a chunk gathered
 * with the game's own, their cut and fill added to what the game's beard gives.
 */
@Mixin(Beardifier.class)
public abstract class TerrainFitMixin implements TerrainFitBeard {
    @Unique
    private TerrainFit.Cut[] oror$cuts;

    @Override
    public void oror$fit(TerrainFit.Cut[] cuts) {
        this.oror$cuts = cuts;
    }

    @Inject(method = "forStructuresInChunk", at = @At("RETURN"))
    private static void oror$gather(StructureManager structures, ChunkPos pos, CallbackInfoReturnable<Beardifier> cir) {
        Beardifier b = cir.getReturnValue();
        if (b != null && structures != null) {
            TerrainFit.Cut[] cuts = TerrainFit.collect(structures, ((TerrainFitStructureManagerAccess) structures).oror$level(), pos);
            if (cuts != null) {
                ((TerrainFitBeard) (Object) b).oror$fit(cuts);
            }
        }
    }

    /** (r119, measured: a tenth of all the making of land went into the throwaway boxes of an ordinary injection here, one for each of a piece of land's hundred thousand points) */
    @ModifyReturnValue(method = "compute", at = @At("RETURN"))
    private double oror$shape(double given, DensityFunction.FunctionContext ctx) {
        TerrainFit.Cut[] cuts = this.oror$cuts;
        return cuts == null ? given : given + TerrainFit.density(cuts, ctx.blockX(), ctx.blockY(), ctx.blockZ());
    }
}
