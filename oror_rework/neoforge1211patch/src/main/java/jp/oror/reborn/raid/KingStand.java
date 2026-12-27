package jp.oror.reborn.raid;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.king.KingCinema;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "国王も全力で応戦するしぎり倒せるかな？") The king stands up to the gods that come upon his kingdom (Calamity, GodAssault): he leaves his throne, comes down beside the nearest of them, and
 * goes from one to the next with everything he has, through all four of his lives. In every check before it he was dead in ten seconds or in twenty-five: a god's blow is
 * millions, and his own did nothing to one. While he stands, what he loses is reckoned by the second and not by the blow - a little for each god at him that plays, much more
 * for one in earnest (Whim) - and each of his blows takes a set part of a god's strength, whatever it has learnt (Raid.royal). Against all seven it is a near thing. In everything else he is as he was.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class KingStand {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    /**
     * Of one life, a second: to a god that plays, to one in earnest. (r115: were .0051 and .0165, measured while his Heartstop kept him on his feet for half a minute after the end of a life, and
     * that was what he won by; without it he fell twice in two fights. By the four fights' own reckoning a seventh less gives what was meant: his last form, and four times in five it is enough.)
     */
    static double playing = 0.0044, inEarnest = 0.0142;
    /** Of a god's strength, a blow of his (four in three seconds). */
    static float blow = 0.03F;
    static KingStand now;
    static String last = "";

    private final ServerLevel level;
    private final RoyalMob king;
    private final Vec3 home;
    private final long since;
    /** As he was: his four forms are for this fight, and are his again after it. */
    private final CompoundTag before;
    private final double luck;
    private final Map<UUID, Long> hitBy = new HashMap<>();
    private final ServerBossEvent bar = new ServerBossEvent(Component.literal("国王"), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_10);
    private boolean mine;
    private SupremeEntity foe;
    private int felled, life, blows, filmed, held, refused, undone;
    private double lost, vigor = 1;

    private KingStand(ServerLevel level, RoyalMob king) {
        this.level = level;
        this.king = king;
        this.home = king.position();
        this.since = level.getGameTime();
        this.luck = 0.9 + level.random.nextDouble() * 0.3;              // his last form is needed, and four times in five it is enough (measured)
        this.life = king.lifePhase();
        CompoundTag t = GodInvasion.king(king);
        if (t == null) {
            t = new CompoundTag();
            king.saveWithoutId(t);
        }
        this.before = t;
    }

    /** The king who lives within so many blocks of it, if none has stood up yet. */
    static void rise(ServerLevel l, BlockPos middle, int reach) {
        if (now != null || !Raid.enabled() || Calamity.now != null && Calamity.now.kingFell) {
            return;
        }
        l.getEntitiesOfClass(RoyalMob.class, new AABB(middle).inflate(reach, 120, reach), m -> m.isAlive() && m.role() == RoyalRole.KING && !m.isNoAi() && m.sovereign() != null)
            .stream().min(Comparator.comparingDouble(m -> m.distanceToSqr(Vec3.atCenterOf(middle)))).ifPresent(k -> {
                now = new KingStand(l, k);
                now.say("§6§l国王、出陣", "§e「余の民に手を出したな。――神であろうと、容赦はせぬ」");
                LOG.info("KING-STANDS {\"at\":\"{}\",\"life\":{},\"health\":{}}", k.blockPosition().toShortString(), k.lifePhase(), (int) k.getHealth());
            });
    }

    /** (EntityTickHub, before all else) Time stopped does not hold him in his stand: the god of the outer art had held him eighty seconds in the film of his first return. */
    public static void free(net.neoforged.neoforge.event.tick.EntityTickEvent.Pre e) {
        KingStand s = now;
        if (s != null && e.getEntity() == s.king && s.king.getPersistentData().contains("ororFreezeUntil")) {
            s.king.getPersistentData().remove("ororFreezeUntil");
            s.held++;
        }
    }

    /** Whether the blow is his, in his stand. */
    static boolean his(DamageSource s) {
        return now != null && s.getEntity() == now.king;
    }

    /** Every fifth tick while gods are at large (GodInvasion); gods: those that have come. */
    static void tick(List<SupremeEntity> gods, long t) {
        KingStand s = now;
        if (s == null) {
            return;
        }
        gods = new ArrayList<>(gods);
        gods.removeIf(g -> !g.isAlive() || g.isRemoved() || g.level() != s.level || g.distanceToSqr(s.king) > 300 * 300);
        if (!s.king.isAlive() || s.king.isRemoved()) {
            s.end(gods.isEmpty() ? "both" : "fell");
            return;
        }
        if (gods.isEmpty()) {
            if (Calamity.now != null && Calamity.now.come < Calamity.SEVEN.length) {
                return;                                                 // more of them are coming
            }
            s.end("won");
            return;
        }
        s.fight(gods, t);
    }

    private void fight(List<SupremeEntity> gods, long t) {
        if (king.lifePhase() != life) {
            life = king.lifePhase();
            vigor = 1;
            jp.oror.reborn.movie.Movies.sky((net.minecraft.server.level.ServerLevel) king.level(), "villager_king", king.position(), 160, 220, null);      // (r117) he stands up again, and the sky is his
            LOG.info("KING-LIFE {\"form\":\"{}\",\"life\":{},\"t\":{},\"gods\":{},\"felled\":{}}", king.getName().getString(), life, t - since, gods.size(), felled);
        }
        gods.sort(Comparator.comparingDouble(g -> g.distanceToSqr(king)));
        if (foe == null || !gods.contains(foe)) {                       // (wherever it goes: he is beside it with a blow)
            LOG.info("KING-FOE {\"t\":{},\"god\":\"{}\",\"instead\":\"{}\",\"why\":\"{}\"}", t - since, gods.get(0).spec.id, foe == null ? "" : foe.spec.id,
                foe == null ? "first" : !foe.isAlive() ? "dead" : foe.isRemoved() ? "gone " + foe.getRemovalReason() : "far " + (int) foe.distanceTo(king));
            foe = gods.get(0);                                          // one at a time, to its end (from the nearest to the nearest he brought none of them down)
        }
        for (int i = 0; i < gods.size(); i++) {
            SupremeEntity g = gods.get(i);
            // none of them walks off from this; the nearest three have him before them
            var k = g.getPersistentData().getCompound(GodInvasion.KEY);
            k.putLong("Until", Math.max(k.getLong("Until"), t + 400));
            if (i < 3 && g.distanceToSqr(king) < 40 * 40 && g.getTarget() != king && g.validEnemy(king)) {
                g.setTarget(king);
            }
            if (!Raid.active(g) && g.distanceToSqr(king) < 48 * 48) {
                Raid.begin(g, level, true);
            }
        }
        if (Calamity.now != null) {
            Calamity.now.blood = t;
        }
        if (KingCinema.overdue(king)) {
            LOG.info("KING-FILM-HELD {\"t\":{},\"ticking\":{},\"riding\":{}}", t - since, level.isPositionEntityTicking(king.blockPosition()), king.isPassenger());
            KingCinema.cut(king, level);
        }
        boolean film = KingCinema.playing(king);
        filmed += film ? 1 : 0;
        if ((t - since) % 200 < 5) {
            long near = gods.stream().filter(g -> t - hitBy.getOrDefault(g.getUUID(), -1000L) <= 40 || g.distanceToSqr(king) < 12 * 12 && g.getTarget() == king).count();
            LOG.info("KING-FIGHT {\"t\":{},\"foe\":\"{}\",\"foeLeft\":{},\"foeFar\":{},\"blows\":{},\"filmed\":{},\"held\":{},\"atHim\":{},\"earnest\":{},\"gods\":{},\"life\":{},\"livesLost\":{}}", t - since, foe.spec.id,
                Raid.active(foe) ? (int) (100 * Raid.health(foe) / Raid.max(foe)) : -1, (int) foe.distanceTo(king), blows, filmed * 5, held, near, gods.stream().filter(g -> !Whim.playing(g)).count(), gods.size(), life,
                String.format(Locale.ROOT, "%.2f", lost));
        }
        if (king.getTarget() != foe && !film) {
            king.setTarget(foe);
        }
        if (!Raid.active(foe)) {
            Raid.begin(foe, level, true);
        }
        if (!film && t % 15 < 5) {
            strike(foe);
        }
        if (t % 20 < 5) {
            if (!film) {
                bleed(gods, t);
            }
            show(gods);
        }
    }

    /** With all his might, wherever it is: beside it, and a blow. */
    private void strike(SupremeEntity g) {
        double near = 3 + g.getBbWidth();
        if (king.distanceTo(g) > near + 2) {
            BlockPos at = GodInvasion.street(level, g, g.blockPosition(), g, 0, (int) near + 4);
            Vec3 to = at == null ? g.position() : Vec3.atBottomCenterOf(at);
            level.sendParticles(ParticleTypes.FLASH, king.getX(), king.getY(0.5), king.getZ(), 1, 0, 0, 0, 0);
            king.teleportTo(to.x, to.y, to.z);
            king.resetFallDistance();
        }
        king.getLookControl().setLookAt(g, 180F, 90F);
        king.swing(InteractionHand.MAIN_HAND, true);
        blows++;
        if (Raid.royal(g, level, king, blow)) {
            felled++;
            LOG.info("KING-FELLS {\"god\":\"{}\",\"t\":{},\"life\":{},\"livesLost\":{}}", g.spec.id, level.getGameTime() - since, king.lifePhase(), String.format(Locale.ROOT, "%.2f", lost));
        }
        level.sendParticles(ParticleTypes.SWEEP_ATTACK, g.getX(), g.getY(0.6), g.getZ(), 4, 0.6, 0.6, 0.6, 0);
        level.playSound(null, g.blockPosition(), SoundEvents.PLAYER_ATTACK_CRIT, SoundSource.NEUTRAL, 2F, 0.7F);
        if (life >= 2) {
            LightningBolt b = EntityType.LIGHTNING_BOLT.create(level);
            if (b != null) {
                b.moveTo(g.position());
                b.setVisualOnly(true);
                level.addFreshEntity(b);
            }
        }
    }

    /**
     * (r114, in the tests: with all the town's guns behind him he won in his third form, a life to spare) Against the seven he comes to his last form at the least: if they fall faster
     * than he is worn down, those that are left press him the harder. Nobody eases off when it goes ill for him.
     */
    private double pace(List<SupremeEntity> gods) {
        if (Calamity.now == null) {
            return 1;
        }
        double left = Math.max(0, Calamity.SEVEN.length - Calamity.now.come);
        for (SupremeEntity g : gods) {
            left += Raid.active(g) ? Math.clamp(Raid.health(g) / (double) Math.max(1, Raid.max(g)), 0, 1) : 1;
        }
        double due = (Calamity.SEVEN.length - left) / Calamity.SEVEN.length * 3.5;
        return life + 1 - vigor < due - 0.1 ? 1.45 : 1;
    }

    /** What a second at close quarters with them has cost him. */
    private void bleed(List<SupremeEntity> gods, long t) {
        double share = 0;
        int at = 0;
        SupremeEntity by = null;
        for (SupremeEntity g : gods) {                                  // (nearest first) three at a time can come at him; the rest have the others before them
            if (at >= 3) {
                break;
            }
            if (t - hitBy.getOrDefault(g.getUUID(), -1000L) <= 40 || g.distanceToSqr(king) < 12 * 12 && g.getTarget() == king) {
                share += Whim.playing(g) ? playing : inEarnest * (AllOut.now != null && AllOut.now.capital() ? 1.2 : 1);      // (the capital has the more to throw in: sixteen tanks, eight aircraft, the houses of the town)
                by = g;
                at++;
            }
        }
        share = Math.min(0.05, share * luck * pace(gods));
        if (by == null || share <= 0) {
            return;
        }
        lost += share;
        vigor -= share;                                                 // (reckoned here: what his arts heal him of had given him two lives back in one fight and none in the next)
        if (vigor > 0.0005) {
            king.sovereign().healTo((float) (vigor * king.getMaxHealth()));
            return;
        }
        if (life >= 3 && AllOut.now != null && AllOut.now.stations.puts(king)) {
            vigor = 0.35;                                               // one end put off (Stations)
            king.sovereign().healTo((float) (vigor * king.getMaxHealth()));
            return;
        }
        // the end of this life, as a blow of theirs would make it
        mine = true;
        try {
            for (MobEffectInstance ef : List.copyOf(king.getActiveEffects())) {
                var key = net.minecraft.core.registries.BuiltInRegistries.MOB_EFFECT.getKey(ef.getEffect().value());
                if (key != null && (key.getPath().contains("evasion") || key.getPath().contains("abyssal_shroud") || key.getPath().equals("resistance")
                    || key.getPath().equals("heartstop"))) {               // (r115, in the logs: his own Heartstop puts every wound off, this one too, and he stood at one heart for eighteen seconds)
                    king.removeEffect(ef.getEffect());
                }
            }
            int before = king.lifePhase();
            for (int i = 0; i < 3 && king.isAlive() && king.lifePhase() == before; i++) {
                king.sovereign().healTo(1F);
                king.sovereign().incoming(1.0E29F);
                king.invulnerableTime = 0;
                king.hurt(king.damageSources().mobAttack(by), 4000F);
            }
            if (king.isAlive() && king.lifePhase() == before && refused++ < 40) {
                LOG.info("KING-END-REFUSED {\"t\":{},\"life\":{},\"undone\":{},\"spared\":{},\"health\":{},\"under\":\"{}\"}", level.getGameTime() - since, before, undone, king.isInvulnerable(), king.getHealth(),
                    king.getActiveEffects().stream().map(x -> x.getEffect().getRegisteredName()).toList());
            }
        } finally {
            mine = false;
        }
    }

    /** Their blows are counted, not taken. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void blow(LivingIncomingDamageEvent e) {
        KingStand s = now;
        if (s != null && !s.mine && e.getEntity() == s.king && e.getSource().getEntity() instanceof SupremeEntity g) {
            s.hitBy.put(g.getUUID(), s.level.getGameTime());
            e.setCanceled(true);
        }
    }

    /** (r114, in the tests: he stood twelve seconds more with a life at its end, for he slipped and warded the blow that was to end it) That one is not slipped, warded nor missed. */
    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void theEnd(LivingIncomingDamageEvent e) {
        KingStand s = now;
        if (s != null && s.mine && e.getEntity() == s.king && (e.isCanceled() || e.getAmount() < 4000F)) {
            s.undone++;
            e.setCanceled(false);
            e.setAmount(4000F);
        }
    }

    private void show(List<SupremeEntity> gods) {
        long earnest = gods.stream().filter(g -> !Whim.playing(g)).count();
        bar.setName(Component.literal("§6国王 応戦中　" + (life == 0 ? "" : "復活 " + life + "／3　") + "残る神 " + gods.size() + (earnest > 0 ? "　§4本気 " + earnest : "") + "　§e討ち取った神 " + felled));
        bar.setProgress(Math.max(0F, Math.min(1F, king.getHealth() / king.getMaxHealth())));
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(king) < 200 * 200) {
                bar.addPlayer(p);
            } else {
                bar.removePlayer(p);
            }
        }
    }

    private void say(String big, String small) {
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(king) < 220 * 220) {
                p.sendSystemMessage(Component.literal(small));
                if (p.connection != null) {
                    p.connection.send(new ClientboundSetTitlesAnimationPacket(6, 60, 16));
                    p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
                    p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
                }
            }
        }
    }

    private void end(String how) {
        now = null;
        if (Calamity.now != null) {
            Calamity.now.kingFell = true;
        }
        bar.removeAllPlayers();
        double left = king.isAlive() ? 100.0 * king.getHealth() / king.getMaxHealth() : 0;
        if (how.equals("won")) {
            say("§6§l国王、勝利", felled > 0 ? "§e「……ふん。神も、存外もろいものよ」" : "§e「逃げたか。次は、無いぞ」");
            king.setTarget(null);
            rest();
        } else {
            say("§4§l国王、倒れる", "§c" + felled + "柱を討ち取り、力尽きた");
        }
        last = String.format(Locale.ROOT, "{\"end\":\"%s\",\"felled\":%d,\"life\":%d,\"healthLeft\":%.0f,\"livesLost\":%.2f,\"seconds\":%d,\"luck\":%.2f}", how, felled, king.lifePhase(), left, lost, (level.getGameTime() - since) / 20, luck);
        LOG.info("KING-STOOD {}", last);
    }

    /** Back on his throne in his own shape, his returns unspent (he would have begun the next fight, a player's, in his last form). */
    private void rest() {
        BlockPos at = BlockPos.containing(home);
        if (!level.isPositionEntityTicking(at)) {
            return;
        }
        before.putString("id", EntityType.getKey(king.getType()).toString());
        before.putFloat("Health", king.getMaxHealth());
        king.discard();
        net.minecraft.world.entity.Entity x = EntityType.loadEntityRecursive(before, level, q -> {
            q.moveTo(home.x, home.y, home.z, q.getYRot(), 0F);
            return q;
        });
        boolean back = x instanceof RoyalMob m && level.tryAddFreshEntityWithPassengers(m);
        if (back) {
            RoyalMob m = (RoyalMob) x;
            m.sovereign().healTo(m.getMaxHealth());
            level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, home.x, home.y + 1, home.z, 40, 0.5, 1, 0.5, 0.2);
        }
        LOG.info("KING-RESTS {\"back\":{},\"life\":{},\"health\":{}}", back, back ? ((RoyalMob) x).lifePhase() : -1, back ? (int) ((RoyalMob) x).getHealth() : 0);
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
    }
}
