package jp.oror.reborn.raid;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.people.Arena;
import jp.oror.reborn.people.Folk;
import jp.oror.reborn.people.PeopleKeeper;
import jp.oror.reborn.realm.Realms;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import jp.oror.reborn.vehicle.Sbw;
import jp.oror.reborn.vehicle.Supply;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.phys.AABB;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ギルドや闘技場とかはきちんと機能してる？　神襲来の時はそれらも役割を持つように") What the houses of a kingdom are for on the day the gods come (AllOut).
 * In the capital each is where its keeper is (Folk); a kingdom the villagers have built up has its tavern, its smithy, its store and its barracks for some of them.
 * <ul>
 * <li>The guild calls the adventurers out, and posts one notice for every player there: a god beaten back.</li>
 * <li>The arena opens its gates: its champions fight on the town's side for once.</li>
 * <li>The infirmary has the fallen on their feet again, a few at a time, while it goes on; the church heals who is worst hurt.</li>
 * <li>The smithy mends the tanks, the helicopters and the guns, and keeps them in shells.</li>
 * <li>The sealer binds a god for three breaths, now and again; the minstrel's song quickens the men; the inn has the children in, and no god's blow falls there.</li>
 * <li>The witch of strength strikes with her own fist; and the goddess of endings puts off one end: the king's.</li>
 * </ul>
 */
public final class Stations {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    private static final String[][] KEEPER = {
        {"guild", "mirei", "緊急依頼です！　冒険者の皆さん、出番ですよ！　……どうか、ご無事で"},
        {"arena", "gozo", "門を開けろォ！　今日の相手は神様だ、客席は要らねえ！"},
        {"clinic", "byakuto", "担架をこちらへ。……閉じていた目を、開けます"},
        {"church", "clemens", "扉は開いている。倒れた者から、火のそばへ"},
        {"forge", "shirin", "……機械が、泣いてる。全部、直す"},
        {"seal", "juno", "三つ数えるあいだだけ、閉じる。……その隙に"},
        {"song", "noel", "さあ、今日の歌は、いま歌わなきゃ意味がない！"},
        {"inn", "tomari", "子どもはこっちだよ！　戸を閉めて、いちばん奥へ！"},
        {"witch", "grete", "魔法？　いいえ、筋肉よ！"},
        {"end", "metsuen", "……まだ、あなたたちの番ではないから"}};

    private final ServerLevel level;
    private final AllOut war;
    private final Map<String, BlockPos> at = new LinkedHashMap<>();
    /** What each has done (the log). */
    private final Map<String, Integer> did = new java.util.TreeMap<>();
    private int spoken;
    private boolean endSpent;

    Stations(ServerLevel level, AllOut war, Calamity.Place place) {
        this.level = level;
        this.war = war;
        CitadelSites.Site s = CitadelSites.capital();
        if (place.name().equals("王都") && s != null) {
            for (String[] k : KEEPER) {
                Folk f = Folk.ALL.get(k[1]);
                this.at.put(k[0], s.toWorld(f.x(), f.y(), f.z()));
            }
            return;
        }
        Map<String, BlockPos> houses = Realms.houses(level, place.middle());
        if (houses.isEmpty()) {                                         // a kingdom the world was made with: its people do what they can in its middle
            this.at.put("guild", place.middle());
            this.at.put("clinic", place.middle());
            this.at.put("forge", place.middle());
            return;
        }
        for (String[] k : new String[][] {{"tavern", "guild"}, {"barracks", "arena"}, {"store", "clinic"}, {"forge", "forge"}, {"home_3", "inn"}, {"keep", "church"}}) {
            if (houses.containsKey(k[0])) {
                this.at.put(k[1], houses.get(k[0]));
            }
        }
    }

    boolean has(String k) {
        return this.at.containsKey(k);
    }

    private void done(String k, int n) {
        this.did.merge(k, n, Integer::sum);
    }

    String told() {
        StringBuilder b = new StringBuilder();
        this.did.forEach((k, v) -> b.append(b.isEmpty() ? "" : " ").append(k).append('=').append(v));
        return b.toString();
    }

    /** Every second of the day. t: since it began. */
    void step(List<SupremeEntity> gods, long t, boolean capital) {
        if (t >= 80 && this.spoken < KEEPER.length && t % 40 < 20) {
            String[] k = KEEPER[this.spoken++];
            while (!has(k[0]) && this.spoken < KEEPER.length) {
                k = KEEPER[this.spoken++];
            }
            if (has(k[0])) {
                Folk f = Folk.ALL.get(k[1]);
                this.war.crowd(Component.literal(capital ? "§e" + f.title() + "・" + f.name() + "：§f「" + k[2] + "」" : "§e" + house(k[0]) + "が動き出した"));
                opens(k[0], gods);
            }
        }
        if (t % 100 < 20) {
            if (has("church")) {
                church();
            }
            if (has("forge")) {
                forge(t);
            }
        }
        if (t % 200 < 20 && t > 300 && has("clinic")) {
            int n = Calamity.recall(this.level, this.at.get("clinic"), capital ? 4 : 2);
            done("clinic", n);
        }
        if (t % 700 < 20 && t > 400 && has("seal")) {
            seal(gods);
        }
        if (t % 400 < 20 && has("song")) {
            for (Mob m : men(1)) {
                m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 420, 1));
                m.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 420, 0));
                this.level.sendParticles(ParticleTypes.NOTE, m.getX(), m.getY(1.2), m.getZ(), 1, 0.3, 0.1, 0.3, 1);
                done("song", 1);
            }
        }
        if (t % 160 < 20 && t > 200 && has("witch")) {
            SupremeEntity g = gods.get(this.level.random.nextInt(gods.size()));
            this.level.sendParticles(ParticleTypes.EXPLOSION, g.getX(), g.getY(0.5), g.getZ(), 6, 1, 1, 1, 0);
            this.level.sendParticles(ParticleTypes.CRIT, g.getX(), g.getY(0.5), g.getZ(), 40, 1, 1, 1, 0.6);
            this.level.playSound(null, g.blockPosition(), SoundEvents.MACE_SMASH_GROUND_HEAVY, SoundSource.NEUTRAL, 3F, 0.8F);
            this.war.people(g, 0.005F);
            done("witch", 1);
        }
        if (t > 1000 && t < 1020 && has("arena")) {
            opens("arena", gods);
        }
    }

    private static String house(String k) {
        return switch (k) {
            case "guild" -> "冒険者の集う酒場";
            case "arena" -> "兵舎の腕自慢たち";
            case "clinic" -> "手当ての場";
            case "church" -> "祈りの間";
            case "forge" -> "銃工房";
            case "inn" -> "子どもたちの避難所";
            default -> k;
        };
    }

    private void opens(String k, List<SupremeEntity> gods) {
        BlockPos p = this.at.get(k);
        this.level.playSound(null, p, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 4F, 1.1F);
        switch (k) {
            case "guild" -> {
                String[] names = {"剣士カイル", "弓使いエルナ", "魔導士ロッタ", "盾持ちバルド", "双剣のシグ", "僧兵オルト"};
                RoyalRole[] as = {RoyalRole.IMPERIAL, RoyalRole.GUARD, RoyalRole.MAGE, RoyalRole.BODYGUARD, RoyalRole.IMPERIAL, RoyalRole.ARCHMAGE};
                int n = has("arena") && has("seal") ? 6 : 3;
                for (int i = 0; i < n; i++) {
                    RoyalMob m = this.war.join(as[i], p, gods);
                    if (m != null) {
                        m.setCustomName(Component.literal("冒険者・" + names[i]));
                        m.setCustomNameVisible(true);
                        m.addTag(AllOut.ADVENTURER);
                        done("guild", 1);
                    }
                }
            }
            case "arena" -> {
                int n = this.did.getOrDefault("arena", 0);
                for (Mob m : Arena.champions(this.level, n, 3)) {
                    this.war.join(m, p, gods);
                    done("arena", 1);
                }
            }
            case "inn" -> {
                if (this.level.isPositionEntityTicking(p)) {
                    for (Villager v : this.level.getEntitiesOfClass(Villager.class, new AABB(p).inflate(220, 60, 220), x -> x.isBaby() && x.isAlive())) {
                        BlockPos in = PeopleKeeper.stand(this.level, p);
                        if (in != null) {
                            v.teleportTo(in.getX() + .5, in.getY(), in.getZ() + .5);
                            done("inn", 1);
                        }
                    }
                }
            }
            default -> {
            }
        }
    }

    private List<Mob> men(double under) {
        return this.level.getEntitiesOfClass(Mob.class, this.war.box(), m -> m.isAlive() && !m.isNoAi() && (m instanceof RoyalMob r ? r.role() != RoyalRole.KING : GodInvasion.defender(m)) && m.getHealth() <= m.getMaxHealth() * under);
    }

    private void church() {
        List<Mob> hurt = new ArrayList<>(men(0.6));
        hurt.sort(Comparator.comparingDouble(m -> m.getHealth() / m.getMaxHealth()));
        for (Mob m : hurt.subList(0, Math.min(8, hurt.size()))) {
            m.heal(m.getMaxHealth() * (m instanceof RoyalMob r && r.role() == RoyalRole.GENERAL ? 0.06F : 0.4F));
            this.level.sendParticles(ParticleTypes.HEART, m.getX(), m.getY(1.1), m.getZ(), 4, 0.4, 0.3, 0.4, 0);
            done("church", 1);
        }
    }

    private void forge(long t) {
        for (Entity v : this.war.vehicles()) {
            Object h = Sbw.call(v, "getHealth"), m = Sbw.call(v, "getMaxHealth");
            if (h instanceof Number a && m instanceof Number b && a.floatValue() < b.floatValue() * 0.95F) {
                Sbw.call(v, "setHealth", Math.min(b.floatValue(), a.floatValue() + b.floatValue() * 0.12F));
                this.level.sendParticles(ParticleTypes.ELECTRIC_SPARK, v.getX(), v.getY() + 1.5, v.getZ(), 16, 1.2, 0.6, 1.2, 0.1);
                done("forge", 1);
            }
            if (t % 600 < 20) {
                Supply.stock(v);
            }
        }
    }

    private void seal(List<SupremeEntity> gods) {
        SupremeEntity g = gods.stream().max(Comparator.comparingInt((SupremeEntity x) -> Whim.playing(x) ? 0 : 1).thenComparingDouble(x -> Raid.active(x) ? Raid.health(x) : 0)).orElse(null);
        if (g == null) {
            return;
        }
        g.getPersistentData().putLong("ororFreezeUntil", this.level.getGameTime() + 60);
        for (int i = 0; i < 48; i++) {
            double a = i * Math.PI / 8, y = i / 48.0 * (g.getBbHeight() + 1);
            this.level.sendParticles(ParticleTypes.ENCHANT, g.getX() + Math.cos(a) * (g.getBbWidth() + 0.6), g.getY() + y, g.getZ() + Math.sin(a) * (g.getBbWidth() + 0.6), 2, 0, 0, 0, 0);
        }
        this.level.playSound(null, g.blockPosition(), SoundEvents.CHAIN_PLACE, SoundSource.NEUTRAL, 4F, 0.6F);
        this.war.crowd(Component.literal("§b封印師・ユーノが" + g.spec.name + "を三秒、閉じた！"));
        done("seal", 1);
    }

    /** The king's last life at its end: put off, once (KingStand). */
    boolean puts(LivingEntity king) {
        if (this.endSpent || !has("end")) {
            return false;
        }
        this.endSpent = true;
        done("end", 1);
        this.level.sendParticles(ParticleTypes.WHITE_ASH, king.getX(), king.getY(1), king.getZ(), 120, 1.5, 1.5, 1.5, 0);
        this.level.playSound(null, king.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.NEUTRAL, 3F, 0.6F);
        this.war.crowd(Component.literal("§5終焉の女神・滅焉媛命：§f「……王よ。あなたの終わりは、わたしが預かります」"));
        LOG.info(String.format(Locale.ROOT, "STATION-END {\"king\":\"%s\"}", king.getName().getString()));
        return true;
    }
}
