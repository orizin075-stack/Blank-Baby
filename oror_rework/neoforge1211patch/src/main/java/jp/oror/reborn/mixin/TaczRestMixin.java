package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.TaczRest;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/**
 * (r104) Keeps, on each living entity, whether TACZ's last shooter tick ran with everything at rest; and, applied after
 * TACZ's own mixin on LivingEntity, lets the config's plugin put {@code TaczRest.rest} first in TACZ's tick handler
 * (see TaczRest and CompatibilityMixinPlugin). Applied only with TACZ loaded.
 */
@Mixin(value = LivingEntity.class, priority = 2000)
public abstract class TaczRestMixin implements TaczRest.Rested {
    @Unique
    private boolean oror$taczRested;

    @Override
    public boolean oror$taczRested() {
        return this.oror$taczRested;
    }

    @Override
    public void oror$taczRested(boolean rested) {
        this.oror$taczRested = rested;
    }
}
