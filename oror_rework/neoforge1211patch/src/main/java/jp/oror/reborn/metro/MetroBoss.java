package jp.oror.reborn.metro;

import java.util.LinkedHashMap;
import java.util.Map;
import jp.oror.reborn.waza.WazaEngine;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.MoveTowardsRestrictionGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.DeferredSpawnEggItem;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * (r118) One of the eight great ones of the three great cities (SK-*, GM-*): what he is by his kind (Who); his thirty techniques run on the mod's own engine (waza/waza_metro.json, WazaEngine.drive), a warning before each. He fights
 * in three measures of his life, each heavier than the last; he does not leave his arena, and if nobody is left there he goes back to his work, whole.
 */
public final class MetroBoss extends Monster {
    /** role 0 the mage, 1 the general, 2 the king. */
    public record Who(String id, String name, Metro city, int role, float life, float blow, double armour, double pace, float wide, float tall, BossEvent.BossBarColor bar, String word) {
    }

    public static final Map<String, Who> ALL = new LinkedHashMap<>();
    public static final Map<String, EntityType<MetroBoss>> TYPES = new LinkedHashMap<>();

    static {
        who("end_mage", "終焉大魔導士", Metro.TERMINUS, 0, 45000, 20, 12, .27, .8F, 2.9F, BossEvent.BossBarColor.PURPLE, "座標は、すでに決まっている");
        who("end_general", "終焉将軍", Metro.TERMINUS, 1, 65000, 30, 22, .33, .9F, 3.1F, BossEvent.BossBarColor.WHITE, "名乗れ。――よい、いざ");
        who("end_king", "エンダー王", Metro.TERMINUS, 2, 120000, 38, 26, .31, 1.5F, 4.6F, BossEvent.BossBarColor.PURPLE, "この天穹の下で、終わりを知れ");
        who("hell_mage", "煉獄大魔導士", Metro.PURGATORY, 0, 45000, 20, 12, .25, 1.0F, 2.5F, BossEvent.BossBarColor.GREEN, "炉の温度が、良い頃合いだ");
        who("hell_general", "煉獄将軍", Metro.PURGATORY, 1, 90000, 40, 28, .28, 1.6F, 3.7F, BossEvent.BossBarColor.RED, "鎚で語ろうぞ！");
        who("hell_king", "煉獄王", Metro.PURGATORY, 2, 80000, 32, 24, .28, 1.3F, 3.2F, BossEvent.BossBarColor.YELLOW, "黄金の庭へようこそ、挑戦者よ");
        who("luck_king", "賭博王", Metro.JACKPOT, 2, 75000, 28, 16, .32, .7F, 2.2F, BossEvent.BossBarColor.YELLOW, "イカサマはしない。だから負けない");
        who("luck_mad", "狂賭怪人", Metro.JACKPOT, 0, 70000, 28, 14, .34, .8F, 2.5F, BossEvent.BossBarColor.PINK, "ヒャハ！　命も賭けようじゃないか！");
    }

    private static void who(String id, String name, Metro city, int role, float life, float blow, double armour, double pace, float wide, float tall, BossEvent.BossBarColor bar, String word) {
        ALL.put(id, new Who(id, name, city, role, life, blow, armour, pace, wide, tall, bar, word));
    }

    static Who of(Metro m, int role) {
        return ALL.values().stream().filter(w -> w.city == m && w.role == role).findFirst().orElse(null);
    }

    public final Who who;
    private final ServerBossEvent bar;
    private int measure;
    /** The taboo broken before him ("": none); how heavy his blows and how quick his feet are by it; one of his shadows; the ghost of one who serves the king. */
    String taboo = "";
    public float heft = 1;
    double haste = 1;
    private boolean far;
    public boolean shade, phantom;
    private String more = "";
    /** (the checks) He does only what he is told. */
    boolean told;

    public MetroBoss(EntityType<? extends MetroBoss> type, Level level, String id) {
        super(type, level);
        this.who = ALL.get(id);
        this.xpReward = 2000;
        this.bar = new ServerBossEvent(Component.literal(this.who.name), this.who.bar, BossEvent.BossBarOverlay.NOTCHED_6);
        this.setPersistenceRequired();
    }

    static AttributeSupplier.Builder attributes(Who w) {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, w.life).add(Attributes.ATTACK_DAMAGE, w.blow).add(Attributes.ARMOR, w.armour).add(Attributes.ARMOR_TOUGHNESS, 8).add(Attributes.MOVEMENT_SPEED, w.pace)
            .add(Attributes.FOLLOW_RANGE, 64).add(Attributes.KNOCKBACK_RESISTANCE, 1).add(Attributes.STEP_HEIGHT, 1.6);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(3, new MeleeAttackGoal(this, 1.1, true));
        this.goalSelector.addGoal(5, new MoveTowardsRestrictionGoal(this, 1));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 24));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
    }

    /** Whom he fights: a player who is in the fight, and whoever raises a hand against him; none of his own city. */
    public boolean foe(LivingEntity t) {
        if (t == null || t == this || !t.isAlive() || t instanceof MetroBoss || t.getTags().contains(MetroLife.TAG)) {
            return false;
        }
        return t instanceof Player p ? !p.isCreative() && !p.isSpectator() : t.getTags().contains("oror_metro_foe") || t == this.getLastHurtByMob() || t instanceof net.minecraft.world.entity.Mob m && m.getTarget() == this;
    }

    @Override
    public boolean canAttack(LivingEntity t) {
        return super.canAttack(t) && foe(t);
    }

    /** From his second measure on the king of the End fights on his wings. */
    public boolean flies() {
        return this.who.id.equals("end_king") && this.measure > 0;
    }

    /** What is said after his name. */
    void called(String s) {
        this.more = s;
        this.bar.setName(Component.literal(this.who.name + s));
    }

    void pace() {
        this.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(this.who.pace * this.haste * (1 + .1 * this.measure) * (this.far ? 1.7 : 1));
    }

    @Override
    public void remove(RemovalReason why) {
        super.remove(why);
        if (!this.level().isClientSide) {
            MetroTaboo.end(this);
        }
    }

    /** 0, 1, 2: how far his life is gone, by thirds. */
    public int measure() {
        return this.measure;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        ServerLevel l = (ServerLevel) this.level();
        this.bar.setProgress(Math.clamp(this.getHealth() / this.getMaxHealth(), 0F, 1F));
        if (this.told) {
            return;
        }
        LivingEntity t = this.getTarget();
        if (t != null && !foe(t)) {
            this.setTarget(null);
            t = null;
        }
        if (this.tickCount % 10 == 0 && (t == null || this.random.nextInt(24) == 0)) {
            Player p = l.getNearestPlayer(this.getX(), this.getY(), this.getZ(), 56, e -> e instanceof Player q && foe(q));
            if (p != null) {
                this.setTarget(p);
            }
        }
        if (this.tickCount % 10 == 5 && t != null && this.far != this.distanceToSqr(t) > (this.far ? 14 * 14 : 24 * 24)) {
            this.far = !this.far;                                       // (whoever runs from him is run after)
            this.pace();
        }
        int now = this.getHealth() < this.getMaxHealth() / 3 ? 2 : this.getHealth() < this.getMaxHealth() * 2 / 3 ? 1 : 0;
        if (now > this.measure) {
            this.measure = now;
            this.addTag(WazaEngine.EARNEST);
            this.pace();
            this.bar.setName(Component.literal(this.who.name + this.more + (now == 1 ? " ―― 本気" : " ―― 極")));
            this.bar.setDarkenScreen(now == 2);
            l.playSound(null, this.blockPosition(), SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 1.4F, now == 2 ? .8F : 1.1F);
            MetroFight.wave(l, this, now);
        }
        MetroFight.hold(l, this);
        MetroTaboo.tick(this);
        WazaEngine.drive(this, true);
    }

    /** One blow takes no more than a thirtieth of his life: a fight has to be fought. */
    @Override
    public boolean hurt(DamageSource by, float amount) {
        if (!by.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (by.is(DamageTypeTags.IS_FALL) || by.is(DamageTypeTags.IS_FIRE) && this.who.city == Metro.PURGATORY || by.is(DamageTypeTags.IS_DROWNING)) {
                return false;
            }
            amount = Math.min(amount, this.getMaxHealth() / 30);
        }
        return super.hurt(by, amount);
    }

    @Override
    public void die(DamageSource by) {
        super.die(by);
        if (!this.isDeadOrDying()) {                                    // (he has stood up again: the phoenix)
            return;
        }
        if (this.level() instanceof ServerLevel l && !this.told && !this.phantom) {
            MetroFight.fallen(l, this, by);
        }
    }

    @Override
    public void startSeenByPlayer(ServerPlayer p) {
        super.startSeenByPlayer(p);
        if (!this.shade) {
            this.bar.addPlayer(p);
        }
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer p) {
        super.stopSeenByPlayer(p);
        this.bar.removePlayer(p);
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    @Override
    public boolean canChangeDimensions(Level from, Level to) {
        return false;
    }

    @Override
    public boolean fireImmune() {
        return this.who == null || this.who.city == Metro.PURGATORY;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag t) {
        super.addAdditionalSaveData(t);
        t.putInt("OrorMeasure", this.measure);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag t) {
        super.readAdditionalSaveData(t);
        this.measure = t.getInt("OrorMeasure");
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    public static final class Registry {
        private static final Map<String, Item> EGGS = new LinkedHashMap<>();

        private Registry() {
        }

        private static ResourceLocation rl(String path) {
            return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path);
        }

        @SubscribeEvent
        public static void register(RegisterEvent e) {
            e.register(Registries.ENTITY_TYPE, h -> {
                for (Who w : ALL.values()) {
                    EntityType<MetroBoss> t = EntityType.Builder.<MetroBoss>of((type, level) -> new MetroBoss(type, level, w.id), MobCategory.MONSTER).sized(w.wide, w.tall).eyeHeight(w.tall * .88F).clientTrackingRange(10).updateInterval(2)
                        .build("oror_supreme_bosses:" + w.id);
                    TYPES.put(w.id, t);
                    h.register(rl(w.id), t);
                }
            });
            e.register(Registries.ITEM, h -> {
                for (Who w : ALL.values()) {
                    Item i = new DeferredSpawnEggItem(() -> TYPES.get(w.id), w.city == Metro.TERMINUS ? 0x1A1224 : w.city == Metro.PURGATORY ? 0x8A1A20 : 0xF6F2EA, w.role == 2 ? 0xFFD04A : w.role == 1 ? 0xC0C0D8 : 0xB070FF, new Item.Properties());
                    EGGS.put(w.id, i);
                    h.register(rl(w.id + "_spawn_egg"), i);
                }
            });
        }

        @SubscribeEvent
        public static void attributes(EntityAttributeCreationEvent e) {
            TYPES.forEach((id, t) -> e.put(t, MetroBoss.attributes(ALL.get(id)).build()));
        }

        @SubscribeEvent
        public static void tab(BuildCreativeModeTabContentsEvent e) {
            if (e.getTabKey().location().equals(rl("supreme_entities"))) {
                EGGS.values().forEach(e::accept);
            }
        }
    }
}
