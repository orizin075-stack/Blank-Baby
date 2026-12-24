package jp.oror.reborn.taboo;

import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.CharacterSpec;
import jp.oror.reborn.EncounterRules;
import jp.oror.reborn.OrorReborn;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.raid.GodInvasion;
import jp.oror.reborn.worldgen.StructureGuard;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "神様襲撃のイベントも実装して 禁忌を犯したからぶっ殺すねみたいな") 神罰: whose sins are full (Taboo) is judged. (The user: "神の襲撃と禁忌は別よ ... 禁忌は罰で何体もやってくるし最初っから必殺連打") A
 * minute's warning, the sky darkens, and several gods come down round him at once - three the first time, five the second, seven ever after - the one whose matter it is opening
 * its domain, and all of them with nothing but their finishing techniques, one upon another (WazaEngine.FURY). They hunt him and nobody else: who runs is overtaken, who hides
 * under the ground is waited for, and the town that shelters him is struck with him (its guards fight). It ends with his death, with the last of the gods' (then every sin is
 * forgiven; what each leaves is his), or after a quarter of an hour. One blow is death: the user's own word on it. One judgment at a time. Off for good: /oror judgment enabled false.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Judgment {
    static final Logger LOG = LoggerFactory.getLogger("OROR Judgment");
    static final String TAG = "oror_judge";
    private static final int WARNING = 1200, LASTS = 18000;
    /** Who is sent for what: the first time, the second, ever after. */
    private static final Map<Taboo.Sin, String[]> SENT = Map.of(
        Taboo.Sin.DEICIDE, new String[] {"arcana", "tenki", "ain_sof_aur"},
        Taboo.Sin.REGICIDE, new String[] {"tenki", "magna_mater", "ain_sof_aur"},
        Taboo.Sin.SLAUGHTER, new String[] {"savior", "magna_mater", "demiurgos"},
        Taboo.Sin.FORBIDDEN, new String[] {"gokuka", "angra_mainyu", "miyohime"},
        Taboo.Sin.TOME, new String[] {"gokuka", "angra_mainyu", "miyohime"});
    private static final Map<String, String> WORDS = Map.of(
        "arcana", "あなたの糸は、ここで切れます。……もう、そう定めました",
        "tenki", "神を討った程度で、天に並んだつもりか。身の程を知って死ね",
        "ain_sof_aur", "あなたが生き延びる世界は、一つも残しませんでした",
        "savior", "これ以上、誰の命も奪わせない。……君を、ここで止める",
        "magna_mater", "あなたは死を、軽く配りすぎました。次は、あなたの番です",
        "demiurgos", "人の子が、越えてはならぬ線を越えたか",
        "gokuka", "……それに触れたんだね。代償は、命でいいよ",
        "angra_mainyu", "見事な罪だ。褒美に、この手で殺してあげよう",
        "miyohime", "きまりをやぶったら、おしまい。いま、そういうきまりにしたの");
    static Op now;
    static String last = "";

    private Judgment() {
    }

    static final class Op {
        ServerLevel level;
        UUID sinner;
        String name, god;
        List<String> sent = new java.util.ArrayList<>();
        Taboo.Sin sin;
        int rank, overtaken, hits, town, slain, came;
        long begun, comes, until, away = -1, leaves = -1, domain;
        final Map<UUID, Long> moved = new HashMap<>();
        boolean waiting, sheltered;
        float hardest, had;
        final List<SupremeEntity> gods = new java.util.ArrayList<>();
        final Set<UUID> helpers = new HashSet<>();
        final ServerBossEvent bar = new ServerBossEvent(Component.literal("神罰"), BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.PROGRESS);
    }

    /** Whether the gods come at all in this world. */
    static final class Mode extends SavedData {
        boolean off;

        static Mode of(MinecraftServer s) {
            return s.overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(Mode::new, Mode::load, null), "oror_judgment");
        }

        private static Mode load(CompoundTag t, HolderLookup.Provider p) {
            Mode m = new Mode();
            m.off = t.getBoolean("Off");
            return m;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            t.putBoolean("Off", this.off);
            return t;
        }
    }

    static boolean off(ServerLevel l) {
        return Mode.of(l.getServer()).off;
    }

    static boolean on(ServerPlayer p) {
        return now != null && now.sinner.equals(p.getUUID());
    }

    // ------------------------------------------------------------------------------------- it begins
    /** Whoever's sins are full and who stands under the open sky of the world, in no fight for half a minute. */
    private static void look(MinecraftServer s) {
        for (ServerLevel l : s.getAllLevels()) {
            if (l.dimension() != Level.OVERWORLD || off(l)) {
                continue;
            }
            for (ServerPlayer p : l.players()) {
                if (Taboo.points(p) >= Taboo.FULL && ready(l, p)) {
                    begin(l, p, null, WARNING);
                    return;
                }
            }
        }
    }

    private static boolean ready(ServerLevel l, ServerPlayer p) {
        return p.isAlive() && !p.isCreative() && !p.isSpectator() && Taboo.of(p).getLong("Rest") <= l.getGameTime() && p.tickCount > 600
            && (p.getLastHurtByMob() == null || p.tickCount - p.getLastHurtByMobTimestamp() > 600) && (p.getLastHurtMob() == null || p.tickCount - p.getLastHurtMobTimestamp() > 600)
            && !StructureGuard.inside(l, p.blockPosition());
    }

    static Op begin(ServerLevel l, ServerPlayer p, String god, int warning) {
        if (now != null) {
            return null;
        }
        Op o = new Op();
        o.level = l;
        o.sinner = p.getUUID();
        o.name = p.getGameProfile().getName();
        o.sin = Taboo.worst(p);
        o.rank = Math.min(2, Taboo.of(p).getInt("Judged"));
        o.god = god != null ? god : SENT.get(o.sin)[o.rank];
        o.sent.add(o.god);
        List<String> rest = new java.util.ArrayList<>(WORDS.keySet());
        rest.remove(o.god);
        java.util.Collections.shuffle(rest, new java.util.Random(l.random.nextLong()));
        o.sent.addAll(rest.subList(0, Math.min(rest.size(), 2 + 2 * o.rank)));
        o.begun = l.getGameTime();
        o.comes = o.begun + warning;
        now = o;
        title(p, "§4§l神罰", "§c禁忌を犯したな。――殺す");
        for (ServerPlayer q : l.getServer().getPlayerList().getPlayers()) {
            q.sendSystemMessage(Component.literal("【神罰】" + o.name + "が禁忌を犯した（" + o.sin.title + "）。" + o.sent.size() + "柱の神が、殺しに降りてくる").withStyle(ChatFormatting.DARK_RED));
        }
        p.sendSystemMessage(Component.literal("　あと" + warning / 20 + "秒。逃げても追ってくる。町に隠れれば、町ごと裁かれる").withStyle(ChatFormatting.RED));
        if (warning > 0) {
            l.setWeatherParameters(0, warning + 2400, true, true);
        }
        horn(l, p.blockPosition(), SoundEvents.BELL_RESONATE, 0.5F);
        horn(l, p.blockPosition(), SoundEvents.WITHER_SPAWN, 0.6F);
        LOG.info("JUDGMENT-BEGIN {\"sinner\":\"{}\",\"sin\":\"{}\",\"points\":{},\"gods\":\"{}\",\"rank\":{},\"in\":{}}", o.name, o.sin, (int) Taboo.points(p), o.sent, o.rank, warning);
        return o;
    }

    // ------------------------------------------------------------------------------------- the clock
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        MinecraftServer s = e.getServer();
        if (!s.tickRateManager().runsNormally()) {
            return;
        }
        Op o = now;
        if (o == null) {
            if (s.getTickCount() % 100 == 41) {
                look(s);
            }
            return;
        }
        try {
            run(o, o.level.getGameTime());
        } catch (RuntimeException ex) {
            LOG.error("JUDGMENT", ex);
            end(o, "broken");
        }
    }

    /** The sinner, if he is in that world and among the living. */
    static ServerPlayer sinner(Op o) {
        return o.level.getPlayerByUUID(o.sinner) instanceof ServerPlayer p && p.isAlive() ? p : null;
    }

    private static void run(Op o, long t) {
        if (t % 10 != 0) {
            return;
        }
        ServerPlayer p = sinner(o);
        if (o.leaves >= 0) {
            if (t >= o.leaves) {
                end(o, "sinner");
            }
            return;
        }
        if (p == null || p.isCreative() || p.isSpectator()) {
            // gone from the world, or from its rules: a minute, then the god goes too, and nothing is forgotten
            if (o.away < 0) {
                o.away = t;
            } else if (t - o.away > 1200) {
                end(o, "fled");
            }
            return;
        }
        o.away = -1;
        for (ServerPlayer q : o.level.players()) {
            boolean near = q == p || q.distanceToSqr(p) < 96 * 96;
            if (near && !o.bar.getPlayers().contains(q)) {
                o.bar.addPlayer(q);
            } else if (!near) {
                o.bar.removePlayer(q);
            }
        }
        if (o.gods.isEmpty()) {
            wait(o, p, t);
        } else {
            hunt(o, p, t);
        }
    }

    private static void wait(Op o, ServerPlayer p, long t) {
        long left = o.comes - t;
        if (left > 0) {
            o.bar.setName(Component.literal("§5神罰　―　" + o.sent.size() + "柱の降臨まで " + left / 20 + "秒"));
            o.bar.setProgress(Math.max(0F, Math.min(1F, (float) left / Math.max(1, o.comes - o.begun))));
            if (t % 100 < 10) {
                bolt(o.level, p.blockPosition(), 18 + o.level.random.nextInt(24));
            }
            if (left <= 200 && t % 20 < 10) {
                horn(o.level, p.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, 0.5F + 0.05F * (10 - left / 20));
            }
            return;
        }
        boolean deep = o.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getBlockX(), p.getBlockZ()) - p.getBlockY() > 8;
        if (deep || !descend(o, p, t)) {
            if (!o.waiting) {
                o.waiting = true;
                p.sendSystemMessage(Component.literal("【神罰】" + o.sent.size() + "柱の神が、地上でお前を待っている。土の下に逃げても、いつかは出てくる").withStyle(ChatFormatting.DARK_RED));
            }
            o.bar.setName(Component.literal("§5神罰　―　神々が地上で待っている"));
            o.bar.setProgress(1F);
            if (t - o.comes > LASTS) {
                end(o, "waited");
            }
        }
    }

    private static boolean descend(Op o, ServerPlayer p, long t) {
        ServerLevel l = o.level;
        double turn = l.random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < o.sent.size(); i++) {
            SupremeEntity g = one(o, p, o.sent.get(i), turn + Math.PI * 2 * i / o.sent.size());
            if (g != null) {
                o.gods.add(g);
            }
        }
        if (o.gods.isEmpty()) {
            return false;
        }
        GodInvasion.note(l, p.blockPosition(), 160);
        o.came = Math.max(o.came, o.gods.size());
        o.until = t + LASTS;
        o.waiting = false;
        o.domain = t + 30;
        title(p, "§4§l" + CharacterSpec.ALL.get(o.god).name, "§c「" + WORDS.getOrDefault(o.god, "禁忌を犯したな。死ね") + "」");
        for (SupremeEntity g : o.gods) {
            for (ServerPlayer q : l.players()) {
                if (q.distanceToSqr(p) < 128 * 128) {
                    q.sendSystemMessage(Component.literal("§5" + g.spec.name + "：§f「" + WORDS.getOrDefault(g.spec.id, "死ね") + "」"));
                }
            }
        }
        LOG.info("JUDGMENT-DESCENT {\"gods\":\"{}\",\"sinner\":\"{}\"}", o.gods.stream().map(g -> g.spec.id + "@" + (int) g.distanceTo(p)).toList(), p.blockPosition().toShortString());
        return true;
    }

    private static SupremeEntity one(Op o, ServerPlayer p, String id, double turn) {
        ServerLevel l = o.level;
        SupremeEntity g = null;
        for (int i = 0; i < 4 && g == null; i++) {
            BlockPos at = p.blockPosition().offset((int) (Math.cos(turn + i * 0.5) * 24), 0, (int) (Math.sin(turn + i * 0.5) * 24));
            if (l.hasChunkAt(at)) {
                g = EncounterRules.spawn(l, id, at, 8);
            }
        }
        if (g == null && OrorReborn.TYPES.get(id).get().create(l) instanceof SupremeEntity made) {
            BlockPos at = p.blockPosition().offset((int) (Math.cos(turn) * 24), 0, (int) (Math.sin(turn) * 24));
            made.moveTo(at.getX() + 0.5, l.getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX(), at.getZ()) + 1, at.getZ() + 0.5, 0F, 0F);
            g = l.addFreshEntity(made) ? made : null;
        }
        if (g == null) {
            return null;
        }
        g.addTag(TAG);
        g.addTag(jp.oror.reborn.waza.WazaEngine.FURY);
        g.arena = true;
        g.setPersistenceRequired();
        beside(o, g, p, 12, 30);
        g.setTarget(p);
        return g;
    }

    /** The god is suddenly there, in the open about him. */
    private static void beside(Op o, SupremeEntity g, ServerPlayer p, int from, int to) {
        BlockPos at = GodInvasion.street(o.level, g, p.blockPosition(), p, from, to);
        if (at == null) {
            return;
        }
        o.level.sendParticles(ParticleTypes.REVERSE_PORTAL, g.getX(), g.getY(0.5), g.getZ(), 80, 0.8, 1.2, 0.8, 0.2);
        g.teleportTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
        LightningBolt b = EntityType.LIGHTNING_BOLT.create(o.level);
        if (b != null) {
            b.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
            b.setVisualOnly(true);
            o.level.addFreshEntity(b);
        }
        o.level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, g.getX(), g.getY() + 0.5, g.getZ(), 1, 0, 0, 0, 0);
        horn(o.level, at, SoundEvents.WARDEN_ROAR, 0.7F);
    }

    private static void hunt(Op o, ServerPlayer p, long t) {
        ServerLevel l = o.level;
        for (SupremeEntity g : List.copyOf(o.gods)) {
            if (g.isAlive() && !g.isRemoved()) {
                continue;
            }
            o.gods.remove(g);
            if (g.getHealth() <= 0F || g.getRemovalReason() == net.minecraft.world.entity.Entity.RemovalReason.KILLED) {
                o.slain++;
                spoils(o, g);
            }                                                            // else its land went out of the world with it
        }
        if (o.gods.isEmpty()) {
            if (o.slain > 0) {
                end(o, "gods");
            } else {
                o.comes = t + 100;                                       // they come again
            }
            return;
        }
        o.bar.setName(Component.literal("§4神罰　―　標的：" + o.name + "　残る神 " + o.gods.size() + "／" + o.came));
        o.bar.setProgress(Math.max(0F, Math.min(1F, (float) (o.until - t) / LASTS)));
        if (t > o.until) {
            end(o, "time");
            return;
        }
        boolean deep = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getBlockX(), p.getBlockZ()) - p.getBlockY() > 8;
        for (SupremeEntity g : o.gods) {
            if (!deep && g.distanceToSqr(p) > 28 * 28 && t - o.moved.getOrDefault(g.getUUID(), 0L) > 60) {
                o.moved.put(g.getUUID(), t);
                o.overtaken++;
                beside(o, g, p, 8, 18);
                p.displayClientMessage(Component.literal("§4逃げられると思ったか"), true);
            }
            LivingEntity at = g.getTarget();
            boolean struck = at != null && at != p && at == g.getLastHurtByMob() && g.tickCount - g.getLastHurtByMobTimestamp() < 60 && at.isAlive();
            if (at != p && !struck && g.validEnemy(p)) {
                g.setTarget(p);
            }
        }
        // the one whose matter it is opens its domain at once
        if (o.domain > 0 && t >= o.domain) {
            o.domain = 0;
            SupremeEntity first = o.gods.get(0);
            var role = jp.oror.reborn.movie.Cast.of(first.spec.id);
            if (role != null && jp.oror.reborn.RebornConfig.DIVINE_DOMAINS.get() && jp.oror.reborn.movie.Domains.of(first) == null) {
                jp.oror.reborn.movie.Domains.open(l, first, role);
            }
        }
        if (t % 20 < 10) {
            // the town he hid in: its guards stand up to the gods, and fall with him
            SupremeEntity g = o.gods.get(0);
            List<LivingEntity> folk = GodInvasion.residents(l, p.blockPosition(), 64);
            o.town = Math.max(o.town, folk.size());
            for (LivingEntity r : folk) {
                if (r instanceof Mob m && GodInvasion.defender(m) && !m.isNoAi() && (m.getTarget() == null || !m.getTarget().isAlive()) && m.canAttack(g)) {
                    m.setTarget(g);
                }
            }
            if (!o.sheltered && folk.size() >= 6) {
                o.sheltered = true;
                for (ServerPlayer q : l.players()) {
                    if (q.distanceToSqr(p) < 160 * 160) {
                        q.sendSystemMessage(Component.literal("§5" + g.spec.name + "：§f「罪人をかくまうなら、この町も同罪だ」"));
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------- how it ends
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        Op o = now;
        if (o == null || o.leaves >= 0 || !(e.getEntity() instanceof ServerPlayer p) || !p.getUUID().equals(o.sinner) || o.gods.isEmpty()) {
            return;
        }
        Taboo.clear(p);
        o.leaves = o.level.getGameTime() + 80;
        for (ServerPlayer q : o.level.getServer().getPlayerList().getPlayers()) {
            q.sendSystemMessage(Component.literal("【神罰】裁きは下った。" + o.name + "の罪は、その命で雪がれた").withStyle(ChatFormatting.DARK_PURPLE));
        }
        for (SupremeEntity g : o.gods) {
            g.removeTag(jp.oror.reborn.waza.WazaEngine.FURY);
            g.setTarget(null);
        }
        horn(o.level, p.blockPosition(), SoundEvents.BELL_RESONATE, 0.7F);
    }

    /** Whoever hurts the god stands by the sinner; how often it struck him, for the check. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void hurt(LivingDamageEvent.Post e) {
        Op o = now;
        if (o == null || o.gods.isEmpty()) {
            return;
        }
        if (e.getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG) && e.getSource().getEntity() instanceof ServerPlayer p) {
            o.helpers.add(p.getUUID());
        } else if (e.getEntity().getUUID().equals(o.sinner) && e.getSource().getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG)) {
            o.hits++;
            if (e.getNewDamage() > o.hardest) {
                o.hardest = e.getNewDamage();
                o.had = e.getEntity().getMaxHealth();
            }
        }
    }

    /** They do not hurt each other, nor turn on each other. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void harm(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) {
        if (now != null && e.getEntity().getTags().contains(TAG) && e.getSource().getEntity() != null && e.getSource().getEntity().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void aim(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent e) {
        if (now != null && e.getNewAboutToBeSetTarget() != null && e.getEntity().getTags().contains(TAG) && e.getNewAboutToBeSetTarget().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    public static boolean raging() {
        return now != null && !now.gods.isEmpty();
    }

    /** One of ours without its judgment (the world stopped in the middle of it) goes; the sins are still there, and another comes for them. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.loadedFromDisk() && e.getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG) && (now == null || !now.gods.contains(g))) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
    }

    static void end(Op o, String how) {
        now = null;
        o.bar.removeAllPlayers();
        long t = o.level.getGameTime();
        ServerPlayer p = o.level.getServer().getPlayerList().getPlayer(o.sinner);
        if (p == null && o.level.getPlayerByUUID(o.sinner) instanceof ServerPlayer q) {
            p = q;
        }
        for (SupremeEntity g : o.gods) {
            if (g.isAlive() && !g.isRemoved()) {
                o.level.sendParticles(ParticleTypes.REVERSE_PORTAL, g.getX(), g.getY(0.5), g.getZ(), 120, 0.8, 1.2, 0.8, 0.2);
                g.discard();
            }
        }
        if (o.begun + 2400 < t || !how.equals("broken")) {
            o.level.setWeatherParameters(6000, 0, false, false);
        }
        switch (how) {
            case "gods" -> {
                for (ServerPlayer q : o.level.getServer().getPlayerList().getPlayers()) {
                    q.sendSystemMessage(Component.literal("【神罰】" + o.name + "は、裁きに降りた" + o.slain + "柱の神をすべて討ち、生き延びた").withStyle(ChatFormatting.GOLD));
                }
                if (p != null) {
                    forgiven(o, p);
                }
            }
            case "time", "waited" -> {
                if (p != null) {
                    CompoundTag k = Taboo.of(p);
                    k.putDouble("Points", 50);
                    k.putLong("Rest", t + 24000);
                    p.sendSystemMessage(Component.literal("【神罰】神々は去った。だが、罪は消えていない（50／100）").withStyle(ChatFormatting.DARK_PURPLE));
                }
            }
            case "fled" -> {
                if (p != null) {
                    Taboo.of(p).putLong("Rest", t + 6000);
                    p.sendSystemMessage(Component.literal("【神罰】神々はお前を見失った。戻れば、また来る").withStyle(ChatFormatting.DARK_PURPLE));
                }
            }
            default -> {
            }
        }
        last = String.format(java.util.Locale.ROOT, "{\"gods\":\"%s\",\"came\":%d,\"slain\":%d,\"sin\":\"%s\",\"rank\":%d,\"end\":\"%s\",\"ticks\":%d,\"hitsOnSinner\":%d,\"hardest\":%.0f,\"ofHealth\":%.0f,\"overtaken\":%d,\"town\":%d,\"helpers\":%d}", o.sent, o.came, o.slain, o.sin, o.rank, how, t - o.begun, o.hits, o.hardest, o.had, o.overtaken,
            o.town, o.helpers.size());
        LOG.info("JUDGMENT-END {}", last);
    }

    /** What each god sent to kill leaves to the one who would not die, and to whoever stood by him. */
    private static void spoils(Op o, SupremeEntity g) {
        Set<UUID> to = new HashSet<>(o.helpers);
        to.add(o.sinner);
        for (UUID u : to) {
            if (!(o.level.getPlayerByUUID(u) instanceof ServerPlayer p)) {
                continue;
            }
            ItemStack box = new ItemStack(Items.PURPLE_SHULKER_BOX);
            box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(List.of(new ItemStack(Items.NETHER_STAR, 2), new ItemStack(Items.NETHERITE_BLOCK, 1), new ItemStack(Items.DIAMOND_BLOCK, 24),
                new ItemStack(Items.EMERALD_BLOCK, 64), new ItemStack(Items.GOLD_BLOCK, 64), new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 4), new ItemStack(Items.TOTEM_OF_UNDYING), new ItemStack(Items.TOTEM_OF_UNDYING),
                new ItemStack(Items.EXPERIENCE_BOTTLE, 64), new ItemStack(Items.ANCIENT_DEBRIS, 8))));
            box.set(DataComponents.CUSTOM_NAME, Component.literal("神罰の遺宝 ― " + g.spec.name).withStyle(s -> s.withColor(ChatFormatting.LIGHT_PURPLE).withItalic(false)));
            give(p, box);
            p.giveExperiencePoints(3000);
            p.sendSystemMessage(Component.literal("【神罰】" + g.spec.name + "を討った！").withStyle(ChatFormatting.GOLD));
        }
    }

    /** All of them down: his sins are gone, and the next judgment is a greater one. */
    private static void forgiven(Op o, ServerPlayer p) {
        Taboo.clear(p);
        CompoundTag k = Taboo.of(p);
        k.putInt("Judged", k.getInt("Judged") + 1);
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 12000, 1));
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 12000, 1));
        title(p, "§6§l神に抗う者", "§e罪はすべて雪がれた");
        o.level.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 0.8F);
    }

    // ------------------------------------------------------------------------------------- odds and ends
    static void give(ServerPlayer p, ItemStack s) {
        if (!p.getInventory().add(s)) {
            p.drop(s, false);
        }
    }

    private static void bolt(ServerLevel l, BlockPos about, int far) {
        double a = l.random.nextDouble() * Math.PI * 2;
        int x = about.getX() + (int) (Math.cos(a) * far), z = about.getZ() + (int) (Math.sin(a) * far);
        LightningBolt b = l.hasChunk(x >> 4, z >> 4) ? EntityType.LIGHTNING_BOLT.create(l) : null;
        if (b != null) {
            b.moveTo(x + 0.5, l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z + 0.5);
            b.setVisualOnly(true);
            l.addFreshEntity(b);
        }
    }

    private static void horn(ServerLevel l, BlockPos at, SoundEvent s, float pitch) {
        l.playSound(null, at, s, SoundSource.HOSTILE, 6F, pitch);
    }

    private static void title(ServerPlayer p, String big, String small) {
        if (p.connection == null) {
            return;
        }
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 70, 20));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("judgment").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").executes(c -> start(c.getSource(), c.getSource().getPlayerOrException(), null))
                .then(Commands.argument("player", EntityArgument.player()).executes(c -> start(c.getSource(), EntityArgument.getPlayer(c, "player"), null))
                    .then(Commands.argument("god", StringArgumentType.word()).suggests((c, b) -> SharedSuggestionProvider.suggest(CharacterSpec.ALL.keySet(), b))
                        .executes(c -> start(c.getSource(), EntityArgument.getPlayer(c, "player"), StringArgumentType.getString(c, "god"))))))
            .then(Commands.literal("stop").executes(c -> {
                if (now != null) {
                    end(now, "stopped");
                }
                return 1;
            }))
            .then(Commands.literal("enabled").then(Commands.argument("on", BoolArgumentType.bool()).executes(c -> {
                Mode m = Mode.of(c.getSource().getServer());
                m.off = !BoolArgumentType.getBool(c, "on");
                m.setDirty();
                c.getSource().sendSuccess(() -> Component.literal(m.off ? "神罰は起こらなくなりました" : "神罰が起こるようになりました"), true);
                return 1;
            })))));
    }

    private static int start(CommandSourceStack s, ServerPlayer p, String god) {
        if (god != null && !CharacterSpec.ALL.containsKey(god)) {
            s.sendFailure(Component.literal("その神はいません: " + god));
            return 0;
        }
        if (now != null || p.level().dimension() != Level.OVERWORLD) {
            s.sendFailure(Component.literal(now != null ? "いま" + now.name + "が裁かれています（/oror judgment stop で止まります）" : "地上の世界でだけ起こせます"));
            return 0;
        }
        begin(p.serverLevel(), p, god, WARNING);
        return 1;
    }
}
