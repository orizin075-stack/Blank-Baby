package jp.oror.reborn.sky;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.entity.PartEntity;

/** (r116) A length of the ship's hull, or of what it hangs from: what a shot or a hand meets. */
public final class SkyPart extends PartEntity<SkyShip> {
    Vec3 at = Vec3.ZERO;
    private EntityDimensions size = EntityDimensions.fixed(0.2F, 0.2F);

    SkyPart(SkyShip of) {
        super(of);
        this.refreshDimensions();
    }

    void fit(ShipPlan.Length n) {
        this.at = n.at();
        this.size = EntityDimensions.fixed(n.wide(), n.high());
        this.refreshDimensions();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder b) {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
    }

    @Override
    public boolean isPickable() {
        return true;
    }

    @Override
    public boolean hurt(DamageSource s, float amount) {
        return getParent().hurt(s, amount);
    }

    @Override
    public InteractionResult interact(Player p, InteractionHand hand) {
        return getParent().interact(p, hand);
    }

    @Override
    public boolean is(Entity e) {
        return this == e || getParent() == e;
    }

    @Override
    public EntityDimensions getDimensions(Pose p) {
        return this.size;
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }
}
