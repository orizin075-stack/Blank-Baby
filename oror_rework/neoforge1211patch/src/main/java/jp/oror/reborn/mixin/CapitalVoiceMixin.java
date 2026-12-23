package jp.oror.reborn.mixin;

import jp.oror.reborn.VillageLedger;
import jp.oror.reborn.VillageProgress;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * (r113) The capital is one place. Its people were gathered into villages of their own by where they live, each a kingdom with its
 * own name, and within its walls one read "この地は村人の王国です" from five kingdoms. Its quarters speak as quarters now, and
 * say nothing of what is not news (that it is a kingdom, that no expedition came together).
 */
@Mixin(VillageProgress.class)
public abstract class CapitalVoiceMixin {
    private static final String[] oror$WAYS = {"北区", "北東区", "東区", "南東区", "南区", "南西区", "西区", "北西区"};

    @Inject(method = "announce", at = @At("HEAD"), cancellable = true)
    private static void oror$oneCapital(ServerLevel level, VillageLedger.Village village, String text, boolean everyone, CallbackInfo ci) {
        if (village == null || village.center == null || !BuildingGuard.inCapital(village.center, 200)) {
            return;
        }
        ci.cancel();
        if (text.startsWith("この地は村人の王国") || text.startsWith("遠征隊が集まらず")) {
            return;
        }
        CitadelSites.Site s = CitadelSites.capital();
        String quarter = "";
        if (s != null) {
            BlockPos c = s.center();
            double x = village.center.getX() - c.getX(), z = village.center.getZ() - c.getZ();
            quarter = x * x + z * z < 130 * 130 ? "・城下" : "・" + oror$WAYS[Math.floorMod((int) Math.round(Math.toDegrees(Math.atan2(x, -z)) / 45), 8)];
        }
        Component said = Component.literal("【王都" + quarter + "】" + text);
        for (ServerPlayer p : level.players()) {
            if (everyone || p.blockPosition().distSqr(village.center) < 160 * 160) {
                p.sendSystemMessage(said);
            }
        }
    }
}
