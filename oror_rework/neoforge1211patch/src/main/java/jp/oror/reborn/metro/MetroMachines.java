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
        int stake, won, pot;
        int[] fell;
        long since;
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

    /** What one coin of that machine is. */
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
        int n = Math.min(coin(at), MetroChips.most(p, l));
        if (p.isShiftKeyDown()) {
            p.sendSystemMessage(Component.literal("§e回胴機§f（1回 " + n + "枚）　同じ印が3つで 桜3倍・鐘8倍・星20倍・宝70倍・七500倍。桜が2つで1倍\n七が3つなら、街じゅうの賭け金がたまった§6大当たり（いま" + pot(l) + "枚）§fも：250枚の台は全額、50枚は5分の1、10枚は25分の1\n戻る割合は、大当たりを入れて平均およそ95％"));
            return;
        }
        if (SPINS.containsKey(p.getUUID()) || SPINS.values().stream().anyMatch(s -> s.at.equals(at)) || !MetroChips.stake(p, l, n)) {
            return;
        }
        RandomSource r = l.getRandom();
        Spin s = new Spin();
        s.level = l;
        s.at = at;
        s.stake = n;
        s.since = l.getGameTime();
        boolean sure = MetroRelic.lucky(p);
        for (int k = 0;; k++) {
            s.fell = new int[] {MetroPlay.turn(r), MetroPlay.turn(r), MetroPlay.turn(r)};
            s.won = MetroPlay.machine(s.fell) * n;
            if (!sure || s.won > n || k > 600) {
                break;
            }
        }
        pot(l, pot(l) + Math.max(1, n / 50));
        if (s.fell[0] == 4 && s.fell[1] == 4 && s.fell[2] == 4) {
            s.pot = (int) ((long) pot(l) * n / 250);
            pot(l, pot(l) - s.pot);
        }
        Direction f = b.hasProperty(BlockStateProperties.FACING) ? b.getValue(BlockStateProperties.FACING) : Direction.SOUTH, a = f.getClockWise(Direction.Axis.Y);
        for (int i = 0; i < 3; i++) {
            s.reels.add(MetroTaboo.show(l, reel(i), at.getX() + .5 + f.getStepX() * .56 + a.getStepX() * (i - 1) * .29, at.getY() + .55, at.getZ() + .5 + f.getStepZ() * .56 + a.getStepZ() * (i - 1) * .29));
        }
        CompoundTag file = MetroLaw.of(l).file(p.getUUID());
        if (file.contains("OwedSpin")) {                                  // (from a turn the world was left in the middle of)
            MetroChips.won(l, p.getUUID(), file.getInt("OwedSpin"));
        }
        file.putInt("OwedSpin", s.won + s.pot);
        SPINS.put(p.getUUID(), s);
    }

    private static String reel(int sign) {
        return String.format(Locale.ROOT, "{id:\"minecraft:item_display\",item:{id:\"minecraft:%s\",count:1},billboard:\"vertical\",view_range:.3f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[.28f,.28f,.28f]}}", REEL[sign]);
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
        int t = (int) (now - s.since);
        if (t <= 30 && t % 3 == 0) {
            for (int i = 0; i < 3; i++) {
                int stop = 12 + i * 9;
                if (t <= stop) {
                    set(s.reels.get(i), t == stop ? s.fell[i] : (t / 3 * 2 + i * 3) % 5);
                    if (t == stop) {
                        s.level.playSound(null, s.at, SoundEvents.IRON_TRAPDOOR_CLOSE, SoundSource.BLOCKS, .6F, 1.3F + i * .15F);
                    }
                }
            }
            s.level.playSound(null, s.at, SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.BLOCKS, .35F, 1.6F);
        }
        if (t == 31) {
            int won = s.won + s.pot;
            MetroLaw.of(s.level).file(id).remove("OwedSpin");
            MetroChips.won(s.level, id, won);
            MetroAudit.note(s.level, id, "REELS", s.stake, won, MetroPlay.signs(s.fell));
            ServerPlayer p = s.level.getServer().getPlayerList().getPlayer(id);
            if (won > 0) {
                s.level.playSound(null, s.at, won >= s.stake * 20 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, .8F, 1.3F);
                s.level.sendParticles(ParticleTypes.WAX_ON, s.at.getX() + .5, s.at.getY() + .8, s.at.getZ() + .5, Math.min(60, 8 + won / s.stake), .4, .4, .4, .1);
            }
            if (p != null) {
                p.displayClientMessage(Component.literal(won > 0 ? "§6" + won + "枚の払い戻し！　§8残り" + MetroChips.has(s.level, id) : "§7はずれ　§8残り" + MetroChips.has(s.level, id) + "　大当たり" + pot(s.level)), true);
                if (won > s.stake) {
                    MetroPlay.points(p, s.level, Math.min(6, 1 + won / s.stake / 2));
                }
                if (s.pot > 0) {
                    s.level.players().forEach(q -> q.sendSystemMessage(Component.literal("§6§l【大当たり】§r§e" + p.getGameProfile().getName() + "§f が七を三つそろえ、§6" + s.pot + "枚§fのたまり金を引き当てました！")));
                }
            }
        }
        if (t > 60) {
            s.reels.forEach(Entity::discard);
            return true;
        }
        return false;
    }

    // ---- five cards

    static void cards(ServerPlayer p, ServerLevel l, BlockPos at) {
        Hand h = HANDS.get(p.getUUID());
        if (h == null || !h.at.equals(at) && (h.cards == null || h.drawn)) {
            HANDS.put(p.getUUID(), h = new Hand());
            h.at = at;
            h.coin = Math.min(coin(at), MetroChips.most(p, l) / 5);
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
            MetroWorks.chose(q, 1, new ItemStack(Items.GOLD_NUGGET, h.coins), "§e賭け " + h.coins + "枚 × " + h.coin + " ＝ " + stake, "押すたびに 1〜5", t -> {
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
        MetroWorks.chose(q, 47, new ItemStack(Items.GOLD_NUGGET), "§e賭け " + stake + "枚", "押すたびに 10 → 50 → 200", t -> {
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
        HANDS.clear();
        MARKS.clear();
        KENO.clear();
    }

    static void tick(ServerLevel l) {
        if (!SPINS.isEmpty()) {
            long now = l.getGameTime();
            SPINS.entrySet().removeIf(e -> e.getValue().level == l && turning(e.getKey(), e.getValue(), now));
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
            for (int t = 0; t <= 61; t++) {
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
