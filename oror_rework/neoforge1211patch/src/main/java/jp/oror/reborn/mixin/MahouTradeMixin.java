package jp.oror.reborn.mixin;

import net.neoforged.neoforge.event.entity.player.TradeWithVillagerEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r109, Mahou Tsukai in the pack) OROR's villagers trade with each other, with no player at the counter: NeoForge's
 * TradeWithVillagerEvent then carries no player, and Mahou Tsukai's handler (its William book) asked that player's
 * level and threw, so the event stopped there and OROR's own listener on it never ran (the game test
 * villagers_trade_with_each_other_using_real_payment failed). A trade with no player is not Mahou Tsukai's.
 */
@Mixin(targets = "stepsword.mahoutsukai.handlers.ServerHandler", remap = false)
public abstract class MahouTradeMixin {
    @Inject(method = "tradeVillager(Lnet/neoforged/neoforge/event/entity/player/TradeWithVillagerEvent;)V", at = @At("HEAD"),
        cancellable = true, remap = false, require = 0)
    private void oror$noPlayer(TradeWithVillagerEvent e, CallbackInfo ci) {
        if (e.getEntity() == null) {
            ci.cancel();
        }
    }
}
