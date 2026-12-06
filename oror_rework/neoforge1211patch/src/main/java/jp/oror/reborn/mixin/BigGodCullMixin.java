package jp.oror.reborn.mixin;

import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.client.GodScale;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r94) The great beasts drawn many times their hitbox (GodScale): culled by the box they are drawn in, not the hitbox. */
@Mixin(Entity.class)
public abstract class BigGodCullMixin {
    @Inject(method = "getBoundingBoxForCulling", at = @At("RETURN"), cancellable = true)
    private void oror$bigGod(CallbackInfoReturnable<AABB> cir) {
        Object self = this;
        if (self instanceof SupremeEntity s) {
            float f = GodScale.of(BuiltInRegistries.ENTITY_TYPE.getKey(s.getType()).getPath());
            if (f > 1F) {
                AABB b = cir.getReturnValue();
                double w = b.getXsize() * f * 1.2, h = b.getYsize() * f;
                cir.setReturnValue(new AABB(s.getX() - w, b.minY, s.getZ() - w, s.getX() + w, b.minY + h, s.getZ() + w));
            }
        }
    }
}
