package jp.oror.reborn.mixin;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r119, the user: "バカみたいに重いから軽量化とデバッグ"; measured: a tenth of what the client reckons in a fight and in a town) The small map sorted every creature about into its lists twenty times a second. Which ones are on it is now
 * settled five times a second; where they are is read from the creatures themselves at every frame, as before, so that the dots move as they did.
 */
@Pseudo
@Mixin(targets = "xaero.hud.minimap.radar.state.RadarStateUpdater", remap = false)
public abstract class RadarRestMixin {
    @Unique
    private int oror$turn;
    @Unique
    private ClientLevel oror$of;

    @Inject(method = "update", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void oror$everyFourth(ClientLevel level, Entity seenFrom, Player player, CallbackInfo ci) {
        if (level == this.oror$of && level != null && (++this.oror$turn & 3) != 0) {
            ci.cancel();
        }
        this.oror$of = level;
    }
}
