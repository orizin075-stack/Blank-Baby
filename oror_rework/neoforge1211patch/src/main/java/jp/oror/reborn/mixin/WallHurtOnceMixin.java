package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r120; measured: two to four of a hundred of the server's work, in a fight and in the capital) Who stands in a wall is struck for one at every tick, and for half a second after each such blow the next ones do nothing; yet each of those was first
 * told to all mods, which reckoned it through. A blow that can do nothing is no longer struck. What hurts hurts as often as before. (A player's are left alone.)
 */
@Mixin(LivingEntity.class)
public abstract class WallHurtOnceMixin {
    @Shadow
    protected float lastHurt;

    @WrapOperation(method = "baseTick", require = 0, at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/LivingEntity;hurt(Lnet/minecraft/world/damagesource/DamageSource;F)Z", ordinal = 0))
    private boolean oror$once(LivingEntity me, DamageSource by, float much, Operation<Boolean> hurt) {
        return !(!(me instanceof Player) && me.invulnerableTime > 10 && much <= this.lastHurt && by == me.damageSources().inWall()) && hurt.call(me, by, much);
    }
}
