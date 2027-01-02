package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.client.Minecraft;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/** (r120) At each of the dozen stages of every picture Superb Warfare went through all that the player wears to see whether a parachute is open, and then drew it at one stage only, and only when one looks through one's own eyes. That is asked first now. */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.client.renderer.curio.ParachuteRenderer$Companion", remap = false)
public abstract class ParachuteStageMixin {
    @WrapMethod(method = "onRenderLevelStage", remap = false, require = 0)
    private void oror$itsOwn(RenderLevelStageEvent event, Operation<Void> draw) {
        if (event.getStage() == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS && Minecraft.getInstance().options.getCameraType().isFirstPerson()) {
            draw.call(event);
        }
    }
}
