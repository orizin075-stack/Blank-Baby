package jp.oror.reborn.sky;

import java.util.List;
import java.util.UUID;
import jp.oror.reborn.combat.Sides;
import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalSovereign;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * (r116, the user: "飛行戦艦とかも作って欲しいな", "どういうもの作って動かすかも調整お願い") A sky battleship. It keeps watch in a wide ring over its home; goes to meet what flies against it, and turns its side to it; stands
 * over a fight on the ground and helps with its guns and what falls from its keel; goes home to be mended when it is badly hurt; and comes down slowly, burning, when it is lost. Whoever of its own side goes
 * aboard has the helm. It is one body to the game (this, with a dozen lengths to be hit), and one picture (SkyShipRenderer); its people are the ones seen on its deck.
 */
public final class SkyShip extends Entity implements Ward.Bearer {
    public enum Order {
        WATCH("見回り"), MEET("迎撃"), HELP("援護射撃"), MEND("帰って修理"), LOST("沈没"), HELM("操縦中"), MOOR("係留中"), RAID("略奪");

        public final String say;

        Order(String say) {
            this.say = say;
        }
    }

    public static EntityType<SkyShip> TYPE;
    public static final float MOST = 2400F;

    public ShipPlan.Kind kind() {
        return ShipPlan.kind(style());
    }

    /** What she can take: the fortress two ships' worth and a half. */
    public float most() {
        return MOST * kind().life;
    }

    private static final EntityDataAccessor<String> STYLE = SynchedEntityData.defineId(SkyShip.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Float> LIFE = SynchedEntityData.defineId(SkyShip.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> ORDER = SynchedEntityData.defineId(SkyShip.class, EntityDataSerializers.INT);
    /** (r117) How much is left of her ward, and where it was struck last. */
    private static final EntityDataAccessor<Float> WARD = SynchedEntityData.defineId(SkyShip.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<org.joml.Vector3f> STRUCK = SynchedEntityData.defineId(SkyShip.class, EntityDataSerializers.VECTOR3);
    private static final double FAST = 0.42, SLOW = 0.17;
    private static final int RELOAD = 130, REACH = 96, LEASH = 230, LENGTHS = 20, ROUND = 4200, REST = 7200;

    private final SkyPart[] parts;
    /** (r117, the user: "バリアも") */
    public final Ward ward = new Ward(this);
    /** (r117) A carrier's: how many of her aircraft lie ready in her hangar, those in the air, when the next may start, when the next is ready. */
    private int ready = AIRCRAFT, nextStart, nextReady;
    private final List<SkyPlane> out = new java.util.ArrayList<>();
    static final int AIRCRAFT = 6, ALOFT = 4;
    /** For the checks: her aircraft that went up, came home, were lost. */
    public int started, landed, planesLost;
    /** (r117) What she has come for, if she came to plunder (SkyRaid). */
    SkyRaid.Errand errand;
    /** The realm it belongs to, and where it is at home (over its dock). */
    UUID realm;
    BlockPos home;
    private double speed, ring;
    private Entity foe;
    /** Where it lies in its dock, and how it lies there; null: it has none, and stays in the air. */
    Vec3 berth;
    float berthYaw;
    /** How long it has kept its watch, or lain in its dock. */
    private int spell;
    /** How far from its home it looks out for them, while it lies there and on its round. */
    int land = 110;
    /** How wide the ring of its watch is. The capital whose flagship it is. A ship that came to fight for a while: when it goes. */
    private double wide = 74;
    private BlockPos capital;
    private long leaves;
    private final int[] volley = {-1, -1}, loaded = {0, 0};
    private int upNext, underNext, mainNext, lostFor;
    /** The run over them that lets fall what is under her keel: since when she is at it, and when the next may begin. */
    private int runs = -1, runNext;
    /** Whom she has at her guns, how low she has brought him, since when nothing more came of it; and those she leaves alone for a while. */
    private int foeId, foeFrom;
    private float foeLow;
    private final java.util.Map<Integer, Integer> passed = new java.util.HashMap<>();
    private boolean maiden;
    private float hurtNow;
    /** For the checks: shots from the sides, upward, downward; hits taken. */
    public int shots, flak, bombs, hits;

    // what is seen of it (client)
    private int steps;
    private double lx, ly, lz, lyaw;
    public float roll, rollO, pitch, pitchO;

    public SkyShip(EntityType<? extends SkyShip> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
        this.parts = new SkyPart[LENGTHS];
        for (int i = 0; i < LENGTHS; i++) {
            this.parts[i] = new SkyPart(this);
        }
        this.setId(ENTITY_COUNTER.getAndAdd(this.parts.length + 1) + 1);
    }

    @Override
    public void setId(int id) {
        super.setId(id);
        for (int i = 0; this.parts != null && i < this.parts.length; i++) {
            this.parts[i].setId(id + i + 1);
        }
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder b) {
        b.define(STYLE, "");
        b.define(LIFE, MOST);
        b.define(ORDER, 0);
        b.define(WARD, 1F);
        b.define(STRUCK, new org.joml.Vector3f());
    }

    // ------------------------------------------------------------------------------------- her ward
    @Override
    public Vec3 out(Vec3 on) {
        return world(on);
    }

    @Override
    public Vec3 in(Vec3 at) {
        return local(at);
    }

    @Override
    public void tellWard(float left) {
        this.entityData.set(WARD, left);
    }

    @Override
    public void tellStruck(org.joml.Vector3f at) {
        this.entityData.set(STRUCK, at);
    }

    @Override
    public Entity self() {
        return this;
    }

    @Override
    public Ward ward() {
        return this.ward;
    }

    @Override
    public Entity skin(Vec3 at) {
        SkyPart near = null;
        double best = Double.MAX_VALUE;
        for (SkyPart p : this.parts) {
            double d = p.getBoundingBox().getSize() < 1 ? Double.MAX_VALUE : p.getBoundingBox().distanceToSqr(at);
            if (d < best) {
                best = d;
                near = p;
            }
        }
        return near;
    }

    /** A shot of the other side's, or of no one's. */
    private boolean foreign(Projectile q) {
        Entity by = q.getOwner();
        return by == null || by.getVehicle() != this && by != this && !(by instanceof LivingEntity x && ours(x));
    }

    /** Of her own side: her people, their friends, and for the villagers' ships whoever plays. */
    boolean ours(LivingEntity x) {
        if (x instanceof Player p) {
            return p.getVehicle() == this || (dark() ? RebelPact.friend(p) : !p.isCreative());
        }
        Mob own = captain();
        return x.getVehicle() == this || own != null && Sides.friends(own, x);
    }

    public UUID realm() {
        return this.realm;
    }

    /** The dock it was built in; how far from its home its people live. */
    public void berth(Vec3 at, float yaw, int land) {
        this.berth = at;
        this.berthYaw = yaw;
        this.land = land;
    }

    void royal(BlockPos of) {
        this.capital = of;
        boolean far = kind() == ShipPlan.Kind.CARRIER;
        this.wide = far ? 196 : 108;                                     // (the carrier is a hundred and fifteen wide: the two must never be over the same roof)
        this.land = far ? 260 : 170;
    }

    BlockPos capital() {
        return this.capital;
    }

    /** It goes away again at that time, whatever is left to fight. */
    void visits(long until) {
        this.leaves = until;
    }

    // ------------------------------------------------------------------------------------- the dark ones' errands (r117, SkyRaid)
    /** For the checks: how far she is with it, how many men went down and came up, what they took; null: she has none. */
    public String told() {
        return this.errand == null ? null : this.errand.phase + "/" + this.errand.landed + "/" + this.errand.lifted + "/" + this.errand.took + "/" + this.errand.points;
    }

    /** She has come to plunder that place. */
    void raids(SkyRaid.Errand e) {
        this.errand = e;
        this.home = e.town;
        this.land = e.half + 40;
        this.wide = 52;
        this.leaves = 0;
        this.entityData.set(ORDER, Order.RAID.ordinal());
    }

    /** Out of her dock for a far place: till she is out of sight of her home. */
    void leavesFor(BlockPos to) {
        this.homeWas = this.home;
        this.home = to;
        this.entityData.set(ORDER, Order.RAID.ordinal());
        this.spell = 0;
    }

    private BlockPos homeWas;

    void packBerth(SkyRaid.Errand e) {
        e.berth = this.berth == null ? null : new long[] {Double.doubleToLongBits(this.berth.x), Double.doubleToLongBits(this.berth.y), Double.doubleToLongBits(this.berth.z)};
        e.berthYaw = this.berthYaw;
        this.berth = null;
    }

    /** What a ship of the book had of life, and of goods. */
    void takes(CompoundTag was) {
        life(Math.max(most() * .5F, was.getFloat("Life")));
        SkyRaid.Errand e = SkyRaid.Errand.load(was, registryAccess());
        if (this.errand != null && e != null) {
            this.errand.berth = e.berth;
            this.errand.berthYaw = e.berthYaw;
        }
    }

    void comesHome(long[] b, float yaw, int land) {
        this.errand = null;
        this.leaves = 0;
        if (b.length == 3) {
            berth(new Vec3(Double.longBitsToDouble(b[0]), Double.longBitsToDouble(b[1]), Double.longBitsToDouble(b[2])), yaw, land);
        }
        home();
    }

    /** New from her builders' hands: she lies on her trestles a little, then rises for the first time. */
    public void maiden() {
        this.maiden = true;
        this.entityData.set(ORDER, Order.MOOR.ordinal());
        this.spell = REST - 220;
    }

    /** Her round is over: home. */
    public void home() {
        this.entityData.set(ORDER, Order.WATCH.ordinal());
        this.spell = ROUND + REST;
    }

    /** It lies where it is and stays there. */
    void lie() {
        berth(position(), getYRot(), 20);
        this.entityData.set(ORDER, Order.MOOR.ordinal());
        this.spell = Integer.MIN_VALUE / 2;
    }

    // ------------------------------------------------------------------------------------- what it is
    public String style() {
        return this.entityData.get(STYLE);
    }

    void style(String s) {
        this.entityData.set(STYLE, s);
        fit();
        life(most());
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> d) {
        super.onSyncedDataUpdated(d);
        if (STYLE.equals(d)) {
            fit();
        }
        if (this.ward != null && level().isClientSide) {                 // (it is told while she is still being made)
            if (WARD.equals(d)) {
                this.ward.hear(this.entityData.get(WARD), level().getGameTime());
            } else if (STRUCK.equals(d) && this.tickCount > 0) {
                this.ward.struck(this.entityData.get(STRUCK), level().getGameTime());
            }
        }
    }

    /** Its lengths as its country's plan has them. */
    private void fit() {
        ShipPlan p = plan();
        for (int i = 0; p != null && this.parts != null && i < LENGTHS && i < p.lengths.size(); i++) {
            this.parts[i].fit(p.lengths.get(i));
        }
        if (p != null && this.ward != null) {
            this.ward.shape(p.w * .5 * 1.12 + 3, p.h * .5 * 1.12 + 3, p.d * .5 * 1.1 + 4, new Vec3(p.w * .5 - p.mid.x, p.h * .5 - p.mid.y, p.d * .5 - p.mid.z), kind().ward, kind().rest, dark() ? 0xB060FF : 0x7FD0FF);
        }
    }

    public ShipPlan plan() {
        return ShipPlan.of(this.style());
    }

    public boolean dark() {
        return this.style().startsWith("dark");
    }

    public float life() {
        return this.entityData.get(LIFE);
    }

    void life(float f) {
        this.entityData.set(LIFE, Mth.clamp(f, 0F, most()));
    }

    public Order order() {
        return Order.values()[Mth.clamp(this.entityData.get(ORDER), 0, Order.values().length - 1)];
    }

    private void order(Order o) {
        if (order() != o) {
            this.entityData.set(ORDER, o.ordinal());
            ShipPlan.LOG.info("SKYSHIP {\"style\":\"{}\",\"order\":\"{}\",\"at\":\"{}\",\"life\":{},\"foe\":\"{}\"}", style(), o, blockPosition().toShortString(), (int) life(), foe == null ? "" : EntityType.getKey(foe.getType()));
            this.spell = 0;
        }
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
        style(t.getString("Style"));
        life(t.contains("Life") ? t.getFloat("Life") : most());
        if (t.hasUUID("Realm")) {
            this.realm = t.getUUID("Realm");
        }
        if (t.contains("Home")) {
            this.home = BlockPos.of(t.getLong("Home"));
        }
        if (t.contains("Berth")) {
            long[] b = t.getLongArray("Berth");
            this.berth = new Vec3(Double.longBitsToDouble(b[0]), Double.longBitsToDouble(b[1]), Double.longBitsToDouble(b[2]));
            this.berthYaw = t.getFloat("BerthYaw");
        }
        this.land = t.contains("Land") ? t.getInt("Land") : this.land;
        if (t.contains("Capital")) {
            royal(BlockPos.of(t.getLong("Capital")));
        }
        this.leaves = t.getLong("Leaves");
        if (t.getBoolean("Moored")) {
            this.entityData.set(ORDER, Order.MOOR.ordinal());
        }
        this.spell = t.getInt("Spell");
        this.maiden = t.getBoolean("Maiden");
        this.ward.load(t);
        this.ready = t.contains("Ready") ? t.getInt("Ready") : AIRCRAFT;
        this.errand = SkyRaid.Errand.load(t, registryAccess());
        if (t.getBoolean("Lost")) {
            this.entityData.set(ORDER, Order.LOST.ordinal());
        }
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
        t.putString("Style", style());
        t.putFloat("Life", life());
        if (this.realm != null) {
            t.putUUID("Realm", this.realm);
        }
        if (this.home != null) {
            t.putLong("Home", this.home.asLong());
        }
        t.putBoolean("Lost", order() == Order.LOST);
        t.putBoolean("Moored", order() == Order.MOOR);
        t.putInt("Spell", this.spell);
        t.putInt("Land", this.land);
        t.putBoolean("Maiden", this.maiden);
        this.ward.save(t);
        t.putInt("Ready", this.ready + this.out.size());
        if (this.errand != null) {
            this.errand.save(t, registryAccess());
        }
        if (this.capital != null) {
            t.putLong("Capital", this.capital.asLong());
        }
        t.putLong("Leaves", this.leaves);
        if (this.berth != null) {
            t.putLongArray("Berth", new long[] {Double.doubleToLongBits(this.berth.x), Double.doubleToLongBits(this.berth.y), Double.doubleToLongBits(this.berth.z)});
            t.putFloat("BerthYaw", this.berthYaw);
        }
    }

    // ------------------------------------------------------------------------------------- one body, many lengths
    @Override
    public boolean isMultipartEntity() {
        return true;
    }

    @Override
    public SkyPart[] getParts() {
        return this.parts;
    }

    @Override
    public void recreateFromPacket(ClientboundAddEntityPacket p) {
        super.recreateFromPacket(p);
        for (int i = 0; i < this.parts.length; i++) {
            this.parts[i].setId(p.getId() + i + 1);
        }
    }

    /** From the ship's own measure (x to its left hand, z ahead) to the world. */
    public Vec3 world(Vec3 on) {
        return world(on, getYRot(), position());
    }

    private static Vec3 world(Vec3 on, float yaw, Vec3 from) {
        double a = Math.toRadians(yaw), c = Math.cos(a), s = Math.sin(a);
        return new Vec3(from.x + on.x * c - on.z * s, from.y + on.y, from.z + on.x * s + on.z * c);
    }

    private Vec3 local(Vec3 at) {
        double a = Math.toRadians(getYRot()), c = Math.cos(a), s = Math.sin(a), dx = at.x - getX(), dz = at.z - getZ();
        return new Vec3(dx * c + dz * s, at.y - getY(), -dx * s + dz * c);
    }

    private void lengths() {
        for (SkyPart p : this.parts) {
            Vec3 was = p.position(), at = world(p.at);
            p.setPos(at.x, at.y, at.z);
            p.xo = p.xOld = was.x;
            p.yo = p.yOld = was.y;
            p.zo = p.zOld = was.z;
        }
    }

    @Override
    public boolean isPickable() {
        return false;                                                   // (its lengths are)
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        ShipPlan p = plan();
        double r = p == null ? 62 : Math.max(62, Math.max(p.w, p.d) * .75), h = p == null ? 52 : Math.max(52, p.h);      // (r117: the carriers are twice as long as a battleship)
        return new AABB(position(), position()).inflate(r, h, r);
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double d) {
        return d < 420 * 420;
    }

    @Override
    public boolean isOnFire() {
        return false;
    }

    // ------------------------------------------------------------------------------------- aboard
    @Override
    protected boolean canAddPassenger(Entity e) {
        ShipPlan p = plan();
        return p != null && order() != Order.LOST && getPassengers().size() < p.crew.size() + 1;
    }

    @Override
    public boolean shouldRiderSit() {
        return false;
    }

    /** Who has the helm, if a player has. */
    public Player pilot() {
        for (Entity e : getPassengers()) {
            if (e instanceof Player p) {
                return p;
            }
        }
        return null;
    }

    private Vec3 place(Entity e) {
        ShipPlan p = plan();
        if (p == null) {
            return Vec3.ZERO;
        }
        Entity helm = pilot() != null ? pilot() : getFirstPassenger();
        if (e == helm) {
            return p.helm;
        }
        int i = 0;
        for (Entity q : getPassengers()) {
            if (q == e) {
                break;
            }
            i += q == helm ? 0 : 1;
        }
        return p.crew.isEmpty() ? p.helm : p.crew.get(i % p.crew.size());
    }

    @Override
    protected void positionRider(Entity e, MoveFunction f) {
        if (hasPassenger(e)) {
            Vec3 at = world(place(e));
            f.accept(e, at.x, at.y, at.z);
            if (!(e instanceof Player)) {
                e.setYBodyRot(getYRot());
            }
        }
    }

    @Override
    public InteractionResult interact(Player p, InteractionHand hand) {
        if (p.isSecondaryUseActive() || p.isPassenger()) {
            return InteractionResult.PASS;
        }
        if (level().isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (dark() && !p.isCreative() && !RebelPact.friend(p)) {
            p.displayClientMessage(Component.literal("敵の船です。乗せてもらえません"), true);
            return InteractionResult.CONSUME;
        }
        if (pilot() != null) {
            p.displayClientMessage(Component.literal("舵は、もうほかの人が握っています"), true);
            return InteractionResult.CONSUME;
        }
        if (!canAddPassenger(p) && getPassengers().size() > 1) {
            getPassengers().get(getPassengers().size() - 1).discard();
        }
        if (p.startRiding(this)) {
            p.displayClientMessage(Component.literal("舵を取りました　前後左右：進む・曲がる　見上げる/見下ろす：上昇・下降　ジャンプ：真上へ　攻撃：砲撃"), false);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    protected void removePassenger(Entity e) {
        super.removePassenger(e);
        if (!level().isClientSide && e instanceof LivingEntity l && l.isAlive()) {
            l.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 900, 0, false, false));
        }
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity e) {
        return e.position();
    }

    // ------------------------------------------------------------------------------------- the day of a ship
    @Override
    public void lerpTo(double x, double y, double z, float yaw, float xRot, int n) {
        this.lx = x;
        this.ly = y;
        this.lz = z;
        this.lyaw = yaw;
        this.steps = 4;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide) {
            seen();
        } else if (level() instanceof ServerLevel l) {
            sail(l);
        }
        lengths();
    }

    /** (client) Whether it is under way. */
    public boolean moves() {
        return Math.abs(getX() - this.xOld) + Math.abs(getY() - this.yOld) + Math.abs(getZ() - this.zOld) > 1.0E-3;
    }

    private void seen() {
        this.rollO = this.roll;
        this.pitchO = this.pitch;
        float was = getYRot();
        double up = getY();
        if (this.steps > 0) {
            float f = 1F / this.steps;
            setPos(getX() + (this.lx - getX()) * f, getY() + (this.ly - getY()) * f, getZ() + (this.lz - getZ()) * f);
            setYRot(was + (float) Mth.wrapDegrees(this.lyaw - was) * f);
            this.steps--;
        }
        boolean lost = order() == Order.LOST;
        this.roll += (Mth.clamp(Mth.wrapDegrees(getYRot() - was) * 7F, -9F, 9F) + (lost ? 14F : 0F) - this.roll) * 0.06F;
        this.pitch += (Mth.clamp((float) (getY() - up) * -24F, -7F, 7F) + (lost ? 10F : 0F) - this.pitch) * 0.06F;
        ShipPlan p = plan();
        if (p != null && this.tickCount % 3 == 0) {
            boolean still = order() == Order.MOOR && this.steps == 0;
            for (ShipPlan.Wheel w : p.wheels) {
                if (!still && this.tickCount % 6 == 0 && w.axis() != 'x') {
                    Vec3 at = world(w.at());
                    level().addParticle(ParticleTypes.CLOUD, true, at.x, at.y, at.z, 0, 0, 0);
                }
            }
            double run = Math.hypot(getX() - this.xOld, getZ() - this.zOld);
            if (run > 0.3 && !lost) {                                    // two white lines behind her when she makes all her way
                for (int k = -1; k <= 1; k += 2) {
                    Vec3 at = world(new Vec3(k * p.w * .42, 1, -p.d * .44));
                    level().addParticle(ParticleTypes.CLOUD, true, at.x, at.y, at.z, 0, 0, 0);
                }
            }
            for (Vec3 v : p.smoke) {
                if (this.tickCount % (still ? 24 : 6) == 0) {
                    Vec3 at = world(v);
                    level().addParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, true, at.x, at.y, at.z, 0, 0.06, 0);
                }
            }
            for (Vec3 v : p.jets) {
                if (!still) {
                    Vec3 at = world(v), back = world(v.add(0, 0, -1)).subtract(at).scale(0.12);
                    level().addParticle(ParticleTypes.FLAME, true, at.x, at.y, at.z, back.x, back.y, back.z);
                }
            }
            if (lost || life() < most() * .35F) {
                Vec3 at = world(new Vec3(this.random.nextGaussian() * 4, this.random.nextDouble() * 12 - 4, this.random.nextGaussian() * 16));
                level().addParticle(ParticleTypes.CAMPFIRE_SIGNAL_SMOKE, true, at.x, at.y, at.z, 0, 0.08, 0);
                level().addParticle(ParticleTypes.FLAME, true, at.x, at.y, at.z, 0, 0.02, 0);
            }
        }
    }

    private void sail(ServerLevel l) {
        ShipPlan p = plan();
        if (p == null) {
            discard();
            return;
        }
        if (this.home == null) {
            this.home = blockPosition();
        }
        this.hurtNow = Math.max(0, this.hurtNow - most() / 200F);
        if (order() == Order.LOST) {
            sink(l);
            return;
        }
        this.ward.tick(l, this::foreign);
        Player at = pilot();
        if (this.tickCount % 20 == 0) {
            think(l, at);
        }
        if (this.errand != null && at == null && this.homeWas == null) {
            this.errand.tick(l, this);
        }
        if (at != null) {
            steer(l, p, at);
        } else {
            course(l, p);
        }
        if (this.foe != null && (!this.foe.isAlive() || this.foe.level() != l || this.foe instanceof SkyShip q && q.order() == Order.LOST)) {
            this.foe = null;
        }
        if (this.foe != null) {
            guns(l, p, this.foe);
        }
        volleys(l, p);
        if (!p.deck.isEmpty()) {
            aircraft(l, p);
        }
    }

    // ------------------------------------------------------------------------------------- what flies from her
    /** (r117, the user: "空母も") While there is one to be fought her aircraft go up, one after the other, four at a time; those that come home are filled up and go again; for one that is lost another is made ready. */
    private void aircraft(ServerLevel l, ShipPlan p) {
        this.out.removeIf(x -> {
            if (!x.isRemoved() && l.getGameTime() - x.lived > 80) {      // it stands where nothing lives any more: back into the hangar with it
                x.discard();
                this.ready = Math.min(AIRCRAFT, this.ready + 1);
            }
            return x.isRemoved() || !x.isAlive();
        });
        if (this.ready + this.out.size() < AIRCRAFT && --this.nextReady <= 0) {
            this.ready++;
            this.nextReady = 900;
        }
        Entity x = this.foe;
        if (x == null || this.ready <= 0 || this.out.size() >= ALOFT || this.tickCount < this.nextStart || order() == Order.MOOR) {
            return;
        }
        SkyPlane q = SkyPlane.start(l, this, dark() ? ShipPlan.DARK_PLANE : ShipPlan.PLANE, world(p.deck.get(0)), world(p.deck.get(1)), x);
        this.nextStart = this.tickCount + 50;
        if (q != null) {
            this.ready--;
            this.started++;
            this.out.add(q);
        }
    }

    /** One of hers is down on her deck again. */
    void home(SkyPlane q) {
        this.out.remove(q);
        this.landed++;
        this.ready = Math.min(AIRCRAFT, this.ready + 1);
    }

    /** Whom one of her aircraft may go for: whom she fights, else one near him. */
    Entity mark() {
        return this.foe;
    }

    public int aloft() {
        return this.out.size();
    }

    /** What one of her aircraft lets fall: with the way it had. */
    boolean drops(ServerLevel l, Vec3 from, Vec3 to, Vec3 way) {
        return clear(l, new net.minecraft.world.entity.projectile.Snowball(l, to.x, to.y, to.z)) && shell(l, from, to, 0.9, 2F, 24F, 30F, 4F, "mortar_shell");
    }

    double length() {
        ShipPlan p = plan();
        return p == null ? 60 : p.d;
    }

    /** Where they come in. */
    Vec3 deck() {
        ShipPlan p = plan();
        return p == null || p.down == null ? position() : world(p.down);
    }

    /** Once a second: whom it fights, and what it does. */
    private void think(ServerLevel l, Player at) {
        this.foe = null;
        boolean lies = order() == Order.MOOR && at == null;
        if (!lies || this.tickCount % 40 == 0) {                         // (in its dock, and on its round, the watch looks over the whole of the place)
            AABB near = getBoundingBox().inflate(REACH, 90, REACH);
            double best = 0;
            for (LivingEntity x : l.getEntitiesOfClass(LivingEntity.class, at != null ? near : near.minmax(new AABB(this.home).inflate(this.land, 90, this.land)), this::hostile)) {
                double w = worth(l, x, at == null);
                if (w > best && at(l, x)) {
                    best = w;
                    this.foe = x;
                }
            }
            for (SkyShip x : l.getEntitiesOfClass(SkyShip.class, near.inflate(60, 40, 60), this::against)) {
                if (900 > best && at(l, x)) {
                    best = 900;
                    this.foe = x;
                }
            }
            if (this.foe != null && at == null) {                        // (seen: she circled for minutes round one that stood where the world does not move, and never came home)
                float has = this.foe instanceof SkyShip q ? q.life() : ((LivingEntity) this.foe).getHealth();
                if (this.foe.getId() != this.foeId || has < this.foeLow - 0.5F) {
                    this.foeId = this.foe.getId();
                    this.foeLow = has;
                    this.foeFrom = this.tickCount;
                } else if (this.tickCount - this.foeFrom > 1500) {
                    this.passed.put(this.foeId, this.tickCount + 3600);
                    this.foe = null;
                }
            }
        }
        this.spell += 20;
        boolean docked = this.berth != null && position().distanceToSqr(this.berth) < 3;
        if (life() < most() && this.foe == null) {
            life(life() + (docked ? 24F : order() == Order.MEND ? 12F : 1F));
        }
        if (at != null) {
            order(Order.HELM);
        } else if (this.errand != null) {
            order(Order.RAID);
        } else if (life() < most() * .3F || order() == Order.MEND && life() < most() * .85F) {
            order(Order.MEND);
        } else if (this.foe != null) {
            order(this.foe instanceof SkyShip || this.foe instanceof LivingEntity x && flies(x) ? Order.MEET : Order.HELP);
        } else if (this.berth == null) {
            order(Order.WATCH);
        } else if (order() == Order.MOOR ? this.spell > REST && l.isDay() && !l.isThundering() : order() == Order.WATCH && this.spell < ROUND && (l.isDay() || this.spell < 1200)) {
            if (dark() && this.realm != null && !this.maiden && order() == Order.MOOR && life() > most() * .9F && SkyRaid.sets(l, this)) {
                return;                                                  // (r117) not a round over her own roofs: over the hills, to where there is something to be had
            }
            if (this.maiden && order() == Order.MOOR) {
                this.maiden = false;
                if (this.realm != null) {
                    jp.oror.reborn.realm.SkyDock.rises(l, this.realm, blockPosition());
                }
            }
            order(Order.WATCH);                                          // a round over the place by day,
        } else {
            order(Order.MOOR);                                           // and then it lies in its dock again
        }
    }

    /** Is it where the world moves, and not one she has tried her guns on for nothing. */
    private boolean at(ServerLevel l, Entity x) {
        if (!this.passed.isEmpty()) {
            this.passed.values().removeIf(t -> t < this.tickCount);
            if (this.passed.containsKey(x.getId())) {
                return false;
            }
        }
        return l.isPositionEntityTicking(x.blockPosition());
    }

    /** A ship of the other side. */
    boolean against(SkyShip x) {
        return x != this && x.isAlive() && x.order() != Order.LOST && x.dark() != dark();
    }

    boolean hostile(LivingEntity x) {
        if (!x.isAlive() || x.getVehicle() == this || x.isInvulnerable()) {
            return false;
        }
        if (x instanceof Player p) {
            return dark() && !p.isCreative() && !p.isSpectator() && !RebelPact.friend(p);
        }
        if (this.errand != null && !SkyRaid.fights(x)) {                 // (she has come for the store, not for those who live there)
            return false;
        }
        Mob own = captain();
        if (own != null && Sides.friends(own, x)) {
            return false;
        }
        return dark() ? RoyalMob.civilian(x) || x instanceof AbstractVillager : RoyalSovereign.hostile(x);
    }

    private static boolean flies(LivingEntity x) {
        return !x.onGround() && x.getY() > x.level().getHeight(Heightmap.Types.MOTION_BLOCKING, x.getBlockX(), x.getBlockZ()) + 5;
    }

    /** What is worth a battleship's powder: the great ones first, what flies before what walks; a lone zombie is the watch's business. */
    private double worth(ServerLevel l, LivingEntity x, boolean goes) {
        double far = Math.sqrt(x.distanceToSqr(this));
        boolean up = flies(x);
        if (far > REACH && !goes || !up && !l.canSeeSky(x.blockPosition().above())) {
            return 0;
        }
        double w = Math.min(400, x.getMaxHealth()) * (up ? 2 : 1);
        if (!up && x.getMaxHealth() < 60) {
            w = 20 * l.getEntitiesOfClass(LivingEntity.class, x.getBoundingBox().inflate(9, 5, 9), this::hostile).size() - 60;
        }
        return w * (goes ? 1.3 - far / 320 : 1.3 - far / REACH);
    }

    Mob captain() {
        for (Entity e : getPassengers()) {
            if (e instanceof Mob m && m.isAlive()) {
                return m;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the helm
    private double floor(ServerLevel l, double ahead) {
        double y = l.getMinBuildHeight();
        ShipPlan p = plan();
        double half = p == null ? 24 : Math.max(24, p.d / 2.0 - 6);
        for (double z = -half; z <= half + ahead; z += 12) {
            Vec3 at = world(new Vec3(0, 0, z));
            if (l.hasChunk((int) Math.floor(at.x) >> 4, (int) Math.floor(at.z) >> 4)) {
                y = Math.max(y, l.getHeight(Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(at.x), (int) Math.floor(at.z)));
            }
        }
        return y;
    }

    private void go(double wantSpeed, float wantYaw, double wantY, double quick) {
        boolean stays = this.homeWas == null && !(this.leaves > 0 && level().getGameTime() > this.leaves) && level() instanceof ServerLevel;
        if (stays && this.tickCount % 5 == 0) {
            this.brink = !((ServerLevel) level()).isPositionEntityTicking(BlockPos.containing(world(new Vec3(0, 0, 60))));
        }
        if (stays && this.brink && this.home != null) {
            // (r118, seen in the checks: after her foe she flew out of the land that is awake, and hung there like a picture till somebody came) Where nothing lives any more she turns back to those she belongs to
            BlockPos back = this.errand != null ? this.errand.town : this.home;
            wantYaw = (float) Math.toDegrees(Math.atan2(-(back.getX() + .5 - getX()), back.getZ() + .5 - getZ()));
            wantSpeed = Math.min(wantSpeed, .1);
        }
        this.speed += Mth.clamp(wantSpeed - this.speed, -0.006, 0.006);
        float turn = (float) (Mth.clamp(Mth.wrapDegrees(wantYaw - getYRot()), -1, 1) * (0.35 + Math.abs(this.speed) * 1.3));
        float yaw = Mth.wrapDegrees(getYRot() + turn);
        double a = Math.toRadians(yaw), up = Mth.clamp((wantY - getY()) * 0.03, -quick, quick);
        setYRot(yaw);
        this.speed *= getY() < wantY - 12 && getY() < this.clear ? 0.9 : 1;      // (first up, out of its dock and over the roofs, then away)
        if (stays && this.brink && !((ServerLevel) level()).isPositionEntityTicking(BlockPos.containing(getX() - Math.sin(a) * this.speed * 8, getY(), getZ() + Math.cos(a) * this.speed * 8))) {
            this.speed = 0;                                              // (on the very edge she only turns)
        }
        setPos(getX() - Math.sin(a) * this.speed, Mth.clamp(getY() + up, level().getMinBuildHeight() + 20, level().getMaxBuildHeight() + 40), getZ() + Math.cos(a) * this.speed);
    }

    private double clear;
    /** Before her the land sleeps. */
    private boolean brink;
    private int over = -1;

    /** (r117: the great ones are a hundred and fifty long) Two ships of one side never run into one another: the lighter goes over the heavier for as long as they are near. */
    private double clearOf(ServerLevel l, ShipPlan p, double low) {
        if (this.tickCount % 20 == getId() % 20 || this.over == -1) {
            this.over = 0;
            double mine = Math.hypot(p.w, p.d) / 2;
            for (SkyShip x : l.getEntitiesOfClass(SkyShip.class, new AABB(position(), position()).inflate(mine + 110, 150, mine + 110), x -> x != this && !this.against(x))) {
                ShipPlan q = x.plan();
                if (q == null || Math.hypot(x.getX() - getX(), x.getZ() - getZ()) > mine + Math.hypot(q.w, q.d) / 2 + 16) {
                    continue;
                }
                double a = p.w * p.d, b = q.w * q.d;
                if (a < b || a == b && getId() < x.getId()) {
                    this.over = Math.max(this.over, (int) (x.getY() + q.h - q.deep + p.deep + 8));
                }
            }
        }
        return this.over > 0 ? Math.max(low, this.over) : low;
    }

    private void course(ServerLevel l, ShipPlan p) {
        double low = floor(l, 26) + p.deep + 14;                         // (its keel fourteen over whatever is beneath and before it)
        low = clearOf(l, p, low);
        this.clear = low - 6;
        Vec3 h = Vec3.atCenterOf(this.home);
        Order o = order();
        if (this.leaves > 0 && l.getGameTime() > this.leaves) {          // she has done what she came for: up, and away
            go(FAST * 1.4, getYRot(), Math.max(low + 30, getY() + 6), 0.2);
            if (l.getGameTime() > this.leaves + 500 || this.errand != null && !l.isPositionEntityTicking(BlockPos.containing(world(new Vec3(0, 0, 60))))) {
                if (this.errand != null) {
                    this.errand.gone(l, this);
                }
                if (!isRemoved()) {
                    List.copyOf(getPassengers()).forEach(Entity::discard);
                    discard();
                }
            }
            return;
        }
        if (this.errand != null && o == Order.RAID && plunder(l, low)) {
            return;
        }
        if (this.berth != null && (o == Order.MOOR || o == Order.MEND)) {
            moor(low);
            return;
        }
        if (this.foe != null && (o == Order.MEET || o == Order.HELP || o == Order.RAID) && Math.hypot(this.foe.getX() - h.x, this.foe.getZ() - h.z) < LEASH) {
            // round about it, its side to it: nearer when it is far, wider when it is close
            double dx = this.foe.getX() - getX(), dz = this.foe.getZ() - getZ(), far = Math.hypot(dx, dz), keep = kind() == ShipPlan.Kind.CARRIER ? 88 : o == Order.MEET ? 44 : 34;
            float to = (float) Math.toDegrees(Math.atan2(-dx, dz)), off = (float) Mth.clamp(90 - (far - keep) * 2.2, 25, 130);
            if (o == Order.HELP && !p.under.isEmpty() && kind() != ShipPlan.Kind.CARRIER) {                 // now and then straight over them, and what she has under her keel falls; once over them she turns her side to them again
                if (this.runs < 0 && this.tickCount >= this.runNext && far > 30 && far < 120) {
                    this.runs = this.tickCount;
                }
                if (this.runs >= 0) {
                    if (this.tickCount - this.runs > 320 || local(this.foe.position()).z < -24) {
                        this.runs = -1;
                        this.runNext = this.tickCount + 380;
                    } else {
                        go(FAST * .8, far < 16 ? getYRot() : to, low + 4, 0.16);
                        return;
                    }
                }
            }
            float left = Mth.wrapDegrees(to - off), right = Mth.wrapDegrees(to + off);
            float want = Math.abs(Mth.wrapDegrees(left - getYRot())) < Math.abs(Mth.wrapDegrees(right - getYRot())) ? left : right;
            go(far > keep * 1.6 ? FAST : 0.26, want, Math.max(low, o == Order.MEET ? this.foe.getY() + 2 : low + 6), 0.16);
            return;
        }
        double dx = getX() - h.x, dz = getZ() - h.z, far = Math.hypot(dx, dz), wide = o == Order.MEND ? 26 : this.wide;
        double t = Math.atan2(dz, dx) + 0.5;                             // the ring over its home, always a little ahead of itself
        Vec3 to = far > wide * 2.2 ? h : new Vec3(h.x + Math.cos(t) * wide, 0, h.z + Math.sin(t) * wide);
        go(far > wide * 2.2 ? FAST : SLOW, (float) Math.toDegrees(Math.atan2(-(to.x - getX()), to.z - getZ())), Math.max(low, h.y + (o == Order.MEND ? 30 : 46)), 0.12);
    }

    /** On her errand; false: she fights, as any ship does. */
    private boolean plunder(ServerLevel l, double low) {
        SkyRaid.Errand e = this.errand;
        float to = (float) Math.toDegrees(Math.atan2(-(e.town.getX() - getX()), e.town.getZ() - getZ()));
        if (this.homeWas != null) {                                      // leaving her own country
            go(FAST * 1.2, to, low + 12, 0.16);
            if (Math.hypot(getX() - this.homeWas.getX(), getZ() - this.homeWas.getZ()) > 240 || !l.isPositionEntityTicking(BlockPos.containing(world(new Vec3(0, 0, 70)))) || this.spell > 2400) {
                SkyRaid.get(l).fades(l, this, false);
            }
            return true;
        }
        switch (e.phase) {
            case COMES -> go(FAST, to, low + 6, 0.16);
            case LANDS, PLUNDERS, LIFTS -> {
                if (e.drop == null) {
                    return false;
                }
                double dx = e.drop.getX() + .5 - getX(), dz = e.drop.getZ() + .5 - getZ(), far = Math.hypot(dx, dz);
                if (far > 44) {
                    go(FAST * .8, (float) Math.toDegrees(Math.atan2(-dx, dz)), low + 2, 0.16);
                } else {                                                 // she stands over it, as still as she can
                    this.speed = 0;
                    double step = Math.min(far, Math.min(0.3, 0.02 + far * 0.03));
                    setPos(getX() + (far < 1.0E-4 ? 0 : dx / far * step), getY() + Mth.clamp((low - getY()) * 0.03, -0.16, 0.16), getZ() + (far < 1.0E-4 ? 0 : dz / far * step));
                }
            }
            default -> {
                return false;
            }
        }
        return true;
    }

    /** Home: over the dock first, there turned as it lay, and down between its piers. */
    private void moor(double low) {
        double dx = this.berth.x - getX(), dz = this.berth.z - getZ(), far = Math.hypot(dx, dz), turn = Mth.wrapDegrees(this.berthYaw - getYRot());
        if (far > 34) {
            go(FAST, (float) Math.toDegrees(Math.atan2(-dx, dz)), Math.max(low, this.berth.y + 24), 0.16);
            return;
        }
        this.speed = 0;
        if (far < 0.05 && Math.abs(turn) < 0.5 && Math.abs(getY() - this.berth.y) < 0.02) {
            if (position().distanceToSqr(this.berth) > 1.0E-6) {
                setPos(this.berth);
                setYRot(this.berthYaw);
            }
            return;
        }
        double step = Math.min(far, Math.min(0.22, 0.02 + far * 0.03));
        boolean over = far < 0.6 && Math.abs(turn) < 2;
        double y = over ? getY() + Mth.clamp(this.berth.y - getY(), -Math.max(0.03, Math.min(0.12, (getY() - this.berth.y) * 0.03)), 0.1) : getY() < this.berth.y + 20 ? getY() + 0.12 : getY();
        if (getY() < this.berth.y + 3 && !over) {
            step = 0;
        }
        setYRot(Mth.wrapDegrees(getYRot() + (float) Mth.clamp(turn, -0.8, 0.8)));
        setPos(getX() + (far < 1.0E-4 ? 0 : dx / far * step), y, getZ() + (far < 1.0E-4 ? 0 : dz / far * step));
    }

    private void steer(ServerLevel l, ShipPlan p, Player at) {
        this.clear = -999;
        double low = floor(l, 10) + p.deep + 4, ahead = at.zza, turn = at.xxa;
        double want = ahead > 0 ? at.isSprinting() ? FAST * 1.5 : FAST : ahead < 0 ? -0.12 : this.speed * 0.6;
        float yaw = getYRot() - (float) Math.signum(turn) * 8;
        double y = getY();
        if (this.berth != null && Math.hypot(this.berth.x - getX(), this.berth.z - getZ()) < 6) {
            low = Math.min(low, this.berth.y);                          // (she may lie in her dock)
        }
        if (ahead > 0 && Math.abs(at.getXRot()) > 12) {
            y -= Math.signum(at.getXRot()) * 6;
        }
        boolean jump = jumps(at);
        go(want, turn == 0 ? getYRot() : yaw, Math.max(low, jump ? getY() + 8 : y), 0.22);
        if (at.swinging && at.swingTime <= 1) {
            Vec3 eye = at.getEyePosition(), to = eye.add(at.getLookAngle().scale(REACH + 30));
            var hit = l.clip(new net.minecraft.world.level.ClipContext(eye, to, net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, at));
            Vec3 on = local(hit.getLocation());
            int s = on.x > 0 ? 0 : 1;
            this.mark = hit.getLocation();
            if (Math.abs(on.x) > 8 && this.tickCount >= this.loaded[s]) {
                this.volley[s] = 0;
                this.loaded[s] = this.tickCount + RELOAD / 2;
            }
        }
        if (this.tickCount % 20 == 0) {
            at.displayClientMessage(Component.literal(kind().say + "　船体 " + (int) (100 * life() / most()) + "%　障壁 " + (this.ward.stands() ? (int) (100 * this.ward.part()) + "%" : "張り直し中") + (p.deck.isEmpty() ? "" : "　艦載機 " + (this.ready + this.out.size())) + "　左舷 " + ready(0) + "　右舷 " + ready(1)), true);
        }
    }

    private static java.lang.reflect.Field jumping;

    /** The key to jump, as the server has it of a rider. */
    private static boolean jumps(Player p) {
        try {
            if (jumping == null) {
                jumping = LivingEntity.class.getDeclaredField("jumping");
                jumping.setAccessible(true);
            }
            return jumping.getBoolean(p);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return false;
        }
    }

    private String ready(int s) {
        int t = this.loaded[s] - this.tickCount;
        return t <= 0 ? "装填済み" : "装填 " + (t / 20 + 1) + "秒";
    }

    // ------------------------------------------------------------------------------------- the guns
    private Vec3 mark;

    private void guns(ServerLevel l, ShipPlan p, Entity x) {
        boolean up = x instanceof SkyShip || x instanceof LivingEntity b && flies(b);
        Vec3 on = local(x.getBoundingBox().getCenter());
        double far = on.length();
        if (pilot() == null) {
            int s = on.x > 0 ? 0 : 1;
            if (far < REACH && Math.abs(on.z) < Math.abs(on.x) * 1.1 + 8 && this.volley[s] < 0 && this.tickCount >= this.loaded[s] && getPassengers().size() > 1 && clear(l, x)) {
                this.volley[s] = 0;
                this.loaded[s] = this.tickCount + RELOAD;
                this.mark = null;
            }
        }
        if (!p.main.isEmpty() && this.tickCount >= this.mainNext && on.z > 30 && Math.abs(on.x) < on.z * .3 && Math.abs(on.y) < on.z * .8 && far < REACH + 30 && clear(l, x)) {
            this.mainNext = this.tickCount + 240;                        // the long guns under her bow: before her only, both at once
            for (Vec3 g : p.main) {
                Vec3 from = world(g);
                if (shell(l, from, lead(from, x, 6), 6, 0.6F, 70F, 60F, 6F, "cannon_shell", "small_cannon_shell", "mortar_shell")) {
                    this.shots++;
                    l.sendParticles(ParticleTypes.EXPLOSION, from.x, from.y, from.z, 3, .6, .6, .6, 0);
                }
            }
            l.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), dark() ? SoundSource.HOSTILE : SoundSource.NEUTRAL, 9F, 0.6F);
        }
        if (!p.up.isEmpty() && up && far < REACH && this.tickCount >= this.upNext) {
            this.upNext = this.tickCount + 9;
            Vec3 from = world(p.up.get(this.tickCount / 9 % p.up.size()));
            if (shell(l, from, lead(from, x, 5.5), 5.5, 1.2F, 16F, 12F, 2.5F, "small_cannon_shell", "cannon_shell")) {
                this.flak++;
            }
        }
        if (!p.under.isEmpty() && !up && this.tickCount >= this.underNext && Math.abs(on.x) < 10 && Math.abs(on.z) < 20 && on.y < -10 && clear(l, x)) {
            this.underNext = this.tickCount + 5;                          // a stick of them, close together (seen: two bombs a second did less than the broadsides she gave up for them)
            for (int k = 0; k < Math.min(2, p.under.size()); k++) {
                if (shell(l, world(p.under.get((this.tickCount / 5 + k) % p.under.size())), new Vec3(x.getX(), x.getY(), x.getZ()), 0.9, 4F, 30F, 45F, 5F, "mortar_shell")) {
                    this.bombs++;
                }
            }
        }
    }

    /** The guns of a side go off one after the other, from the bow aft. */
    private void volleys(ServerLevel l, ShipPlan p) {
        for (int s = 0; s < 2; s++) {
            if (this.volley[s] < 0) {
                continue;
            }
            int n = this.volley[s]++, side = s == 0 ? 1 : -1;
            List<ShipPlan.Gun> of = p.side.stream().filter(g -> g.side() == side).toList();
            if (n % 2 != 0) {
                continue;
            }
            if (n / 2 >= of.size()) {
                this.volley[s] = -1;
                continue;
            }
            Vec3 from = world(of.get(of.size() - 1 - n / 2).at()), to = this.mark != null ? this.mark : this.foe != null ? lead(from, this.foe, 4.2) : null;
            if (to != null && shell(l, from, to, 4.2, 1.6F, 26F, 22F, 3.5F, "cannon_shell", "small_cannon_shell", "mortar_shell")) {
                this.shots++;
            }
        }
    }

    private Vec3 lead(Vec3 from, Entity x, double v) {
        Vec3 c = x.getBoundingBox().getCenter();
        if (x instanceof SkyShip q) {                                    // (some length of her, not her middle)
            c = q.parts[this.random.nextInt(LENGTHS)].getBoundingBox().getCenter();
        }
        return c.add(x.getDeltaMovement().scale(Math.min(30, c.distanceTo(from) / v)));
    }

    /** No one of its own so near the mark that the shell would have him too. */
    /** Nobody of her own beside him; and on a raid none of those who carry no arms (r118, seen in the raid's trial: two of ten villagers died of shells that were meant for the guards beside them). */
    private boolean clear(ServerLevel l, Entity x) {
        Mob own = captain();
        return own == null || l.getEntitiesOfClass(LivingEntity.class, x.getBoundingBox().inflate(6, 4, 6), q -> q != x && q.isAlive() && !(q instanceof net.minecraft.world.entity.animal.Animal) && (Sides.friends(own, q) || this.errand != null && q instanceof net.minecraft.world.entity.npc.AbstractVillager)).isEmpty();
    }

    private boolean shell(ServerLevel l, Vec3 from, Vec3 to, double v, float spread, float hit, float boom, float wide, String... kinds) {
        Projectile s = null;
        for (String k : kinds) {
            EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.fromNamespaceAndPath("superbwarfare", k)).orElse(null);
            if (t != null && t.create(l) instanceof Projectile q) {
                s = q;
                break;
            }
        }
        if (s == null) {
            return false;
        }
        Player at = pilot();
        s.setPos(from.x, from.y, from.z);
        s.setOwner(at != null ? at : captain());
        Sbw.call(s, "setDamage", hit);
        Sbw.call(s, "setExplosionDamage", boom);
        Sbw.call(s, "setExplosionRadius", wide);
        Sbw.call(s, "setExplosionDestroy", false);
        Vec3 d = to.subtract(from);
        double t = d.length() / v, g = s.isNoGravity() ? 0 : s.getGravity();
        d = d.add(0, 0.5 * g * t * t, 0);
        s.shoot(d.x, d.y, d.z, (float) v, spread);
        if (!l.addFreshEntity(s)) {
            return false;
        }
        SoundEvent bang = BuiltInRegistries.SOUND_EVENT.getOptional(ResourceLocation.fromNamespaceAndPath("superbwarfare", "mortar_fire")).orElse(SoundEvents.GENERIC_EXPLODE.value());
        l.playSound(null, from.x, from.y, from.z, bang, dark() ? SoundSource.HOSTILE : SoundSource.NEUTRAL, 5F, 0.7F + l.random.nextFloat() * 0.2F);
        Vec3 o = d.normalize();
        l.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, from.x + o.x, from.y + o.y, from.z + o.z, 4, .3, .3, .3, .02);
        l.sendParticles(ParticleTypes.FLASH, from.x + o.x, from.y + o.y, from.z + o.z, 1, 0, 0, 0, 0);
        return true;
    }

    // ------------------------------------------------------------------------------------- hurt, and lost
    @Override
    public boolean hurt(DamageSource s, float amount) {
        if (level().isClientSide || isRemoved() || order() == Order.LOST || s.is(DamageTypeTags.IS_FALL) || s.is(DamageTypeTags.IS_DROWNING) || s.is(DamageTypeTags.IS_FIRE) && s.getEntity() == null) {
            return false;
        }
        if (s.getEntity() instanceof LivingEntity by && (by.getVehicle() == this || by instanceof Player p && !dark() && !p.isCreative() || captain() != null && Sides.friends(captain(), by))) {
            return false;
        }
        if (s.getEntity() != null && s.getEntity().getVehicle() instanceof SkyShip) {
            amount *= 0.3F;                                             // (planks and plates against the like of her own guns: a fight of a minute or two)
        }
        // (a god's blow is millions: no more than a twentieth of her at once, nor more than a sixth in a few seconds)
        float n = Math.min(Math.min(amount, most() / 20F), most() / 6F - this.hurtNow);
        if (level() instanceof ServerLevel sl && this.ward.stands()) {    // (her ward first; what is over when it breaks is lost with it)
            Vec3 from = s.getSourcePosition() != null ? s.getSourcePosition() : s.getDirectEntity() != null ? s.getDirectEntity().position() : null;
            return this.ward.takes(sl, Math.min(amount, most() / 20F), from == null ? null : local(from));
        }
        if (n <= 0) {
            return false;
        }
        this.hurtNow += n;
        this.hits++;
        life(life() - n);
        level().playSound(null, blockPosition(), SoundEvents.ZOMBIE_ATTACK_WOODEN_DOOR, SoundSource.NEUTRAL, 3F, 0.5F);
        if (life() <= 0) {
            lose((ServerLevel) level());
        }
        return true;
    }

    private void lose(ServerLevel l) {
        order(Order.LOST);
        this.lostFor = 0;
        for (Entity e : List.copyOf(getPassengers())) {
            e.stopRiding();
        }
        SkyFleet.lost(l, this);
        l.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 8F, 0.5F);
    }

    /** Slowly down, afire, and the ground has what is left of her. */
    private void sink(ServerLevel l) {
        this.lostFor++;
        this.speed *= 0.995;
        double a = Math.toRadians(getYRot()), low = floor(l, 0) + 4;
        setYRot(Mth.wrapDegrees(getYRot() + 0.25F));
        setPos(getX() - Math.sin(a) * this.speed, getY() - Math.min(0.45, this.lostFor * 0.004), getZ() + Math.cos(a) * this.speed);
        if (this.lostFor % 12 == 0) {
            Vec3 at = world(new Vec3(this.random.nextGaussian() * 5, this.random.nextDouble() * 14 - 6, this.random.nextGaussian() * 16));
            l.sendParticles(ParticleTypes.EXPLOSION, at.x, at.y, at.z, 2, 1, 1, 1, 0);
            l.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 4F, 0.8F);
        }
        ShipPlan p = plan();
        if (getY() - (p == null ? 10 : p.deep) <= low - 4 || this.lostFor > 1200) {
            for (int z = -20; z <= 20; z += 10) {
                Vec3 at = world(new Vec3(0, -6, z));
                l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, at.x, at.y, at.z, 1, 0, 0, 0, 0);
            }
            l.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 10F, 0.6F);
            for (ItemStack st : List.of(new ItemStack(Items.IRON_INGOT, 24 + l.random.nextInt(24)), new ItemStack(Items.COPPER_INGOT, 32 + l.random.nextInt(32)), new ItemStack(Items.GUNPOWDER, 16 + l.random.nextInt(16)),
                new ItemStack(Items.GOLD_INGOT, 6 + l.random.nextInt(8)), new ItemStack(Items.EMERALD, 8 + l.random.nextInt(12)))) {
                spawnAtLocation(st);
            }
            if (this.errand != null) {
                this.errand.lost(l, this, blockPosition());
            }
            discard();
        }
    }
}
