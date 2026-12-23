package jp.oror.reborn.mixin;

import java.util.Optional;
import jp.oror.reborn.worldgen.PackedStructures;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplateManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r113) The structures that are packed small (PackedStructures) come before the template of the same name. */
@Mixin(StructureTemplateManager.class)
public abstract class PackedStructureMixin {
    @Shadow
    private ResourceManager resourceManager;

    @Shadow
    public abstract StructureTemplate readStructure(CompoundTag nbt);

    @Inject(method = "loadFromResource", at = @At("HEAD"), cancellable = true)
    private void oror$packed(ResourceLocation id, CallbackInfoReturnable<Optional<StructureTemplate>> cir) {
        CompoundTag t = PackedStructures.read(this.resourceManager, id);
        if (t != null) {
            cir.setReturnValue(Optional.of(this.readStructure(t)));
        }
    }
}
