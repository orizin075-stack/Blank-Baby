package jp.oror.reborn.mixin;

import java.util.Set;

import net.minecraft.nbt.CompoundTag;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r95) A miner whose furnace has no fuel goes on digging, and its status ("燃料待ち", what the player has to do something
 * about) was kept only over "searching for ore": once an ore lay in reach it read "digging a tunnel" and the want of fuel
 * was no longer shown (the fuel GameTest, when another test's ore came within its reach). It now stays while the miner
 * looks for ore, walks to it or digs; service() sets it afresh each round of work, so it clears once there is fuel.
 */
@Mixin(targets = "jp.oror.reborn.IndustryStatus", remap = false)
public abstract class FuelWaitStatusMixin {
    private static final Set<String> OROR$DIGGING = Set.of("鉱脈を探しています", "鉱脈へ移動しています", "通路を掘削しています", "採掘しています",
        "ドリルで掘削しています", "掘削できない障害物");

    @Inject(method = "put", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void oror$keepFuelWait(CompoundTag tag, String key, String value, CallbackInfo ci) {
        if ("State".equals(key) && OROR$DIGGING.contains(value) && "燃料待ち".equals(tag.getString(key))) {
            ci.cancel();
        }
    }
}
