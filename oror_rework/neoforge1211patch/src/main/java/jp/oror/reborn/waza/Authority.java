package jp.oror.reborn.waza;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.raid.Raid;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;

/**
 * (r113, the user: "読み直して姿かたち能力分析し直し") the standing powers the settings give some gods that nothing in the fight showed: a thing they
 * are, not a technique they use. Only in a raid ({@link Raid}: a player's fight with a god), each small, each told to the one who meets it.
 * <ul>
 * <li>Hephaistos: a way of attack seen once is designed against: the same weapon again and again tells less and less (to -30%), another tells whole;</li>
 * <li>Arcana: now and then a blow is fated to miss; Ain Soph Aur: he takes the branch in which it did not land (what missed is added to the next that lands);</li>
 * <li>Ouroboros: a shot's end is joined to its beginning, and it is the shooter's;</li>
 * <li>Angra Mainyu: the most murderous of the last five seconds is answered with a curse of the same;</li>
 * <li>Gokuka: whoever strikes it from near is stained: for five seconds healing takes by half;</li>
 * <li>Elseria and Merlinus: a spell's own conditions are rewritten: magic tells half.</li>
 * </ul>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Authority {
    private static final String STAIN = "OrorStainedUntil";
    private static final int WAYS = 6;                              // the ways of attack Hephaistos keeps

    private record Known(int times, long last) {
    }

    private static final Map<SupremeEntity, Map<String, Known>> DESIGNS = new WeakHashMap<>();
    private static final Map<SupremeEntity, Map<UUID, Float>> MALICE = new WeakHashMap<>();
    private static final Map<SupremeEntity, Long> ANSWER = new WeakHashMap<>();

    private Authority() {
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void blow(LivingDamageEvent.Pre e) {
        if (!(e.getEntity() instanceof SupremeEntity b) || !(b.level() instanceof ServerLevel sl) || b.spec == null || !Raid.active(b)
            || e.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY) || !(e.getSource().getEntity() instanceof LivingEntity by) || e.getNewDamage() <= 0) {
            return;
        }
        DamageSource s = e.getSource();
        long now = sl.getGameTime();
        switch (b.spec.id) {
            case "hephaistos" -> {
                Map<String, Known> known = DESIGNS.computeIfAbsent(b, x -> new HashMap<>());
                known.values().removeIf(k -> now - k.last > 300);
                String way = way(s, by);
                Known k = known.get(way);
                int times = k == null ? 1 : k.last == now ? k.times : k.times + 1;
                if (k != null || known.size() < WAYS) {
                    known.put(way, new Known(times, now));
                }
                int steps = Math.min(6, times / 6);
                if (steps > 0) {
                    e.setNewDamage(e.getNewDamage() * (1 - 0.05F * steps));
                    if (times % 6 == 0 && times <= 36) {
                        tell(by, "§b工廠がその攻撃への耐性を設計した（-" + steps * 5 + "%）。別の武器や魔法なら、まだ通る");
                        sl.sendParticles(ParticleTypes.ELECTRIC_SPARK, b.getX(), b.getY(0.6), b.getZ(), 24, b.getBbWidth() * 0.5, b.getBbHeight() * 0.3, b.getBbWidth() * 0.5, 0.2);
                        sl.playSound(null, b.blockPosition(), SoundEvents.ANVIL_USE, SoundSource.HOSTILE, 0.8F, 1.5F);
                    }
                }
            }
            case "arcana" -> {
                if (b.getRandom().nextInt(8) == 0) {
                    owe(b, by, e.getNewDamage());
                    miss(e, sl, b, by, "§e運命の糸が手繰られ、一撃は外れた——その重みは次の一撃に乗る");
                } else {
                    paid(e, b, by);
                }
            }
            case "ain_sof_aur" -> {
                if (b.getRandom().nextInt(9) == 0) {
                    owe(b, by, e.getNewDamage());
                    miss(e, sl, b, by, "§d「当たらなかった世界」が選ばれた——次の一撃は、二つの世界の分だけ重い");
                    sl.sendParticles(ParticleTypes.REVERSE_PORTAL, b.getX(), b.getY(0.5), b.getZ(), 30, 0.5, 0.8, 0.5, 0.05);
                } else {
                    paid(e, b, by);
                }
            }
            case "ouroboros" -> {
                if (s.getDirectEntity() instanceof Projectile && b.getRandom().nextInt(4) == 0) {
                    float back = Math.min(8.0F, e.getNewDamage());
                    miss(e, sl, b, by, "§5終わりが始まりへ結ばれ、撃った弾が自分へ帰ってきた");
                    by.hurt(b.damageSources().indirectMagic(b, b), back);
                }
            }
            case "angra_mainyu" -> {
                Map<UUID, Float> m = MALICE.computeIfAbsent(b, x -> new HashMap<>());
                m.merge(by.getUUID(), e.getNewDamage(), Float::sum);
                long due = ANSWER.computeIfAbsent(b, x -> now + 100);
                if (now >= due) {
                    ANSWER.put(b, now + 100);
                    UUID most = m.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse(null);
                    m.clear();
                    if (most != null && sl.getEntity(most) instanceof LivingEntity t && t.isAlive() && t.distanceToSqr(b) < 48 * 48) {
                        t.addEffect(new MobEffectInstance(MobEffects.WITHER, 80, 1), b);
                        sl.sendParticles(ParticleTypes.SQUID_INK, t.getX(), t.getY(0.5), t.getZ(), 20, 0.4, 0.6, 0.4, 0.02);
                        tell(t, "§8いちばん強い害意が、あなた自身へ返された");
                    }
                }
            }
            case "gokuka" -> {
                if (s.getDirectEntity() == by && by.distanceToSqr(b) < 25) {
                    if (by.getPersistentData().getLong(STAIN) < now) {
                        tell(by, "§5呪いの飛沫を浴びた：5秒間、回復が半分になる");
                        sl.sendParticles(ParticleTypes.WITCH, by.getX(), by.getY(0.6), by.getZ(), 12, 0.3, 0.5, 0.3, 0.02);
                    }
                    by.getPersistentData().putLong(STAIN, now + 100);
                }
            }
            case "elseria", "merlinus" -> {
                if (magic(s)) {
                    e.setNewDamage(e.getNewDamage() * 0.5F);
                    if (now % 20 < 3) {
                        tell(by, "§b術の成り立つ条件が書き換えられ、魔法は半ば解けた");
                    }
                }
            }
            default -> {
            }
        }
    }

    /** What a blow that was made to miss would have done: the next to land carries it (a fight of a quarter of an hour is not to grow longer by chance alone). */
    private static final Map<SupremeEntity, Map<UUID, Float>> OWED = new WeakHashMap<>();

    /** And the second's room that blow would have filled: the next has it over its own. */
    private static final Map<SupremeEntity, Float> ROOM = new WeakHashMap<>();

    public static float owedRoom(SupremeEntity b) {
        return ROOM.getOrDefault(b, 0F);
    }

    public static void roomTaken(SupremeEntity b) {
        ROOM.remove(b);
    }

    private static void owe(SupremeEntity b, LivingEntity by, float amount) {
        float told = Raid.landable(b, amount);
        if (told > 0F) {
            ROOM.merge(b, told, Float::sum);
        }
        OWED.computeIfAbsent(b, x -> new HashMap<>()).merge(by.getUUID(), amount, Float::sum);
    }

    private static void paid(LivingDamageEvent.Pre e, SupremeEntity b, LivingEntity by) {
        Map<UUID, Float> m = OWED.get(b);
        Float f = m == null ? null : m.remove(by.getUUID());
        if (f != null) {
            e.setNewDamage(e.getNewDamage() + f);
        }
    }

    @SubscribeEvent
    public static void heal(LivingHealEvent e) {
        LivingEntity t = e.getEntity();
        if (!t.level().isClientSide && t.getPersistentData().contains(STAIN)) {
            if (t.getPersistentData().getLong(STAIN) > t.level().getGameTime()) {
                e.setAmount(e.getAmount() * 0.5F);
            } else {
                t.getPersistentData().remove(STAIN);
            }
        }
    }

    /** How a blow was dealt: its kind, and the thing in the hand. */
    private static String way(DamageSource s, LivingEntity by) {
        ItemStack held = by.getMainHandItem();
        return s.getMsgId() + "|" + (magic(s) || held.isEmpty() ? "" : net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(held.getItem()).toString());
    }

    private static boolean magic(DamageSource s) {
        String id = s.typeHolder().unwrapKey().map(k -> k.location().toString()).orElse("");
        return id.startsWith("irons_spellbooks:") || id.endsWith(":magic") || id.endsWith(":indirect_magic") || id.contains("_magic") || s.is(DamageTypeTags.WITCH_RESISTANT_TO);
    }

    private static void miss(LivingDamageEvent.Pre e, ServerLevel sl, SupremeEntity b, LivingEntity by, String said) {
        e.setNewDamage(0);
        sl.sendParticles(ParticleTypes.END_ROD, b.getX(), b.getY(0.6), b.getZ(), 10, 0.5, 0.6, 0.5, 0.08);
        sl.playSound(null, b.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.HOSTILE, 1.0F, 1.6F);
        tell(by, said);
    }

    private static void tell(LivingEntity to, String said) {
        if (to instanceof ServerPlayer p) {
            p.displayClientMessage(Component.literal(said), true);
        }
    }
}
