package jp.oror.reborn.mixin;

import com.atsuishio.superbwarfare.data.gun.GunData;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.Map;
import jp.oror.reborn.perf.FarSync;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * (r120; measured in the capital: a tenth of what the client reckons at each tick, and a thirtieth of the server's) Superb Warfare's machines sent everything that lies in all their guns to everybody at every tick, whether anything had changed or not,
 * and the client put it all together anew each time. It is sent now when something that one of the guns keeps has changed, and once in two seconds in any case. (What a player sees of it, its shots, its heat, its rounds, comes as soon as before.)
 */
@Pseudo
@Mixin(targets = "com.atsuishio.superbwarfare.entity.vehicle.base.VehicleEntity", remap = false)
public abstract class VehicleSyncMixin implements FarSync.News {
    @Unique
    private static final int OROR$ANYWAY = 40;
    @Unique
    private long oror$guns, oror$all;
    @Unique
    private int oror$gunsAt = Integer.MIN_VALUE / 2, oror$allAt = Integer.MIN_VALUE / 2;

    @Shadow(remap = false)
    public abstract Map<String, GunData> getGunDataMap();

    @Shadow(remap = false)
    public abstract float getTurretYRot();

    @Shadow(remap = false)
    public abstract float getTurretXRot();

    @Shadow(remap = false)
    public abstract float getGunYRot();

    @Shadow(remap = false)
    public abstract float getGunXRot();

    @Shadow(remap = false)
    public abstract float getHealth();

    @Shadow(remap = false)
    public abstract float getLaserScale();

    @Shadow(remap = false)
    public abstract boolean isWreck();

    @Shadow(remap = false)
    public abstract boolean engineRunning();

    @Unique
    private static long oror$sum(Map<?, GunData> guns) {
        long h = 17;
        for (GunData g : guns.values()) {
            h = (h * 31 + System.identityHashCode(g)) * 1000003 + g.tag.hashCode();             // (its own count of changes moves at every tick, whether anything changed or not; what it keeps does not)
        }
        return h;
    }

    @SuppressWarnings("unchecked")
    @WrapOperation(method = "baseTick()V", remap = false, require = 0,
        at = @At(value = "INVOKE", target = "Lnet/minecraft/network/syncher/SynchedEntityData;set(Lnet/minecraft/network/syncher/EntityDataAccessor;Ljava/lang/Object;Z)V", remap = false))
    private void oror$whenNew(SynchedEntityData data, EntityDataAccessor<?> which, Object guns, boolean force, Operation<Void> send) {
        if (force && guns instanceof Map<?, ?> m) {
            Entity me = (Entity) (Object) this;
            long sum = oror$sum((Map<?, GunData>) m);
            if (sum == this.oror$guns && me.tickCount - this.oror$gunsAt < OROR$ANYWAY && me.tickCount >= this.oror$gunsAt) {
                FarSync.guns++;
                return;
            }
            this.oror$guns = sum;
            this.oror$gunsAt = me.tickCount;
        }
        send.call(data, which, guns, force);
    }

    @Unique
    private net.minecraft.nbt.CompoundTag oror$letter;

    @Override
    public boolean oror$read(net.minecraft.nbt.CompoundTag letter) {
        if (letter.equals(this.oror$letter)) {
            return true;
        }
        this.oror$letter = letter;
        return false;
    }

    @Override
    public boolean oror$nothingNew() {
        Entity me = (Entity) (Object) this;
        long h = oror$sum(this.getGunDataMap());
        h = h * 31 + Double.doubleToLongBits(me.getX());
        h = h * 31 + Double.doubleToLongBits(me.getY());
        h = h * 31 + Double.doubleToLongBits(me.getZ());
        h = h * 31 + Float.floatToIntBits(me.getYRot());
        h = h * 31 + Float.floatToIntBits(me.getXRot());
        h = h * 31 + Float.floatToIntBits(this.getTurretYRot());
        h = h * 31 + Float.floatToIntBits(this.getTurretXRot());
        h = h * 31 + Float.floatToIntBits(this.getGunYRot());
        h = h * 31 + Float.floatToIntBits(this.getGunXRot());
        h = h * 31 + Float.floatToIntBits(this.getHealth());
        h = h * 31 + Float.floatToIntBits(this.getLaserScale());
        h = h * 31 + (this.isWreck() ? 1 : 0);
        h = h * 31 + (this.engineRunning() ? 1 : 0);
        if (h == this.oror$all && me.tickCount - this.oror$allAt < 20 && me.tickCount >= this.oror$allAt) {
            return true;
        }
        this.oror$all = h;
        this.oror$allAt = me.tickCount;
        return false;
    }
}
