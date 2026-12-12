package jp.oror.reborn.mixin;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;

import jp.oror.reborn.ci.ValidationSupport;
import net.minecraft.gametest.framework.TestFunction;
import net.neoforged.fml.ModList;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** (r95) TACZ and JEG left the pack for Superb Warfare: the GameTests written against those mods are left out (logged as
 * GAMETEST-SKIP, as the TUKUYO ones are) when the mod they test is not loaded, so they neither run nor count as failures. */
@Mixin(value = ValidationSupport.class, remap = false)
public abstract class GameTestModGateMixin {
    private static final Logger OROR$LOG = LoggerFactory.getLogger("OROR Validation");
    private static final Map<String, String> OROR$NEEDS = Map.of("jeg_", "jeg", "tacz_", "tacz");

    @Inject(method = "functions", at = @At("RETURN"), cancellable = true, remap = false, require = 0)
    private static void oror$gate(CallbackInfoReturnable<Collection<TestFunction>> cir) {
        Collection<TestFunction> all = cir.getReturnValue();
        if (all == null) {
            return;
        }
        List<TestFunction> kept = new ArrayList<>(all.size());
        for (TestFunction f : all) {
            String missing = null;
            for (Map.Entry<String, String> e : OROR$NEEDS.entrySet()) {
                if (f.testName().startsWith(e.getKey()) && !ModList.get().isLoaded(e.getValue())) {
                    missing = e.getValue();
                }
            }
            if (missing == null) {
                kept.add(f);
            } else {
                OROR$LOG.info("GAMETEST-SKIP {}: needs the mod {}, not in the pack; not a pass", f.testName(), missing);
            }
        }
        if (kept.size() != all.size()) {
            cir.setReturnValue(kept);
        }
    }
}
