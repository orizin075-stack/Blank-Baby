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
 * (r113, the user: "神様襲撃のイベントも実装して 禁忌を犯したからぶっ殺すねみたいな") 神罰: whose sins are full (Taboo) is judged. A minute's warning, the sky darkens, and the god whose matter
 * it is comes down beside him and hunts him, and nobody else: who runs is overtaken, who hides under the ground is waited for, and the town that shelters him is struck with
 * him (its guards fight). It ends with his death, with the god's (then what the god leaves is his, and every sin forgiven), or after ten minutes. The more judgments he has
 * outlived, the greater the god that is sent. One judgment at a time. Off for good: /oror judgment enabled false.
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
        Taboo.Sin.SLAUGHTER, new String[] {"savior", "magna_mater", "fallen_savior"},
        Taboo.Sin.FORBIDDEN, new String[] {"gokuka", "angra_mainyu", "miyohime"},
        Taboo.Sin.TOME, new String[] {"gokuka", "angra_mainyu", "miyohime"});
    private static final Map<String, String> WORDS = Map.of(
        "arcana", "あなたの糸は、ここで切れます。……もう、そう定めました",
        "tenki", "神を討った程度で、天に並んだつもりか。身の程を知って死ね",
        "ain_sof_aur", "あなたが生き延びる世界は、一つも残しませんでした",
        "savior", "これ以上、誰の命も奪わせない。……君を、ここで止める",
        "magna_mater", "あなたは死を、軽く配りすぎました。次は、あなたの番です",
        "fallen_savior", "救う者はもういない。奪った数だけ、死ね",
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
        Taboo.Sin sin;
        int rank, overtaken, hits, town;
        long begun, comes, until, away = -1, leaves = -1, moved;
        boolean waiting, sheltered;
        float hardest, had;
        SupremeEntity mob;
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
        o.begun = l.getGameTime();
        o.comes = o.begun + warning;
        now = o;
        String who = CharacterSpec.ALL.get(o.god).name;
        title(p, "§4§l神罰", "§c禁忌を犯したな。――殺す");
        for (ServerPlayer q : l.getServer().getPlayerList().getPlayers()) {
            q.sendSystemMessage(Component.literal("【神罰】" + o.name + "が禁忌を犯した（" + o.sin.title + "）。" + who + "が、殺しに降りてくる").withStyle(ChatFormatting.DARK_RED));
        }
        p.sendSystemMessage(Component.literal("　あと" + warning / 20 + "秒。逃げても追ってくる。町に隠れれば、町ごと裁かれる").withStyle(ChatFormatting.RED));
        if (warning > 0) {
            l.setWeatherParameters(0, warning + 2400, true, true);
        }
        horn(l, p.blockPosition(), SoundEvents.BELL_RESONATE, 0.5F);
        horn(l, p.blockPosition(), SoundEvents.WITHER_SPAWN, 0.6F);
        LOG.info("JUDGMENT-BEGIN {\"sinner\":\"{}\",\"sin\":\"{}\",\"points\":{},\"god\":\"{}\",\"rank\":{},\"in\":{}}", o.name, o.sin, (int) Taboo.points(p), o.god, o.rank, warning);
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
        if (o.mob == null) {
            wait(o, p, t);
        } else {
            hunt(o, p, t);
        }
    }

    private static void wait(Op o, ServerPlayer p, long t) {
        String who = CharacterSpec.ALL.get(o.god).name;
        long left = o.comes - t;
        if (left > 0) {
            o.bar.setName(Component.literal("§5神罰　―　" + who + "降臨まで " + left / 20 + "秒"));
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
                p.sendSystemMessage(Component.literal("【神罰】" + who + "が、地上でお前を待っている。土の下に逃げても、いつかは出てくる").withStyle(ChatFormatting.DARK_RED));
            }
            o.bar.setName(Component.literal("§5神罰　―　" + who + "が地上で待っている"));
            o.bar.setProgress(1F);
            if (t - o.comes > LASTS) {
                end(o, "waited");
            }
        }
    }

    private static boolean descend(Op o, ServerPlayer p, long t) {
        ServerLevel l = o.level;
        SupremeEntity g = null;
        double turn = l.random.nextDouble() * Math.PI * 2;
        for (int i = 0; i < 8 && g == null; i++) {
            BlockPos at = p.blockPosition().offset((int) (Math.cos(turn + i * Math.PI / 4) * 26), 0, (int) (Math.sin(turn + i * Math.PI / 4) * 26));
            if (l.hasChunkAt(at)) {
                g = EncounterRules.spawn(l, o.god, at, 8);
            }
        }
        if (g == null) {
            if (OrorReborn.TYPES.get(o.god).get().create(l) instanceof SupremeEntity made) {
                BlockPos at = p.blockPosition().offset((int) (Math.cos(turn) * 24), 0, (int) (Math.sin(turn) * 24));
                made.moveTo(at.getX() + 0.5, l.getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX(), at.getZ()) + 1, at.getZ() + 0.5, 0F, 0F);
                g = l.addFreshEntity(made) ? made : null;
            }
            if (g == null) {
                return false;
            }
        }
        g.addTag(TAG);
        g.arena = true;
        g.setPersistenceRequired();
        o.mob = g;
        o.until = t + LASTS;
        o.waiting = false;
        beside(o, p, 18, 34);
        g.setTarget(p);
        String who = g.spec.name, words = WORDS.getOrDefault(o.god, "禁忌を犯したな。死ね");
        title(p, "§4§l" + who, "§c「" + words + "」");
        for (ServerPlayer q : l.players()) {
            if (q.distanceToSqr(p) < 128 * 128) {
                q.sendSystemMessage(Component.literal("§5" + who + "：§f「" + words + "」"));
            }
        }
        LOG.info("JUDGMENT-DESCENT {\"god\":\"{}\",\"at\":\"{}\",\"sinner\":\"{}\",\"life\":{}}", o.god, g.blockPosition().toShortString(), p.blockPosition().toShortString(), (int) g.getMaxHealth());
        return true;
    }

    /** The god is suddenly there, in the open about him. */
    private static void beside(Op o, ServerPlayer p, int from, int to) {
        SupremeEntity g = o.mob;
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
        SupremeEntity g = o.mob;
        if (!g.isAlive() || g.isRemoved()) {
            if (g.getHealth() > 0F && g.getRemovalReason() != net.minecraft.world.entity.Entity.RemovalReason.KILLED) {
                o.mob = null;                                            // its land went out of the world with it: it comes again
                o.comes = t + 100;
            } else {
                end(o, "god");
            }
            return;
        }
        o.bar.setName(Component.literal("§4神罰　―　" + g.spec.name + "　標的：" + o.name));
        o.bar.setProgress(Math.max(0F, Math.min(1F, (float) (o.until - t) / LASTS)));
        if (t > o.until) {
            end(o, "time");
            return;
        }
        boolean deep = o.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getBlockX(), p.getBlockZ()) - p.getBlockY() > 8;
        if (!deep && g.distanceToSqr(p) > 64 * 64 && t - o.moved > 100) {
            o.moved = t;
            o.overtaken++;
            beside(o, p, 12, 24);
            p.displayClientMessage(Component.literal("§4逃げられると思ったか"), true);
        }
        LivingEntity at = g.getTarget();
        boolean struck = at != null && at != p && at == g.getLastHurtByMob() && g.tickCount - g.getLastHurtByMobTimestamp() < 60 && at.isAlive();
        if (at != p && !struck && g.validEnemy(p)) {
            g.setTarget(p);
        }
        if (t % 20 < 10) {
            // the town he hid in: its guards stand up to the god, and fall with him
            List<LivingEntity> folk = GodInvasion.residents(o.level, g.blockPosition(), 64);
            o.town = Math.max(o.town, folk.size());
            for (LivingEntity r : folk) {
                if (r instanceof Mob m && GodInvasion.defender(m) && !m.isNoAi() && (m.getTarget() == null || !m.getTarget().isAlive()) && m.canAttack(g)) {
                    m.setTarget(g);
                }
            }
            if (!o.sheltered && folk.size() >= 6) {
                o.sheltered = true;
                for (ServerPlayer q : o.level.players()) {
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
        if (o == null || o.leaves >= 0 || !(e.getEntity() instanceof ServerPlayer p) || !p.getUUID().equals(o.sinner) || o.mob == null) {
            return;
        }
        Taboo.clear(p);
        o.leaves = o.level.getGameTime() + 80;
        for (ServerPlayer q : o.level.getServer().getPlayerList().getPlayers()) {
            q.sendSystemMessage(Component.literal("【神罰】裁きは下った。" + o.name + "の罪は、その命で雪がれた").withStyle(ChatFormatting.DARK_PURPLE));
        }
        if (o.mob.isAlive()) {
            o.mob.setTarget(null);
            horn(o.level, o.mob.blockPosition(), SoundEvents.BELL_RESONATE, 0.7F);
        }
    }

    /** Whoever hurts the god stands by the sinner; how often it struck him, for the check. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void hurt(LivingDamageEvent.Post e) {
        Op o = now;
        if (o == null || o.mob == null) {
            return;
        }
        if (e.getEntity() == o.mob && e.getSource().getEntity() instanceof ServerPlayer p) {
            o.helpers.add(p.getUUID());
        } else if (e.getEntity().getUUID().equals(o.sinner) && e.getSource().getEntity() == o.mob) {
            o.hits++;
            if (e.getNewDamage() > o.hardest) {
                o.hardest = e.getNewDamage();
                o.had = e.getEntity().getMaxHealth();
            }
        }
    }

    /** One of ours without its judgment (the world stopped in the middle of it) goes; the sins are still there, and another comes for them. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.loadedFromDisk() && e.getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG) && (now == null || now.mob != g)) {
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
        String who = CharacterSpec.ALL.get(o.god).name;
        int boxes = 0;
        if (o.mob != null && o.mob.isAlive() && !o.mob.isRemoved()) {
            o.level.sendParticles(ParticleTypes.REVERSE_PORTAL, o.mob.getX(), o.mob.getY(0.5), o.mob.getZ(), 120, 0.8, 1.2, 0.8, 0.2);
            o.mob.discard();
        }
        if (o.begun + 2400 < t || !how.equals("broken")) {
            o.level.setWeatherParameters(6000, 0, false, false);
        }
        switch (how) {
            case "god" -> {
                for (ServerPlayer q : o.level.getServer().getPlayerList().getPlayers()) {
                    q.sendSystemMessage(Component.literal("【神罰】" + o.name + "は、裁きに降りた" + who + "を討ち、生き延びた").withStyle(ChatFormatting.GOLD));
                }
                if (p != null) {
                    boxes = spoils(o, p);
                }
                for (UUID u : o.helpers) {
                    if (!u.equals(o.sinner) && o.level.getPlayerByUUID(u) instanceof ServerPlayer q) {
                        give(q, new ItemStack(Items.NETHER_STAR, 1 + o.rank));
                        give(q, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 2));
                        q.giveExperiencePoints(1500);
                    }
                }
            }
            case "time", "waited" -> {
                if (p != null) {
                    CompoundTag k = Taboo.of(p);
                    k.putDouble("Points", 50);
                    k.putLong("Rest", t + 24000);
                    p.sendSystemMessage(Component.literal("【神罰】" + who + "は去った。だが、罪は消えていない（50／100）").withStyle(ChatFormatting.DARK_PURPLE));
                }
            }
            case "fled" -> {
                if (p != null) {
                    Taboo.of(p).putLong("Rest", t + 6000);
                    p.sendSystemMessage(Component.literal("【神罰】" + who + "はお前を見失った。戻れば、また来る").withStyle(ChatFormatting.DARK_PURPLE));
                }
            }
            default -> {
            }
        }
        last = String.format(java.util.Locale.ROOT, "{\"god\":\"%s\",\"sin\":\"%s\",\"rank\":%d,\"end\":\"%s\",\"ticks\":%d,\"hitsOnSinner\":%d,\"hardest\":%.0f,\"ofHealth\":%.0f,\"overtaken\":%d,\"town\":%d,\"helpers\":%d,\"boxes\":%d}", o.god, o.sin, o.rank, how, t - o.begun, o.hits, o.hardest, o.had, o.overtaken,
            o.town, o.helpers.size(), boxes);
        LOG.info("JUDGMENT-END {}", last);
    }

    /** What a god sent to kill leaves to the one who would not die: his sins forgiven, two boxes and more for the greater. */
    private static int spoils(Op o, ServerPlayer p) {
        Taboo.clear(p);
        CompoundTag k = Taboo.of(p);
        k.putInt("Judged", k.getInt("Judged") + 1);
        int n = 1 + o.rank;
        for (int i = 0; i < n; i++) {
            ItemStack box = new ItemStack(Items.PURPLE_SHULKER_BOX);
            box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(List.of(new ItemStack(Items.NETHER_STAR, 2 + o.rank), new ItemStack(Items.NETHERITE_BLOCK, 1 + o.rank), new ItemStack(Items.DIAMOND_BLOCK, 24),
                new ItemStack(Items.EMERALD_BLOCK, 64), new ItemStack(Items.GOLD_BLOCK, 64), new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 6), new ItemStack(Items.TOTEM_OF_UNDYING), new ItemStack(Items.TOTEM_OF_UNDYING),
                new ItemStack(Items.EXPERIENCE_BOTTLE, 64), new ItemStack(Items.ANCIENT_DEBRIS, 16), new ItemStack(Items.DRAGON_BREATH, 16))));
            box.set(DataComponents.CUSTOM_NAME, Component.literal("神罰の遺宝" + (n > 1 ? "（" + (i + 1) + "／" + n + "）" : "")).withStyle(s -> s.withColor(ChatFormatting.LIGHT_PURPLE).withItalic(false)));
            give(p, box);
        }
        p.giveExperiencePoints(3000 + 2000 * o.rank);
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 12000, 1));
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 12000, 1));
        title(p, "§6§l神に抗う者", "§e罪はすべて雪がれた");
        o.level.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 0.8F);
        return n;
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
