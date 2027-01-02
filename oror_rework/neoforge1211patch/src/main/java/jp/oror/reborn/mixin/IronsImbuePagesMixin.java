package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.List;
import jp.oror.reborn.perf.ImbuePages;
import net.minecraft.world.item.Item;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/** (r119) The recipe book's pages of spells laid into weapons: a few spells shown for each weapon instead of every one at every level (ImbuePages). */
@Pseudo
@Mixin(targets = "io.redspace.ironsspellbooks.jei.ArcaneAnvilJeiRecipe", remap = false)
public abstract class IronsImbuePagesMixin {
    @Shadow(remap = false)
    Item leftItem;

    @WrapOperation(method = "getRecipeItems", remap = false, require = 0,
        at = @At(value = "INVOKE", target = "Lio/redspace/ironsspellbooks/api/registry/SpellRegistry;getEnabledSpells()Ljava/util/List;", ordinal = 0, remap = false))
    private List<?> oror$aFew(Operation<List<?>> original) {
        return ImbuePages.few(this.leftItem, original.call());
    }
}
