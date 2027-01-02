package jp.oror.reborn.metro;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

/**
 * (r119, SG-C03 C08 C12 C38) The machines along the halls. Those with an eye in front turn three reels, and a part of every stake in the city goes into one great pot that the three sevens empty; those with a mouth deal five cards, of which
 * one keeps what one likes. What a machine takes is written on it by where it stands: ten, fifty or two hundred and fifty. And in the lounge the house of numbers: forty balls, ten of them drawn.
 */
final class MetroMachines {
    private static final String[] REEL = {"sweet_berries", "bell", "nether_star", "diamond", "gold_block"};
    private static final int[] COIN = {10, 50, 250};
    static final int FULL = 5000;

    private static final class Spin {
        ServerLevel level;
        BlockPos at;
        int stake, won, pot, free;
        int[] fell;
        long since;
        boolean near, gift;
        final List<Entity> reels = new ArrayList<>();
    }

    private static final class Hand {
        BlockPos at;
        int coin, coins = 1, paid;
        int[] cards;
        final boolean[] held = new boolean[5];
        boolean drawn;
    }

    private static final Map<UUID, Spin> SPINS = new HashMap<>();
    private static final Map<UUID, Hand> HANDS = new HashMap<>();
    private static final Map<UUID, Set<Integer>> MARKS = new HashMap<>();
    private static final Map<UUID, Integer> KENO = new HashMap<>();

    private MetroMachines() {
    }

    /** What one coin of that machine is: the canopy over it tells (r121): green copper 10, gold 50, amethyst 250, weeping obsidian 1000; where there is none, its number. */
    static int coin(ServerLevel l, BlockPos p) {
        BlockState c = l.getBlockState(p.above(2));
        if (c.is(net.minecraft.world.level.block.Blocks.WAXED_OXIDIZED_CUT_COPPER)) {
            return 10;
        }
        if (c.is(net.minecraft.world.level.block.Blocks.GOLD_BLOCK)) {
            return 50;
        }
        if (c.is(net.minecraft.world.level.block.Blocks.AMETHYST_BLOCK)) {
            return 250;
        }
        return c.is(net.minecraft.world.level.block.Blocks.CRYING_OBSIDIAN) ? 1000 : coin(p);
    }

    private static final String[] HUE = {"§a", "§e", "§d", "§5"};

    /** What stands on a machine for him who looks at it. */
    static String sign(ServerPlayer p, ServerLevel l, BlockPos at, boolean reels) {
        int n = coin(l, at), k = n == 10 ? 0 : n == 50 ? 1 : n == 250 ? 2 : 3;
        String folk = MetroGuests.at(at);
        if (folk != null) {
            return "§7" + folk + "が遊んでいます　§8（右クリックで、ゆずってもらう）";
        }
        String by = reels ? SPINS.entrySet().stream().filter(e -> e.getValue().at.equals(at)).map(e -> l.getServer().getPlayerList().getPlayer(e.getKey())).filter(java.util.Objects::nonNull).map(q -> q.getGameProfile().getName()).findFirst().orElse(null) : null;
        int free = MetroLaw.of(l).file(p.getUUID()).getInt("Free" + n);
        return by != null ? "§7" + by + " さんが遊んでいます" : HUE[k] + (reels ? "回胴機" : "ビデオポーカー") + "　1" + (reels ? "回 " : "枚 ") + n + "枚" + (n > MetroChips.most(p, l) ? "　§8（銀の客から）" : reels && free > 0 ? "　§b無料であと" + free + "回" : "　§7右クリックで遊ぶ" + (reels ? "・しゃがんで配当" : ""));
    }

    static boolean spins(UUID id) {
        return SPINS.containsKey(id);
    }

    /** By its number alone. */
    static int coin(BlockPos p) {
        int h = Math.floorMod((p.getX() / 5 * 31 + p.getZ() / 5 * 17 + p.getY()) * 7919 >> 3, 10);
        return COIN[h < 6 ? 0 : h < 9 ? 1 : 2];
    }

    static int pot(ServerLevel l) {
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        return c.contains("Pot") ? c.getInt("Pot") : FULL;
    }

    private static void pot(ServerLevel l, int n) {
        MetroLaw.of(l).file(MetroLife.CITY).putInt("Pot", Math.max(FULL, n));
        MetroLaw.of(l).setDirty();
    }

    // ---- three reels

    static void spin(ServerPlayer p, ServerLevel l, BlockPos at, BlockState b) {
        int n = coin(l, at);
        if (p.isShiftKeyDown()) {
            p.sendSystemMessage(Component.literal("§e回胴機§f（1回 " + n + "枚）　同じ印が3つで 桜3倍・鐘8倍・星15倍＋§b無料" + MetroPlay.FREE + "回§f・宝70倍・七500倍。桜が2つで1倍\n七が3つなら、街じゅうの賭け金がたまった§6大当たり（いま" + pot(l) + "枚）§fも：250枚からの台は全額、50枚は5分の1、10枚は25分の1\n戻る割合は、大当たりを入れて平均およそ97％\n§a緑の屋根 10枚§f・§e金 50枚§f・§d紫 250枚§f・§5黒い涙 1000枚§f（銀の客から）\n§7回っているあいだにもう一度押すと、自動で10回まわす。もう一度で止まる"));
            return;
        }
        Spin mine = SPINS.get(p.getUUID());
        if (mine != null) {
            if (mine.at.equals(at)) {
                Integer left = AUTO.remove(p.getUUID());
                if (left == null) {
                    AUTO.put(p.getUUID(), 10);
                }
                p.displayClientMessage(Component.literal(left == null ? "§b自動で、あと10回まわします §7（もう一度押すと止まる）" : "§7自動を止めました"), true);
            } else {
                p.displayClientMessage(Component.literal("§7あなたは、ほかの台で遊んでいます"), true);
            }
            return;
        }
        if (MetroGuests.rises(l, at)) {
            p.displayClientMessage(Component.literal("§7「どうぞ、そろそろ帰るところでしたから」"), true);
        }
        ServerPlayer other = SPINS.entrySet().stream().filter(s -> s.getValue().at.equals(at)).map(s -> l.getServer().getPlayerList().getPlayer(s.getKey())).filter(java.util.Objects::nonNull).findFirst().orElse(null);
        if (other != null || SPINS.values().stream().anyMatch(s -> s.at.equals(at))) {
            p.displayClientMessage(Component.literal("§7この台では、" + (other == null ? "ほかの人" : other.getGameProfile().getName() + " さん") + "が遊んでいます"), true);
            return;
        }
        CompoundTag book = MetroLaw.of(l).file(p.getUUID());
        boolean gift = book.getInt("Free" + n) > 0;
        if (!gift && n > MetroChips.most(p, l)) {
            p.displayClientMessage(Component.literal("§7" + n + "枚の台は、もっと賭けてきた客から（いまは1回" + MetroChips.most(p, l) + "枚まで）"), true);
            return;
        }
        if (gift) {
            book.putInt("Free" + n, book.getInt("Free" + n) - 1);
            MetroLaw.of(l).setDirty();
        } else if (!MetroChips.stake(p, l, n)) {
            return;
        }
        RandomSource r = l.getRandom();
        Spin s = new Spin();
        s.level = l;
        s.at = at;
        s.stake = n;
        s.gift = gift;
        s.since = l.getGameTime();
        boolean sure = MetroRelic.lucky(p);
        for (int k = 0;; k++) {
            s.fell = new int[] {MetroPlay.turn(r), MetroPlay.turn(r), MetroPlay.turn(r)};
            s.won = MetroPlay.machine(s.fell) * n;
            if (!sure || s.won > n || k > 600) {
                break;
            }
        }
        if (!gift) {
            pot(l, pot(l) + Math.max(1, n / 50));
        }
        s.near = s.fell[0] == s.fell[1] && s.fell[0] > 0;               // (two alike: the third takes its time)
        s.free = s.fell[0] == 2 && s.fell[1] == 2 && s.fell[2] == 2 ? MetroPlay.FREE : 0;
        if (s.fell[0] == 4 && s.fell[1] == 4 && s.fell[2] == 4) {
            s.pot = (int) ((long) pot(l) * Math.min(n, 250) / 250);
            pot(l, pot(l) - s.pot);
        }
        Direction f = b.hasProperty(BlockStateProperties.FACING) ? b.getValue(BlockStateProperties.FACING) : Direction.SOUTH, a = f.getClockWise(Direction.Axis.Y);
        for (int i = 0; i < 3; i++) {
            s.reels.add(MetroTaboo.show(l, reel(i), at.getX() + .5 + f.getStepX() * .6 + a.getStepX() * (i - 1) * .36, at.getY() + .56, at.getZ() + .5 + f.getStepZ() * .6 + a.getStepZ() * (i - 1) * .36));
        }
        CompoundTag file = MetroLaw.of(l).file(p.getUUID());
        if (file.contains("OwedSpin")) {                                  // (from a turn the world was left in the middle of)
            MetroChips.won(l, p.getUUID(), file.getInt("OwedSpin"));
        }
        file.putInt("OwedSpin", s.won + s.pot);
        SPINS.put(p.getUUID(), s);
    }

    /** (r121, one of the folk at a machine) Three signs before its eye. */
    static List<Entity> signs(ServerLevel l, BlockPos at, Direction f) {
        Direction a = f.getClockWise(Direction.Axis.Y);
        List<Entity> q = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            q.add(MetroTaboo.show(l, reel(i), at.getX() + .5 + f.getStepX() * .6 + a.getStepX() * (i - 1) * .36, at.getY() + .56, at.getZ() + .5 + f.getStepZ() * .6 + a.getStepZ() * (i - 1) * .36));
        }
        return q;
    }

    static void sign(Entity e, int sign) {
        set(e, sign);
    }

    private static String reel(int sign) {
        return String.format(Locale.ROOT, "{id:\"minecraft:item_display\",item:{id:\"minecraft:%s\",count:1},billboard:\"vertical\",view_range:.3f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[.36f,.36f,.36f]}}", REEL[sign]);
    }

    private static void set(Entity e, int sign) {
        try {
            CompoundTag all = e.saveWithoutId(new CompoundTag());
            all.put("item", TagParser.parseTag("{id:\"minecraft:" + REEL[sign] + "\",count:1}"));
            e.load(all);
        } catch (CommandSyntaxException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static boolean turning(UUID id, Spin s, long now) {
        int t = (int) (now - s.since), last = s.near ? 66 : 30;
        if (t <= last && t % 3 == 0) {
            for (int i = 0; i < 3; i++) {
                int stop = i == 2 ? last : 12 + i * 9;
                if (t <= stop && (t < 36 || t % 6 == 0)) {
                    set(s.reels.get(i), t == stop ? s.fell[i] : (t / 3 * 2 + i * 3) % 5);
                    if (t == stop) {
                        s.level.playSound(null, s.at, SoundEvents.IRON_TRAPDOOR_CLOSE, SoundSource.BLOCKS, .6F, 1.3F + i * .15F);
                    }
                }
            }
            s.level.playSound(null, s.at, SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.BLOCKS, .35F, 1.6F);
            if (s.near && t > 21 && t < last) {                         // the two stand, the third still runs
                s.level.playSound(null, s.at, SoundEvents.NOTE_BLOCK_PLING.value(), SoundSource.BLOCKS, .5F, .6F + (t - 21) * .03F);
                s.level.sendParticles(s.fell[0] == 4 ? ParticleTypes.FLAME : ParticleTypes.END_ROD, s.at.getX() + .5, s.at.getY() + 1.2, s.at.getZ() + .5, 2, .5, .1, .5, .01);
                ServerPlayer p = t == 24 ? s.level.getServer().getPlayerList().getPlayer(id) : null;
                if (p != null) {
                    p.displayClientMessage(Component.literal("§6§lリーチ！　§r§f" + MetroPlay.signs(s.fell).split("・")[0] + "が二つ……"), true);
                }
            }
        }
        if (t == last + 1) {
            int won = s.won + s.pot;
            MetroLaw.of(s.level).file(id).remove("OwedSpin");
            MetroChips.won(s.level, id, won);
            MetroAudit.note(s.level, id, "REELS", s.gift ? 0 : s.stake, won, MetroPlay.signs(s.fell) + (s.gift ? "（無料）" : ""));
            if (s.free > 0) {
                CompoundTag b = MetroLaw.of(s.level).file(id);
                b.putInt("Free" + s.stake, b.getInt("Free" + s.stake) + s.free);
                MetroLaw.of(s.level).setDirty();
            }
            ServerPlayer p = s.level.getServer().getPlayerList().getPlayer(id);
            if (won > 0) {
                s.level.playSound(null, s.at, won >= s.stake * 20 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, .8F, 1.3F);
                s.level.sendParticles(ParticleTypes.WAX_ON, s.at.getX() + .5, s.at.getY() + .8, s.at.getZ() + .5, Math.min(60, 8 + won / s.stake), .4, .4, .4, .1);
            }
            if (p != null) {
                p.displayClientMessage(Component.literal(s.free > 0 ? "§b§l星が三つ！　§r§6" + won + "枚と、" + s.stake + "枚の台を無料で" + s.free + "回" : won > 0 ? "§6" + won + "枚の払い戻し！　§8残り" + MetroChips.has(s.level, id) : "§7はずれ　§8残り" + MetroChips.has(s.level, id) + "　大当たり" + pot(s.level)), true);
                if (won > s.stake) {
                    MetroPlay.points(p, s.level, Math.min(6, 1 + won / s.stake / 2));
                }
                if (s.pot > 0) {
                    s.level.players().forEach(q -> q.sendSystemMessage(Component.literal("§6§l【大当たり】§r§e" + p.getGameProfile().getName() + "§f が七を三つそろえ、§6" + s.pot + "枚§fのたまり金を引き当てました！")));
                }
            }
        }
        ServerPlayer p = s.level.getServer().getPlayerList().getPlayer(id);
        boolean on = p != null && p.level() == s.level && p.distanceToSqr(s.at.getX() + .5, s.at.getY(), s.at.getZ() + .5) < 36;
        int auto = on ? AUTO.getOrDefault(id, 0) : 0;
        if (t > last + (auto > 0 ? 16 : 30)) {
            s.reels.forEach(Entity::discard);
            if (auto > 0 && !p.isShiftKeyDown()) {
                AGAIN.put(id, s);
            } else {
                AUTO.remove(id);
            }
            return true;
        }
        return false;
    }

    /** Turns still to be made for him who let the machine run by itself; and the machine at which the next of them begins. */
    private static final Map<UUID, Integer> AUTO = new HashMap<>();
    private static final Map<UUID, Spin> AGAIN = new HashMap<>();

    // ---- five cards

    static void cards(ServerPlayer p, ServerLevel l, BlockPos at) {
        MetroGuests.rises(l, at);
        Hand h = HANDS.get(p.getUUID());
        if (h == null || !h.at.equals(at) && (h.cards == null || h.drawn)) {
            HANDS.put(p.getUUID(), h = new Hand());
            h.at = at;
            h.coin = Math.min(coin(l, at), MetroChips.most(p, l) / 5);
        }
        hand(p, l, h);
    }

    private static void hand(ServerPlayer p, ServerLevel l, Hand h) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        boolean holding = h.cards != null && !h.drawn;
        int stake = h.coin * h.coins;
        for (int i = 0; i < 5; i++) {
            int k = i;
            if (h.cards == null) {
                MetroWorks.chose(q, 11 + i, new ItemStack(Items.PAPER), "§8？", "", t -> {
                });
            } else {
                MetroWorks.chose(q, 11 + i, MetroTables.card(h.cards[i]), "§l" + MetroFelt.face(h.cards[i]).replace("§0", "§f"), holding ? h.held[i] ? "§a残す" : "§7捨てる（押すと残す）" : "", t -> {
                    if (h.cards != null && !h.drawn) {
                        h.held[k] = !h.held[k];
                        hand(t, l, h);
                    }
                });
                if (holding && h.held[i]) {
                    MetroWorks.chose(q, 20 + i, new ItemStack(Items.LIME_DYE), "§a残す", "", t -> {
                    });
                }
            }
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.BOOK), "§e配当（1枚につき）", "J以上のペア1　ツーペア2　スリーカード3　ストレート4\nフラッシュ6　フルハウス9　フォーカード25\nストレートフラッシュ50　ロイヤル250（5枚賭けなら800）\n戻る割合は上手に選べば約99％", t -> {
        });
        q.add(MetroChips.purse(0, p, l));
        if (holding) {
            MetroWorks.chose(q, 8, new ItemStack(Items.LIME_CONCRETE), "§a引き直す", "残すと決めた札のほかを、新しくします", t -> draw(t, l, h));
        } else {
            MetroWorks.chose(q, 1, MetroCoin.icon(stake), "§e賭け " + h.coins + "枚 × " + h.coin + " ＝ " + stake, "押すたびに 1〜5", t -> {
                if (h.cards == null || h.drawn) {
                    h.coins = h.coins % 5 + 1;
                    hand(t, l, h);
                }
            });
            MetroWorks.chose(q, 8, new ItemStack(Items.LIME_CONCRETE), "§a配る（" + stake + "枚）", h.drawn ? h.paid > 0 ? "§6払い戻し " + h.paid + "枚" : "§7はずれ" : "", t -> deal(t, l, h));
        }
        MetroMenu.redo(p, "ビデオポーカー", 3, q);
    }

    static void deal(ServerPlayer t, ServerLevel l, Hand h) {
        if (h.cards != null && !h.drawn || !MetroChips.stake(t, l, h.coin * h.coins)) {
            return;
        }
        h.cards = MetroOdds.deal(l.getRandom(), 10);
        h.drawn = false;
        h.paid = 0;
        Arrays.fill(h.held, false);
        t.playNotifySound(SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, .8F, 1.2F);
        hand(t, l, h);
    }

    static void draw(ServerPlayer t, ServerLevel l, Hand h) {
        if (h.cards == null || h.drawn) {
            return;
        }
        int next = 5;
        for (int i = 0; i < 5; i++) {
            if (!h.held[i]) {
                h.cards[i] = h.cards[next];
            }
            next++;
        }
        h.drawn = true;
        int[] five = Arrays.copyOf(h.cards, 5);
        int m = MetroOdds.machine(five);
        h.paid = (m == 800 && h.coins < 5 ? 250 : m) * h.coin * h.coins;
        MetroChips.won(l, t.getUUID(), h.paid);
        String hand = MetroOdds.HAND[MetroOdds.rank(MetroOdds.best(five))];
        MetroAudit.note(l, t.getUUID(), "CARDS", h.coin * h.coins, h.paid, hand);
        t.displayClientMessage(Component.literal(h.paid > 0 ? "§6《" + hand + "》 " + h.paid + "枚の払い戻し" : "§7" + hand + "――はずれ"), true);
        t.playNotifySound(h.paid > 0 ? SoundEvents.PLAYER_LEVELUP : SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, .8F, h.paid > 0 ? 1.3F : .8F);
        if (h.paid > h.coin * h.coins) {
            MetroPlay.points(t, l, Math.min(6, 1 + m / 2));
        }
        hand(t, l, h);
    }

    // ---- the house of numbers

    static void numbers(ServerPlayer p, ServerLevel l, int[] drawn) {
        Set<Integer> m = MARKS.computeIfAbsent(p.getUUID(), k -> new TreeSet<>());
        int stake = KENO.getOrDefault(p.getUUID(), 10);
        Set<Integer> d = new HashSet<>();
        for (int i = 0; drawn != null && i < 10; i++) {
            d.add(drawn[i] + 1);
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int n = 1; n <= 40; n++) {
            int k = n;
            boolean on = m.contains(n), fell = d.contains(n);
            q.add(new MetroMenu.Choice((n - 1) / 8 * 9 + (n - 1) % 8, MetroMenu.icon(new ItemStack(on && fell ? Items.GOLD_BLOCK : fell ? Items.WHITE_CONCRETE : on ? Items.LIME_CONCRETE : Items.GRAY_CONCRETE, n), (on && fell ? "§6" : on ? "§a" : "§7") + n, on && fell ? "当たり！" : fell ? "出た玉" : on ? "選んでいる" : "押すと選ぶ（6つまで）"),
                t -> {
                    if (!m.remove(k) && m.size() < 6) {
                        m.add(k);
                    }
                    numbers(t, l, null);
                }));
        }
        StringBuilder b = new StringBuilder();
        for (int h = 1; h <= m.size(); h++) {
            if (MetroOdds.keno(m.size(), h) > 0) {
                b.append(h).append("個当たり ").append(MetroOdds.keno(m.size(), h) / 100.0).append("倍\n");
            }
        }
        MetroWorks.chose(q, 8, new ItemStack(Items.BOOK), "§e配当（" + m.size() + "つ選んだとき）", b.isEmpty() ? "1〜40から6つまで選ぶ" : b + "戻る割合は約92％", t -> {
        });
        q.add(MetroChips.purse(45, p, l));
        MetroWorks.chose(q, 47, MetroCoin.icon(stake), "§e賭け " + stake + "枚", "押すたびに 10 → 50 → 200", t -> {
            KENO.put(t.getUUID(), stake == 10 ? 50 : stake == 50 ? 200 : 10);
            numbers(t, l, null);
        });
        MetroWorks.chose(q, 49, new ItemStack(Items.ENDER_EYE), "§dおまかせで選ぶ", "", t -> {
            m.clear();
            for (int i : Arrays.copyOf(ball(l), 6)) {
                m.add(i + 1);
            }
            numbers(t, l, null);
        });
        MetroWorks.chose(q, 53, new ItemStack(m.isEmpty() ? Items.GRAY_DYE : Items.LIME_DYE), m.isEmpty() ? "§7先に数字を選んでください" : "§a10個の玉を引く", "", t -> {
            if (!m.isEmpty() && MetroChips.stake(t, l, stake)) {
                int[] o = ball(l);
                int hit = 0;
                for (int i = 0; i < 10; i++) {
                    hit += m.contains(o[i] + 1) ? 1 : 0;
                }
                int won = (int) ((long) stake * MetroOdds.keno(m.size(), hit) / 100);
                MetroChips.won(l, t.getUUID(), won);
                MetroAudit.note(l, t.getUUID(), "KENO", stake, won, m.size() + "つ選んで" + hit + "個当たり");
                t.playNotifySound(won > stake ? SoundEvents.PLAYER_LEVELUP : SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.PLAYERS, .8F, 1.2F);
                t.displayClientMessage(Component.literal("§f" + hit + "個当たり　" + (won > 0 ? "§6" + won + "枚の払い戻し" : "§7はずれ")), true);
                numbers(t, l, o);
            }
        });
        MetroMenu.redo(p, "数字の家（ケノ）", 6, q);
    }

    private static int[] ball(ServerLevel l) {
        int[] d = new int[40];
        for (int i = 0; i < 40; i++) {
            d[i] = i;
        }
        for (int i = 0; i < 10; i++) {
            int k = i + l.getRandom().nextInt(40 - i), t = d[i];
            d[i] = d[k];
            d[k] = t;
        }
        return d;
    }

    static void over(net.minecraft.server.MinecraftServer s) {
        ServerLevel l = Metro.JACKPOT.level(s);
        HANDS.forEach((id, h) -> {
            if (l != null && h.cards != null && !h.drawn) {             // (dealt and never drawn: the stake goes back)
                MetroChips.add(l, id, h.coin * h.coins);
            }
        });
        SPINS.clear();
        AUTO.clear();
        AGAIN.clear();
        HANDS.clear();
        MARKS.clear();
        KENO.clear();
    }

    static void tick(ServerLevel l) {
        if (!SPINS.isEmpty()) {
            long now = l.getGameTime();
            SPINS.entrySet().removeIf(e -> e.getValue().level == l && turning(e.getKey(), e.getValue(), now));
            AGAIN.forEach((id, s) -> {
                ServerPlayer p = l.getServer().getPlayerList().getPlayer(id);
                int left = AUTO.getOrDefault(id, 0);
                AUTO.remove(id);
                if (p != null && left > 0) {
                    spin(p, l, s.at, l.getBlockState(s.at));
                    if (left > 1 && SPINS.containsKey(id)) {
                        AUTO.put(id, left - 1);
                    }
                }
            });
            AGAIN.clear();
        }
        if (l.getGameTime() % 10 == 4) {
            MetroPlay.looks(l);
        }
    }

    // ---- the checks

    /** One of each machine played through; what is wrong with it. */
    static List<String> play(ServerPlayer p, ServerLevel l, BlockPos at) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        int had = MetroChips.has(l, id);
        spin(p, l, at, net.minecraft.world.level.block.Blocks.OBSERVER.defaultBlockState());
        Spin s = SPINS.remove(id);
        if (s == null || s.reels.size() != 3) {
            bad.add("the reels: " + s);
        } else {
            for (int t = 0; t <= 97; t++) {
                turning(id, s, s.since + t);
            }
            int now = MetroChips.has(l, id);
            if (now != had - s.stake + s.won + s.pot || s.reels.stream().anyMatch(e -> !e.isRemoved())) {
                bad.add("the reels: had " + had + ", laid " + s.stake + ", won " + s.won + "+" + s.pot + ", has " + now);
            }
        }
        had = MetroChips.has(l, id);
        cards(p, l, at);
        Hand h = HANDS.get(id);
        deal(p, l, h);
        h.held[0] = h.held[3] = true;
        int a = h.cards[0], b = h.cards[3], c = h.cards[1];
        draw(p, l, h);
        if (h.cards[0] != a || h.cards[3] != b || h.cards[1] == c || !h.drawn || MetroChips.has(l, id) != had - h.coin * h.coins + h.paid) {
            bad.add("five cards: " + Arrays.toString(h.cards) + ", had " + had + ", has " + MetroChips.has(l, id) + ", paid " + h.paid);
        }
        HANDS.remove(id);
        had = MetroChips.has(l, id);
        MARKS.put(id, new TreeSet<>(Set.of(3, 17, 40)));
        numbers(p, l, null);
        MetroMenu.last.stream().filter(q -> q.slot() == 53).findFirst().ifPresent(q -> q.does().accept(p));
        int now = MetroChips.has(l, id) - had + 10;
        if (now != 0 && now != 20 && now != 530) {
            bad.add("the numbers paid " + now);
        }
        return bad;
    }
}
