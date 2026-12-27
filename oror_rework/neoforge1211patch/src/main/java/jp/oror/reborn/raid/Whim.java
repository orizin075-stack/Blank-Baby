package jp.oror.reborn.raid;

import java.util.Map;
import jp.oror.reborn.RebornConfig;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.movie.Cast;
import jp.oror.reborn.movie.Domains;
import jp.oror.reborn.waza.WazaEngine;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "七禍来襲や神の襲撃は遊びだからね 本気は出さない ただし興味をひいたりしたら話は別") The seven come to play. While one plays it uses its common and special techniques only, opens
 * no domain, and a player takes a third of his health from a blow and no more. Whoever goes on hitting it, lives through its blows, or takes half its strength has its
 * interest; then it is in earnest: its domain at once, every technique, and its blows are what a god's are.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Whim {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    public static final String PLAY = WazaEngine.PLAY;
    private static final String FUN = "OrorFun", AT = "OrorFunAt";
    private static final float SHARE = 0.34F;
    /** Who is caught easily, and what they say then. */
    private static final Map<String, Double> KEEN = Map.of("innocence", 2.0, "brutality", 1.5, "forbidden_arcana", 1.2);
    private static final Map<String, String> WORDS = Map.of(
        "innocence", "わあ、すごいすごい！　ねえ、もっと。……ほんきで、あそぼ？",
        "sweet_pact", "おや……。あなたのことは、契約抜きで欲しくなりました",
        "forbidden_arcana", "未知の反応を確認。……全術式を、開く",
        "relentless_research", "素晴らしい検体です。……出し惜しみは、やめにしましょう",
        "cursed_love", "まあ……まだ壊れないのね。好きになってしまいそう",
        "fallen_savior", "お前は、強いな。……なら、本気で救ってやる",
        "brutality", "ハハッ、硬ぇ！　硬ぇなあ、おい！　……ここからは、本気だ");
    /** For the check. */
    static int earnest;

    private Whim() {
    }

    static void play(SupremeEntity g) {
        g.addTag(PLAY);
    }

    static boolean playing(Entity e) {
        return e.getTags().contains(PLAY);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void light(LivingDamageEvent.Pre e) {
        if (e.getEntity() instanceof Player p && e.getSource().getEntity() instanceof SupremeEntity g && playing(g)) {
            e.setNewDamage(Math.min(e.getNewDamage(), p.getMaxHealth() * SHARE));
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void blow(LivingDamageEvent.Post e) {
        if (e.getEntity() instanceof SupremeEntity g && playing(g) && e.getSource().getEntity() instanceof ServerPlayer) {
            fun(g, 4);
        } else if (e.getEntity() instanceof ServerPlayer p && p.getHealth() > 0F && e.getNewDamage() > 0F && e.getSource().getEntity() instanceof SupremeEntity g && playing(g)) {
            fun(g, 12);
        }
    }

    private static void fun(SupremeEntity g, double by) {
        CompoundTag d = g.getPersistentData();
        long now = g.level().getGameTime();
        if (now - d.getLong(AT) < 10) {
            return;
        }
        d.putLong(AT, now);
        double is = d.getDouble(FUN) + by * KEEN.getOrDefault(g.spec.id, 1.0);
        d.putDouble(FUN, is);
        if (is >= 100) {
            earnest(g);
        }
    }

    /** Once a second for each that has come (GodInvasion): half its strength gone, and it is a game no more. */
    static void look(SupremeEntity g) {
        if (playing(g) && Raid.active(g) && Raid.health(g) < Raid.max(g) * 0.5F) {
            earnest(g);
        }
    }

    static void earnest(SupremeEntity g) {
        if (!g.removeTag(PLAY) || !(g.level() instanceof ServerLevel l)) {
            return;
        }
        g.addTag(WazaEngine.EARNEST);
        earnest++;
        String name = g.spec.name;
        for (ServerPlayer p : l.players()) {
            if (p.distanceToSqr(g) < 160 * 160) {
                p.sendSystemMessage(Component.literal("§4" + name + "：§f「" + WORDS.getOrDefault(g.spec.id, "……おもしろい") + "」"));
                if (p.connection != null && p.distanceToSqr(g) < 64 * 64) {
                    p.connection.send(new ClientboundSetTitlesAnimationPacket(5, 40, 12));
                    p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal("§cここからは、本気だ")));
                    p.connection.send(new ClientboundSetTitleTextPacket(Component.literal("§4§l" + name + "が興味を示した")));
                }
            }
        }
        l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, g.getX(), g.getY(0.5), g.getZ(), 2, 0.5, 0.5, 0.5, 0);
        l.playSound(null, g.blockPosition(), SoundEvents.WARDEN_ROAR, SoundSource.HOSTILE, 5F, 0.5F);
        Cast.Role r = Cast.of(g.spec.id);
        jp.oror.reborn.movie.Movies.sky(l, g.spec.id, g.position(), 160, 420, null);      // (r117) and the sky over the battle is its own
        if (r != null && RebornConfig.DIVINE_DOMAINS.get() && Domains.of(g) == null) {
            Domains.open(l, g, r);
        }
        LOG.info("GOD-EARNEST {\"god\":\"{}\",\"fun\":{},\"strength\":{}}", g.spec.id, (int) g.getPersistentData().getDouble(FUN), Raid.active(g) ? (int) (100 * Raid.health(g) / Raid.max(g)) : 100);
    }
}
