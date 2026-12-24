package jp.oror.reborn.purge;

import com.mojang.brigadier.arguments.BoolArgumentType;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.realm.Realm;
import jp.oror.reborn.realm.Realms;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import jp.oror.reborn.royal.RoyalThreats;
import jp.oror.reborn.vehicle.RoyalPilots;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.joml.Vector3f;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "襲撃者の村や都市に偵察兵がやってきて観察したりプレイヤーが実装した特殊アイテムでマーキングして衛兵なんかの村人に渡すと特殊イベント村人襲撃が起こるように", "戦車やヘリを狩り出して徹底的に殲滅作戦が行われる
 * 襲撃者側のプレイヤーは地獄を見る その代わり勝てば莫大な利益を得れる") 村人襲撃 ― 殲滅作戦: the kingdom goes out against a place of the raiders'. It begins with a scout who got home (Scouts), or with
 * a mark given to a guard or a villager (DenMark). The army comes from the side the word came from, in waves: guards, mages and the emperor's own on foot, tanks and
 * armoured cars from the second, helicopters from the third (a camp: the last), shells out of the sky, and the general himself at the end of it (General). The raiders
 * call up what they have, some with rockets for the tanks. A player who stands with them (the king's enemy, or a bearer of the rebels' certificate) is hunted as they
 * are, and the army comes half as strong again; if it is broken, its war chest is his.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Purge {
    static final Logger LOG = LoggerFactory.getLogger("OROR Purge");
    static final String UNIT = "oror_purge", LEVY = "oror_purge_levy", OF = "OrorPurge";
    private static final int WAIT = 24000, LONGEST = 24000;
    private static final DustParticleOptions RED = new DustParticleOptions(new Vector3f(0.95F, 0.1F, 0.08F), 1.6F);
    static Op now;
    /** The last one's end (the check reads it). */
    static String last = "";

    private Purge() {
    }

    /** Whether the kingdom's army is out for this one's life at the moment. */
    public static boolean under(net.minecraft.world.entity.player.Player p) {
        return now != null && now.on && now.rebels.contains(p.getUUID());
    }

    /** One operation. */
    static final class Op {
        final UUID id = UUID.randomUUID();
        ServerLevel level;
        Den den;
        BlockPos from;
        UUID by;
        long begun, march, nextWave, lastShell, quiet = -1;
        boolean on, forced, hell;
        int wave, waves, sent, peak, tanks, helis, raised, fallenRaiders, fallenArmy, generalsSlain, shells;
        final List<Mob> army = new ArrayList<>();
        final List<Entity> machines = new ArrayList<>();
        final List<General> generals = new ArrayList<>();
        final Set<UUID> rebels = new HashSet<>(), loyal = new HashSet<>();
        final Map<BlockPos, Long> falling = new HashMap<>();
        final ServerBossEvent bar = new ServerBossEvent(Component.literal("殲滅作戦"), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_6),
            hold = new ServerBossEvent(Component.literal("守り"), BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.PROGRESS);
    }

    // ------------------------------------------------------------------------------------- what is kept
    /** Where there was one lately, and whether scouts go out by themselves. */
    static final class Memory extends SavedData {
        final Map<Long, Long> rest = new HashMap<>();
        boolean scouts = true;

        static Memory get(ServerLevel l) {
            return l.getServer().overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(Memory::new, Memory::load, null), "oror_purge");
        }

        private static Memory load(CompoundTag t, HolderLookup.Provider p) {
            Memory m = new Memory();
            for (Tag x : t.getList("Rest", Tag.TAG_COMPOUND)) {
                m.rest.put(((CompoundTag) x).getLong("At"), ((CompoundTag) x).getLong("Until"));
            }
            m.scouts = !t.getBoolean("NoScouts");
            return m;
        }

        @Override
        public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
            ListTag l = new ListTag();
            this.rest.forEach((k, v) -> {
                CompoundTag c = new CompoundTag();
                c.putLong("At", k);
                c.putLong("Until", v);
                l.add(c);
            });
            t.put("Rest", l);
            t.putBoolean("NoScouts", !this.scouts);
            return t;
        }

        /** Ticks until the kingdom goes there again; 0: now. */
        long left(BlockPos at, long now) {
            this.rest.values().removeIf(u -> u < now);
            long most = 0;
            for (Map.Entry<Long, Long> e : this.rest.entrySet()) {
                if (BlockPos.of(e.getKey()).distSqr(at) < 96 * 96) {
                    most = Math.max(most, e.getValue() - now);
                }
            }
            return most;
        }
    }

    // ------------------------------------------------------------------------------------- how it begins
    /** Why the kingdom does not march on it now, or null. */
    static String refuse(ServerLevel l, Den d) {
        if (now != null) {
            return "討伐軍はいま" + now.den.name() + "へ出ている。戻るまで待ってくれ";
        }
        long left = Memory.get(l).left(d.center(), l.getGameTime());
        return left > 0 ? "あそこは攻めたばかりだ。軍の立て直しに、あと" + Math.max(1, left / 1200) + "分かかる" : null;
    }

    /** The order is given: they march in so many ticks, from the side `from` lies on. */
    static Op order(ServerLevel l, Den d, BlockPos from, ServerPlayer by, int ticks) {
        Op o = new Op();
        o.level = l;
        o.den = d;
        o.from = from;
        o.by = by == null ? null : by.getUUID();
        o.begun = l.getGameTime();
        o.march = o.begun + ticks;
        o.waves = new int[] {3, 3, 5, 7}[d.tier()];
        if (by != null) {
            o.loyal.add(o.by);
        }
        now = o;
        LOG.info("PURGE-ORDER {\"den\":\"{}\",\"kind\":\"{}\",\"tier\":{},\"at\":\"{}\",\"by\":\"{}\",\"marchIn\":{}}", d.name(), d.kind(), d.tier(), d.center().toShortString(), by == null ? "scout" : by.getScoreboardName(), ticks);
        tell(l, d.center(), 200, "§4【警報】§c王国の討伐軍が、" + d.name() + "の殲滅に動き出した。あと" + ticks / 20 + "秒");
        if (by != null && !d.within(by.blockPosition(), 200)) {
            by.sendSystemMessage(Component.literal("【討伐令】" + d.name() + "の殲滅作戦が発令された。あと" + ticks / 20 + "秒で到着する。見届けるなら急げ").withStyle(ChatFormatting.GOLD));
        }
        return o;
    }

    // ------------------------------------------------------------------------------------- the clock
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel over = e.getServer().overworld();
        if (over == null || !over.tickRateManager().runsNormally()) {
            return;
        }
        long t = over.getGameTime();
        if (t % 10 == 0) {
            Scouts.tick(over, t);
        }
        if (t % 1200 == 77) {
            wander(over, t);
        }
        Op o = now;
        if (o == null) {
            return;
        }
        try {
            if (!o.on) {
                wait(o, o.level.getGameTime());
            } else {
                fight(o, o.level.getGameTime());
            }
        } catch (RuntimeException ex) {
            LOG.error("PURGE", ex);
            end(o, "broken");
        }
    }

    /** Now and then the kingdom sends a scout to a place of the raiders' that a player is at. */
    private static void wander(ServerLevel l, long t) {
        Memory m = Memory.get(l);
        if (!m.scouts || now != null || !Scouts.OUT.isEmpty() || l.isNight() || l.players().isEmpty() || l.random.nextInt(4) != 0) {
            return;
        }
        ServerPlayer p = l.players().get(l.random.nextInt(l.players().size()));
        if (p.isSpectator() || CitadelSites.capital() == null && Realms.get(l).all().stream().allMatch(Realm::dark)) {
            return;
        }
        Den d = Den.find(l, p.blockPosition());
        if (d == null || d.raiders(l).size() < 4 || m.left(d.center(), t) > 0) {
            return;
        }
        if (Scouts.send(l, d)) {
            m.rest.put(d.center().asLong(), t + 24000);              // caught or not, no other for a day; a purge sets its own
            m.setDirty();
        }
    }

    private static void wait(Op o, long t) {
        ServerLevel l = o.level;
        if (t % 20 != 0) {
            return;
        }
        long left = (o.march - t) / 20;
        o.bar.setName(Component.literal("§c殲滅作戦　" + o.den.name() + "　―　討伐軍到着まで " + Math.max(0, left) + "秒"));
        o.bar.setProgress(Math.max(0F, Math.min(1F, (float) (o.march - t) / Math.max(1, o.march - o.begun))));
        watchers(o, 120);
        if (left > 0 && left <= 30 && left % 10 == 0) {
            horn(l, o.den.center(), SoundEvents.RAID_HORN.value(), 0.7F);
        }
        if (left > 0) {
            return;
        }
        boolean near = o.forced;
        for (ServerPlayer p : l.players()) {
            near |= !p.isSpectator() && o.den.within(p.blockPosition(), 90);
        }
        if (near && l.isPositionEntityTicking(o.den.center())) {
            begin(o, t);
        } else if (t - o.march > WAIT) {
            end(o, "nobody");
        } else if (left == -5) {
            for (UUID u : o.loyal) {
                if (l.getPlayerByUUID(u) instanceof ServerPlayer p) {
                    p.sendSystemMessage(Component.literal("【討伐軍】" + o.den.name() + "の手前で陣を張り、あなたの到着を待っている").withStyle(ChatFormatting.GOLD));
                }
            }
        }
    }

    private static void begin(Op o, long t) {
        ServerLevel l = o.level;
        o.on = true;
        o.begun = o.nextWave = t;
        sides(o, 60);
        o.hell |= !o.rebels.isEmpty();
        for (ServerPlayer p : l.players()) {
            if (o.den.within(p.blockPosition(), 120)) {
                title(p, "§4§l殲滅作戦", o.rebels.contains(p.getUUID()) ? "§c王国軍が来る。" + o.den.name() + "を守り抜け" : "§e王国軍、" + o.den.name() + "へ突入");
            }
        }
        horn(l, o.den.center(), SoundEvents.RAID_HORN.value(), 0.55F);
        for (UUID u : o.rebels) {
            if (l.getPlayerByUUID(u) instanceof ServerPlayer p) {
                p.sendSystemMessage(Component.literal("襲撃者たち：王の犬どもめ、戦車まで出してきやがった！　これを使え。勝てば、奴らの軍資金は全部お前のものだ！").withStyle(ChatFormatting.DARK_GREEN));
                arms(l, p, o.den.tier());
            }
        }
        LOG.info("PURGE-BEGIN {\"den\":\"{}\",\"waves\":{},\"raiders\":{},\"rebels\":{},\"loyal\":{}}", o.den.name(), o.waves, o.den.raiders(l).size(), o.rebels.size(), o.loyal.size());
    }

    /** What the raiders have for one who stands with them against tanks. */
    private static void arms(ServerLevel l, ServerPlayer p, int tier) {
        ItemStack rpg = jp.oror.reborn.RealmBridge.gun(l, "rpg", 8 + 4 * tier);
        if (!rpg.isEmpty()) {
            Spoils.give(p, rpg);
        }
        Spoils.give(p, new ItemStack(Items.GOLDEN_APPLE, 4 + 2 * tier));
        Spoils.give(p, new ItemStack(Items.TOTEM_OF_UNDYING));
    }

    // ------------------------------------------------------------------------------------- the battle
    private static void fight(Op o, long t) {
        ServerLevel l = o.level;
        for (General g : o.generals) {
            g.tick(l, o, t);
        }
        shells(o, t);
        if (t % 10 != 0) {
            return;
        }
        o.army.removeIf(m -> !m.isAlive() || m.isRemoved());
        o.machines.removeIf(v -> v.isRemoved() || !v.isAlive() || Sbw.wreck(v));
        for (int i = o.generals.size() - 1; i >= 0; i--) {
            General g = o.generals.get(i);
            if (!g.mob.isAlive() || g.mob.isRemoved()) {
                g.end();
                o.generals.remove(i);
                if (!g.mob.isAlive()) {
                    o.generalsSlain++;
                    tell(l, o.den.center(), 200, "§6【討ち取った】§e村人将軍が倒れた！　王国軍が浮き足立っている");
                    rout(o);
                    horn(l, g.mob.blockPosition(), SoundEvents.WITHER_DEATH, 1.4F);
                }
            }
        }
        List<Raider> raiders = o.den.raiders(l);
        if (t % 20 == 0) {
            sides(o, 40);
            orders(o, raiders);
            bars(o, raiders);
        }
        boolean stand = false;
        for (UUID u : o.rebels) {
            stand |= l.getPlayerByUUID(u) instanceof ServerPlayer p && p.isAlive() && !p.isSpectator() && o.den.within(p.blockPosition(), 40);
        }
        if (o.wave < o.waves && t >= o.nextWave && (o.wave == 0 || o.army.size() <= Math.max(1, o.sent / 4) || t - o.nextWave > 1200)) {
            wave(o, t);
            return;
        }
        if (o.wave == 0) {
            return;
        }
        if (o.wave >= o.waves && o.army.isEmpty() && t > o.nextWave - 500) {
            end(o, "raiders");
        } else if (raiders.isEmpty() && !stand && o.wave < o.waves) {
            if (t < o.nextWave - 200) {
                return;                                                 // twenty seconds between two waves at the least
            }
            wave(o, t);                                                 // to the last of them: the next comes at once, on whoever still crawls out
        } else if (raiders.isEmpty() && !stand) {
            if (o.quiet < 0) {
                o.quiet = t;
            } else if (t - o.quiet > 100) {
                end(o, "kingdom");
            }
        } else {
            o.quiet = -1;
            if (t - o.begun > LONGEST) {
                end(o, "dusk");
            }
        }
    }

    /** The next wave: who comes, and what the raiders call up against it. */
    private static void wave(Op o, long t) {
        ServerLevel l = o.level;
        int w = ++o.wave, tier = o.den.tier();
        boolean lastOne = w == o.waves;
        float k = (o.hell ? 1.5F : 1F) * (1F + 0.25F * Math.max(0, o.rebels.size() - 1));
        double side = Math.atan2(o.from.getZ() - o.den.center().getZ(), o.from.getX() - o.den.center().getX());
        int guards = Math.min(20, Math.round((3 + 2 * tier + w) * k)), imperial = Math.round((tier - 1 + w / 2) * k), mages = w >= 2 ? Math.min(4, tier + (o.hell ? 1 : 0)) : 0;
        int generals = lastOne ? Math.max(1, tier - 1) : tier >= 2 && w == o.waves - 2 ? 1 : 0;
        int tanks = w < 2 ? 0 : Math.min(o.hell ? 5 : 4, tier + (w >= 4 ? 1 : 0) + (o.hell ? 1 : 0)) - (int) o.machines.stream().filter(v -> !heli(v)).count();
        int helis = w < 3 ? 0 : Math.min(o.hell ? 4 : 3, (lastOne ? tier : Math.max(1, tier - 1)) + (o.hell ? 1 : 0)) - (int) o.machines.stream().filter(Purge::heli).count();
        o.sent = o.army.size();
        for (int i = 0; i < guards; i++) {
            soldier(o, RoyalRole.GUARD, side);
        }
        for (int i = 0; i < imperial; i++) {
            soldier(o, RoyalRole.IMPERIAL, side);
        }
        for (int i = 0; i < mages; i++) {
            soldier(o, tier == 3 && lastOne && i == 0 ? RoyalRole.ARCHMAGE : RoyalRole.MAGE, side);
        }
        for (int i = 0; i < generals; i++) {
            RoyalMob g = soldier(o, RoyalRole.GENERAL, side);
            soldier(o, RoyalRole.BODYGUARD, side);
            if (g != null) {
                o.generals.add(new General(g));
            }
        }
        for (int i = 0; i < tanks; i++) {
            machine(o, i % 3 == 2 ? "bmp_2" : l.random.nextBoolean() ? "t_90a" : "m_1a_2", side, 2);
        }
        for (int i = 0; i < helis; i++) {
            machine(o, tier >= 2 && i == 0 ? "mi_28" : "ah_6", side, 2);
        }
        o.sent = Math.max(1, o.army.size());
        o.peak = Math.max(o.peak, o.sent);
        o.nextWave = t + 600;
        int called = Math.round((4 + 3 * tier) * (o.hell ? 1F : 0.8F));
        int have = o.den.raiders(l).size();
        for (int i = 0; i < called && have + i < 14 + 12 * tier; i++) {
            levy(o, i, w);
        }
        for (UUID u : o.rebels) {                                       // the rebels' picked men stand by whoever stands by them
            if (l.getPlayerByUUID(u) instanceof ServerPlayer p && p.isAlive() && o.den.within(p.blockPosition(), 40)) {
                RebelPact.summon(p, l, w % 3 == 0 ? "ender" : w % 3 == 2 ? "piglin" : "illager");
                Spoils.give(p, new ItemStack(Items.GOLDEN_APPLE, 2));
            }
        }
        String what = "第" + w + "波" + (tanks > 0 ? "　戦車" + tanks + "両" : "") + (helis > 0 ? "　ヘリ" + helis + "機" : "") + (generals > 0 ? "　§6村人将軍 出陣" : "");
        for (ServerPlayer p : l.players()) {
            if (o.den.within(p.blockPosition(), 120)) {
                title(p, generals > 0 ? "§6§l村人将軍 出陣" : "§c第" + w + "波", generals > 0 ? "§c一騎当千の将が、単騎で斬り込んでくる" : "§7" + what);
            }
        }
        horn(l, o.den.center(), SoundEvents.RAID_HORN.value(), 0.8F + 0.05F * w);
        LOG.info("PURGE-WAVE {\"wave\":{},\"army\":{},\"tanks\":{},\"helis\":{},\"machines\":{},\"generals\":{},\"raiders\":{},\"hell\":{},\"life\":\"{}\"}", w, o.army.size(), tanks, helis, o.machines.size(), generals, o.den.raiders(l).size(), o.hell, life(o));
    }

    static boolean heli(Entity v) {
        return "HELICOPTER".equals(Sbw.engine(v));
    }

    private static RoyalMob soldier(Op o, RoyalRole role, double side) {
        BlockPos at = spot(o.level, o.den, side + (o.level.random.nextDouble() - 0.5) * 0.9, 22, 40, 1);
        RoyalMob m = at == null ? null : RoyalRegistry.TYPES.get(role).create(o.level);
        if (m == null) {
            return null;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, (float) Math.toDegrees(side) + 90F, 0F);
        m.setPersistenceRequired();
        enlist(o, m);
        o.level.addFreshEntity(m);
        return m;
    }

    private static void enlist(Op o, Mob m) {
        m.addTag(UNIT);
        m.getPersistentData().putUUID(OF, o.id);
        o.army.add(m);
        o.raised++;
    }

    private static void machine(Op o, String id, double side, int seats) {
        boolean air = id.equals("mi_28") || id.equals("ah_6");
        for (int i = 0; i < 6; i++) {
            BlockPos at = spot(o.level, o.den, side + (o.level.random.nextDouble() - 0.5) * (1.0 + 0.3 * i), air ? 34 : 28, air ? 64 : 52, air ? 4 : 3);
            if (at == null) {
                continue;
            }
            Vec3 c = Vec3.atBottomCenterOf(at), to = Vec3.atCenterOf(o.den.center()).subtract(c);
            Entity v = RoyalPilots.deploy(o.level, c, (float) Math.toDegrees(Math.atan2(-to.x, to.z)), id, seats, m -> enlist(o, m));
            if (v == null) {
                return;
            }
            v.addTag(UNIT);
            v.getPersistentData().putUUID(OF, o.id);
            CompoundTag p = v.getPersistentData().getCompound(RoyalPilots.KEY);
            p.putInt("Rev", 1_000_000);
            if (!air) {
                p.putLong("Home", o.den.center().asLong());             // with nobody in sight it goes on into the place
            }
            v.getPersistentData().put(RoyalPilots.KEY, p);
            o.machines.add(v);
            if (air) {
                o.helis++;
            } else {
                o.tanks++;
            }
            return;
        }
    }

    /** One the raiders call up: among them some with machine guns, and with rockets for the tanks. */
    private static void levy(Op o, int i, int w) {
        ServerLevel l = o.level;
        BlockPos at = null;
        for (int k = 0; k < 12 && at == null; k++) {
            double a = l.random.nextDouble() * Math.PI * 2, d = 4 + l.random.nextDouble() * o.den.radius() * 0.6;
            at = open(l, o.den.center().getX() + (int) (Math.cos(a) * d), o.den.center().getZ() + (int) (Math.sin(a) * d), 1);
        }
        if (at == null) {
            return;
        }
        EntityType<? extends Mob> type = i == 0 && w >= 3 && w % 2 == 1 ? EntityType.RAVAGER : i % 9 == 8 ? EntityType.EVOKER : i % 7 == 6 ? EntityType.WITCH : i % 3 == 1 ? EntityType.VINDICATOR : EntityType.PILLAGER;
        Mob m = type.create(l);
        if (m == null) {
            return;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, l.random.nextFloat() * 360, 0);
        m.finalizeSpawn(l, l.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        if (m instanceof Raider r) {
            r.setCanJoinRaid(false);
        }
        if (type == EntityType.PILLAGER && i % 2 == 0) {
            m.getPersistentData().putString("OrorFortArm", i % 4 == 0 && w >= 2 ? "rocket" : "machine");
        }
        m.addTag(LEVY);
        l.addFreshEntity(m);
        // no rabble: those who come to die for the place are its best, and harder the greater it is
        jp.oror.reborn.MobLevels.set(m, Math.min(5, 2 + o.den.tier() + (o.hell ? 1 : 0)));
        var life = m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
        if (life != null && !life.hasModifier(GRIT)) {
            life.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(GRIT, 2.0 + 4.0 * o.den.tier(), net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        m.setHealth(m.getMaxHealth());
        m.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 24000, o.hell ? 2 : 1, false, false));
        m.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 24000, o.hell ? 1 : 0, false, false));
    }

    private static final net.minecraft.resources.ResourceLocation GRIT = net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "purge_levy");

    /** (for the log) what a man of each side can take. */
    private static String life(Op o) {
        Map<String, String> m = new java.util.TreeMap<>();
        for (Mob x : o.army) {
            m.put(EntityType.getKey(x.getType()).getPath(), (int) x.getMaxHealth() + "hp");
        }
        for (Raider x : o.den.raiders(o.level)) {
            if (x.getTags().contains(LEVY)) {
                m.put(EntityType.getKey(x.getType()).getPath() + " levy", (int) x.getMaxHealth() + "hp");
            }
        }
        return m.toString();
    }

    /** Their general is dead: a third of the men on foot throw down their arms and run, the others lose heart. */
    private static void rout(Op o) {
        ServerLevel l = o.level;
        for (Mob m : new ArrayList<>(o.army)) {
            if (m.isPassenger() || !m.isAlive()) {
                continue;
            }
            if (l.random.nextInt(3) == 0 && !(m instanceof RoyalMob r && r.role() == RoyalRole.GENERAL)) {
                l.sendParticles(ParticleTypes.POOF, m.getX(), m.getY(0.5), m.getZ(), 8, .3, .5, .3, 0.03);
                o.army.remove(m);
                o.fallenArmy++;
                m.discard();
            } else {
                m.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 600, 1));
                m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 600, 1));
            }
        }
    }

    /** Everyone has someone to fight, and goes on until he finds him. */
    private static void orders(Op o, List<Raider> raiders) {
        ServerLevel l = o.level;
        List<LivingEntity> foes = new ArrayList<>(raiders);
        for (UUID u : o.rebels) {
            if (l.getPlayerByUUID(u) instanceof ServerPlayer p && p.isAlive() && !p.isCreative() && !p.isSpectator() && o.den.within(p.blockPosition(), 60)) {
                RoyalThreats.register(p);                               // the kingdom's enemy, for as long as this lasts
                foes.add(p);
                if (l.getGameTime() % 600 == 0 && o.machines.stream().anyMatch(Purge::heli)) {
                    p.addEffect(new MobEffectInstance(MobEffects.GLOWING, 160, 0, false, false));
                    p.displayClientMessage(Component.literal("§cヘリの探照灯に捉えられた！"), true);
                }
            }
        }
        for (Mob m : o.army) {
            if (m.tickCount > 4 && m instanceof RoyalMob r && !m.getTags().contains("oror_purge_homed")) {
                m.addTag("oror_purge_homed");
                home(r, o.den.center().offset(l.random.nextInt(17) - 8, 0, l.random.nextInt(17) - 8));
                marching(r);
            }
            if (m.isPassenger()) {
                continue;
            }
            LivingEntity t = m.getTarget();
            if (t == null || !t.isAlive() || t.getHealth() <= 0F) {
                LivingEntity f = nearest(m, foes, 72);
                if (f != null && m.canAttack(f)) {
                    m.setTarget(f);
                } else if (m.getNavigation().isDone()) {
                    m.getNavigation().moveTo(o.den.center().getX() + .5, o.den.center().getY(), o.den.center().getZ() + .5, 1.15);
                }
            }
            // who has not come nearer nor struck for half a minute (a cliff, a river) comes by another way
            CompoundTag d = m.getPersistentData();
            boolean moved = m.blockPosition().distSqr(BlockPos.of(d.getLong("OrorPurgeAt"))) > 9 || m.getLastHurtMob() != null && m.tickCount - m.getLastHurtMobTimestamp() < 200;
            d.putInt("OrorPurgeStill", moved ? 0 : d.getInt("OrorPurgeStill") + 1);
            if (moved) {
                d.putLong("OrorPurgeAt", m.blockPosition().asLong());
            } else if (d.getInt("OrorPurgeStill") > 30) {
                d.putInt("OrorPurgeStill", 0);
                BlockPos p = spot(l, o.den, l.random.nextDouble() * Math.PI * 2, -o.den.radius() / 2, 14, 1);
                if (p != null) {
                    m.teleportTo(p.getX() + .5, p.getY(), p.getZ() + .5);
                }
            }
        }
        List<LivingEntity> men = new ArrayList<>(o.army);
        for (Raider r : raiders) {
            if (!r.isNoAi() && (r.getTarget() == null || !r.getTarget().isAlive())) {
                LivingEntity f = nearest(r, men, 56);
                if (f != null) {
                    r.setTarget(f);
                } else if (r.getTags().contains(LEVY) && r.getNavigation().isDone() && !o.army.isEmpty()) {
                    Mob m = o.army.get(l.random.nextInt(o.army.size()));
                    r.getNavigation().moveTo(m, 1.0);
                }
            }
        }
    }

    private static LivingEntity nearest(Mob m, List<LivingEntity> of, double within) {
        LivingEntity best = null;
        double least = within * within;
        for (LivingEntity x : of) {
            double d = x.distanceToSqr(m);
            if (x.isAlive() && d < least) {
                least = d;
                best = x;
            }
        }
        return best;
    }

    /** What a man of the marching army can take at most: the emperor's own (4,680) and the bodyguards are not to be worn down by the raiders in a day. The general is as he is. */
    private static void marching(RoyalMob m) {
        double most = switch (m.role()) {
            case GUARD -> 260;
            case MAGE -> 320;
            case IMPERIAL -> 1000;
            case BODYGUARD -> 1200;
            case ARCHMAGE, SAGE -> 1500;
            default -> 0;
        };
        var life = m.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
        if (most > 0 && life != null && life.getValue() > most && !life.hasModifier(GRIT)) {
            float share = m.getHealth() / m.getMaxHealth();
            life.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(GRIT, most / life.getValue() - 1, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
            m.setHealth(m.getMaxHealth() * share);
        }
    }

    private static Field home;

    /** A soldier goes back to where he was first set down when he has nobody to fight (RoyalMob's home): on this day that is the enemy's ground. */
    private static void home(RoyalMob m, BlockPos p) {
        try {
            if (home == null) {
                home = RoyalMob.class.getDeclaredField("home");
                home.setAccessible(true);
            }
            home.set(m, Den.ground((ServerLevel) m.level(), p));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            LOG.warn("PURGE home {}", ex.toString());
        }
    }

    /** Shells out of the sky, each shown by a red ring two seconds before: on the raiders and on who stands with them, never near the army's own. They break no block. */
    private static void shells(Op o, long t) {
        ServerLevel l = o.level;
        if (o.wave >= 2 && (o.hell || o.den.tier() >= 2) && t - o.lastShell > (o.hell ? 260 : 420)) {
            o.lastShell = t;
            List<LivingEntity> marks = new ArrayList<>(o.den.raiders(l));
            for (UUID u : o.rebels) {
                if (l.getPlayerByUUID(u) instanceof ServerPlayer p && p.isAlive() && o.den.within(p.blockPosition(), 40)) {
                    marks.add(p);
                    marks.add(p);
                    p.displayClientMessage(Component.literal("§4砲撃が来る――赤い輪から離れろ"), true);
                }
            }
            for (int i = 0; i < 2 + o.den.tier() + (o.hell ? 2 : 0) && !marks.isEmpty(); i++) {
                LivingEntity m = marks.get(l.random.nextInt(marks.size()));
                BlockPos at = Den.ground(l, m.blockPosition().offset(l.random.nextInt(9) - 4, 0, l.random.nextInt(9) - 4));
                if (o.army.stream().noneMatch(a -> a.blockPosition().distSqr(at) < 49)) {
                    o.falling.put(at, t + 40 + i * 6);
                    l.playSound(null, at, SoundEvents.FIREWORK_ROCKET_LAUNCH, SoundSource.HOSTILE, 3F, 0.5F);
                }
            }
        }
        if (o.falling.isEmpty()) {
            return;
        }
        for (Map.Entry<BlockPos, Long> f : new ArrayList<>(o.falling.entrySet())) {
            BlockPos p = f.getKey();
            if (t % 4 == 0) {
                for (int i = 0; i < 12; i++) {
                    double a = i * Math.PI / 6;
                    l.sendParticles(RED, p.getX() + .5 + Math.cos(a) * 4, p.getY() + .2, p.getZ() + .5 + Math.sin(a) * 4, 1, 0, 0, 0, 0);
                }
            }
            if (t >= f.getValue()) {
                o.falling.remove(p);
                o.shells++;
                Mob gunner = o.army.isEmpty() ? null : o.army.get(0);
                l.explode(gunner, p.getX() + .5, p.getY() + .5, p.getZ() + .5, 3.4F, false, Level.ExplosionInteraction.NONE);
                l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, p.getX() + .5, p.getY() + 1, p.getZ() + .5, 1, 0, 0, 0, 0);
            }
        }
    }

    // ------------------------------------------------------------------------------------- how it ends
    static void end(Op o, String who) {
        now = null;
        ServerLevel l = o.level;
        long t = l.getGameTime();
        o.bar.removeAllPlayers();
        o.hold.removeAllPlayers();
        o.generals.forEach(General::end);
        int tier = o.den.tier(), boxes = 0;
        String name = o.den.name();
        boolean kingdom = who.equals("kingdom"), raiders = who.equals("raiders");
        if (kingdom) {
            tell(l, o.den.center(), 240, "§6【殲滅完了】§e" + name + "は落ちた。王国軍の勝利だ");
            for (ServerPlayer p : players(o, o.loyal, 160)) {
                title(p, "§6§l殲滅完了", "§e" + name + "は落ちた");
                Spoils.loyal(l, p, tier, p.getUUID().equals(o.by));
            }
            for (ServerPlayer p : players(o, o.rebels, 160)) {
                title(p, "§4§l陥落", "§7" + name + "は王国軍に踏み潰された……");
            }
            if (o.den.realm() != null && Realms.conquer(l, o.den.realm())) {
                tell(l, o.den.center(), 240, "§a焼け跡に、村人の開拓者たちが向かっている");
            }
        } else if (raiders) {
            tell(l, o.den.center(), 240, "§4【撃退】§c" + name + "は、王国軍を退けた！");
            for (ServerPlayer p : players(o, o.rebels, 160)) {
                title(p, "§6§l大勝利", "§e王国軍を退け、軍資金を奪い取った");
                boxes += Spoils.rebel(l, p, tier, o.generalsSlain);
            }
            for (ServerPlayer p : players(o, o.loyal, 160)) {
                title(p, "§7§l敗走", "§7討伐軍は壊滅した……");
            }
            if (tier >= 2 && !o.rebels.isEmpty() && prize(o)) {
                tell(l, o.den.center(), 240, "§6王国軍が捨てていった戦車が残されている。乗り手はいない");
            }
        } else if (o.on) {
            tell(l, o.den.center(), 240, "§7【撤収】王国軍は日が暮れて引き上げた。" + name + "はまだ立っている");
            for (ServerPlayer p : players(o, o.rebels, 160)) {
                boxes += Spoils.rebel(l, p, 1, o.generalsSlain);
            }
        }
        last = String.format(Locale.ROOT, "{\"den\":\"%s\",\"tier\":%d,\"end\":\"%s\",\"ticks\":%d,\"waves\":%d,\"raised\":%d,\"tanks\":%d,\"helis\":%d,\"shells\":%d,\"fallenRaiders\":%d,\"fallenArmy\":%d,\"generalsSlain\":%d,\"boxes\":%d,\"rebels\":%d}",
            name, tier, who, t - o.begun, o.wave, o.raised, o.tanks, o.helis, o.shells, o.fallenRaiders, o.fallenArmy, o.generalsSlain, boxes, o.rebels.size());
        LOG.info("PURGE-END {}", last);
        if (o.on) {
            Memory m = Memory.get(l);
            m.rest.put(o.den.center().asLong(), l.getServer().overworld().getGameTime() + 48000);
            m.setDirty();
        }
        // the army goes home, its machines with it
        for (Entity v : o.machines) {
            v.getPassengers().forEach(Entity::discard);
            v.discard();
        }
        for (Mob m : o.army) {
            if (m.isAlive()) {
                l.sendParticles(ParticleTypes.POOF, m.getX(), m.getY(0.5), m.getZ(), 6, .3, .5, .3, 0.02);
                m.discard();
            }
        }
    }

    /** One of theirs left on the field, whole, for the one who beat them. */
    private static boolean prize(Op o) {
        for (int i = 0; i < 12; i++) {
            BlockPos at = spot(o.level, o.den, o.level.random.nextDouble() * Math.PI * 2, 4, 30, 3);
            if (at == null || !Sbw.present() || !Sbw.has("t_90a")) {
                continue;
            }
            Entity v = RoyalPilots.deploy(o.level, Vec3.atBottomCenterOf(at), 0F, "t_90a", 0, null);
            if (v != null) {
                v.removeTag(RoyalPilots.CREWED);
                v.getPersistentData().remove(RoyalPilots.KEY);
                return true;
            }
        }
        return false;
    }

    private static List<ServerPlayer> players(Op o, Set<UUID> of, int more) {
        List<ServerPlayer> out = new ArrayList<>();
        for (UUID u : of) {
            if (o.level.getPlayerByUUID(u) instanceof ServerPlayer p && o.den.within(p.blockPosition(), more)) {
                out.add(p);
            }
        }
        return out;
    }

    /** Who is there, and on whose side. */
    private static void sides(Op o, int more) {
        for (ServerPlayer p : o.level.players()) {
            if (p.isSpectator() || !o.den.within(p.blockPosition(), more)) {
                continue;
            }
            if (RebelPact.friend(p) && !p.getUUID().equals(o.by)) {
                if (o.rebels.add(p.getUUID()) && o.on) {
                    o.hell = true;
                }
                o.loyal.remove(p.getUUID());
            } else if (!o.rebels.contains(p.getUUID())) {
                o.loyal.add(p.getUUID());
            }
        }
    }

    private static void bars(Op o, List<Raider> raiders) {
        int tanks = 0, helis = 0;
        for (Entity v : o.machines) {
            if (heli(v)) {
                helis++;
            } else {
                tanks++;
            }
        }
        o.bar.setName(Component.literal("§c殲滅作戦　第" + o.wave + "波／" + o.waves + "　―　王国軍 残り" + o.army.size() + (tanks > 0 ? "　戦車" + tanks : "") + (helis > 0 ? "　ヘリ" + helis : "")));
        o.bar.setProgress(Math.max(0F, Math.min(1F, (float) o.army.size() / Math.max(1, o.sent))));
        o.hold.setName(Component.literal("§a" + o.den.name() + "の守り　残り" + raiders.size()));
        o.hold.setProgress(Math.max(0F, Math.min(1F, raiders.size() / (float) Math.max(1, 14 + 12 * o.den.tier()))));
        watchers(o, 100);
    }

    private static void watchers(Op o, int more) {
        for (ServerPlayer p : o.level.players()) {
            boolean near = o.den.within(p.blockPosition(), more) || !o.on && p.getUUID().equals(o.by);
            see(o.bar, p, near);
            see(o.hold, p, near && o.on);
            o.generals.forEach(g -> see(g.bar, p, near));
        }
    }

    private static void see(ServerBossEvent b, ServerPlayer p, boolean on) {
        if (on) {
            b.addPlayer(p);
        } else {
            b.removePlayer(p);
        }
    }

    // ------------------------------------------------------------------------------------- small things
    /** Open ground so many blocks beyond the place's edge (negative: within it), round about that side; null if there is none. half: how much room it needs. */
    static BlockPos spot(ServerLevel l, Den d, double side, int near, int far, int half) {
        for (int i = 0; i < 40; i++) {
            double a = side + (l.random.nextDouble() - 0.5) * (0.3 + i * 0.12), r = Math.max(4, d.radius() + near + l.random.nextDouble() * (far - near));
            BlockPos p = open(l, d.center().getX() + (int) (Math.cos(a) * r), d.center().getZ() + (int) (Math.sin(a) * r), half);
            if (p != null) {
                return p;
            }
        }
        return null;
    }

    private static BlockPos open(ServerLevel l, int x, int z, int half) {
        BlockPos p = new BlockPos(x, 0, z);
        if (!l.isLoaded(p) || !l.isPositionEntityTicking(p)) {
            return null;
        }
        int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        for (int dx = -half; dx <= half; dx += Math.max(1, half)) {
            for (int dz = -half; dz <= half; dz += Math.max(1, half)) {
                int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x + dx, z + dz);
                if (Math.abs(h - y) > 1 || !l.getFluidState(new BlockPos(x + dx, h - 1, z + dz)).isEmpty()) {
                    return null;
                }
            }
        }
        return new BlockPos(x, y, z);
    }

    static void tell(ServerLevel l, BlockPos at, int within, String line) {
        for (ServerPlayer p : l.players()) {
            if (p.blockPosition().distSqr(at) < (double) within * within) {
                p.sendSystemMessage(Component.literal(line));
            }
        }
    }

    private static void horn(ServerLevel l, BlockPos at, SoundEvent s, float pitch) {
        l.playSound(null, at, s, SoundSource.HOSTILE, 12F, pitch);
    }

    private static void title(ServerPlayer p, String big, String small) {
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 50, 14));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(small)));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal(big)));
    }

    // ------------------------------------------------------------------------------------- what else hears of it
    /** On this day the raiders strike as men do who have nowhere to run to: their blows, and those of the rebels' picked men, tell on the army's mail. */
    @SubscribeEvent
    public static void blow(net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) {
        Op o = now;
        if (o == null || !o.on || !e.getEntity().getTags().contains(UNIT) || !(e.getSource().getEntity() instanceof LivingEntity by)) {
            return;
        }
        if (by.getTags().contains(LEVY) || by instanceof Raider || by.getPersistentData().getBoolean(RebelPact.ALLY)) {
            e.setAmount(e.getAmount() * (2F + o.den.tier()));
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void death(LivingDeathEvent e) {
        Op o = now;
        LivingEntity d = e.getEntity();
        if (o == null || !o.on || d.level() != o.level) {
            return;
        }
        if (d instanceof Raider && o.den.within(d.blockPosition(), 40)) {
            o.fallenRaiders++;
            for (General g : o.generals) {
                if (e.getSource().getEntity() == g.mob) {
                    g.slain++;
                }
            }
        } else if (d.getTags().contains(UNIT)) {
            o.fallenArmy++;
        } else if (d instanceof ServerPlayer p && o.rebels.contains(p.getUUID())) {
            for (General g : o.generals) {
                if (e.getSource().getEntity() == g.mob) {
                    g.slain++;
                }
            }
        }
    }

    /** What was left of an army when the world was closed is not there when it opens again. */
    @SubscribeEvent
    public static void joined(EntityJoinLevelEvent e) {
        Entity x = e.getEntity();
        if (e.getLevel().isClientSide) {
            return;
        }
        if (now != null && x instanceof Mob m && x.getTags().contains(UNIT) && x.getPersistentData().hasUUID(OF) && x.getPersistentData().getUUID(OF).equals(now.id)
            && now.army.stream().noneMatch(a -> a.getUUID().equals(m.getUUID()) && !a.isRemoved())) {
            now.army.add(m);                                            // gone with its ground for a while, and back
        }
        if ((x.getTags().contains(UNIT) && (now == null || !x.getPersistentData().hasUUID(OF) || !x.getPersistentData().getUUID(OF).equals(now.id))
            || x.getTags().contains(Scouts.TAG) && e.loadedFromDisk())) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        now = null;
        Scouts.clear();
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("purge").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").executes(c -> start(c.getSource())))
            .then(Commands.literal("scout").executes(c -> scout(c.getSource())))
            .then(Commands.literal("scouts").then(Commands.argument("on", BoolArgumentType.bool()).executes(c -> {
                Memory m = Memory.get(c.getSource().getLevel());
                m.scouts = BoolArgumentType.getBool(c, "on");
                m.setDirty();
                c.getSource().sendSuccess(() -> Component.literal(m.scouts ? "王国の偵察兵が、ときどき襲撃者の拠点を見に来ます" : "王国の偵察兵は、自分からは来なくなります"), true);
                return 1;
            })))
            .then(Commands.literal("stop").executes(c -> {
                if (now != null) {
                    end(now, "stopped");
                }
                return 1;
            }))));
    }

    private static int start(CommandSourceStack s) {
        Den d = Den.find(s.getLevel(), BlockPos.containing(s.getPosition()));
        if (d == null || now != null) {
            s.sendFailure(Component.literal(now != null ? "殲滅作戦はもう始まっています（/oror purge stop で止まります）" : "ここは襲撃者の拠点ではありません"));
            return 0;
        }
        CitadelSites.Site c = CitadelSites.capital();
        order(s.getLevel(), d, c == null ? d.center().offset(300, 0, 0) : c.center(), null, 200);
        return 1;
    }

    private static int scout(CommandSourceStack s) {
        Den d = Den.find(s.getLevel(), BlockPos.containing(s.getPosition()));
        if (d == null || !Scouts.send(s.getLevel(), d)) {
            s.sendFailure(Component.literal("ここは襲撃者の拠点ではないか、偵察兵の立てる場所がありません"));
            return 0;
        }
        s.sendSuccess(() -> Component.literal(d.name() + "へ、王国の偵察兵が来ました"), true);
        return 1;
    }
}
