package jp.oror.reborn.people;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import jp.oror.reborn.citadel.CitadelSites;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "闘技場だったら強者やモブとと戦って報酬もらえたりとか") The arena of the capital. Gozo, at its south gate, has three
 * lists: the ranks (five bouts of beasts, each harder), the champions (six by name, one after another as they are beaten), and
 * the endless bout, whose rounds go on while one stands, with a chance to leave with the winnings after every third. One pays to
 * enter and is set on the sand; no one dies there: who falls is carried out, and has lost his stake. A first victory over each
 * has its prize; after that emeralds. The guard of the capital leaves the arena's beasts alone, and they the townsfolk.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Arena {
    private static final Logger LOG = LoggerFactory.getLogger("OROR People");
    static final String TAG = "OrorArena";
    /** The sand: its middle in the capital's coordinates, its half axes. */
    private static final int CX = 64, CY = 65, CZ = -178;
    private static final double A = 18, B = 12;
    private static final String[] CLASS = {"入門の部", "若獅子の部", "鉄血の部", "修羅の部", "覇者の部"};
    private static final String[][][] WAVES = {
        {{"zombie", "4"}, {"skeleton", "3", "zombie", "2"}},
        {{"spider", "4", "zombie", "3"}, {"husk", "4", "stray", "2"}, {"vindicator", "2", "pillager", "3"}},
        {{"vindicator", "3", "witch", "1"}, {"bogged", "4", "cave_spider", "4"}, {"wither_skeleton", "3", "blaze", "2"}, {"ravager", "1", "pillager", "3"}},
        {{"piglin_brute", "2", "zombified_piglin", "4"}, {"evoker", "1", "vindicator", "4"}, {"wither_skeleton", "5", "breeze", "2"}, {"ravager", "2", "witch", "2"}},
        {{"piglin_brute", "4"}, {"evoker", "2", "ravager", "2"}, {"wither_skeleton", "6", "breeze", "3"}, {"warden", "1"}}};
    private static final int[] FEE = {4, 10, 20, 40, 80}, PRIZE = {10, 28, 60, 130, 280};
    /** id, name, how it is, health, blow, scale, weapon, what the first victory brings. */
    private static final Object[][] CHAMPION = {
        {"vindicator", "鎖斧のロウガ", 0, 160, 10, 1.15, "iron_axe"}, {"stray", "白狐のリーゼ", 0, 170, 9, 1.1, "bow"}, {"iron_golem", "鉄壁のガルド", 0, 420, 14, 1.15, ""},
        {"evoker", "幻術師ミラージュ", 0, 260, 12, 1.15, ""}, {"piglin_brute", "紅蓮のバルザ", 0, 460, 18, 1.35, "netherite_axe"}, {"wither_skeleton", "先代王者の影", 0, 820, 22, 1.55, "netherite_sword"}};
    private static final int[] CFEE = {8, 12, 20, 30, 50, 90}, CPRIZE = {24, 36, 64, 96, 160, 320};
    public static int begun, won, lost;

    private static final class Bout {
        ServerPlayer p;
        ServerLevel level;
        CitadelSites.Site site;
        Vec3 mid;
        int kind, index, wave, wait, out, round, pot;
        long began;
        boolean asked;
        final List<Mob> foes = new ArrayList<>();
        ServerBossEvent bar;
        float health;
    }

    private static Bout bout;

    private Arena() {
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        bout = null;
    }

    static boolean fighting(LivingEntity p) {
        return bout != null && bout.p == p;
    }

    private static CompoundTag book(ServerPlayer p) {
        CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
        if (!d.contains("Arena")) {
            d.put("Arena", new CompoundTag());
        }
        return d.getCompound("Arena");
    }

    // ------------------------------------------------------------------------------------- the lists
    static void page(ServerPlayer p, Services.Page q) {
        CompoundTag a = book(p);
        if (CitadelSites.capital() == null || p.level() != p.server.overworld() || !p.level().isLoaded(CitadelSites.capital().toWorld(CX, CY, CZ))) {
            q.line = "ここじゃ砂が足りねえ。戦うなら、王都の闘技場へ来な！";
            return;
        }
        if (bout != null) {
            q.line = bout.p.getScoreboardName() + "の試合の最中だ。席で待ってな！";
            return;
        }
        int best = a.getInt("Class"), champ = a.getInt("Champion");
        for (int i = 0; i < CLASS.length; i++) {
            int k = i;
            q.buy(p, "【勝ち抜き】" + CLASS[i], WAVES[i].length + "戦　賞金：エメラルド" + PRIZE[i] + (i < best ? "　（制覇済み）" : "　初制覇の褒美あり") + (i > best ? "　※前の部を制覇してから" : ""), FEE[i], x -> start(x, 0, k));
            if (i > best) {
                lock(q);
            }
        }
        for (int i = 0; i <= Math.min(champ, CHAMPION.length - 1); i++) {
            int k = i;
            q.buy(p, "【強者】" + CHAMPION[i][1], "一騎打ち　賞金：エメラルド" + CPRIZE[i] + (i < champ ? "　（撃破済み）" : "　初撃破の褒美あり"), CFEE[i], x -> start(x, 1, k));
        }
        q.buy(p, "【果てなき連戦】", "倒れるまで続く。三戦ごとに賞金を持って降りられる　最高" + a.getInt("Endless") + "戦", 20, x -> start(x, 2, 0));
    }

    private static void lock(Services.Page q) {
        Services.Option o = q.options.remove(q.options.size() - 1);
        q.add(o.label(), o.hint(), false, o.act());
    }

    /** (r113) The champions from so many on, for the day the gods come (raid/Stations): on the town's side. */
    public static List<Mob> champions(ServerLevel l, int from, int n) {
        List<Mob> out = new ArrayList<>();
        for (int i = from; i < Math.min(CHAMPION.length, from + n); i++) {
            Mob m = Guild.foe(l, BlockPos.ZERO, CHAMPION[i]);
            if (m != null) {
                m.addTag(jp.oror.reborn.raid.AllOut.CHAMPION);
                m.setCustomName(Component.literal("闘士・" + CHAMPION[i][1]).withStyle(ChatFormatting.GOLD));
                Guild.set(m, net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, m.getMaxHealth() * 4);
                m.setHealth(m.getMaxHealth());
                out.add(m);
            }
        }
        return out;
    }

    static void start(ServerPlayer p, int kind, int index) {
        CitadelSites.Site s = CitadelSites.capital();
        if (bout != null || s == null) {
            return;
        }
        Bout b = new Bout();
        b.p = p;
        b.level = p.serverLevel();
        b.site = s;
        b.kind = kind;
        b.index = index;
        BlockPos m = s.toWorld(CX, CY, CZ);
        BlockPos f = PeopleKeeper.stand(b.level, m);
        b.mid = Vec3.atBottomCenterOf(f == null ? m : f);
        b.began = b.level.getGameTime();
        b.wait = 100;
        b.health = p.getHealth();
        b.bar = new ServerBossEvent(Component.literal(title(b)), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.PROGRESS);
        b.bar.addPlayer(p);
        bout = b;
        begun++;
        Services.close(p);
        BlockPos in = PeopleKeeper.stand(b.level, BlockPos.containing(b.mid.x, b.mid.y, b.mid.z + B - 3));
        p.teleportTo(b.level, in == null ? b.mid.x : in.getX() + .5, in == null ? b.mid.y : in.getY(), in == null ? b.mid.z + B - 3 : in.getZ() + .5, 180, 0);
        jp.oror.reborn.worldgen.Trials.title(p, title(b), kind == 1 ? "一騎打ち" : "構えろ――", ChatFormatting.GOLD);
        b.level.playSound(null, BlockPos.containing(b.mid), SoundEvents.RAID_HORN.value(), SoundSource.PLAYERS, 30F, 1.2F);
        LOG.info("ARENA {} enters {}", p.getScoreboardName(), title(b));
    }

    private static String title(Bout b) {
        return b.kind == 0 ? CLASS[b.index] : b.kind == 1 ? (String) CHAMPION[b.index][1] : "果てなき連戦";
    }

    // ------------------------------------------------------------------------------------- the bout
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Bout b = bout;
        if (b == null) {
            return;
        }
        if (b.p.hasDisconnected() || b.p.isRemoved() || !b.p.isAlive() || b.p.level() != b.level) {
            end(b, false, true);
            return;
        }
        // on the sand, or not at all
        double q = Math.hypot((b.p.getX() - b.mid.x) / (A + 4), (b.p.getZ() - b.mid.z) / (B + 4));
        if (q > 1 || b.p.getY() > b.mid.y + 14) {
            if (++b.out % 20 == 1) {
                b.p.displayClientMessage(Component.literal("砂の上へ戻れ！　あと" + (6 - b.out / 20) + "秒で棄権になる").withStyle(ChatFormatting.RED), true);
            }
            if (b.out > 120) {
                end(b, false, false);
                return;
            }
        } else {
            b.out = 0;
        }
        b.foes.removeIf(m -> !m.isAlive() || m.isRemoved());
        for (Mob m : b.foes) {
            if (b.level.getGameTime() % 10 == 0) {
                if (m.getTarget() != b.p) {
                    m.setTarget(b.p);
                }
                if (Math.hypot((m.getX() - b.mid.x) / (A + 2), (m.getZ() - b.mid.z) / (B + 2)) > 1 || m.getY() < b.mid.y - 3) {
                    m.teleportTo(b.mid.x, b.mid.y + 0.2, b.mid.z);
                }
            }
        }
        if (b.wait > 0) {
            if (--b.wait % 20 == 0 && b.wait > 0 && b.wait <= 60) {
                b.p.displayClientMessage(Component.literal("開始まで " + b.wait / 20).withStyle(ChatFormatting.YELLOW), true);
            }
            if (b.wait == 0) {
                call(b);
            }
            return;
        }
        float all = 0, left = 0;
        for (Mob m : b.foes) {
            all += m.getMaxHealth();
            left += m.getHealth();
        }
        b.bar.setProgress(all <= 0 ? 0 : Math.min(1, left / all));
        if (!b.foes.isEmpty()) {
            return;
        }
        cheer(b);
        b.wave++;
        if (b.kind == 0 && b.wave >= WAVES[b.index].length || b.kind == 1) {
            end(b, true, false);
            return;
        }
        if (b.kind == 2) {
            b.round++;
            b.pot += 4 + b.round * 2;
            if (b.round % 3 == 0) {
                b.p.displayClientMessage(Component.literal(b.round + "戦突破！　賞金はいまエメラルド" + b.pot + "。しゃがんで立つと降りられる（10秒）").withStyle(ChatFormatting.GOLD), false);
                b.asked = true;
                b.wait = 200;
                return;
            }
        }
        b.wait = 60;
    }

    /** Between two rounds of the endless bout one may bow out: crouched, with the winnings. */
    @SubscribeEvent
    public static void bow(net.neoforged.neoforge.event.tick.PlayerTickEvent.Post e) {
        Bout b = bout;
        if (b != null && b.asked && b.wait > 0 && e.getEntity() == b.p && b.wait < 180 && b.p.isShiftKeyDown()) {
            end(b, true, false);
        } else if (b != null && b.wait == 0) {
            b.asked = false;
        }
    }

    private static void call(Bout b) {
        b.asked = false;
        var rnd = b.level.random;
        if (b.kind == 1) {
            Mob m = Guild.foe(b.level, BlockPos.containing(b.mid.x, b.mid.y, b.mid.z - B + 4), CHAMPION[b.index]);
            if (m != null) {
                enter(b, m);
            }
        } else {
            String[] w;
            if (b.kind == 0) {
                w = WAVES[b.index][b.wave];
            } else {
                String[][][] all = WAVES;
                String[][] c = all[Math.min(4, b.round / 3)];
                w = c[rnd.nextInt(c.length)];
            }
            for (int i = 0; i + 1 < w.length; i += 2) {
                int n = Integer.parseInt(w[i + 1]) + (b.kind == 2 ? b.round / 6 : 0);
                for (int k = 0; k < n; k++) {
                    if (!(EntityType.byString("minecraft:" + w[i]).map(t -> t.create(b.level)).orElse(null) instanceof Mob m)) {
                        continue;
                    }
                    double a = Math.PI + rnd.nextDouble() * Math.PI;
                    m.moveTo(b.mid.x + Math.cos(a) * (A - 4), b.mid.y + 0.1, b.mid.z + Math.sin(a) * (B - 3), 0, 0);
                    m.finalizeSpawn(b.level, b.level.getCurrentDifficultyAt(m.blockPosition()), MobSpawnType.EVENT, null);
                    if (b.kind == 2) {
                        Guild.set(m, net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, m.getMaxHealth() * (1 + b.round * 0.08));
                        m.setHealth(m.getMaxHealth());
                    }
                    if (m.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).isEmpty()) {
                        m.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));
                    }
                    enter(b, m);
                }
            }
        }
        b.bar.setName(Component.literal(title(b) + (b.kind == 0 ? "　" + (b.wave + 1) + "／" + WAVES[b.index].length : b.kind == 2 ? "　" + (b.round + 1) + "戦目" : "")));
        b.level.playSound(null, BlockPos.containing(b.mid), SoundEvents.BELL_BLOCK, SoundSource.PLAYERS, 3F, 0.8F);
        if (b.foes.isEmpty()) {
            end(b, true, false);                                       // nothing would come: the stake is not kept for that
        }
    }

    private static void enter(Bout b, Mob m) {
        m.addTag(TAG);
        m.setPersistenceRequired();
        m.setTarget(b.p);
        if (b.level.addFreshEntity(m)) {
            b.foes.add(m);
            b.level.sendParticles(ParticleTypes.CLOUD, m.getX(), m.getY() + 1, m.getZ(), 14, .4, .6, .4, .03);
        }
    }

    private static void cheer(Bout b) {
        for (int i = 0; i < 5; i++) {
            double a = b.level.random.nextDouble() * Math.PI * 2;
            BlockPos at = BlockPos.containing(b.mid.x + Math.cos(a) * 30, b.mid.y + 9, b.mid.z + Math.sin(a) * 20);
            b.level.playSound(null, at, SoundEvents.VILLAGER_CELEBRATE, SoundSource.NEUTRAL, 3F, 0.8F + b.level.random.nextFloat() * 0.5F);
            b.level.sendParticles(ParticleTypes.FIREWORK, at.getX(), at.getY() + 4, at.getZ(), 24, .4, .4, .4, .15);
        }
    }

    private static void end(Bout b, boolean victory, boolean gone) {
        bout = null;
        b.bar.removeAllPlayers();
        b.foes.forEach(Mob::discard);
        for (Projectile x : b.level.getEntitiesOfClass(Projectile.class, new AABB(b.mid, b.mid).inflate(28, 16, 22))) {
            x.discard();
        }
        LOG.info("ARENA {} {} {} after {} ticks", b.p.getScoreboardName(), victory ? "wins" : gone ? "is gone from" : "loses", title(b), b.level.getGameTime() - b.began);
        if (gone) {
            lost++;
            return;
        }
        ServerPlayer p = b.p;
        BlockPos out = PeopleKeeper.stand(b.level, b.site.toWorld(CX, CY, -145));
        CompoundTag a = book(p);
        PeopleData.get(b.level).setDirty();
        if (victory) {
            won++;
            int prize = b.kind == 0 ? PRIZE[b.index] : b.kind == 1 ? CPRIZE[b.index] : b.pot;
            Services.give(p, new ItemStack(Items.EMERALD, prize));
            p.giveExperiencePoints(prize * 3);
            Guild.points(p, b.kind == 0 ? 2 + b.index * 3 : b.kind == 1 ? 4 + b.index * 4 : Math.min(20, b.round));
            String first = "";
            if (b.kind == 0 && b.index >= a.getInt("Class")) {
                a.putInt("Class", b.index + 1);
                ItemStack g = new ItemStack[] {new ItemStack(Items.IRON_BLOCK, 4), new ItemStack(Items.DIAMOND, 5), new ItemStack(Items.TOTEM_OF_UNDYING), new ItemStack(Items.NETHERITE_INGOT, 2), new ItemStack(Items.NETHER_STAR)}[b.index];
                first = "　初制覇の褒美：" + g.getHoverName().getString() + "×" + g.getCount();
                Services.give(p, g);
            } else if (b.kind == 1 && b.index >= a.getInt("Champion")) {
                a.putInt("Champion", b.index + 1);
                ItemStack g = new ItemStack[] {new ItemStack(Items.GOLDEN_APPLE, 4), new ItemStack(Items.ENDER_PEARL, 16), new ItemStack(Items.DIAMOND, 8), new ItemStack(Items.TOTEM_OF_UNDYING, 1), new ItemStack(Items.NETHERITE_INGOT, 3), new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 4)}[b.index];
                first = "　初撃破の褒美：" + g.getHoverName().getString() + "×" + g.getCount();
                Services.give(p, g);
            } else if (b.kind == 2) {
                a.putInt("Endless", Math.max(a.getInt("Endless"), b.round));
            }
            jp.oror.reborn.worldgen.Trials.title(p, "勝　利", title(b) + "　賞金 エメラルド" + prize, ChatFormatting.GOLD);
            p.displayClientMessage(Component.literal("豪蔵「見事だ！　客が総立ちだぞ！」　賞金：エメラルド" + prize + first).withStyle(ChatFormatting.GOLD), false);
            for (int i = 0; i < 3; i++) {
                cheer(b);
            }
        } else {
            lost++;
            if (b.kind == 2) {
                a.putInt("Endless", Math.max(a.getInt("Endless"), b.round));
            }
            jp.oror.reborn.worldgen.Trials.title(p, "敗　北", "豪蔵に担ぎ出された", ChatFormatting.DARK_RED);
            p.displayClientMessage(Component.literal("豪蔵「立てるか？　よし、立てるなら次がある。顔を洗ってこい！」").withStyle(ChatFormatting.GRAY), false);
        }
        p.setHealth(Math.max(p.getMaxHealth() * (victory ? 1F : 0.6F), 1));
        p.clearFire();
        p.removeAllEffects();
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 4, false, false));
        if (out != null) {
            p.teleportTo(b.level, out.getX() + .5, out.getY(), out.getZ() + .5, 0, 0);
        }
    }

    // ------------------------------------------------------------------------------------- no one dies there
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void falls(LivingDeathEvent e) {
        Bout b = bout;
        if (b != null && e.getEntity() == b.p) {
            e.setCanceled(true);
            b.p.setHealth(1);
            end(b, false, false);
        }
    }

    @SubscribeEvent
    public static void drops(LivingDropsEvent e) {
        if (e.getEntity().getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    /** The arena's beasts and the town let each other be. */
    @SubscribeEvent
    public static void target(LivingChangeTargetEvent e) {
        LivingEntity to = e.getNewAboutToBeSetTarget();
        if (to == null) {
            return;
        }
        boolean me = e.getEntity().getTags().contains(TAG), it = to.getTags().contains(TAG);
        if (me && (bout == null || to != bout.p) || it && !me && (bout == null || e.getEntity() != bout.p)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void hurt(LivingIncomingDamageEvent e) {
        boolean it = e.getEntity().getTags().contains(TAG);
        LivingEntity by = e.getSource().getEntity() instanceof LivingEntity l ? l : null;
        if (by != null && (it && !by.getTags().contains(TAG) && (bout == null || by != bout.p && !(by instanceof net.minecraft.world.entity.TamableAnimal t && t.getOwner() == bout.p)) || by.getTags().contains(TAG) && (bout == null || e.getEntity() != bout.p) && !it)) {
            e.setCanceled(true);
        }
    }

    /** (a world stopped in the middle of a bout) */
    @SubscribeEvent
    public static void stray(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() && e.getEntity() instanceof Mob m && m.getTags().contains(TAG)) {
            e.setCanceled(true);
        }
    }

    static Vec3 sand() {
        return bout == null ? Vec3.ZERO : bout.mid;
    }

    static UUID who() {
        return bout == null ? null : bout.p.getUUID();
    }
}
