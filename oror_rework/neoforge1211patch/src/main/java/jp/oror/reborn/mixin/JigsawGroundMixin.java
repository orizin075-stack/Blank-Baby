package jp.oror.reborn.mixin;

import java.util.Optional;
import net.minecraft.world.level.levelgen.VerticalAnchor;
import net.minecraft.world.level.levelgen.heightproviders.ConstantHeight;
import net.minecraft.world.level.levelgen.heightproviders.HeightProvider;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * (r113) The gods' holy grounds begin forty-four blocks under the land (their halls), and the game asks for the biome where a
 * structure begins: in the caves below, which are not savanna or forest but dripstone and lush caves (Ferdinand's was refused
 * at every one of two hundred places). The point it asks at is raised to the ground; the pieces are laid as before.
 */
@Mixin(JigsawStructure.class)
public abstract class JigsawGroundMixin {
    @Shadow
    @Final
    private HeightProvider startHeight;

    @Inject(method = "findGenerationPoint", at = @At("RETURN"), cancellable = true)
    private void oror$onTheGround(Structure.GenerationContext context, CallbackInfoReturnable<Optional<Structure.GenerationStub>> cir) {
        if (this.startHeight instanceof ConstantHeight c && c.getValue() instanceof VerticalAnchor.Absolute a && a.y() == -44 && cir.getReturnValue().isPresent()) {
            Structure.GenerationStub s = cir.getReturnValue().get();
            cir.setReturnValue(Optional.of(new Structure.GenerationStub(s.position().above(46), s.generator())));
        }
    }
}
