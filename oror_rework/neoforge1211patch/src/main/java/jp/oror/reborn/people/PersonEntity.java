package jp.oror.reborn.people;

import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.OpenDoorGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/**
 * (r113) One of the people (Folk): at their place, about their work, and there to be spoken to (Services). They are no one's
 * enemy and no one's prey: a blow does not hurt them; three in a row, and they go home until the next day. The ones
 * PeopleKeeper sets out are not kept with the world (it sets them out again); one from an egg is.
 */
public class PersonEntity extends PathfinderMob {
    public final Folk folk;
    /** Set out by the keeper, not by a player's egg. */
    boolean keeper;
    @Nullable
    BlockPos home;
    private int blows;
    private long lastBlow;
    @Nullable
    private Player talking;

    public PersonEntity(EntityType<? extends PersonEntity> type, Level level, String id) {
        super(type, level);
        this.folk = Folk.ALL.get(id);
        if (this.getNavigation() instanceof GroundPathNavigation g) {
            g.setCanOpenDoors(true);
        }
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder attributes() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 200).add(Attributes.MOVEMENT_SPEED, 0.26).add(Attributes.FOLLOW_RANGE, 24).add(Attributes.KNOCKBACK_RESISTANCE, 0.8);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new OpenDoorGoal(this, true));
        this.goalSelector.addGoal(2, new MoveTowardsRestrictionGoal(this, 0.8));
        this.goalSelector.addGoal(4, new WaterAvoidingRandomStrollGoal(this, 0.55, 0.0008F));
        this.goalSelector.addGoal(5, new LookAtPlayerGoal(this, Player.class, 8F));
        this.goalSelector.addGoal(6, new RandomLookAroundGoal(this));
    }

    void settle(BlockPos at) {
        this.home = at;
        this.restrictTo(at, this.folk.roam());
    }

    @Override
    public boolean shouldBeSaved() {
        return !this.keeper && super.shouldBeSaved();
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag t) {
        super.addAdditionalSaveData(t);
        if (this.home != null) {
            t.putLong("OrorHome", this.home.asLong());
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag t) {
        super.readAdditionalSaveData(t);
        if (t.contains("OrorHome")) {
            this.settle(BlockPos.of(t.getLong("OrorHome")));
        }
    }

    // ------------------------------------------------------------------------------------- at work
    @Override
    public void aiStep() {
        super.aiStep();
        if (!(this.level() instanceof ServerLevel l)) {
            return;
        }
        if (this.talking != null) {
            if (!this.talking.isAlive() || this.talking.distanceToSqr(this) > 64 || !Services.speaking(this.talking, this)) {
                this.talking = null;
            } else {
                this.getNavigation().stop();
                this.getLookControl().setLookAt(this.talking, 30, 30);
            }
            return;
        }
        if ((this.tickCount + this.getId() * 7) % 50 == 0 && this.getNavigation().isDone()) {
            this.swing(InteractionHand.MAIN_HAND);
            Player near = l.getNearestPlayer(this, 24);
            if (near == null) {
                return;
            }
            double x = this.getX() + this.getLookAngle().x * 0.7, y = this.getY() + 0.95, z = this.getZ() + this.getLookAngle().z * 0.7;
            l.sendParticles(mote(), x, y, z, 2, 0.25, 0.12, 0.25, 0.01);          // (r113) at the hands, few and small: they hid the face
            SoundEvent s = sound();
            if (s != null && (this.tickCount / 50) % 3 == 0) {
                l.playSound(null, this.blockPosition(), s, SoundSource.NEUTRAL, 0.5F, 0.9F + this.random.nextFloat() * 0.3F);
            }
        }
    }

    private ParticleOptions mote() {
        return switch (this.folk.work()) {
            case "cook", "serve" -> ParticleTypes.SMOKE;
            case "forge" -> ParticleTypes.LAVA;
            case "study", "screen", "seal" -> ParticleTypes.ENCHANT;
            case "heal", "pray" -> ParticleTypes.HAPPY_VILLAGER;
            case "brew" -> ParticleTypes.WITCH;
            case "train", "guard" -> ParticleTypes.CRIT;
            case "farm", "bloom", "flower" -> ParticleTypes.COMPOSTER;
            case "sing" -> ParticleTypes.NOTE;
            case "star", "dream" -> new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(1F, 0.95F, 0.75F), 0.6F);
            case "end" -> ParticleTypes.WHITE_ASH;
            case "fish" -> ParticleTypes.FISHING;
            case "bee" -> ParticleTypes.FALLING_HONEY;
            case "lamp" -> ParticleTypes.FLAME;
            case "run" -> ParticleTypes.CLOUD;
            case "build" -> ParticleTypes.CRIT;
            default -> ParticleTypes.WAX_ON;
        };
    }

    @Nullable
    private SoundEvent sound() {
        return switch (this.folk.work()) {
            case "cook" -> SoundEvents.CAMPFIRE_CRACKLE;
            case "forge" -> SoundEvents.ANVIL_USE;
            case "study", "desk" -> SoundEvents.BOOK_PAGE_TURN;
            case "brew" -> SoundEvents.BREWING_STAND_BREW;
            case "sing" -> SoundEvents.NOTE_BLOCK_HARP.value();
            case "build" -> SoundEvents.WOOD_HIT;
            case "fish" -> SoundEvents.FISHING_BOBBER_THROW;
            case "bee" -> SoundEvents.BEE_LOOP;
            case "coin" -> SoundEvents.CHAIN_HIT;
            case "farm" -> SoundEvents.CROP_BREAK;
            default -> null;
        };
    }

    // ------------------------------------------------------------------------------------- spoken to
    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (player instanceof ServerPlayer p) {
            this.talking = p;
            Services.open(p, this);
        }
        return InteractionResult.sidedSuccess(this.level().isClientSide);
    }

    public String line() {
        return this.folk.lines().get(this.random.nextInt(this.folk.lines().size()));
    }

    // ------------------------------------------------------------------------------------- struck
    @Override
    public boolean hurt(DamageSource by, float amount) {
        if (by.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return super.hurt(by, amount);
        }
        if (this.level() instanceof ServerLevel l && by.getEntity() instanceof ServerPlayer p) {
            long now = l.getGameTime();
            this.blows = now - this.lastBlow < 200 ? this.blows + 1 : 1;
            this.lastBlow = now;
            l.sendParticles(ParticleTypes.ENCHANTED_HIT, this.getX(), this.getY() + 1, this.getZ(), 12, 0.3, 0.5, 0.3, 0.1);
            p.displayClientMessage(Component.literal(this.folk.name() + "「" + (this.blows == 1 ? "……いま、何か？" : this.blows == 2 ? "やめてもらおうか" : "今日はもう帰らせてもらう") + "」"), false);
            if (this.blows >= 3 && !p.isCreative()) {
                PeopleKeeper.away(this.folk.id(), now + 24000);
                l.sendParticles(ParticleTypes.POOF, this.getX(), this.getY() + 1, this.getZ(), 30, 0.4, 0.8, 0.4, 0.05);
                l.playSound(null, this.blockPosition(), SoundEvents.ILLUSIONER_MIRROR_MOVE, SoundSource.NEUTRAL, 1F, 1F);
                this.discard();
            }
        }
        return false;
    }

    @Override
    public boolean canBeSeenAsEnemy() {
        return false;
    }

    @Override
    public boolean canBeSeenByAnyone() {
        return false;
    }

    @Override
    public boolean canAttack(LivingEntity e) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean canBeLeashed() {
        return false;
    }
}
