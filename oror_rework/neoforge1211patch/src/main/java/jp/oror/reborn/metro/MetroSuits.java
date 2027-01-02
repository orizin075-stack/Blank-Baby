package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r121) Two games at the corner tables. Colours: four sit down with seven cards each and lay colour upon colour or number upon number; who is rid of his first takes the four entries less a little. And Higher or Lower: one card lies open, is the next one above it or
 * below? What is unlikely pays more, and one may go on or take what one has.
 */
final class MetroSuits {
    private static final String[] HUE = {"§c赤", "§e黄", "§a緑", "§9青"};
    private static final Item[] DYE = {Items.RED_CONCRETE, Items.YELLOW_CONCRETE, Items.LIME_CONCRETE, Items.LIGHT_BLUE_CONCRETE};
    private static final String[] WHO = {"右どなりの紳士", "向かいの婦人", "左どなりの若者"};
    /** What lies above the nine: miss a turn, turn about, draw two; and of no colour: choose one, choose one and draw four. */
    private static final int SKIP = 10, TURN = 11, TWO = 12, ANY = 52, FOUR = 53;

    static final class Game {
        int stake, hue, dir = 1, at, moves;
        final List<Integer> deck = new ArrayList<>(), heap = new ArrayList<>();
        final List<List<Integer>> hand = new ArrayList<>();
        final List<String> told = new ArrayList<>();
        int asks = -1;                                                  // the card of no colour he is laying, till he has named one
    }

    private static final Map<UUID, Game> GAMES = new HashMap<>();

    private MetroSuits() {
    }

    private static int hue(int c) {
        return c >= ANY ? -1 : c / 13;
    }

    private static int sign(int c) {
        return c >= ANY ? c : c % 13;
    }

    private static String name(int c) {
        int s = sign(c);
        return c == ANY ? "§d色がえ" : c == FOUR ? "§d色がえ・4枚" : HUE[hue(c)] + (s == SKIP ? "のとばし" : s == TURN ? "の逆回り" : s == TWO ? "の2枚" : "の" + s);
    }

    private static ItemStack icon(int c) {
        int s = sign(c);
        return new ItemStack(c >= ANY ? c == ANY ? Items.ENDER_EYE : Items.NETHER_STAR : DYE[hue(c)], c < ANY && s > 0 && s < 10 ? s : 1);
    }

    private static List<Integer> deck(RandomSource r) {
        List<Integer> d = new ArrayList<>();
        for (int h = 0; h < 4; h++) {
            for (int s = 0; s <= TWO; s++) {
                d.add(h * 13 + s);
                if (s > 0) {
                    d.add(h * 13 + s);
                }
            }
        }
        for (int i = 0; i < 4; i++) {
            d.add(ANY);
            d.add(FOUR);
        }
        Collections.shuffle(d, new java.util.Random(r.nextLong()));
        return d;
    }

    private static boolean fits(Game g, int c) {
        int top = g.heap.get(g.heap.size() - 1);
        return c >= ANY || hue(c) == g.hue || top < ANY && sign(c) == sign(top);
    }

    private static int draw(Game g, int who, int n) {
        int last = -1;
        for (int i = 0; i < n; i++) {
            if (g.deck.isEmpty()) {
                int top = g.heap.remove(g.heap.size() - 1);
                g.deck.addAll(g.heap);
                g.heap.clear();
                g.heap.add(top);
                Collections.shuffle(g.deck, new java.util.Random(g.moves * 7919L + top));
                if (g.deck.isEmpty()) {
                    return last;
                }
            }
            last = g.deck.remove(g.deck.size() - 1);
            g.hand.get(who).add(last);
        }
        return last;
    }

    private static String who(int i) {
        return i == 0 ? "あなた" : WHO[i - 1];
    }

    private static void tell(Game g, String s) {
        g.told.add(0, s);
        while (g.told.size() > 7) {
            g.told.remove(g.told.size() - 1);
        }
    }

    /** He lays it (and names the colour, if it has none). True if that was his last. */
    private static boolean lay(Game g, int who, int c, int hue) {
        g.hand.get(who).remove((Integer) c);
        g.heap.add(c);
        g.hue = c >= ANY ? hue : hue(c);
        tell(g, "§f" + who(who) + "：" + name(c) + (c >= ANY ? "→" + HUE[hue] : "") + (g.hand.get(who).size() == 1 ? "　§6残り1枚！" : ""));
        if (g.hand.get(who).isEmpty()) {
            return true;
        }
        int s = sign(c);
        g.dir = s == TURN ? -g.dir : g.dir;
        int next = Math.floorMod(who + g.dir, 4);
        if (s == TWO || c == FOUR) {
            draw(g, next, s == TWO ? 2 : 4);
            tell(g, "§7" + who(next) + "は" + (s == TWO ? 2 : 4) + "枚引いて休み");
        }
        g.at = Math.floorMod(who + g.dir * (s == SKIP || s == TWO || c == FOUR ? 2 : 1), 4);
        return false;
    }

    /** One of the others at the table: the colour he has most of first, his wild cards last, and hard on who is about to win. True if he has won. */
    private static boolean plays(Game g, int who) {
        List<Integer> h = g.hand.get(who);
        int[] many = new int[4];
        h.forEach(c -> {
            if (c < ANY) {
                many[hue(c)]++;
            }
        });
        int most = 0;
        for (int i = 1; i < 4; i++) {
            most = many[i] > many[most] ? i : most;
        }
        int next = Math.floorMod(who + g.dir, 4), best = -1, score = -1;
        boolean hurry = g.hand.get(next).size() <= 2;
        for (int c : h) {
            if (fits(g, c)) {
                int s = sign(c), v = c >= ANY ? hurry && c == FOUR ? 90 : 1 : 20 + many[hue(c)] * 3 + (s >= SKIP ? hurry ? 40 : 6 : s / 2);
                if (v > score) {
                    score = v;
                    best = c;
                }
            }
        }
        if (best < 0) {
            int c = draw(g, who, 1);
            if (c < 0 || !fits(g, c)) {
                tell(g, "§7" + who(who) + "は1枚引いた");
                g.at = next;
                return false;
            }
            best = c;
        }
        return lay(g, who, best, most);
    }

    static void open(ServerPlayer p, ServerLevel l) {
        Game g = GAMES.get(p.getUUID());
        if (g != null) {
            table(p, l, g);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        int[] s = {50, 200, 1000};
        for (int i = 0; i < 3; i++) {
            int n = s[i];
            boolean may = n <= MetroChips.most(p, l);
            MetroWorks.chose(q, 11 + i * 2, new ItemStack(DYE[i]), (may ? "§e" : "§8") + "参加料 " + n + "枚", "四人で、手札7枚から\n同じ色か、同じ数字を重ねていく。出せなければ1枚引く\n先に手札をなくした人が " + n * 37 / 10 + "枚", t -> {
                if (may && !GAMES.containsKey(t.getUUID()) && MetroChips.stake(t, l, n)) {
                    GAMES.put(t.getUUID(), deal(l.getRandom(), n));
                    MetroHouse.sound(t, SoundEvents.BOOK_PAGE_TURN, 1.2F);
                    table(t, l, GAMES.get(t.getUUID()));
                }
            });
        }
        MetroWorks.chose(q, 19, new ItemStack(Items.COMPARATOR), "§d数字の上下へ", "もう一つの遊び", t -> higher(t, l));
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "色合わせの卓", 3, q);
    }

    /** (the pictures) A hand dealt. */
    static void now(ServerPlayer p, ServerLevel l) {
        GAMES.putIfAbsent(p.getUUID(), deal(l.getRandom(), 50));
        table(p, l, GAMES.get(p.getUUID()));
    }

    static Game deal(RandomSource r, int stake) {
        Game g = new Game();
        g.stake = stake;
        g.deck.addAll(deck(r));
        for (int i = 0; i < 4; i++) {
            g.hand.add(new ArrayList<>());
            draw(g, i, 7);
        }
        int k = g.deck.size() - 1;
        while (sign(g.deck.get(k)) > 9) {
            k--;
        }
        g.heap.add(g.deck.remove(k));
        g.hue = hue(g.heap.get(0));
        return g;
    }

    private static void table(ServerPlayer p, ServerLevel l, Game g) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 1; i < 4; i++) {
            MetroWorks.chose(q, i * 2 - 1, new ItemStack(new Item[] {Items.IRON_HELMET, Items.GOLDEN_HELMET, Items.LEATHER_HELMET}[i - 1], Math.clamp(g.hand.get(i).size(), 1, 64)), "§f" + WHO[i - 1] + "　残り" + g.hand.get(i).size() + "枚", "", t -> {
            });
        }
        int top = g.heap.get(g.heap.size() - 1);
        MetroWorks.chose(q, 13, icon(top), "§f場の札　" + name(top), "いまの色は " + HUE[g.hue] + "\n§7まわる向き " + (g.dir > 0 ? "右" : "左") + "\n" + String.join("\n", g.told), t -> {
        });
        if (g.asks >= 0) {
            for (int i = 0; i < 4; i++) {
                int h = i;
                MetroWorks.chose(q, 28 + i * 2, new ItemStack(DYE[i]), HUE[i] + "にする", "", t -> {
                    int c = g.asks;
                    if (GAMES.get(t.getUUID()) == g && c >= 0) {
                        g.asks = -1;
                        turn(t, l, g, lay(g, 0, c, h));
                    }
                });
            }
            MetroMenu.redo(p, "色合わせ", 6, q);
            return;
        }
        List<Integer> mine = new ArrayList<>(g.hand.get(0));
        Collections.sort(mine);
        for (int i = 0; i < Math.min(27, mine.size()); i++) {
            int c = mine.get(i);
            boolean fits = fits(g, c);
            MetroWorks.chose(q, 27 + i, icon(c), (fits ? "" : "§8") + name(c), fits ? "§a出せる" : "§8いまは出せない", t -> {
                if (GAMES.get(t.getUUID()) != g || !fits(g, c) || g.asks >= 0) {
                    return;
                }
                MetroHouse.sound(t, SoundEvents.BOOK_PAGE_TURN, 1.4F);
                if (c >= ANY) {
                    g.asks = c;
                    table(t, l, g);
                } else {
                    turn(t, l, g, lay(g, 0, c, 0));
                }
            });
        }
        MetroWorks.chose(q, 17, new ItemStack(Items.PAPER), "§e1枚引く", "引いた札が出せれば、続けて出してもよい", t -> {
            if (GAMES.get(t.getUUID()) != g || g.asks >= 0) {
                return;
            }
            int c = draw(g, 0, 1);
            tell(g, "§7あなたは1枚引いた");
            MetroHouse.sound(t, SoundEvents.BOOK_PAGE_TURN, .9F);
            if (c >= 0 && fits(g, c)) {
                table(t, l, g);
            } else {
                g.at = Math.floorMod(g.dir, 4);
                turn(t, l, g, false);
            }
        });
        MetroMenu.redo(p, "色合わせ", 6, q);
    }

    /** The others play till it is his turn again, or somebody has won. */
    private static void turn(ServerPlayer p, ServerLevel l, Game g, boolean won) {
        int first = won ? 0 : -1;
        while (first < 0 && g.at != 0) {
            int who = g.at;
            first = plays(g, who) ? who : -1;
            if (++g.moves > 2000) {
                first = 3;
            }
        }
        if (first < 0) {
            table(p, l, g);
            return;
        }
        GAMES.remove(p.getUUID());
        int pays = first == 0 ? g.stake * 37 / 10 : 0;
        MetroChips.won(l, p.getUUID(), pays);
        MetroAudit.note(l, p.getUUID(), "SUITS", g.stake, pays, first == 0 ? "あがり" : who(first) + "があがり");
        p.closeContainer();
        MetroHouse.title(p, first == 0 ? "§6§lあがり！" : "§7" + who(first) + "があがった", first == 0 ? "§e+" + pays + "枚" : "", 40);
        MetroHouse.sound(p, first == 0 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 1F);
        if (first == 0) {
            MetroPlay.points(p, l, 3);
        }
    }

    // ---- higher or lower

    private static final class Climb {
        int stake, card, steps;
        double worth = 1;
    }

    private static final Map<UUID, Climb> CLIMB = new HashMap<>();

    /** What a right word pays: over the chance of it, less three in a hundred. (The same number again is lost.) */
    private static double pays(int card, boolean up) {
        int n = up ? 13 - card : card - 1;
        return n == 0 ? 0 : Math.floor(13.0 / n * 97) / 100;
    }

    static void higher(ServerPlayer p, ServerLevel l) {
        Climb c = CLIMB.get(p.getUUID());
        List<MetroMenu.Choice> q = new ArrayList<>();
        if (c == null) {
            int[] s = {20, 100, 500};
            for (int i = 0; i < 3; i++) {
                int n = s[i];
                MetroWorks.chose(q, 11 + i * 2, MetroCoin.icon(n), "§e" + n + "枚で始める", "開いた札より、次の札は上か下か。同じ数字は負け\n当てにくいほうが高い。当たるたびに、続けるか受け取るかを選ぶ\n戻る割合 97％（一度ごと）", t -> {
                    if (!CLIMB.containsKey(t.getUUID()) && MetroChips.stake(t, l, n)) {
                        Climb a = new Climb();
                        a.stake = n;
                        a.card = 1 + l.getRandom().nextInt(13);
                        CLIMB.put(t.getUUID(), a);
                        higher(t, l);
                    }
                });
            }
            q.add(MetroChips.purse(22, p, l));
            MetroMenu.redo(p, "数字の上下", 3, q);
            return;
        }
        int now = (int) Math.floor(c.stake * c.worth);
        MetroWorks.chose(q, 13, new ItemStack(Items.PAPER, c.card), "§f§l" + MetroPlay.card(c.card), c.steps + "回続けて当たり　いま §e" + now + "枚", t -> {
        });
        for (int i = 0; i < 2; i++) {
            boolean up = i == 0;
            double v = pays(c.card, up);
            MetroWorks.chose(q, up ? 11 : 15, new ItemStack(v == 0 ? Items.GRAY_CONCRETE : up ? Items.RED_CONCRETE : Items.BLUE_CONCRETE), (v == 0 ? "§8" : up ? "§c" : "§9") + (up ? "上" : "下"), v == 0 ? "ありえない" : "当たれば " + v + "倍 → " + (int) Math.floor(c.stake * c.worth * v) + "枚", t -> {
                if (v == 0 || CLIMB.get(t.getUUID()) != c) {
                    return;
                }
                int next = 1 + l.getRandom().nextInt(13), was = c.card;
                boolean right = up ? next > was : next < was;
                c.card = next;
                if (!right) {
                    CLIMB.remove(t.getUUID());
                    MetroAudit.note(l, t.getUUID(), "HILO", c.stake, 0, MetroPlay.card(was) + "の次は" + MetroPlay.card(next));
                    MetroHouse.bar(t, "§7次の札は §f" + MetroPlay.card(next) + "§7……はずれ");
                    MetroHouse.sound(t, SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), .8F);
                } else {
                    c.worth *= v;
                    c.steps++;
                    MetroHouse.sound(t, SoundEvents.NOTE_BLOCK_BELL.value(), Math.min(2F, .8F + c.steps * .12F));
                    if (c.stake * c.worth > c.stake * 200.0) {
                        bank(t, l, c);
                    }
                }
                higher(t, l);
            });
        }
        if (c.steps > 0) {
            MetroWorks.chose(q, 22, new ItemStack(Items.CHEST), "§a受け取る　" + now + "枚", "", t -> {
                if (CLIMB.get(t.getUUID()) == c) {
                    bank(t, l, c);
                    higher(t, l);
                }
            });
        }
        MetroMenu.redo(p, "数字の上下", 3, q);
    }

    private static void bank(ServerPlayer p, ServerLevel l, Climb c) {
        CLIMB.remove(p.getUUID());
        int won = (int) Math.floor(c.stake * c.worth);
        MetroChips.won(l, p.getUUID(), won);
        MetroAudit.note(l, p.getUUID(), "HILO", c.stake, won, c.steps + "回続けて当たり");
        MetroHouse.bar(p, "§6" + won + "枚を受け取った");
        MetroHouse.sound(p, SoundEvents.PLAYER_LEVELUP, 1.2F);
        if (won >= c.stake * 2) {
            MetroPlay.points(p, l, Math.min(5, c.steps));
        }
    }

    /** The world stops: a game begun and not ended gives its stake back. */
    static void over(ServerLevel l) {
        GAMES.forEach((id, g) -> MetroChips.add(l, id, g.stake));
        CLIMB.forEach((id, c) -> MetroChips.add(l, id, (int) Math.floor(c.stake * c.worth)));
        GAMES.clear();
        CLIMB.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        RandomSource r = RandomSource.create(121);
        int[] won = new int[4];
        int long_ = 0;
        for (int n = 0; n < 4000; n++) {                                // four of the house among themselves: each should win his quarter, and no game go on for ever
            Game g = deal(r, 50);
            g.at = n % 4;
            int k = 0;
            while (!plays(g, g.at)) {
                if (++k > 1500) {
                    bad.add("a game of colours never ends");
                    break;
                }
            }
            int cards = g.deck.size() + g.heap.size() + g.hand.stream().mapToInt(List::size).sum();
            if (cards != 108) {
                bad.add("a game of colours with " + cards + " cards");
                break;
            }
            long_ = Math.max(long_, k);
            for (int i = 0; i < 4; i++) {
                won[i] += g.hand.get(i).isEmpty() ? 1 : 0;
            }
        }
        for (int i = 0; i < 4; i++) {
            if (won[i] < 860 || won[i] > 1140) {
                bad.add("at the table of colours seat " + i + " wins " + won[i] + " of 4000");
            }
        }
        for (int c = 1; c <= 13; c++) {
            for (boolean up : new boolean[] {true, false}) {
                double back = pays(c, up) * (up ? 13 - c : c - 1) / 13;
                if (back != 0 && (back < .955 || back > .971)) {
                    bad.add("higher or lower from " + c + " gives back " + back);
                }
            }
        }
        UUID id = p.getUUID();
        GAMES.clear();
        CLIMB.clear();
        int had = MetroChips.has(l, id);
        open(p, l);
        MetroMenu.last.get(0).does().accept(p);
        for (int i = 0; i < 400 && GAMES.containsKey(id); i++) {        // (he lays the first that fits, or draws)
            Game g = GAMES.get(id);
            List<MetroMenu.Choice> m = MetroMenu.last;
            MetroMenu.Choice c = m.stream().filter(q -> g.asks >= 0 ? q.slot() >= 28 : q.slot() >= 27 && q.icon().get(net.minecraft.core.component.DataComponents.LORE).lines().get(0).getString().contains("§a")).findFirst().orElseGet(() -> m.stream().filter(q -> q.slot() == 17).findFirst().orElseThrow());
            c.does().accept(p);
        }
        int now = MetroChips.has(l, id);
        if (GAMES.containsKey(id) || now != had - 50 && now != had + 135) {
            bad.add("a game of colours played: " + had + " -> " + now);
        }
        had = MetroChips.has(l, id);
        higher(p, l);
        MetroMenu.last.get(0).does().accept(p);
        Climb c = CLIMB.get(id);
        for (int i = 0; i < 3 && CLIMB.get(id) == c; i++) {
            MetroMenu.last.get(c.card <= 7 ? 1 : 2).does().accept(p);
        }
        if (CLIMB.get(id) == c) {
            int due = (int) Math.floor(c.stake * c.worth);
            bank(p, l, c);
            had += due;
        }
        if (MetroChips.has(l, id) != had - 20) {
            bad.add("higher or lower: " + (had - 20) + " due, has " + MetroChips.has(l, id));
        }
        return bad;
    }
}
