package jp.oror.reborn.mixin;

import jp.oror.reborn.worldgen.Apart;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r113) OROR's dungeons and exchange keep off the gods' citadels, the realms and one another (Apart). */
@Mixin(ChunkGenerator.class)
public abstract class StructureApartMixin {
    @Inject(method = "tryGenerateStructure", at = @At("HEAD"), cancellable = true)
    private void oror$apart(StructureSet.StructureSelectionEntry entry, StructureManager structures, RegistryAccess registries, RandomState random, StructureTemplateManager templates,
                            long seed, ChunkAccess chunk, ChunkPos pos, SectionPos section, CallbackInfoReturnable<Boolean> cir) {
        if (Apart.tooNear(entry, ((TerrainFitStructureManagerAccess) structures).oror$level(), pos)) {
            cir.setReturnValue(false);
        }
    }
}
