package jp.oror.reborn.mixin;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r98) An arrow, spectral arrow or trident that a mob shot and that may not be picked up goes five seconds after it
 * stuck in the ground, not sixty. In r97's night stand on the plains 226 of the 627 entities round the player were such
 * arrows (57 skeletons and 40 pillagers shooting): each still ticks, and every search for entities near them (targets,
 * collisions, pushing) walks past them. A player's arrows, and any arrow that may be picked up, keep vanilla's minute.
 */
@Mixin(AbstractArrow.class)
public abstract class ArrowLitterMixin {
    @Unique
    private static final int OROR$LITTER_LIFE = 100;
    @Unique
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Perf");
    @Unique
    private static boolean oror$told;

    @Shadow(remap = false)
    private int life;

    @Inject(method = "tickDespawn()V", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$litter(CallbackInfo ci) {
        AbstractArrow self = (AbstractArrow) (Object) this;
        if (this.life < OROR$LITTER_LIFE - 1 || self.pickup != AbstractArrow.Pickup.DISALLOWED || self.level().isClientSide) {
            return;
        }
        EntityType<?> type = self.getType();
        if (type != EntityType.ARROW && type != EntityType.SPECTRAL_ARROW && type != EntityType.TRIDENT) {
            return;
        }
        Entity owner = self.getOwner();
        if (owner instanceof Player) {
            return;
        }
        if (!oror$told) {
            oror$told = true;
            OROR$LOG.info("ARROW-LITTER a mob's arrow stuck in the ground goes after five seconds");
        }
        self.discard();
        ci.cancel();
    }
}
