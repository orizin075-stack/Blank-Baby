package jp.oror.reborn.mixin;

import jp.oror.reborn.perf.EntityLoads;
import net.minecraft.world.level.entity.EntityPersistentStorage;
import net.minecraft.world.level.entity.PersistentEntitySectionManager;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ", and before: "モブの挙動が変"; found by a mill wheel that stood still) Until the creatures of a piece of land are read, nothing on it lives: no creature moves, no water runs, no crop grows. While
 * the server is behind its time the game opened one such piece in four ticks, five in a second, where hundreds were waiting: the heavier it went, the longer new land lay dead, and what was left behind could not be put away either. Now as
 * many are opened as two thousandths of a second hold, which is all of them where there is nothing in them.
 */
@Mixin(PersistentEntitySectionManager.class)
public abstract class EntityLoadsMixin {
    @Shadow
    @Final
    private EntityPersistentStorage<?> permanentStorage;

    @Inject(method = "tick", at = @At("HEAD"))
    private void oror$bringIn(CallbackInfo ci) {
        EntityLoads.bringIn(this.permanentStorage);
    }
}
