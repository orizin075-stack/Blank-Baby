package jp.oror.reborn.purge;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

/**
 * (r113, the user: "何なら将軍とかやってきて一騎当千されるからだいぶキツイ", "村人王国に将軍はいるよ 参考で見てみ") The kingdom's own general (RoyalRole.GENERAL: sword and shield, his spells, his
 * orders to the men about him) at the head of a purge: he goes in before his men, alone against all of them. What he always was, and for this day twice the life, and
 * two things a sword like his does among many: he cuts down all about him, and he breaks through a line to the one he has chosen. Both are shown before they fall.
 */
final class General {
    private static final ResourceLocation LIFE = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "purge_general");
    private static final DustParticleOptions GOLD = new DustParticleOptions(new Vector3f(0.95F, 0.72F, 0.25F), 1.3F), RED = new DustParticleOptions(new Vector3f(0.9F, 0.12F, 0.1F), 1.3F);
    final RoyalMob mob;
    final ServerBossEvent bar = new ServerBossEvent(Component.literal("村人将軍"), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_10);
    /** Who has fallen by his hand, and how often he swept and broke through (the check). */
    int slain, sweeps, charges;
    private int act, left;
    private long next, cry;
    private Vec3 from, to;
    private final List<UUID> struck = new ArrayList<>();

    General(RoyalMob mob) {
        this.mob = mob;
        this.bar.setDarkenScreen(false);
        AttributeInstance a = mob.getAttribute(Attributes.MAX_HEALTH);
        if (a != null && !a.hasModifier(LIFE)) {
            a.addPermanentModifier(new AttributeModifier(LIFE, 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
        mob.setHealth(mob.getMaxHealth());
    }

    /** Every tick while the purge goes on. */
    void tick(ServerLevel l, Purge.Op op, long now) {
        this.bar.setProgress(Math.max(0F, Math.min(1F, this.mob.getHealth() / this.mob.getMaxHealth())));
        if (now % 20 == 0) {
            this.bar.setName(Component.literal("§6村人将軍§r　一騎当千" + (this.slain == 0 ? "" : "　―　" + this.slain + "人斬り")));
        }
        if (!this.mob.isAlive() || this.mob.isNoAi()) {
            return;
        }
        if (this.act == 1) {
            sweep(l);
            return;
        }
        if (this.act == 2) {
            charge(l);
            return;
        }
        if (now % 5 != 0 || now < this.next) {
            return;
        }
        if (now >= this.cry) {
            this.cry = now + 700;
            this.next = now + 30;
            l.playSound(null, this.mob.blockPosition(), SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 6F, 1.25F);
            for (LivingEntity u : l.getEntitiesOfClass(RoyalMob.class, this.mob.getBoundingBox().inflate(28), LivingEntity::isAlive)) {
                u.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 240, 0));
                u.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 240, 0));
                l.sendParticles(GOLD, u.getX(), u.getY(1.1), u.getZ(), 6, .3, .2, .3, 0);
            }
            return;
        }
        List<LivingEntity> near = foes(l, 5.5);
        if (near.size() >= 2 || near.size() == 1 && l.random.nextInt(4) == 0) {
            this.act = 1;
            this.left = 16;
            l.playSound(null, this.mob.blockPosition(), SoundEvents.TRIDENT_THUNDER.value(), SoundSource.HOSTILE, 0.7F, 1.7F);
            warn(l, "千人斬り");
            return;
        }
        LivingEntity t = this.mob.getTarget();
        double d = t == null ? 0 : t.distanceTo(this.mob);
        if (t != null && t.isAlive() && d > 8 && d < 26 && this.mob.hasLineOfSight(t)) {
            this.act = 2;
            this.left = 26;
            this.from = this.mob.position();
            this.to = t.position().add(t.position().subtract(this.from).normalize().scale(4));
            this.struck.clear();
            l.playSound(null, this.mob.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 1.6F, 1.3F);
            warn(l, "敵中突破");
        }
    }

    /** Sixteen ticks of warning, a ring as wide as the blow; then all within it. */
    private void sweep(ServerLevel l) {
        this.left--;
        this.mob.getNavigation().stop();
        if (this.left > 0) {
            for (int i = 0; i < 10; i++) {
                double a = i * Math.PI / 5 + this.left * 0.2;
                l.sendParticles(RED, this.mob.getX() + Math.cos(a) * 5.5, this.mob.getY() + 0.2, this.mob.getZ() + Math.sin(a) * 5.5, 1, 0, 0, 0, 0);
            }
            return;
        }
        this.act = 0;
        this.next = l.getGameTime() + 70;
        this.sweeps++;
        this.mob.swing(InteractionHand.MAIN_HAND, true);
        for (int i = 0; i < 12; i++) {
            double a = i * Math.PI / 6;
            l.sendParticles(ParticleTypes.SWEEP_ATTACK, this.mob.getX() + Math.cos(a) * 3.4, this.mob.getY(0.55), this.mob.getZ() + Math.sin(a) * 3.4, 1, 0, 0, 0, 0);
        }
        l.playSound(null, this.mob.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.HOSTILE, 2F, 0.6F);
        for (LivingEntity f : foes(l, 5.5)) {
            blow(l, f, 0.35F, f.position().subtract(this.mob.position()).normalize().scale(0.9).add(0, 0.45, 0));
        }
    }

    /** A line drawn to the one he has chosen and past him; then through it. */
    private void charge(ServerLevel l) {
        this.left--;
        Vec3 way = this.to.subtract(this.from).multiply(1, 0, 1);
        double far = way.length();
        if (far < 1) {
            this.act = 0;
            return;
        }
        Vec3 n = way.normalize();
        if (this.left > 12) {
            for (double d = 1; d < far; d += 1.5) {
                l.sendParticles(RED, this.from.x + n.x * d, this.from.y + 0.25, this.from.z + n.z * d, 1, 0.1, 0, 0.1, 0);
            }
            this.mob.getNavigation().stop();
            return;
        }
        this.mob.setDeltaMovement(n.x * far / 11, Math.max(-0.4, this.mob.getDeltaMovement().y), n.z * far / 11);
        this.mob.hasImpulse = true;
        l.sendParticles(GOLD, this.mob.getX(), this.mob.getY(0.5), this.mob.getZ(), 5, .3, .5, .3, 0);
        for (LivingEntity f : foes(l, 2.4)) {
            if (!this.struck.contains(f.getUUID())) {
                this.struck.add(f.getUUID());
                blow(l, f, 0.45F, new Vec3(-n.z, 0.35, n.x).scale(l.random.nextBoolean() ? 0.8 : -0.8).add(0, 0.7, 0));
            }
        }
        if (this.left <= 0) {
            this.act = 0;
            this.charges++;
            this.next = l.getGameTime() + 90;
            this.mob.setDeltaMovement(this.mob.getDeltaMovement().scale(0.2));
        }
    }

    /** A share of his sword's own strength; from a shield it glances off. */
    private void blow(ServerLevel l, LivingEntity f, float share, Vec3 push) {
        float dmg = (float) this.mob.getAttributeValue(Attributes.ATTACK_DAMAGE) * share;
        if (f.hurt(this.mob.damageSources().mobAttack(this.mob), dmg)) {
            f.push(push.x, push.y, push.z);
            f.hurtMarked = true;
        }
    }

    private List<LivingEntity> foes(ServerLevel l, double r) {
        return l.getEntitiesOfClass(LivingEntity.class, new AABB(this.mob.blockPosition()).inflate(r + 1), f -> f.isAlive() && f.distanceTo(this.mob) <= r + f.getBbWidth() * 0.5
            && (f instanceof Raider || f instanceof Player p && !p.isCreative() && !p.isSpectator() && this.mob.canAttack(p) || f == this.mob.getTarget()));
    }

    private void warn(ServerLevel l, String what) {
        for (ServerPlayer p : l.players()) {
            if (p.distanceToSqr(this.mob) < 20 * 20) {
                p.displayClientMessage(Component.literal("村人将軍：" + what + " ―― 離れろ").withStyle(ChatFormatting.RED), true);
            }
        }
    }

    void end() {
        this.bar.removeAllPlayers();
    }
}
