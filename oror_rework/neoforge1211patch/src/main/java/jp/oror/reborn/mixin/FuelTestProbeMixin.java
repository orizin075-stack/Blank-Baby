package jp.oror.reborn.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.Container;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** (r95) The fuel GameTest failed twice running after the gun mods left ("No fuel means no product"): what the furnace, the chest
 * by it and the worker's state hold when it is checked (FUEL-PROBE), so the cause can be told. */
@Mixin(targets = "jp.oror.reborn.ProgressionGameTests", remap = false)
public abstract class FuelTestProbeMixin {
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR GameTest");

    @Inject(method = "lambda$no_fuel_waits_then_real_fuel_resumes_smelting$5", at = @At("HEAD"), remap = false, require = 0)
    private static void oror$probe(GameTestHelper h, Villager v, CallbackInfo ci) {
        try {
            BlockPos st = jp.oror.reborn.VillagerIndustry.station(v);
            if (st == null) {
                OROR$LOG.info("FUEL-PROBE {\"station\":null,\"state\":\"{}\"}", jp.oror.reborn.VillagerIndustry.data(v).toString().replace("\"", "'"));
                return;
            }
            StringBuilder b = new StringBuilder();
            b.append("{\"state\":\"").append(jp.oror.reborn.VillagerIndustry.data(v).toString().replace("\"", "'")).append('"');
            b.append(",\"tick\":").append(h.getLevel().getGameTime()).append(",\"alive\":").append(v.isAlive());
            b.append(",\"hand\":\"").append(v.getMainHandItem()).append("\",\"inv\":\"").append(v.getInventory().toString().replace("\"", "'")).append('"');
            for (BlockPos p : new BlockPos[]{st, st.north(), st.south(), st.east(), st.west(), st.above(), st.below()}) {
                BlockEntity be = h.getLevel().getBlockEntity(p);
                if (be instanceof Container c) {
                    StringBuilder items = new StringBuilder();
                    for (int i = 0; i < c.getContainerSize(); i++) {
                        if (!c.getItem(i).isEmpty()) {
                            items.append(i).append('=').append(c.getItem(i)).append(' ');
                        }
                    }
                    b.append(",\"").append(be.getType().builtInRegistryHolder().key().location()).append('@')
                        .append(p.equals(st) ? "station" : Direction.fromDelta(p.getX() - st.getX(), p.getY() - st.getY(), p.getZ() - st.getZ()))
                        .append("\":\"").append(items.toString().trim()).append('"');
                }
            }
            OROR$LOG.info("FUEL-PROBE {}", b.append('}'));
        } catch (Throwable t) {
            OROR$LOG.info("FUEL-PROBE failed {}", t.toString());
        }
    }
}
