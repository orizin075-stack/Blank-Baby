package jp.oror.reborn.sky;

import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * (r117, the user: "空母も") What flies from a carrier's deck: it runs along it, climbs, comes at its mark from behind with two guns, or low over the ground with one bomb, breaks away, comes again; when its fuel or its
 * shot is spent it flies the round behind the carrier's stern and is down on her deck again. Four of them at most to a carrier; each thinks four times a second and no more. It is one small body and one small picture.
 */
public final class SkyPlane extends Entity {
    public static EntityType<SkyPlane> TYPE;
    private static final EntityDataAccessor<String> STYLE = SynchedEntityData.defineId(SkyPlane.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Boolean> LOST = SynchedEntityData.defineId(SkyPlane.class, EntityDataSerializers.BOOLEAN);
    private static final float MOST = 60F;
    private static final int FUEL = 1500;
    /** Half the size it is drawn at. */
    public static final float SCALE = 0.5F;

    private enum Way {
        START, SEEK, PASS, HOME, FINAL
    }

    private Way way = Way.START;
    private UUID mother;
    private SkyShip ship;
    private Entity mark;
    private float life = MOST;
    private double speed = 0.15;
    private Vec3 dir = new Vec3(0, 0, 1), aim = Vec3.ZERO;
    private int since, shots = 240, bombs = 3, lostFor, fire, back;
    /** The world's time when it last flew: where nothing lives any more it stands still, and its ship asks for that. */
    long lived;
    // what is seen of it (client)
    private int steps;
    private double lx, ly, lz, lyaw, lxr;
    public float roll, rollO;

    public SkyPlane(EntityType<? extends SkyPlane> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    /** Off the deck, from there to there. */
    static SkyPlane start(ServerLevel l, SkyShip of, String style, Vec3 from, Vec3 to, Entity mark) {
        SkyPlane q = TYPE.create(l);
        if (q == null) {
            return null;
        }
        q.entityData.set(STYLE, style);
        q.ship = of;
        q.mother = of.getUUID();
        q.mark = mark;
        q.lived = l.getGameTime();
        q.dir = to.subtract(from).normalize();
        q.aim = to.add(q.dir.scale(30)).add(0, 6, 0);
        q.moveTo(from.x, from.y, from.z, (float) Math.toDegrees(Math.atan2(-q.dir.x, q.dir.z)), 0);
        if (!l.addFreshEntity(q)) {
            return null;
        }
        l.playSound(null, from.x, from.y, from.z, SoundEvents.FIREWORK_ROCKET_LAUNCH, SoundSource.NEUTRAL, 3F, 0.5F);
        return q;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder b) {
        b.define(STYLE, ShipPlan.PLANE);
        b.define(LOST, false);
    }

    public String style() {
        return this.entityData.get(STYLE);
    }

    public ShipPlan plan() {
        return ShipPlan.of(style());
    }

    public boolean dark() {
        return style().startsWith("dark");
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
        this.entityData.set(STYLE, t.getString("Style"));
        this.mother = t.hasUUID("Mother") ? t.getUUID("Mother") : null;
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
        t.putString("Style", style());
        if (this.mother != null) {
            t.putUUID("Mother", this.mother);
        }
    }

    /** (Those aloft are counted with the carrier's when she is written down.) */
    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean isPickable() {
        return !isRemoved() && !this.entityData.get(LOST);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 260 * 260;
    }

    @Override
    public void lerpTo(double x, double y, double z, float yaw, float xRot, int n) {
        this.lx = x;
        this.ly = y;
        this.lz = z;
        this.lyaw = yaw;
        this.lxr = xRot;
        this.steps = 3;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            seen();
        } else if (level() instanceof ServerLevel l) {
            fly(l);
        }
    }

    private void seen() {
        this.rollO = this.roll;
        float was = getYRot();
        if (this.steps > 0) {
            float f = 1F / this.steps;
            setPos(getX() + (this.lx - getX()) * f, getY() + (this.ly - getY()) * f, getZ() + (this.lz - getZ()) * f);
            setYRot(was + (float) Mth.wrapDegrees(this.lyaw - was) * f);
            setXRot(getXRot() + (float) (this.lxr - getXRot()) * f);
            this.steps--;
        }
        boolean lost = this.entityData.get(LOST);
        this.roll += lost ? 9F : (Mth.clamp(Mth.wrapDegrees(getYRot() - was) * 9F, -62F, 62F) - this.roll) * 0.16F;
        if (this.tickCount % 2 == 0 && lost) {
            level().addParticle(ParticleTypes.LARGE_SMOKE, true, getX(), getY(), getZ(), 0, 0.02, 0);
            level().addParticle(ParticleTypes.FLAME, true, getX(), getY(), getZ(), 0, 0, 0);
        } else if (dark() && this.tickCount % 2 == 0) {
            level().addParticle(ParticleTypes.PORTAL, true, getX(), getY(), getZ(), 0, 0, 0);
        } else if (this.tickCount % 5 == 0) {
            level().addParticle(ParticleTypes.CLOUD, true, getX(), getY(), getZ(), 0, 0, 0);
        }
    }

    // ------------------------------------------------------------------------------------- its flight
    private void fly(ServerLevel l) {
        this.since++;
        this.lived = l.getGameTime();
        if (this.entityData.get(LOST)) {
            falls(l);
            return;
        }
        if (this.ship == null && this.mother != null && l.getEntity(this.mother) instanceof SkyShip s) {
            this.ship = s;
        }
        boolean alone = this.ship == null || this.ship.isRemoved() || this.ship.order() == SkyShip.Order.LOST;
        if (this.tickCount > FUEL + 900 || alone && this.tickCount > 200 && this.since > 300) {
            if (!alone && this.ship.distanceToSqr(this) < 60 * 60) {
                this.ship.home(this);
            }
            discard();
            return;
        }
        if (this.tickCount % 5 == 0) {
            think(l, alone);
        }
        double top = this.way == Way.START ? 0.95 : this.way == Way.FINAL ? 0.5 : 0.95;
        this.speed += Mth.clamp(top - this.speed, -0.02, this.way == Way.START ? 0.03 : 0.02);
        Vec3 want = (this.back > 0 && !alone && this.way != Way.FINAL ? this.ship.position().add(0, 14, 0) : this.aim).subtract(position());
        if (want.lengthSqr() > 1) {
            // it cannot turn on the spot: so much of a circle a tick
            Vec3 w = want.normalize();
            double turn = this.way == Way.START ? 0.02 : this.way == Way.FINAL || this.back > 0 ? 0.12 : 0.062, dot = Mth.clamp(this.dir.dot(w), -1, 1), ang = Math.acos(dot);
            if (ang > 1.0E-3) {
                Vec3 off = w.subtract(this.dir.scale(dot));
                off = off.lengthSqr() < 1.0E-6 ? new Vec3(-this.dir.z, 0, this.dir.x) : off.normalize();
                double a = Math.min(ang, turn);
                this.dir = this.dir.scale(Math.cos(a)).add(off.scale(Math.sin(a))).normalize();
            }
        }
        Vec3 to = position().add(this.dir.scale(this.speed));
        if (this.way != Way.START && this.way != Way.FINAL && this.tickCount % 3 == 0) {      // never into the ground
            // (r117, seen: they flew out of the land that is awake, stood still in the air there, and none ever came home) before its edge they turn back to their ship
            if (--this.back <= 0 && !l.isPositionEntityTicking(BlockPos.containing(position().add(this.dir.x * 30, 0, this.dir.z * 30)))) {
                this.back = 12;
            }
            Vec3 a = position().add(this.dir.scale(14));
            int x = Mth.floor(a.x), z = Mth.floor(a.z);
            if (l.hasChunk(x >> 4, z >> 4)) {
                double low = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) + 5;
                if (a.y < low) {
                    this.dir = new Vec3(this.dir.x, Math.max(this.dir.y, 0.35), this.dir.z).normalize();
                }
            } else {
                this.way = Way.HOME;
            }
        }
        if (!l.isPositionEntityTicking(BlockPos.containing(to))) {        // at the very edge: not over it
            if (alone) {
                discard();
                return;
            }
            Vec3 in = this.ship.position().add(0, 14, 0).subtract(position());
            this.dir = in.lengthSqr() < 1 ? this.dir.scale(-1) : in.normalize();
            to = position();
            this.back = 12;
        }
        setPos(to);
        setYRot((float) Math.toDegrees(Math.atan2(-this.dir.x, this.dir.z)));
        setXRot((float) -Math.toDegrees(Math.asin(this.dir.y)));
        if (this.way == Way.SEEK && this.mark != null) {
            guns(l);
        }
    }

    /** (the checks) What it is about. */
    public String told() {
        return this.way + " " + this.since + " of " + this.tickCount + (this.ship == null ? " no ship" : " " + (int) this.ship.distanceTo(this) + " from her") + " shots " + this.shots + " bombs " + this.bombs;
    }

    private void go(Way w) {
        if (this.way != w) {
            this.way = w;
            this.since = 0;
        }
    }

    private void think(ServerLevel l, boolean alone) {
        if (this.mark != null && (!this.mark.isAlive() || this.mark.isRemoved() || this.mark.level() != l || this.mark instanceof SkyShip q && q.order() == SkyShip.Order.LOST)) {
            this.mark = null;
        }
        if (this.mark == null && !alone) {
            this.mark = this.ship.mark();
        }
        boolean spent = this.tickCount > FUEL || this.shots <= 0 && this.bombs <= 0 || this.mark == null || alone;
        switch (this.way) {
            case START -> {
                if (this.since > 34) {
                    go(spent ? Way.HOME : Way.SEEK);
                }
            }
            case SEEK -> {
                if (spent) {
                    go(Way.HOME);
                    return;
                }
                Vec3 c = this.mark.getBoundingBox().getCenter();
                boolean up = above(l, this.mark);
                double far = c.distanceTo(position()), flat = Math.hypot(c.x - getX(), c.z - getZ());
                if (up) {
                    this.aim = c.add(this.mark.getDeltaMovement().scale(Math.min(24, far / 2)));
                    if (far < (this.mark instanceof SkyShip ? 26 : 9)) {
                        away(l);
                    }
                } else {                                                // low over it, the guns first, then what hangs under it
                    this.aim = c.add(0, flat > 34 ? 20 : 11, 0);
                    if (this.bombs > 0 && flat < 7) {
                        bomb(l, c);
                        away(l);
                    } else if (flat < 5) {
                        away(l);
                    }
                }
                if (this.since > 500) {
                    away(l);
                }
            }
            case PASS -> {
                if (this.since > 46) {
                    go(spent ? Way.HOME : Way.SEEK);
                }
            }
            case HOME -> {
                if (alone) {
                    this.aim = position().add(this.dir.scale(60)).add(0, 20, 0);
                    return;
                }
                if (!spent && this.since > 60) {
                    go(Way.SEEK);
                    return;
                }
                Vec3 deck = this.ship.deck(), back = this.ship.world(new Vec3(0, 16, (dark() ? 1 : -1) * (this.ship.length() / 2 + 26))).subtract(this.ship.position());
                this.aim = this.ship.position().add(back);
                if (Math.hypot(this.aim.x - getX(), this.aim.z - getZ()) < 22 || this.since > 400 || !l.isPositionEntityTicking(BlockPos.containing(this.aim))) {        // (no round behind her stern where nothing lives)
                    go(Way.FINAL);
                    this.aim = deck;
                }
            }
            case FINAL -> {
                if (alone) {
                    go(Way.HOME);
                    return;
                }
                this.aim = this.ship.deck();
                if (this.aim.distanceTo(position()) < 7) {
                    this.ship.home(this);
                    discard();
                } else if (this.since > 420) {
                    go(Way.HOME);
                }
            }
        }
    }

    /** Past it and up, to one side, then round again. */
    private void away(ServerLevel l) {
        double a = Math.atan2(this.dir.z, this.dir.x) + (l.random.nextBoolean() ? .7 : -.7);
        this.aim = position().add(Math.cos(a) * 60, 12 + l.random.nextInt(10), Math.sin(a) * 60);
        go(Way.PASS);
    }

    static boolean above(ServerLevel l, Entity x) {
        return x instanceof SkyShip || x instanceof SkyPlane || !x.onGround() && x.getY() > l.getHeight(Heightmap.Types.MOTION_BLOCKING, x.getBlockX(), x.getBlockZ()) + 5;
    }

    private Mob gunner() {
        return this.ship == null || this.ship.isRemoved() ? null : this.ship.captain();
    }

    /** Two guns in the wings, straight ahead only: a burst of them while it has its mark before it. */
    private void guns(ServerLevel l) {
        if (this.shots <= 0 || --this.fire > 0) {
            return;
        }
        this.fire = 3;
        Entity x = this.mark;
        Vec3 c = x.getBoundingBox().getCenter(), to = c.subtract(position());
        double far = to.length();
        boolean big = x instanceof SkyShip;
        if (far > (big ? 90 : 52) || this.dir.dot(to.scale(1 / Math.max(.1, far))) < (big ? .9 : .965)) {
            return;
        }
        Mob by = gunner();
        if (by == null) {
            return;
        }
        this.shots--;
        for (int s = -1; s <= 1; s += 2) {
            Vec3 from = position().add(new Vec3(-this.dir.z, 0, this.dir.x).normalize().scale(s * 1.5)).add(this.dir.scale(2));
            for (int i = 1; i < 8; i += 2) {
                Vec3 p = from.lerp(c, i / 9.0);
                l.sendParticles(ParticleTypes.CRIT, p.x, p.y, p.z, 1, 0, 0, 0, 0);
            }
        }
        if (this.shots % 3 == 0) {
            l.playSound(null, getX(), getY(), getZ(), SoundEvents.FIREWORK_ROCKET_BLAST, dark() ? SoundSource.HOSTILE : SoundSource.NEUTRAL, 3F, 1.6F);
        }
        Entity hit = x instanceof SkyShip q ? q.skin(position()) : x;
        if (hit != null && l.random.nextFloat() < 0.7F) {
            x.invulnerableTime = 0;
            hit.hurt(l.damageSources().mobAttack(by), big ? 9F : 4F);
        }
    }

    private void bomb(ServerLevel l, Vec3 at) {
        if (this.ship != null && this.ship.drops(l, position().add(0, -1.5, 0), at, this.dir.scale(this.speed))) {
            this.bombs--;
        }
    }

    // ------------------------------------------------------------------------------------- its end
    @Override
    public boolean hurt(DamageSource s, float amount) {
        if (level().isClientSide || isRemoved() || this.entityData.get(LOST) || this.way == Way.START && this.since < 10) {
            return false;
        }
        if (s.getEntity() instanceof LivingEntity by && this.ship != null && this.ship.ours(by)) {
            return false;
        }
        this.life -= amount;
        if (this.life <= 0) {
            this.entityData.set(LOST, true);
            if (this.ship != null) {
                this.ship.planesLost++;
            }
            this.since = 0;
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 4F, 1.2F);
        }
        return true;
    }

    private void falls(ServerLevel l) {
        this.lostFor++;
        this.dir = new Vec3(this.dir.x, Math.max(-0.9, this.dir.y - 0.02), this.dir.z).normalize();
        setPos(position().add(this.dir.scale(0.8)));
        setXRot((float) -Math.toDegrees(Math.asin(this.dir.y)));
        int x = getBlockX(), z = getBlockZ();
        if (this.lostFor > 200 || !l.hasChunk(x >> 4, z >> 4) || getY() <= l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) + 1) {
            l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, getX(), getY() + 1, getZ(), 1, 0, 0, 0, 0);
            l.playSound(null, getX(), getY(), getZ(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 4F, 0.9F);
            if (l.hasChunk(x >> 4, z >> 4)) {
                spawnAtLocation(new ItemStack(Items.IRON_NUGGET, 6 + l.random.nextInt(12)));
                spawnAtLocation(new ItemStack(Items.COPPER_INGOT, 1 + l.random.nextInt(3)));
            }
            discard();
        }
    }
}
