package jp.oror.reborn.mixin;

import java.util.Map;
import java.util.Optional;
import jp.oror.reborn.perf.TemplateRest;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r119) When each plan of a building was last asked for (TemplateRest). */
@Mixin(StructureTemplateManager.class)
public abstract class TemplateShelfMixin implements TemplateRest.Shelf {
    @Shadow
    @Final
    private Map<ResourceLocation, Optional<StructureTemplate>> structureRepository;

    @Override
    public Map<ResourceLocation, Optional<StructureTemplate>> oror$shelf() {
        return this.structureRepository;
    }

    @Inject(method = "get", at = @At("HEAD"))
    private void oror$asked(ResourceLocation id, CallbackInfoReturnable<Optional<StructureTemplate>> cir) {
        TemplateRest.asked(id);
    }
}
