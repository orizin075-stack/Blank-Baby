package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * (r119, SG-C23 C30 C53) The street of shadows: the eight floors below the back street of the city of play. Its money is its own (shadow notes, ten for a bar of gold, kept in the city's book and never as a thing that can be copied);
 * from the third floor down it asks for the day's word. Who stays and plays draws the watch: twenty seconds of bells, then they come down the pit; whoever they lay hands on loses half his notes and stands in the street again,
 * nothing worse, and two ladders on every floor lead out. At the bottom a lift goes the wrong way: to the mad one's hall, without the fifty storeys.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class MetroShadow {
    private static final String TAG = "oror_metro_shadow_", RAIDER = "oror_metro_raider", NOTES = "Shade";
    static final String[] NAME = {"地下調査組合", "影の両替屋", "合言葉の扉", "割符の迷路", "六賽の胴元", "逆転盤", "影の市", "逆さ昇降機"};
    private static final String[] FACE = {"filled_map", "gold_nugget", "iron_door", "tripwire_hook", "bone", "recovery_compass", "chest", "ominous_trial_key"};
    static final String[] WORD = {"白い鴉", "七番目の椅子", "塩と月", "笑わない道化", "錆びた冠", "裏返しの星"};
    /** thing*count=notes */
    private static final String[] GOODS = {"golden_carrot*16=40", "ender_pearl*8=60", "experience_bottle*16=90", "golden_apple*2=90", "netherite_scrap*1=160", "echo_shard*2=180", "totem_of_undying*1=420", "enchanted_golden_apple*1=600", "ominous_trial_key*1=120"};
    /** Where on each floor its counter stands: which way from the pit, how far out. */
    private static final double[][] STAND = {{0, .62}, {2.4, .62}, {4.8, .62}, {.917, .62}, {3.317, .62}, {5.717, .62}, {.983, .705}, {.99, .832}};
    private static final int WARN = 400, RAID = 1200, HEAT = 900, DAY = 24000;

    private static final Map<Integer, List<Entity>> SIGNS = new HashMap<>();
    private static final Map<Integer, BlockPos> AT = new HashMap<>();
    /** Who is at the wheel turned about: what he has staked, and what it is worth by now. */
    private static final Map<UUID, int[]> WHEEL = new HashMap<>();
    private static final Map<UUID, Run> RUNS = new HashMap<>();
    private static final Map<UUID, Long> FALLS = new HashMap<>();
    private static final List<Mob> WATCH = new ArrayList<>();
    private static final Map<UUID, Integer> HELD = new HashMap<>();
    static long raid = -1;
    static int heat, came;
    /** (the checks) One who is not really there. */
    static ServerPlayer tester;

    /** The maze's game: three tallies, one after the other. */
    private static final class Run {
        BlockPos at;
        int found;
        long until;
        final List<Entity> shown = new ArrayList<>();

        void clear() {
            this.shown.forEach(Entity::discard);
            this.shown.clear();
        }
    }

    private MetroShadow() {
    }

    private static List<ServerPlayer> guests(ServerLevel l) {
        return tester != null ? List.of(tester) : l.players();
    }

    private static ServerPlayer guest(ServerLevel l, UUID id) {
        return tester != null && tester.getUUID().equals(id) ? tester : l.getServer().getPlayerList().getPlayer(id);
    }

    // ---- where

    /** The floor he is on, 0 to 7; or -1. */
    static int floor(MetroPlan plan, double x, double y, double z) {
        int[] p = plan.mark("pit");
        if (p == null || Math.abs(x - p[0]) > 49 || Math.abs(z - p[2]) > 49) {
            return -1;
        }
        int d = (int) Math.floor(p[1] - 11 - y + 8);
        return d < 0 || d / 10 > 7 ? -1 : d / 10;
    }

    /** That floor as a hall: its middle, where one stands, and how far it goes. */
    static int[] hall(MetroPlan plan, int n) {
        int[] p = plan.mark("pit");
        return new int[] {p[0], p[1] - 11 - 10 * n, p[2], 46, 46, 8};
    }

    /** n: 0-7 the floors' counters, 8-23 the ladders out (two a floor), 24 the way home from the mad one's hall. */
    private static BlockPos at(ServerLevel l, MetroPlan plan, int n) {
        return AT.computeIfAbsent(n, k -> n == 24 ? MetroTaboo.spot(l, plan.mark("mage"), Math.PI * .75, .9) : n < 8 ? MetroTaboo.spot(l, hall(plan, n), STAND[n][0], STAND[n][1])
            : MetroTaboo.spot(l, hall(plan, (n - 8) / 2), (n - 8) / 2 * 2.4 + Math.PI * (n % 2 == 0 ? .6 : 1.4), .92));
    }

    static BlockPos street(MetroPlan plan) {
        int[] p = plan.mark("pit");
        return new BlockPos(p[0] + 17, p[1] + 1, p[2]);
    }

    private static void up(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        BlockPos q = street(plan);
        if (p == tester) {
            p.setPos(q.getX() + .5, q.getY(), q.getZ() + .5);
        } else {
            p.teleportTo(l, q.getX() + .5, q.getY(), q.getZ() + .5, 90F, 0F);
        }
        WHEEL.remove(p.getUUID());
        stop(p.getUUID());
    }

    // ---- notes and the word

    static int notes(ServerLevel l, UUID id) {
        return MetroLaw.of(l).file(id).getInt(NOTES);
    }

    static void notes(ServerLevel l, UUID id, int by) {
        CompoundTag f = MetroLaw.of(l).file(id);
        f.putInt(NOTES, Math.max(0, f.getInt(NOTES) + by));
        MetroLaw.of(l).setDirty();
    }

    private static boolean pay(ServerPlayer p, ServerLevel l, int n) {
        if (notes(l, p.getUUID()) < n) {
            p.displayClientMessage(Component.literal("§7影札が足りません（" + n + "枚／いま" + notes(l, p.getUUID()) + "枚）。地下2階の両替屋で金と替えられます"), true);
            return false;
        }
        notes(l, p.getUUID(), -n);
        return true;
    }

    static int day(ServerLevel l) {
        return (int) (l.getGameTime() / DAY) + 1;
    }

    /** The word of the day (MetroWorks.news lets it slip). */
    static int word(ServerLevel l) {
        return RandomSource.create(l.getSeed() ^ day(l) * 0x9E3779B97F4A7C15L).nextInt(WORD.length);
    }

    static boolean let(ServerLevel l, UUID id) {
        return MetroLaw.of(l).file(id).getInt("ShadeDay") == day(l);
    }

    // ---- the counters

    @SubscribeEvent
    public static void touch(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getTarget().getType() != EntityType.INTERACTION || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) {
            return;
        }
        for (String t : e.getTarget().getTags()) {
            if (t.startsWith(TAG)) {
                use(p, p.serverLevel(), Integer.parseInt(t.substring(TAG.length())));
                e.setCanceled(true);
                return;
            }
        }
    }

    static void use(ServerPlayer p, ServerLevel l, int n) {
        MetroPlan plan = ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
        if (n == 25) {
            tally(p, l, plan);
            return;
        }
        if (n >= 8) {
            boolean run = raid > 0 && n < 24;
            up(p, l, plan);
            sound(p, SoundEvents.LADDER_STEP, .8F);
            p.displayClientMessage(Component.literal(run ? "§a逃げきった――影札は1枚も取られていない" : "§7地上へ戻った"), true);
            return;
        }
        if (raid > 0) {
            p.displayClientMessage(Component.literal("§cシャッターが下りている――警備局のガサ入れだ。§f非常口§cへ"), true);
            return;
        }
        if (n > 2 && !let(l, p.getUUID())) {
            p.displayClientMessage(Component.literal("§7「合言葉を通してから来な」――地下3階の扉で、今日の合言葉を"), true);
            return;
        }
        switch (n) {
            case 0 -> guild(p, l);
            case 1 -> change(p, l);
            case 2 -> door(p, l, plan);
            case 3 -> maze(p, l, plan);
            case 4 -> dice(p, l, 10);
            case 5 -> wheel(p, l);
            case 6 -> market(p, l);
            default -> lift(p, l, plan);
        }
    }

    private static MetroMenu.Choice told(int slot, ItemStack s, String name, String... says) {
        return new MetroMenu.Choice(slot, MetroMenu.icon(s, name, says), t -> {
        });
    }

    private static MetroMenu.Choice purse(ServerPlayer p, ServerLevel l) {
        return told(4, new ItemStack(Items.PAPER), "§d影札 " + notes(l, p.getUUID()) + "枚", "地下だけで通る札（金1本＝10枚）", "品物ではないので、落とすことも奪われることもない", "――ガサ入れで捕まったときは、半分を取り上げられる");
    }

    private static void guild(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(purse(p, l));
        q.add(told(10, new ItemStack(Items.FILLED_MAP), "§e地下の案内", "1階 調査組合　2階 両替屋　3階 合言葉の扉", "4階 割符の迷路　5階 六賽　6階 逆転盤", "7階 影の市　8階 逆さ昇降機", "どの階にも非常口が2つある"));
        int h = heat * 100 / HEAT;
        q.add(told(12, new ItemStack(h > 70 ? Items.REDSTONE : h > 35 ? Items.GLOWSTONE_DUST : Items.GUNPOWDER), "§c警備局の気配 " + h + "％", "地下で過ごすほど、賭けるほど高まる", "100％でガサ入れ。20秒の鐘のあと、衛兵が降りてくる"));
        q.add(new MetroMenu.Choice(14, MetroMenu.icon(new ItemStack(Items.KNOWLEDGE_BOOK), "§f合言葉の手がかりを買う", "金2本", "今日の合言葉の候補を、二つまで絞る", "（地上の「街の噂」でも、ただで小耳にはさめる）"), t -> {
            if (MetroWorks.pay(t, Metro.JACKPOT, 2)) {
                int w = word(l), o = (w + 1 + l.getRandom().nextInt(WORD.length - 1)) % WORD.length;
                boolean first = l.getRandom().nextBoolean();
                t.sendSystemMessage(Component.literal("§e調査組合§f「今日の合言葉は『" + WORD[first ? w : o] + "』か『" + WORD[first ? o : w] + "』のどちらかだ」"));
                t.closeContainer();
            }
        }));
        q.add(new MetroMenu.Choice(16, MetroMenu.icon(new ItemStack(Items.BELL), "§6警備局に密告する", "金8本の謝礼がその場で出る（1日1回）", "すぐにガサ入れが始まり、今日の合言葉は使えなくなる"), t -> {
            CompoundTag f = MetroLaw.of(l).file(t.getUUID());
            if (f.getInt("ShadeTold") == day(l)) {
                t.displayClientMessage(Component.literal("§7今日はもう、信じてもらえません"), true);
                return;
            }
            f.putInt("ShadeTold", day(l));
            f.putInt("ShadeDay", -day(l));
            MetroLaw.of(l).setDirty();
            MetroWorks.give(t, new ItemStack(Items.GOLD_INGOT, 8));
            t.closeContainer();
            bells(l);
        }));
        MetroMenu.open(p, NAME[0], 3, q);
    }

    private static void change(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(purse(p, l));
        int[] n = {1, 8, 32};
        for (int i = 0; i < 3; i++) {
            int k = n[i];
            q.add(new MetroMenu.Choice(10 + i, MetroMenu.icon(new ItemStack(Items.GOLD_INGOT, k), "§e金" + k + "本 → 影札" + k * 10 + "枚"), t -> {
                if (MetroWorks.pay(t, Metro.JACKPOT, k)) {
                    notes(l, t.getUUID(), k * 10);
                    sound(t, SoundEvents.VILLAGER_YES, 1F);
                    change(t, l);
                }
            }));
            q.add(new MetroMenu.Choice(14 + i, MetroMenu.icon(new ItemStack(Items.PAPER, k), "§d影札" + k * 11 + "枚 → 金" + k + "本", "（1割は両替屋の取り分）"), t -> {
                if (pay(t, l, k * 11)) {
                    MetroWorks.give(t, new ItemStack(Items.GOLD_INGOT, k));
                    sound(t, SoundEvents.CHAIN_PLACE, 1.4F);
                    change(t, l);
                }
            }));
        }
        MetroMenu.open(p, NAME[1], 3, q);
    }

    private static void door(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        int said = MetroLaw.of(l).file(p.getUUID()).getInt("ShadeDay");
        if (said == day(l)) {
            p.displayClientMessage(Component.literal("§a「よう。今日はもう通してある。下へ行きな」"), true);
            return;
        }
        if (said == -day(l)) {
            p.displayClientMessage(Component.literal("§c「……密告屋に言う言葉はねえ。明日まで顔を見せるな」"), true);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(told(4, new ItemStack(Items.IRON_DOOR), "§f「今日の合言葉は？」", "地上の「街の噂」か、地下1階の調査組合で聞ける", "外れると、影札5枚を巻き上げられて地上へつまみ出される"));
        for (int i = 0; i < WORD.length; i++) {
            int k = i;
            q.add(new MetroMenu.Choice(i < 3 ? 10 + i * 3 : 19 + (i - 3) * 3, MetroMenu.icon(new ItemStack(Items.NAME_TAG), "§e「" + WORD[i] + "」"), t -> {
                t.closeContainer();
                say(t, l, plan, k);
            }));
        }
        MetroMenu.open(p, NAME[2], 3, q);
    }

    static void say(ServerPlayer t, ServerLevel l, MetroPlan plan, int k) {
        if (k == word(l)) {
            MetroLaw.of(l).file(t.getUUID()).putInt("ShadeDay", day(l));
            MetroLaw.of(l).setDirty();
            sound(t, SoundEvents.IRON_DOOR_OPEN, .8F);
            t.displayClientMessage(Component.literal("§a「……通りな」　今日は下の階で遊べる"), true);
        } else {
            notes(l, t.getUUID(), -5);
            up(t, l, plan);
            sound(t, SoundEvents.IRON_DOOR_CLOSE, .6F);
            t.displayClientMessage(Component.literal("§c「出直してこい」――つまみ出された"), true);
        }
    }

    // ---- the maze

    private static void maze(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        if (RUNS.containsKey(p.getUUID())) {
            p.displayClientMessage(Component.literal("§7割符を探せ――光の柱が目印だ"), true);
            return;
        }
        int done = f.getInt("MazeDay") == day(l) ? f.getInt("MazeRuns") : 0;
        if (done >= 3) {
            p.displayClientMessage(Component.literal("§7今日の割符は、もう出きった（1日3回まで）"), true);
            return;
        }
        f.putInt("MazeDay", day(l));
        f.putInt("MazeRuns", done + 1);
        MetroLaw.of(l).setDirty();
        Run r = new Run();
        RUNS.put(p.getUUID(), r);
        hide(l, plan, r);
        p.sendSystemMessage(Component.literal("§d割符の迷路§f　迷路のどこかに割符が現れる。1枚45秒、3枚そろえれば完走（影札 10・20・40枚、3枚目にはダイスの鍵）"));
    }

    private static void hide(ServerLevel l, MetroPlan plan, Run r) {
        r.clear();
        RandomSource g = l.getRandom();
        BlockPos was = r.at;
        for (int i = 0; i < 12; i++) {
            r.at = MetroTaboo.spot(l, hall(plan, 3), g.nextDouble() * Math.PI * 2, .45 + g.nextDouble() * .45);
            if (was == null || was.distSqr(r.at) > 25 * 25) {
                break;
            }
        }
        r.until = l.getGameTime() + 900;
        double x = r.at.getX() + .5, y = r.at.getY(), z = r.at.getZ() + .5;
        r.shown.add(MetroTaboo.show(l, face("tripwire_hook"), x, y + 1.1, z));
        r.shown.add(MetroTaboo.show(l, MetroTaboo.text("§d割符 " + (r.found + 1) + "枚目", .8F), x, y + 1.9, z));
        Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1.3f,height:2.2f,response:1b}", x, y, z);
        hand.addTag(TAG + 25);
        r.shown.add(hand);
    }

    private static void tally(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        Run r = RUNS.get(p.getUUID());
        if (r == null) {
            p.displayClientMessage(Component.literal("§7これは、ほかの人の割符だ"), true);
            return;
        }
        r.found++;
        int won = 5 << r.found;
        notes(l, p.getUUID(), won);
        sound(p, SoundEvents.EXPERIENCE_ORB_PICKUP, .7F + r.found * .2F);
        if (r.found < 3) {
            hide(l, plan, r);
            p.displayClientMessage(Component.literal("§d割符 " + r.found + "枚目 §f影札 +" + won + "　――次の割符が現れた"), true);
            return;
        }
        stop(p.getUUID());
        MetroWorks.give(p, key(1));
        sound(p, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1.2F);
        p.displayClientMessage(Component.literal("§6完走！ §f影札 +" + won + "　割符の底から§dダイスの鍵§fが出てきた"), true);
    }

    private static void stop(UUID id) {
        Run r = RUNS.remove(id);
        if (r != null) {
            r.clear();
        }
    }

    // ---- six dice, and the wheel turned about

    /** What a stake comes back as. kind: 0 over twenty-one in all, 1 under it, 2 four of a kind or more. */
    static int pays(int[] dice, int kind, int stake) {
        int sum = 0, most = 0;
        int[] of = new int[7];
        for (int d : dice) {
            sum += d;
            most = Math.max(most, ++of[d]);
        }
        return kind == 0 ? sum > 21 ? stake * 2 : 0 : kind == 1 ? sum < 21 ? stake * 2 : 0 : most >= 4 ? stake * 18 : 0;
    }

    private static int[] cast(RandomSource r) {
        int[] d = new int[6];
        for (int i = 0; i < 6; i++) {
            d[i] = 1 + r.nextInt(6);
        }
        return d;
    }

    private static void dice(ServerPlayer p, ServerLevel l, int stake) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(purse(p, l));
        int[] n = {10, 50, 200};
        for (int i = 0; i < 3; i++) {
            int k = n[i];
            q.add(new MetroMenu.Choice(0 + i * 9, MetroMenu.icon(new ItemStack(k == stake ? Items.LIME_DYE : Items.GRAY_DYE), (k == stake ? "§a" : "§7") + "賭け " + k + "枚"), t -> dice(t, l, k)));
        }
        String[] name = {"§c大（22以上）", "§9小（20以下）", "§6四つぞろい"}, says = {"当たれば2倍", "当たれば2倍", "六つのうち四つ以上が同じ目なら18倍"};
        Item[] icon = {Items.RED_CONCRETE, Items.BLUE_CONCRETE, Items.GOLD_BLOCK};
        for (int i = 0; i < 3; i++) {
            int k = i;
            q.add(new MetroMenu.Choice(11 + i * 2, MetroMenu.icon(new ItemStack(icon[i]), name[i], says[i], "合計がちょうど21なら、大小どちらも胴元の勝ち"), t -> {
                if (!pay(t, l, stake)) {
                    return;
                }
                int[] d = cast(l.getRandom());
                int won = pays(d, k, stake), sum = 0;
                StringBuilder b = new StringBuilder();
                for (int v : d) {
                    sum += v;
                    b.append((char) ('⚀' + v - 1));
                }
                notes(l, t.getUUID(), won);
                heat += 12;
                sound(t, won > 0 ? SoundEvents.PLAYER_LEVELUP : SoundEvents.BONE_BLOCK_BREAK, won > 0 ? 1.3F : .8F);
                t.displayClientMessage(Component.literal("§f" + b + " ＝ " + sum + "　" + (won > 0 ? "§6影札 +" + won : "§7はずれ")), true);
                dice(t, l, stake);
            }));
        }
        MetroMenu.open(p, NAME[4], 3, q);
    }

    /** Seven fields, one of them the skull: each turn that is not the skull makes what lies there a little more; one may stop whenever one likes. */
    static int grown(int stake, int turns) {
        return (int) Math.floor(stake * Math.pow(1.13, turns));
    }

    private static void wheel(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(purse(p, l));
        int[] on = WHEEL.get(p.getUUID());
        if (on == null) {
            int[] n = {20, 100, 300};
            for (int i = 0; i < 3; i++) {
                int k = n[i];
                q.add(new MetroMenu.Choice(11 + i * 2, MetroMenu.icon(new ItemStack(Items.RECOVERY_COMPASS, i + 1), "§d" + k + "枚を置いて回す", "七つの目のうち、髑髏は一つだけ", "外れるたびに1.13倍。いつ降りてもいい", "髑髏が出たら、全部なくなる"), t -> {
                    if (pay(t, l, k)) {
                        WHEEL.put(t.getUUID(), new int[] {k, 0});
                        turn(t, l);
                    }
                }));
            }
        } else {
            int now = grown(on[0], on[1]);
            q.add(new MetroMenu.Choice(11, MetroMenu.icon(new ItemStack(Items.RECOVERY_COMPASS), "§dもう一度回す", "次に外れれば " + grown(on[0], on[1] + 1) + "枚", "髑髏（7分の1）なら全部なくなる"), t -> turn(t, l)));
            q.add(new MetroMenu.Choice(15, MetroMenu.icon(new ItemStack(Items.PAPER, Math.clamp(now / 10, 1, 64)), "§aここで降りる", now + "枚を受け取る"), t -> {
                int[] o = WHEEL.remove(t.getUUID());
                if (o != null) {
                    notes(l, t.getUUID(), grown(o[0], o[1]));
                    sound(t, SoundEvents.PLAYER_LEVELUP, 1.2F);
                    wheel(t, l);
                }
            }));
        }
        MetroMenu.open(p, NAME[5] + (on == null ? "" : "　" + on[1] + "回 生き残り"), 3, q);
    }

    private static void turn(ServerPlayer t, ServerLevel l) {
        int[] o = WHEEL.get(t.getUUID());
        if (o == null) {
            return;
        }
        heat += 6;
        if (l.getRandom().nextInt(7) == 0) {
            WHEEL.remove(t.getUUID());
            sound(t, SoundEvents.WITHER_SKELETON_AMBIENT, .7F);
            t.displayClientMessage(Component.literal("§8☠ §7髑髏――" + grown(o[0], o[1]) + "枚が消えた"), true);
        } else {
            o[1]++;
            sound(t, SoundEvents.NOTE_BLOCK_CHIME.value(), Math.min(2F, .7F + o[1] * .1F));
        }
        wheel(t, l);
    }

    // ---- the market, and the lift

    private static ItemStack key(int n) {
        ItemStack s = new ItemStack(Items.OMINOUS_TRIAL_KEY, n);
        s.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME, Component.literal("§dダイスの鍵"));
        return s;
    }

    private static void market(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(purse(p, l));
        for (int i = 0; i < GOODS.length; i++) {
            String[] a = GOODS[i].split("[*=]");
            int n = Integer.parseInt(a[1]), cost = Integer.parseInt(a[2]);
            ItemStack s = a[0].equals("ominous_trial_key") ? key(n) : new ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.withDefaultNamespace(a[0])), n);
            q.add(new MetroMenu.Choice(9 + i, MetroMenu.icon(s, a[0].equals("ominous_trial_key") ? "§dダイスの鍵" : "§f" + s.getHoverName().getString() + " ×" + n, "影札 " + cost + "枚", a[0].equals("ominous_trial_key") ? "地下8階の逆さ昇降機を動かす" : ""), t -> {
                if (pay(t, l, cost)) {
                    MetroWorks.give(t, s.copy());
                    sound(t, SoundEvents.BARREL_CLOSE, 1.1F);
                    market(t, l);
                }
            }));
        }
        MetroMenu.open(p, NAME[6], 3, q);
    }

    private static void lift(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(told(4, new ItemStack(Items.OMINOUS_TRIAL_KEY), "§5逆さ昇降機", "上へ動いて、下へ着く", "狂賭怪人の広間へ直行する（50階の塔も賭博王も、関係ない）", "着いた先にも、地上へ帰る非常口がある"));
        q.add(new MetroMenu.Choice(13, MetroMenu.icon(key(1), "§dダイスの鍵を差す", "鍵1本", "近く（6マス）にいる仲間も、いっしょに降りる"), t -> {
            if (!t.isCreative() && t.getInventory().clearOrCountMatchingItems(s -> s.is(Items.OMINOUS_TRIAL_KEY), 1, t.inventoryMenu.getCraftSlots()) < 1) {
                t.displayClientMessage(Component.literal("§7鍵がない――割符の迷路の完走か、影の市で手に入る"), true);
                return;
            }
            t.closeContainer();
            for (ServerPlayer o : guests(l)) {
                if (o == t || o.distanceToSqr(t) < 36 && !o.isSpectator() && let(l, o.getUUID())) {
                    FALLS.put(o.getUUID(), l.getGameTime());
                    o.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 200, 0, false, false));
                    o.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 130, 6, false, false));
                }
            }
        }));
        MetroMenu.open(p, NAME[7], 3, q);
    }

    private static final String[] WALL = {"大理石", "錆びた鉄", "歯車", "トランプ", "賽の目"};

    private static void falling(ServerLevel l, MetroPlan plan) {
        FALLS.entrySet().removeIf(f -> {
            ServerPlayer p = guest(l, f.getKey());
            long t = l.getGameTime() - f.getValue();
            if (p == null || p.level() != l || !p.isAlive()) {
                return true;
            }
            if (t % 20 == 0 && t < 100) {
                int k = (int) (t / 20);
                p.connection.send(new ClientboundSetTitlesAnimationPacket(0, 24, 4));
                p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal("§8壁が" + WALL[k] + "に変わっていく")));
                p.connection.send(new ClientboundSetTitleTextPacket(Component.literal("§5" + (k < 3 ? "B" + (8 + k * 7) : "§kB99"))));
                sound(p, SoundEvents.NOTE_BLOCK_HAT.value(), 1.4F - k * .2F);
                sound(p, SoundEvents.PISTON_CONTRACT, .9F - k * .1F);
            }
            if (t < 110) {
                return false;
            }
            BlockPos q = at(l, plan, 24);
            p.teleportTo(l, q.getX() + .5, q.getY(), q.getZ() + 2.5, 180F, 0F);
            p.fallDistance = 0;
            sound(p, SoundEvents.BELL_RESONATE, .5F);
            return true;
        });
    }

    // ---- the watch comes down

    private static void tell(ServerLevel l, MetroPlan plan, String s, SoundEvent e, float pitch) {
        for (ServerPlayer p : guests(l)) {
            if (floor(plan, p.getX(), p.getY(), p.getZ()) >= 0) {
                p.sendSystemMessage(Component.literal(s));
                sound(p, e, pitch);
            }
        }
    }

    static void bells(ServerLevel l) {
        if (raid < 0) {
            raid = l.getGameTime();
            heat = 0;
            tell(l, ((MetroGenerator) l.getChunkSource().getGenerator()).plan(), "§c〔鐘の音〕警備局のガサ入れだ！ §f20秒後に衛兵が降りてくる――§a緑の非常口§fから逃げれば、影札は無事", SoundEvents.BELL_BLOCK, .7F);
        }
    }

    private static void raid(ServerLevel l, MetroPlan plan) {
        long t = l.getGameTime() - raid;
        List<ServerPlayer> below = guests(l).stream().filter(p -> !p.isSpectator() && floor(plan, p.getX(), p.getY(), p.getZ()) >= 0).toList();
        if (t < WARN) {
            if (t % 20 == 0) {
                for (ServerPlayer p : below) {
                    p.displayClientMessage(Component.literal("§cガサ入れまで " + (WARN - t) / 20 + "秒　§f非常口は各階に2つ"), true);
                    sound(p, SoundEvents.BELL_BLOCK, .7F);
                }
            }
            return;
        }
        WATCH.removeIf(Entity::isRemoved);
        if (t >= WARN + RAID || t > WARN + 100 && below.isEmpty()) {
            for (ServerPlayer p : below) {
                int more = notes(l, p.getUUID()) / 10;
                notes(l, p.getUUID(), more);
                p.sendSystemMessage(Component.literal("§a警備局は引き上げた。§f最後まで隠れきった――胴元たちからの祝儀、影札 +" + more));
            }
            WATCH.forEach(Entity::discard);
            WATCH.clear();
            HELD.clear();
            raid = -1;
            return;
        }
        if (t % 40 == 0) {
            for (ServerPlayer p : below) {                              // (they come down on each floor where somebody is)
                int n = floor(plan, p.getX(), p.getY(), p.getZ());
                int[] h = hall(plan, n);
                if (WATCH.size() < 12 && WATCH.stream().filter(w -> floor(plan, w.getX(), w.getY(), w.getZ()) == n).count() < 4) {
                    BlockPos at = MetroTaboo.spot(l, h, l.getRandom().nextDouble() * Math.PI * 2, .4);
                    Mob w = at.distSqr(p.blockPosition()) < 64 ? null : MetroLife.guard(l, Metro.JACKPOT, at);
                    if (w != null) {
                        w.addTag(RAIDER);
                        WATCH.add(w);
                        came++;
                        l.sendParticles(ParticleTypes.CLOUD, w.getX(), w.getY() + .5, w.getZ(), 12, .4, .5, .4, .02);
                    }
                }
            }
        }
        if (t % 10 != 0) {
            return;
        }
        for (Mob w : WATCH) {
            ServerPlayer p = below.stream().filter(q -> !q.isCreative() && Math.abs(q.getY() - w.getY()) < 6).min(java.util.Comparator.comparingDouble(w::distanceToSqr)).orElse(null);
            if (p == null) {
                continue;
            }
            w.getNavigation().moveTo(p, 1.1);
            w.getLookControl().setLookAt(p);
            if (w.distanceToSqr(p) < 5 && w.hasLineOfSight(p) && HELD.merge(p.getUUID(), 2, Integer::sum) > 4) {
                caught(l, plan, p);
                return;
            }
        }
        HELD.replaceAll((k, v) -> v - 1);
        HELD.values().removeIf(v -> v <= 0);
    }

    static void caught(ServerLevel l, MetroPlan plan, ServerPlayer p) {
        int lost = (notes(l, p.getUUID()) + 1) / 2;
        notes(l, p.getUUID(), -lost);
        HELD.remove(p.getUUID());
        up(p, l, plan);
        sound(p, SoundEvents.CHAIN_PLACE, .7F);
        p.sendSystemMessage(Component.literal("§c警備局に捕まった。§f影札" + lost + "枚を取り上げられ、地上へ放り出された（お尋ね者にはならない）"));
    }

    // ---- by the clock

    private static String face(String item) {
        return String.format(Locale.ROOT, "{id:\"minecraft:item_display\",item:{id:\"minecraft:%s\",count:1},billboard:\"vertical\",view_range:1f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[.7f,.7f,.7f]}}", item);
    }

    private static void sound(ServerPlayer p, SoundEvent e, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), e, SoundSource.PLAYERS, .8F, pitch);
    }

    private static void signs(ServerLevel l, MetroPlan plan) {
        int[] hall = plan.mark("mage");
        for (int i = 0; i <= 24; i++) {
            int n = i, f = n < 8 ? n : (n - 8) / 2;
            boolean near = guests(l).stream().anyMatch(p -> n == 24 ? p.distanceToSqr(hall[0], hall[1], hall[2]) < 90 * 90 : floor(plan, p.getX(), p.getY(), p.getZ()) == f);
            List<Entity> have = SIGNS.computeIfAbsent(n, k -> new ArrayList<>());
            have.removeIf(Entity::isRemoved);
            if (!near || have.size() < 5) {
                have.forEach(Entity::discard);
                have.clear();
            }
            if (!near || !have.isEmpty()) {
                continue;
            }
            BlockPos p = at(l, plan, n);
            double x = p.getX() + .5, y = p.getY(), z = p.getZ() + .5;
            have.add(MetroTaboo.show(l, MetroTaboo.block(n < 8 ? "polished_blackstone" : "lime_concrete", -.4F, 0, -.4F, .8F, n < 8 ? .9F : .1F, .8F, 1), x, y, z));
            have.add(MetroTaboo.show(l, MetroTaboo.block(n < 8 ? "crimson_planks" : "verdant_froglight", -.48F, n < 8 ? .9F : .1F, -.48F, .96F, .12F, .96F, 1), x, y, z));
            have.add(MetroTaboo.show(l, face(n < 8 ? FACE[n] : "ladder"), x, y + 1.5, z));
            have.add(MetroTaboo.show(l, MetroTaboo.text(n < 8 ? "§d" + NAME[n] : "§a非常口（地上へ）", .75F), x, y + 2.1, z));
            Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1.3f,height:2.2f,response:1b}", x, y, z);
            hand.addTag(TAG + n);
            have.add(hand);
        }
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        if (plan.mark("pit") == null) {
            return;
        }
        long now = l.getGameTime();
        if (!FALLS.isEmpty()) {
            falling(l, plan);
        }
        if (raid > now) {                                               // (another world than the one the bells rang in)
            raid = -1;
        }
        if (raid >= 0) {
            raid(l, plan);
        }
        if (now % 20 != 9) {
            return;
        }
        signs(l, plan);
        boolean below = guests(l).stream().anyMatch(p -> !p.isSpectator() && floor(plan, p.getX(), p.getY(), p.getZ()) > 1 && notes(l, p.getUUID()) > 0);
        heat = Math.max(0, heat + (below ? 1 : -2));
        if (heat >= HEAT && raid < 0) {
            bells(l);
        }
        for (UUID id : List.copyOf(RUNS.keySet())) {
            Run r = RUNS.get(id);
            ServerPlayer p = guest(l, id);
            long left = r.until - now;
            if (left <= 0 || p == null && !MetroTaboo.trial || p != null && floor(plan, p.getX(), p.getY(), p.getZ()) != 3) {
                stop(id);
                if (p != null) {
                    p.displayClientMessage(Component.literal("§7割符は消えた（" + r.found + "枚）"), true);
                }
                continue;
            }
            l.sendParticles(ParticleTypes.END_ROD, r.at.getX() + .5, r.at.getY() + 2.5, r.at.getZ() + .5, 16, .05, 1.6, .05, 0);
            if (p != null) {
                p.displayClientMessage(Component.literal("§d割符まで " + (int) Math.sqrt(r.at.distSqr(p.blockPosition())) + "マス　§f残り" + left / 20 + "秒"), true);
            }
        }
    }

    // ---- the checks

    /** What comes back of a hundred staked, by each way of playing. */
    static double[] worth(RandomSource r, int n) {
        long[] back = new long[3];
        for (int i = 0; i < n; i++) {
            int[] d = cast(r);
            for (int k = 0; k < 3; k++) {
                back[k] += pays(d, k, 100);
            }
        }
        return new double[] {back[0] / (double) n, back[1] / (double) n, back[2] / (double) n, 100 * 1.13 * 6 / 7};
    }

    static BlockPos place(ServerLevel l, MetroPlan plan, int n) {
        return at(l, plan, n);
    }

    static int out() {
        return SIGNS.values().stream().mapToInt(List::size).sum() + WATCH.size() * 1000;
    }

    static String where() {
        return (tester == null ? "" : tester.blockPosition().toShortString()) + " <- " + WATCH.stream().map(w -> w.blockPosition().toShortString() + (w.getNavigation().isDone() ? " still" : "")).toList();
    }

    static BlockPos tallyAt(UUID id) {
        Run r = RUNS.get(id);
        return r == null ? null : r.at;
    }

    static int wheelOf(UUID id) {
        int[] o = WHEEL.get(id);
        return o == null ? 0 : grown(o[0], o[1]);
    }
}
