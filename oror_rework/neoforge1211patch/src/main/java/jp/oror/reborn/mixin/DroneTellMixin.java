package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import jp.oror.reborn.perf.DroneTell;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/**
 * (r120; measured: a tenth of what each picture of the capital cost the processor) The drone mod asks at every picture whether each vehicle in sight wears the net against drones, and looks the method by which to ask up by its name for every one of
 * the vehicle's slots; and whether a creature is a drone it tells by spelling out its name and comparing eight others, for everybody drawn. A kind is now told once, a slot is asked directly, and a vehicle is asked once a tick.
 */
@Pseudo
@Mixin(targets = "nl.smartstreamlabs.sbwdroneconfig.SbwCompat", remap = false)
public abstract class DroneTellMixin {
    @WrapMethod(method = "isSupportedDrone", remap = false, require = 0)
    private static boolean oror$kind(Entity e, Operation<Boolean> spell) {
        if (e == null) {
            return spell.call(e);
        }
        Boolean known = DroneTell.KINDS.get(e.getType());
        if (known == null) {
            known = spell.call(e);
            DroneTell.KINDS.put(e.getType(), known);
        }
        return known;
    }

    @WrapMethod(method = "hasVehicleAntiDroneNetUpgrade", remap = false, require = 0)
    private static boolean oror$net(Entity e, Operation<Boolean> look) {
        return e == null ? look.call(e) : DroneTell.of(e).net(e, () -> look.call(e));
    }

    @WrapMethod(method = "getVehicleItem", remap = false, require = 0)
    private static ItemStack oror$slot(Entity e, int slot, Operation<ItemStack> byName) {
        if (e instanceof Container c && slot >= 0 && slot < c.getContainerSize()) {
            return c.getItem(slot);
        }
        return e != null && DroneTell.ask(e, DroneTell.ITEM, slot) instanceof ItemStack i ? i : byName.call(e, slot);
    }

    @WrapMethod(method = "getVehicleContainerSize", remap = false, require = 0)
    private static int oror$slots(Entity e, Operation<Integer> byName) {
        if (e instanceof Container c) {
            return Math.max(0, c.getContainerSize());
        }
        return e != null && DroneTell.ask(e, DroneTell.SIZE) instanceof Integer n ? Math.max(0, n) : byName.call(e);
    }
}
