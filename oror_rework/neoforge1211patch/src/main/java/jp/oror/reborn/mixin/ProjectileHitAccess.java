package jp.oror.reborn.mixin;

import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ProjectileDeflection;
import net.minecraft.world.phys.HitResult;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** (r117) A shot that meets a ward (sky/Ward): it bursts there as it would on what it was fired at. */
@Mixin(Projectile.class)
public interface ProjectileHitAccess {
    @Invoker("hitTargetOrDeflectSelf")
    ProjectileDeflection oror$meets(HitResult on);
}
