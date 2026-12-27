package jp.oror.reborn.sky;

import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/** (r117, the user: "バリアも") The ward over a castle: it stands up when ships of the other side come, takes what they throw at it, and is taken down again when they are gone. Who comes on foot walks through it. */
public final class CastleWard extends Entity implements Ward.Bearer {
    public static EntityType<CastleWard> TYPE;
    private static final EntityDataAccessor<Float> LEFT = SynchedEntityData.defineId(CastleWard.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Vector3f> STRUCK = SynchedEntityData.defineId(CastleWard.class, EntityDataSerializers.VECTOR3), SIZE = SynchedEntityData.defineId(CastleWard.class, EntityDataSerializers.VECTOR3);
    private static final EntityDataAccessor<Boolean> DARK = SynchedEntityData.defineId(CastleWard.class, EntityDataSerializers.BOOLEAN);
    private static final float MOST = 1600F;
    public final Ward ward = new Ward(this);
    private long until;

    public CastleWard(EntityType<? extends CastleWard> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    /** Over that ground, for so long; the one that stands there already stands on. */
    public static CastleWard raise(ServerLevel l, AABB over, boolean dark, int ticks) {
        Vec3 c = over.getCenter();
        long till = l.getGameTime() + ticks;
        for (CastleWard w : l.getEntitiesOfClass(CastleWard.class, new AABB(c, c).inflate(12, 60, 12))) {
            w.until = Math.max(w.until, till);
            return w;
        }
        CastleWard w = TYPE.create(l);
        if (w == null) {
            return null;
        }
        w.moveTo(c.x, over.minY, c.z, 0, 0);
        w.entityData.set(DARK, dark);
        w.entityData.set(SIZE, new Vector3f((float) (over.getXsize() / 2 + 7), (float) (over.getYsize() / 2 + 8), (float) (over.getZsize() / 2 + 7)));
        w.until = till;
        if (!l.addFreshEntity(w)) {
            return null;
        }
        l.playSound(null, w.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.NEUTRAL, 8F, 0.7F);
        ShipPlan.LOG.info("WARD-RAISED {\"at\":\"{}\",\"size\":\"{}\"}", w.blockPosition().toShortString(), w.entityData.get(SIZE));
        return w;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder b) {
        b.define(LEFT, 1F);
        b.define(STRUCK, new Vector3f());
        b.define(SIZE, new Vector3f(10, 10, 10));
        b.define(DARK, false);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> d) {
        super.onSyncedDataUpdated(d);
        if (this.ward == null) {
            return;
        }
        if (SIZE.equals(d) || DARK.equals(d)) {
            Vector3f s = this.entityData.get(SIZE);
            this.ward.shape(s.x, s.y, s.z, new Vec3(0, s.y - 6, 0), MOST, 900, this.entityData.get(DARK) ? 0xB060FF : 0xFFD070);
        }
        if (level().isClientSide) {
            if (LEFT.equals(d)) {
                this.ward.hear(this.entityData.get(LEFT), level().getGameTime());
            } else if (STRUCK.equals(d) && this.tickCount > 0) {
                this.ward.struck(this.entityData.get(STRUCK), level().getGameTime());
            }
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            if (this.tickCount == 1) {                                  // (it climbs from the ground when it is first seen)
                this.ward.hear(0F, level().getGameTime());
                this.ward.hear(1F, level().getGameTime());
            }
            return;
        }
        ServerLevel l = (ServerLevel) level();
        if (l.getGameTime() > this.until) {
            discard();
            return;
        }
        this.ward.tick(l, this::foreign);
    }

    private boolean foreign(Projectile q) {
        Entity by = q.getOwner();
        if (this.entityData.get(DARK)) {
            return by instanceof Player p && !RebelPact.friend(p) || by instanceof RoyalMob || by != null && by.getVehicle() instanceof SkyShip s && !s.dark();
        }
        return by instanceof Enemy || by != null && by.getVehicle() instanceof SkyShip s && s.dark();
    }

    @Override
    public boolean hurt(DamageSource s, float amount) {
        if (!(level() instanceof ServerLevel l) || !this.ward.stands()) {
            return false;
        }
        Vec3 from = s.getSourcePosition();
        return this.ward.takes(l, Math.min(amount, MOST / 12), from == null ? null : in(from));
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 300 * 300;
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    // ------------------------------------------------------------------------------------- the ward's bearer
    @Override
    public Vec3 out(Vec3 on) {
        return on.add(position());
    }

    @Override
    public Vec3 in(Vec3 at) {
        return at.subtract(position());
    }

    @Override
    public void tellWard(float left) {
        this.entityData.set(LEFT, left);
    }

    @Override
    public void tellStruck(Vector3f at) {
        this.entityData.set(STRUCK, at);
    }

    @Override
    public Entity self() {
        return this;
    }

    @Override
    public Entity skin(Vec3 at) {
        return this;
    }

    @Override
    public Ward ward() {
        return this.ward;
    }
}
