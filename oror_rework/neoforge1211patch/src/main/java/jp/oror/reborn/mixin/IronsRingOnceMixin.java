package jp.oror.reborn.mixin;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;

/**
 * (r119; measured: four to eight of a hundred of what the client reckons) Whether the player wears the ring that sees the unseen was looked up in all his slots for every creature drawn and every creature on the map, seen or unseen.
 * The answer is now kept for the tick it was given in.
 */
@Pseudo
@Mixin(targets = "io.redspace.ironsspellbooks.item.curios.CurioBaseItem", remap = false)
public abstract class IronsRingOnceMixin {
    /** Of the client and of the server: whose answer, of which of his ticks, and what it was. */
    @Unique
    private final int[] oror$who = {Integer.MIN_VALUE, Integer.MIN_VALUE}, oror$when = new int[2];
    @Unique
    private final boolean[] oror$worn = new boolean[2];

    @WrapMethod(method = "isEquippedBy", remap = false, require = 0)
    private boolean oror$once(LivingEntity of, Operation<Boolean> look) {
        if (!(of instanceof Player)) {
            return look.call(of);
        }
        int side = of.level().isClientSide ? 0 : 1;
        if (this.oror$who[side] != of.getId() || this.oror$when[side] != of.tickCount) {
            this.oror$worn[side] = look.call(of);
            this.oror$who[side] = of.getId();
            this.oror$when[side] = of.tickCount;
        }
        return this.oror$worn[side];
    }
}
