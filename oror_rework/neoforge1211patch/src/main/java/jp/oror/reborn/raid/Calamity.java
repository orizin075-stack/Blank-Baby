package jp.oror.reborn.raid;

import com.mojang.brigadier.arguments.BoolArgumentType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import jp.oror.reborn.CharacterSpec;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.king.KingCourt;
import jp.oror.reborn.realm.Realm;
import jp.oror.reborn.realm.Realms;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.SectionPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "神による突発的な王国襲撃も理不尽イベントとして 全能とかの７体がやってきて暴虐の限りを尽くす") 七禍来襲: for no reason at all, and with fifteen seconds' warning, the seven of the
 * last volume come upon a kingdom a player is in, one after another, each in a quarter of its own, and do as they please for five minutes (GodInvasion drives each of them).
 * They leave each other alone. One a player is fighting stays until it is done with. ("超低確率の激レアイベントで") Rarest of all: once in two hundred days or so spent in a kingdom, and never twice in sixty;
 * /oror calamity enabled false ends it for good.
 * <p>What it leaves is made good: the king of the capital comes back only if he has not died his last death, and the town's people are posted but once, so a whim of the gods
 * would have taken the king's story and the town from the world for ever. Everyone they slew is remembered, and brought back two minutes later, a few at a time.</p>
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Calamity {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Raid");
    static final String TAG = "oror_seven";
    /** In the order they come, and what each has to say to it: the slow ones first, Brutality last (he had the town empty in half a minute, before the Omnipotent came to it). */
    static final String[][] SEVEN = {
        {"innocence", "あそぼ！　こわれても、またなおしてあげるね"},
        {"sweet_pact", "もう頑張らなくていいんですよ。お代は、この国ひとつで結構です"},
        {"forbidden_arcana", "観測を開始する。悲鳴も、記録に値する"},
        {"relentless_research", "動かないで。大丈夫、いつか必ず、全員救いますから"},
        {"cursed_love", "まあ、こんなに愛し合っているのね。どこで壊れるのか、見せてちょうだい"},
        {"fallen_savior", "罪を犯す前に、救ってやる。……すまない"},
        {"brutality", "ハハハハハ！　硬いのはどいつだ。全員まとめて、かかって来い！"}};
    static String words(String id) {
        for (String[] s : SEVEN) {
            if (s[0].equals(id)) {
                return s[1];
            }
        }
        return "……";
    }

    private static final int OMEN = 300, APART = 25, LASTS = 6000, REST = 1440000;
    public static Op now;
    static String last = "";
    /** The check's: the dead are back at once. */
    static boolean hurry;
    /** The last moment a god was at large among people (this, a raid, a judgment): what they broke is mended after it. */
    private static long quiet;

    /** Whether gods are at large among people: the seven, a raid, a judgment. */
    public static boolean wrath() {
        return now != null || GodInvasion.raging() || jp.oror.reborn.taboo.Judgment.raging();
    }

    private Calamity() {
    }

    /** A kingdom to fall on. */
    record Place(String name, BlockPos middle, int reach) {
    }

    public static final class Op {
        ServerLevel level;
        Place place;
        long begun, first, blood;
        int come, slain, people, lost, spared;
        boolean kingFell;
        final List<SupremeEntity> gods = new ArrayList<>();
        final Set<UUID> fighters = new HashSet<>();
        final Map<UUID, Vec3> homes = new HashMap<>();
        final Map<String, Integer> kills = new TreeMap<>();
        final ServerBossEvent bar = new ServerBossEvent(Component.literal("七禍来襲"), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_6);
    }

    // ------------------------------------------------------------------------------------- what is kept
    /** When they may come again, and those to be brought back. */
    static final class Memory extends SavedData {
        boolean off;
        long next;
        String place = "";
        final List<CompoundTag> dead = new ArrayList<>(), machines = new ArrayList<>();

        static Memory of(ServerLevel l) {
            return l.getServer().overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(Memory::new, Memory::load, null), "oror_calamity");
        }

        private static Memory load(CompoundTag t, HolderLookup.Provider p) {
            Memory m = new Memory();
            m.off = t.getBoolean("Off");
            m.next = t.getLong("Next");
            m.place = t.getString("Place");
            for (Tag x : t.getList("Dead", Tag.TAG_COMPOUND)) {
                m.dead.add((CompoundTag) x);
            }
            for (Tag x : t.getList("Machines", Tag.TAG_COMPOUND)) {
                m.machines.add((CompoundTag) x);
            }
            return m;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            t.putBoolean("Off", this.off);
            t.putLong("Next", this.next);
            t.putString("Place", this.place);
            ListTag l = new ListTag();
            l.addAll(this.dead);
            t.put("Dead", l);
            ListTag v = new ListTag();
            v.addAll(this.machines);
            t.put("Machines", v);
            return t;
        }
    }

    // ------------------------------------------------------------------------------------- where
    /** The kingdom that stands there: the capital, one the world was made with, or one the villagers have built up themselves; null if none. */
    static Place place(ServerLevel l, BlockPos p) {
        CitadelSites.Site s = CitadelSites.capital();
        if (s != null && Math.max(Math.abs(s.center().getX() - p.getX()), Math.abs(s.center().getZ() - p.getZ())) < 320) {
            return new Place("王都", s.center(), 150);
        }
        Realm r = Realms.get(l).at(p);
        if (r != null && !r.dark() && r.stage() >= 4) {
            return new Place(Realms.name(l, r), r.center, r.reach());
        }
        var st = l.registryAccess().registryOrThrow(Registries.STRUCTURE).get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "villager_kingdom"));
        if (st != null && l.isLoaded(p)) {
            for (StructureStart x : l.structureManager().startsForStructure(SectionPos.of(p), st)) {
                if (x.isValid()) {
                    BoundingBox b = x.getBoundingBox();
                    BlockPos c = b.getCenter();
                    int y = l.isLoaded(c) ? Math.min(l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ()), c.getY()) : p.getY();
                    return new Place("村人王国", new BlockPos(c.getX(), y, c.getZ()), Math.min(150, Math.max(b.getXSpan(), b.getZSpan()) / 2));
                }
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- the clock
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel l = e.getServer().overworld();
        if (l == null || !l.tickRateManager().runsNormally()) {
            return;
        }
        long t = l.getGameTime();
        if (now == null) {
            if (t % 1200 == 613) {
                whim(l, t);
            }
            if (wrath()) {
                quiet = t;
            } else if (AllOut.now == null && t % (hurry ? 5 : 100) == 0 && t - quiet > (hurry ? 40 : 2400)) {
                mend(l, t);
            }
            return;
        }
        quiet = t;
        if (t % 10 != 0) {
            return;
        }
        try {
            run(now, t);
        } catch (RuntimeException ex) {
            LOG.error("CALAMITY", ex);
            end(now, "broken");
        }
    }

    /** No reason. */
    private static void whim(ServerLevel l, long t) {
        Memory m = Memory.of(l);
        if (m.off || t < m.next || l.getDayTime() < 7 * 24000L || !m.dead.isEmpty() || WildRaid.now != null || wrath() || l.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL || l.random.nextInt(4000) != 0) {
            return;
        }
        List<ServerPlayer> all = new ArrayList<>(l.players());
        all.removeIf(p -> p.isSpectator() || p.isCreative() || !p.isAlive());
        if (all.isEmpty()) {
            return;
        }
        Place at = place(l, all.get(l.random.nextInt(all.size())).blockPosition());
        if (at != null && GodInvasion.residents(l, at.middle, Math.min(96, at.reach)).size() >= 12) {
            begin(l, at, OMEN);
        }
    }

    static Op begin(ServerLevel l, Place at, int omen) {
        if (now != null) {
            return null;
        }
        Op o = new Op();
        o.level = l;
        o.place = at;
        o.begun = l.getGameTime();
        o.first = o.begun + omen;
        for (LivingEntity x : GodInvasion.residents(l, at.middle, at.reach + 60)) {
            o.homes.put(x.getUUID(), x.position());
        }
        o.people = o.homes.size();
        now = o;
        Memory m = Memory.of(l);
        m.next = o.begun + REST;
        m.setDirty();
        for (ServerPlayer p : near(o)) {
            title(p, "§4§l七禍来襲", "§7理由はない。ただ、気が向いただけだ");
            p.sendSystemMessage(Component.literal("【凶兆】" + at.name + "の空が、七つに割れた。……逃げろ").withStyle(ChatFormatting.DARK_RED));
        }
        l.setWeatherParameters(0, omen + LASTS, true, true);
        jp.oror.reborn.movie.Movies.sky(l, "forbidden_arcana", Vec3.atCenterOf(at.middle), at.reach + 160, omen + 60, null);      // (r117) and it is seen that the sky has broken
        l.playSound(null, at.middle, SoundEvents.END_PORTAL_SPAWN, SoundSource.HOSTILE, 12F, 0.5F);
        l.playSound(null, at.middle, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 12F, 0.7F);
        LOG.info("CALAMITY-BEGIN {\"place\":\"{}\",\"at\":\"{}\",\"reach\":{},\"people\":{}}", at.name, at.middle.toShortString(), at.reach, o.people);
        return o;
    }

    private static List<ServerPlayer> near(Op o) {
        List<ServerPlayer> l = new ArrayList<>(o.level.players());
        l.removeIf(p -> Math.hypot(p.getX() - o.place.middle.getX(), p.getZ() - o.place.middle.getZ()) > o.place.reach + 200);
        return l;
    }

    private static void run(Op o, long t) {
        ServerLevel l = o.level;
        if (t < o.first) {
            if (t % 60 < 10) {
                l.playSound(null, o.place.middle, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 12F, 0.7F);
                double a = l.random.nextDouble() * Math.PI * 2, d = l.random.nextDouble() * o.place.reach;
                bolt(l, o.place.middle.getX() + Math.cos(a) * d, o.place.middle.getZ() + Math.sin(a) * d);
            }
            return;
        }
        if (o.come < SEVEN.length && t >= o.first + (long) o.come * APART) {
            arrive(o, o.come++, t);
            AllOut.rise(l, o.place);
            KingStand.rise(l, o.place.middle, o.place.reach + 80);          // at the first of them: with all seven there he was dead before he stood
        }
        o.gods.removeIf(g -> {
            if (g.isAlive() && !g.isRemoved()) {
                return false;
            }
            boolean slain = Raid.spent(g);
            LOG.info("CALAMITY-GONE {\"god\":\"{}\",\"slain\":{},\"health\":{},\"removed\":\"{}\"}", g.spec.id, slain, g.getHealth(), g.getRemovalReason());
            if (slain) {
                o.slain++;
                reward(o, g);
            }
            return true;
        });
        int standing = 0;
        if (t % 40 < 10) {
            for (LivingEntity x : GodInvasion.residents(l, o.place.middle, o.place.reach + 60)) {
                standing += o.homes.containsKey(x.getUUID()) ? 1 : 0;
            }
            o.bar.setName(Component.literal("§4七禍来襲　―　" + o.place.name + "　残る者 " + standing + "／" + o.people + "　居座る禍 " + o.gods.size() + AllOut.line()));
            o.bar.setProgress(Math.max(0F, Math.min(1F, standing / (float) Math.max(1, o.people))));
            List<ServerPlayer> seen = near(o);
            for (ServerPlayer p : List.copyOf(o.bar.getPlayers())) {
                if (!seen.contains(p)) {
                    o.bar.removePlayer(p);
                }
            }
            seen.forEach(o.bar::addPlayer);
        }
        if (t % 20 < 10) {
            // nobody of the town before it: whoever else is there will do
            for (SupremeEntity g : o.gods) {
                LivingEntity at = g.getTarget();
                if (at == null || !g.validEnemy(at)) {
                    ServerPlayer p = null;
                    for (ServerPlayer q : l.players()) {
                        if (g.validEnemy(q) && q.distanceToSqr(g) < 96 * 96 && (p == null || q.distanceToSqr(g) < p.distanceToSqr(g))) {
                            p = q;
                        }
                    }
                    if (p != null && GodInvasion.residents(l, g.blockPosition(), 32).isEmpty()) {
                        g.setTarget(p);
                        o.blood = Math.max(o.blood, t - 400);
                    }
                }
            }
        }
        if (o.come >= SEVEN.length && t - Math.max(o.blood, o.first) > 900) {
            end(o, "bored");                                             // three quarters of a minute without anyone to break
            return;
        }
        if (o.come >= SEVEN.length && o.gods.isEmpty()) {
            end(o, o.slain >= SEVEN.length ? "beaten" : "left");
        } else if (t - o.first > 48000) {
            end(o, "long");
        }
    }

    private static void arrive(Op o, int i, long t) {
        ServerLevel l = o.level;
        double a = Math.PI * 2 * i / SEVEN.length, d = i == 0 ? 0 : Math.max(0, o.place.reach - 60) * 0.7;
        BlockPos quarter = o.place.middle.offset((int) (Math.cos(a) * d), 0, (int) (Math.sin(a) * d));
        if (GodInvasion.residents(l, quarter, 96).isEmpty()) {
            quarter = o.place.middle;
        }
        SupremeEntity g = GodInvasion.begin(l, SEVEN[i][0], quarter);
        String who = CharacterSpec.ALL.get(SEVEN[i][0]).name;
        if (g == null) {
            LOG.info("CALAMITY-NO-ROOM {}", SEVEN[i][0]);
            return;
        }
        g.addTag(TAG);
        Whim.play(g);
        g.getPersistentData().getCompound(GodInvasion.KEY).putLong("Until", o.first + (long) SEVEN.length * APART + LASTS);
        o.gods.add(g);
        bolt(l, g.getX(), g.getZ());
        jp.oror.reborn.movie.Movies.sky(l, SEVEN[i][0], g.position(), 240, APART + 80, null);      // seven of them, and seven skies one after the other
        l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, g.getX(), g.getY() + 0.5, g.getZ(), 1, 0, 0, 0, 0);
        for (ServerPlayer p : near(o)) {
            if (i == 0) {
                title(p, "§4§l七柱、降臨", "§c暴虐の限りを尽くす");
            }
            p.sendSystemMessage(Component.literal("§4" + who + "：§f「" + SEVEN[i][1] + "」"));
        }
        LOG.info("CALAMITY-ARRIVES {\"god\":\"{}\",\"t\":{},\"at\":\"{}\"}", SEVEN[i][0], t - o.begun, g.blockPosition().toShortString());
    }

    // ------------------------------------------------------------------------------------- among themselves, and what they do to whom
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void harm(LivingIncomingDamageEvent e) {
        if (now != null && e.getEntity().getTags().contains(TAG) && e.getSource().getEntity() != null && e.getSource().getEntity().getTags().contains(TAG)) {
            e.setCanceled(true);
            now.spared++;
        }
    }

    @SubscribeEvent
    public static void aim(LivingChangeTargetEvent e) {
        if (now != null && e.getNewAboutToBeSetTarget() != null && e.getEntity().getTags().contains(TAG) && e.getNewAboutToBeSetTarget().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    /** One a player stands up to does not walk off: a minute more for every blow. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void struck(LivingDamageEvent.Post e) {
        if (now != null && e.getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG) && e.getSource().getEntity() instanceof ServerPlayer p) {
            now.fighters.add(p.getUUID());
            CompoundTag k = g.getPersistentData().getCompound(GodInvasion.KEY);
            k.putLong("Until", Math.max(k.getLong("Until"), g.level().getGameTime() + 1200));
            now.blood = g.level().getGameTime();
        }
    }

    /** Who fell in it is written down as he was. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void fell(LivingDeathEvent e) {
        Op o = now;
        LivingEntity x = e.getEntity();
        if (o == null) {
            // in a raid of one god or two, or beside one who is judged: whom a god slew
            if (x.level() instanceof ServerLevel l && RoyalMob.civilian(x) && l.dimension() == Level.OVERWORLD && wrath() && e.getSource().getEntity() instanceof SupremeEntity) {
                remember(l, x, GodInvasion.home(x));
                Memory m = Memory.of(l);
                if (m.place.isEmpty() || m.place.startsWith("!")) {
                    Place at = place(l, x.blockPosition());
                    m.place = at == null ? "町" : at.name;
                }
            }
            return;
        }
        if (x.level() != o.level || !RoyalMob.civilian(x) || Math.hypot(x.getX() - o.place.middle.getX(), x.getZ() - o.place.middle.getZ()) > o.place.reach + 80) {
            return;
        }
        o.blood = o.level.getGameTime();
        if (x.getTags().contains(AllOut.TAG)) {
            return;                                                     // of the relief: none of the town's
        }
        o.lost++;
        Entity by = e.getSource().getEntity();
        o.kills.merge(by instanceof SupremeEntity g ? g.spec.id : by == null ? e.getSource().getMsgId() : EntityType.getKey(by.getType()).getPath(), 1, Integer::sum);
        remember(o.level, x, o.homes.getOrDefault(x.getUUID(), x.position()));
    }

    private static void remember(ServerLevel l, LivingEntity x, Vec3 home) {
        CompoundTag d = x.getPersistentData();
        // the throne's court is the court keeper's to bring back; a gunner's gun has its own keeper
        if (!(x instanceof Mob) || "throne".equals(d.getString("OrorCitadelPost")) || d.contains("OrorMotor") || x.getTags().contains("oror_purge")) {
            return;
        }
        AllOut.disarm(x);
        CompoundTag t = GodInvasion.king(x);                             // a king as he was before it, with all his lives
        if (t == null) {
            t = new CompoundTag();
            x.saveWithoutId(t);
        }
        t.putString("id", EntityType.getKey(x.getType()).toString());
        t.putFloat("Health", x.getMaxHealth());
        for (String k : new String[] {"DeathTime", "HurtTime", "HurtByTimestamp", "FallDistance", "Fire", "active_effects"}) {
            t.remove(k);
        }
        t.putDouble("OrorHomeX", home.x);
        t.putDouble("OrorHomeY", home.y);
        t.putDouble("OrorHomeZ", home.z);
        Memory m = Memory.of(l);
        m.dead.add(t);
        m.setDirty();
    }

    /** One of them left over from before the world was closed is not let in again. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide && e.loadedFromDisk() && e.getEntity() instanceof SupremeEntity g && g.getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
        hurry = false;
    }

    // ------------------------------------------------------------------------------------- how it ends
    static void end(Op o, String how) {
        now = null;
        o.bar.removeAllPlayers();
        ServerLevel l = o.level;
        for (SupremeEntity g : o.gods) {
            if (g.isAlive() && !g.isRemoved()) {
                l.sendParticles(ParticleTypes.REVERSE_PORTAL, g.getX(), g.getY(0.5), g.getZ(), 80, 0.8, 1.2, 0.8, 0.2);
                g.discard();
            }
        }
        l.setWeatherParameters(6000, 0, false, false);
        for (ServerPlayer p : near(o)) {
            p.sendSystemMessage(Component.literal(o.slain >= SEVEN.length ? "【七禍来襲】七つの禍は、すべて討たれた。" + o.place.name + "は語り継ぐだろう" : "【七禍来襲】禍は、飽きたように去っていった。" + o.place.name + "で倒れた者 " + o.lost + "人")
                .withStyle(o.slain >= SEVEN.length ? ChatFormatting.GOLD : ChatFormatting.DARK_RED));
        }
        for (UUID u : o.fighters) {
            if (l.getPlayerByUUID(u) instanceof ServerPlayer p) {
                give(p, new ItemStack(Items.EMERALD_BLOCK, 32));
                give(p, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 2));
                p.giveExperiencePoints(2000);
                KingCourt.favour(p, 20);
                p.sendSystemMessage(Component.literal("【" + o.place.name + "】禍に立ち向かってくれたこと、決して忘れません").withStyle(ChatFormatting.GREEN));
            }
        }
        Memory m = Memory.of(l);
        m.place = o.place.name;
        m.setDirty();
        last = String.format(Locale.ROOT, "{\"place\":\"%s\",\"end\":\"%s\",\"ticks\":%d,\"came\":%d,\"slain\":%d,\"people\":%d,\"lost\":%d,\"toBringBack\":%d,\"kills\":\"%s\",\"spared\":%d,\"fighters\":%d}", o.place.name, how,
            l.getGameTime() - o.begun, o.come, o.slain, o.people, o.lost, m.dead.size(), o.kills, o.spared, o.fighters.size());
        LOG.info("CALAMITY-END {}", last);
    }

    /** One of the seven is down: to everyone who fought them. */
    private static void reward(Op o, SupremeEntity g) {
        for (UUID u : o.fighters) {
            if (!(o.level.getPlayerByUUID(u) instanceof ServerPlayer p)) {
                continue;
            }
            box(p, "七禍の遺物 ― " + g.spec.name);
            p.giveExperiencePoints(3000);
        }
        for (ServerPlayer p : near(o)) {
            p.sendSystemMessage(Component.literal("【七禍来襲】" + g.spec.name + "が討たれた！").withStyle(ChatFormatting.GOLD));
        }
    }

    static void box(ServerPlayer p, String name) {
        ItemStack box = new ItemStack(Items.RED_SHULKER_BOX);
        box.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(List.of(new ItemStack(Items.NETHER_STAR, 2), new ItemStack(Items.NETHERITE_INGOT, 8), new ItemStack(Items.DIAMOND_BLOCK, 16),
            new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 3), new ItemStack(Items.TOTEM_OF_UNDYING), new ItemStack(Items.EXPERIENCE_BOTTLE, 64))));
        box.set(DataComponents.CUSTOM_NAME, Component.literal(name).withStyle(s -> s.withColor(ChatFormatting.RED).withItalic(false)));
        give(p, box);
    }

    // ------------------------------------------------------------------------------------- what is made good
    /** While it goes on: so many of the fallen on their feet again at the infirmary (Stations). The king is not among them. */
    static int recall(ServerLevel l, BlockPos at, int most) {
        Memory m = Memory.of(l);
        String king = EntityType.getKey(jp.oror.reborn.royal.RoyalRegistry.TYPES.get(jp.oror.reborn.royal.RoyalRole.KING)).toString();
        int n = 0;
        for (int i = 0; i < m.dead.size() && n < most; ) {
            CompoundTag d = m.dead.get(i);
            Vec3 home = new Vec3(d.getDouble("OrorHomeX"), d.getDouble("OrorHomeY"), d.getDouble("OrorHomeZ"));
            BlockPos bed = l.isPositionEntityTicking(at) ? jp.oror.reborn.people.PeopleKeeper.stand(l, at) : null;
            Vec3 to = bed != null ? Vec3.atBottomCenterOf(bed) : l.isPositionEntityTicking(BlockPos.containing(home)) ? home : null;
            if (d.getString("id").equals(king) || to == null) {
                i++;
                continue;
            }
            m.dead.remove(i);
            Entity x = EntityType.loadEntityRecursive(d, l, q -> {
                q.moveTo(to.x, to.y, to.z, q.getYRot(), 0F);
                return q;
            });
            if (x instanceof LivingEntity q) {
                q.setHealth(q.getMaxHealth() * 0.7F);
                q.setDeltaMovement(Vec3.ZERO);
                q.fallDistance = 0F;
                if (l.tryAddFreshEntityWithPassengers(q)) {
                    n++;
                    l.sendParticles(ParticleTypes.HAPPY_VILLAGER, to.x, to.y + 1, to.z, 12, 0.4, 0.8, 0.4, 0);
                }
            }
        }
        if (n > 0) {
            m.setDirty();
        }
        return n;
    }

    private static void mend(ServerLevel l, long t) {
        Memory m = Memory.of(l);
        if (!m.machines.isEmpty() && AllOut.now == null && m.machines.removeIf(q -> AllOut.restore(l, q))) {
            m.setDirty();
        }
        if (m.dead.isEmpty()) {
            return;
        }
        int n = 0;
        for (int i = 0; i < m.dead.size() && n < (hurry ? 24 : 4); ) {
            CompoundTag d = m.dead.get(i);
            Vec3 at = new Vec3(d.getDouble("OrorHomeX"), d.getDouble("OrorHomeY"), d.getDouble("OrorHomeZ"));
            if (!l.isPositionEntityTicking(BlockPos.containing(at))) {
                i++;                                                     // his part of the town is not there now: when it is
                continue;
            }
            m.dead.remove(i);
            n++;
            Entity x = EntityType.loadEntityRecursive(d, l, q -> {
                q.moveTo(at.x, at.y, at.z, q.getYRot(), 0F);
                return q;
            });
            if (x instanceof LivingEntity q) {
                q.setHealth(q.getMaxHealth());
                q.setDeltaMovement(Vec3.ZERO);
                q.fallDistance = 0F;
                if (l.tryAddFreshEntityWithPassengers(q)) {
                    l.sendParticles(ParticleTypes.HAPPY_VILLAGER, at.x, at.y + 1, at.z, 12, 0.4, 0.8, 0.4, 0);
                }
            }
        }
        if (n > 0) {
            if (m.place != null && !m.place.isEmpty() && !m.place.startsWith("!")) {
                tell(l, m, "【復興】" + m.place + "の神官たちが祈りを捧げ、倒れた者たちが息を吹き返しはじめた");
                m.place = "!" + m.place;
            }
            if (m.dead.isEmpty()) {
                tell(l, m, "【復興】" + m.place.replace("!", "") + "は、元の姿を取り戻した");
                m.place = "";
            }
            m.setDirty();
        }
    }

    private static void tell(ServerLevel l, Memory m, String line) {
        for (ServerPlayer p : l.players()) {
            if (place(l, p.blockPosition()) != null) {
                p.sendSystemMessage(Component.literal(line).withStyle(ChatFormatting.GREEN));
            }
        }
        LOG.info("CALAMITY-MEND {} left {}", line, m.dead.size());
    }

    // ------------------------------------------------------------------------------------- odds and ends
    private static void give(ServerPlayer p, ItemStack s) {
        if (!p.getInventory().add(s)) {
            p.drop(s, false);
        }
    }

    private static void bolt(ServerLevel l, double x, double z) {
        LightningBolt b = l.hasChunk((int) Math.floor(x) >> 4, (int) Math.floor(z) >> 4) ? EntityType.LIGHTNING_BOLT.create(l) : null;
        if (b != null) {
            b.moveTo(x, l.getHeight(Heightmap.Types.MOTION_BLOCKING, (int) Math.floor(x), (int) Math.floor(z)), z);
            b.setVisualOnly(true);
            l.addFreshEntity(b);
        }
    }

    static void title(ServerPlayer p, String big, String small) {
        if (p.connection == null) {
            return;
        }
        p.connection.send(new ClientboundSetTitlesAnimationPacket(6, 60, 16));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("calamity").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").executes(c -> {
                ServerLevel l = c.getSource().getLevel();
                Place at = l.dimension() != Level.OVERWORLD ? null : place(l, BlockPos.containing(c.getSource().getPosition()));
                if (at == null || now != null) {
                    c.getSource().sendFailure(Component.literal(now != null ? "もう禍が来ています（/oror calamity stop で止まります）" : "王国の中で実行してください（王都、村人王国、「都」以上に育った村）"));
                    return 0;
                }
                begin(l, at, OMEN);
                return 1;
            }))
            .then(Commands.literal("stop").executes(c -> {
                if (now != null) {
                    end(now, "stopped");
                }
                return 1;
            }))
            .then(Commands.literal("enabled").then(Commands.argument("on", BoolArgumentType.bool()).executes(c -> {
                Memory m = Memory.of(c.getSource().getLevel());
                m.off = !BoolArgumentType.getBool(c, "on");
                m.setDirty();
                c.getSource().sendSuccess(() -> Component.literal(m.off ? "七禍は、もうひとりでには来ません" : "七禍が、いつか気まぐれに来るようになりました"), true);
                return 1;
            })))));
    }
}
