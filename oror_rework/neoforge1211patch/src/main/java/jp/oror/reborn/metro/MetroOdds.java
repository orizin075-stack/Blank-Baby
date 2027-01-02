package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * (r119, the user: "大体のカジノ要素とか取引とか諸々の要素をきちんと実装") The rules of the house, and nothing else: what may be staked on, what falls, what comes back of a hundred. Nothing here knows of players or worlds, so that the checks can play each
 * a hundred thousand times. Every field is fair to what a real house gives; what comes back is told before one stakes.
 */
final class MetroOdds {
    /** One field of the cloth: where it lies in the menu, its look, how many of that look, its name, what it pays. */
    record Spot(int slot, Item icon, int many, String name, String pays) {
    }

    abstract static class Game {
        final String id, name;
        final String[] rules;
        final Spot[] spots;

        Game(String id, String name, String[] rules, List<Spot> spots) {
            this.id = id;
            this.name = name;
            this.rules = rules;
            this.spots = spots.toArray(Spot[]::new);
        }

        abstract int[] fall(RandomSource r);

        /** What a hundred on that field come back as, the stake in it. */
        abstract int back(int spot, int[] o);

        abstract String tell(int[] o);
    }

    private MetroOdds() {
    }

    static boolean red(int n) {
        return n > 0 && (n <= 10 || n >= 19 && n <= 28 ? n % 2 == 1 : n % 2 == 0);
    }

    private static Item number(int n) {
        return n == 0 ? Items.LIME_CONCRETE : red(n) ? Items.RED_CONCRETE : Items.BLACK_CONCRETE;
    }

    static String wheel(int n) {
        return (n == 0 ? "§a" : red(n) ? "§c" : "§8") + n;
    }

    /** Thirty-seven numbers in a real wheel's order are in MetroTables; here it is enough that each is as likely as the next. */
    static final Game ROULETTE = new Game("roulette", "ルーレット", new String[] {"0〜36の37の目。好きな欄に、いくつでも置ける", "数字は36倍、列（12の数字）は3倍、赤黒・奇数偶数・前半後半は2倍", "0が出たら、数字の0だけが当たり", "戻る割合はどこに置いても97.3％"}, roulette()) {
        @Override
        int[] fall(RandomSource r) {
            return new int[] {r.nextInt(37)};
        }

        @Override
        int back(int s, int[] o) {
            int n = o[0];
            if (s <= 36) {
                return n == s ? 3600 : 0;
            }
            return n > 0 && switch (s) {
                case 37 -> red(n);
                case 38 -> !red(n);
                case 39 -> n % 2 == 1;
                case 40 -> n % 2 == 0;
                case 41 -> n <= 18;
                case 42 -> n >= 19;
                default -> (n - 1) / 12 == s - 43;
            } ? s < 43 ? 200 : 300 : 0;
        }

        @Override
        String tell(int[] o) {
            return wheel(o[0]) + "番 §f" + (o[0] == 0 ? "緑" : (red(o[0]) ? "赤" : "黒") + "・" + (o[0] % 2 == 1 ? "奇数" : "偶数") + "・" + (o[0] <= 18 ? "前半" : "後半"));
        }
    };

    private static List<Spot> roulette() {
        List<Spot> a = new ArrayList<>();
        for (int n = 0; n <= 36; n++) {
            a.add(new Spot(n == 0 ? 0 : 8 + n, number(n), Math.max(1, n), wheel(n), "36倍"));
        }
        a.add(new Spot(1, Items.RED_WOOL, 1, "§c赤", "2倍"));
        a.add(new Spot(2, Items.BLACK_WOOL, 1, "§8黒", "2倍"));
        a.add(new Spot(3, Items.PAPER, 1, "§f奇数", "2倍"));
        a.add(new Spot(4, Items.PAPER, 2, "§f偶数", "2倍"));
        a.add(new Spot(5, Items.MAP, 1, "§f前半 1〜18", "2倍"));
        a.add(new Spot(6, Items.MAP, 2, "§f後半 19〜36", "2倍"));
        for (int i = 0; i < 3; i++) {
            a.add(new Spot(45 + i, Items.GREEN_CARPET, i + 1, "§a" + (i * 12 + 1) + "〜" + (i * 12 + 12), "3倍"));
        }
        return a;
    }

    /** The great wheel of fortune: fifty-four pegs. */
    private static final int[] PEGS = {24, 15, 7, 4, 2, 1, 1}, BIG = {200, 300, 600, 1100, 2100, 4600, 4600};
    private static final String[] SIGN = {"§f一", "§e二", "§a五", "§b十", "§d二十", "§6冠", "§c星"};
    static final Game WHEEL = new Game("wheel", "大当たりの輪", new String[] {"54のくさびが付いた、縦の大きな輪", "一は2倍、二は3倍、五は6倍、十は11倍、二十は21倍、冠と星は46倍", "大きく狙うほど、戻る割合は下がる（89〜78％）"}, wheelSpots()) {
        @Override
        int[] fall(RandomSource r) {
            int n = r.nextInt(54), i = 0;
            while (n >= PEGS[i]) {
                n -= PEGS[i++];
            }
            return new int[] {i};
        }

        @Override
        int back(int s, int[] o) {
            return s == o[0] ? BIG[s] : 0;
        }

        @Override
        String tell(int[] o) {
            return SIGN[o[0]] + "§fのくさび";
        }
    };

    static String sign(int i) {
        return SIGN[i];
    }

    private static List<Spot> wheelSpots() {
        Item[] m = {Items.IRON_NUGGET, Items.GOLD_NUGGET, Items.EMERALD, Items.LAPIS_LAZULI, Items.AMETHYST_SHARD, Items.GOLDEN_HELMET, Items.NETHER_STAR};
        List<Spot> a = new ArrayList<>();
        for (int i = 0; i < 7; i++) {
            a.add(new Spot(19 + i, m[i], 1, SIGN[i], BIG[i] / 100 + "倍（54分の" + PEGS[i] + "）"));
        }
        return a;
    }

    /** Three dice under a bell. What a total pays, from four on. */
    private static final int[] TOTAL = {6600, 3400, 2000, 1300, 1000, 800, 700, 700, 800, 1000, 1300, 2000, 3400, 6600};
    static final Game SICBO = new Game("sicbo", "大小", new String[] {"伏せた鐘の中の、三つの賽", "大は11〜17、小は4〜10で2倍（ぞろ目は親の勝ち）", "一つの目は、出た数だけ払われる（1つ2倍・2つ3倍・3つ13倍）", "合計の数字ずばり、どれかのぞろ目33倍、決めたぞろ目190倍"}, sicbo()) {
        @Override
        int[] fall(RandomSource r) {
            return new int[] {1 + r.nextInt(6), 1 + r.nextInt(6), 1 + r.nextInt(6)};
        }

        @Override
        int back(int s, int[] o) {
            int sum = o[0] + o[1] + o[2];
            boolean same = o[0] == o[1] && o[1] == o[2];
            if (s < 2) {
                return !same && (s == 0 ? sum >= 11 : sum <= 10) ? 200 : 0;
            }
            if (s < 8) {
                int n = 0;
                for (int d : o) {
                    n += d == s - 1 ? 1 : 0;
                }
                return n == 0 ? 0 : n == 3 ? 1300 : 100 + n * 100;
            }
            if (s < 22) {
                return sum == s - 4 ? TOTAL[s - 8] : 0;
            }
            return same && (s == 22 || o[0] == s - 22) ? s == 22 ? 3300 : 19000 : 0;
        }

        @Override
        String tell(int[] o) {
            int sum = o[0] + o[1] + o[2];
            boolean same = o[0] == o[1] && o[1] == o[2];
            return "§f" + die(o[0]) + die(o[1]) + die(o[2]) + " ＝ " + sum + (same ? "　§6ぞろ目" : sum >= 11 ? "　§c大" : "　§9小");
        }
    };

    static String die(int n) {
        return String.valueOf((char) ('⚀' + n - 1));
    }

    private static List<Spot> sicbo() {
        List<Spot> a = new ArrayList<>();
        a.add(new Spot(0, Items.RED_CONCRETE, 1, "§c大（11〜17）", "2倍"));
        a.add(new Spot(1, Items.BLUE_CONCRETE, 1, "§9小（4〜10）", "2倍"));
        for (int i = 1; i <= 6; i++) {
            a.add(new Spot(1 + i, Items.BONE, i, "§f" + die(i) + " が出る", "1つ2倍・2つ3倍・3つ13倍"));
        }
        for (int i = 4; i <= 17; i++) {
            a.add(new Spot(i <= 12 ? 5 + i : 5 + i, Items.PAPER, i, "§e合計 " + i, TOTAL[i - 4] / 100 + "倍"));
        }
        a.add(new Spot(29, Items.GOLD_INGOT, 1, "§6どれかのぞろ目", "33倍"));
        for (int i = 1; i <= 6; i++) {
            a.add(new Spot(29 + i, Items.GOLD_BLOCK, i, "§6" + die(i) + die(i) + die(i), "190倍"));
        }
        return a;
    }

    /** Two dice thrown till it is decided; each two of what falls are one throw. */
    static final Game CRAPS = new Game("craps", "クラップス", new String[] {"二つの賽。最初の一投が7・11ならパスの勝ち、2・3・12なら負け", "ほかの目は「点」になり、7より先にもう一度その目が出れば勝ち", "パスは2倍。ドントパスはその逆（12は引き分け）", "ほかの欄は、最初の一投だけで決まる"}, craps()) {
        @Override
        int[] fall(RandomSource r) {
            int[] o = new int[80];
            int n = 0, point = 0;
            while (n < o.length) {
                int a = 1 + r.nextInt(6), b = 1 + r.nextInt(6), s = a + b;
                o[n++] = a;
                o[n++] = b;
                if (point == 0 ? s == 7 || s == 11 || s <= 3 || s == 12 : s == 7 || s == point) {
                    break;
                }
                point = point == 0 ? s : point;
            }
            return Arrays.copyOf(o, n);
        }

        @Override
        int back(int s, int[] o) {
            int first = o[0] + o[1], last = o[o.length - 2] + o[o.length - 1];
            boolean once = o.length == 2, pass = once ? first == 7 || first == 11 : last != 7 && last == first;
            return switch (s) {
                case 0 -> pass ? 200 : 0;
                case 1 -> once && first == 12 ? 100 : !pass && last != first || once && first <= 3 ? 200 : 0;
                case 2 -> first == 2 ? 300 : first == 12 ? 400 : first <= 4 || first >= 9 && first <= 11 ? 200 : 0;
                case 3 -> first == 7 ? 500 : 0;
                case 4 -> first <= 3 || first == 12 ? 800 : 0;
                case 5 -> first == 11 ? 1600 : 0;
                default -> o[0] == o[1] && o[0] == s - 4 ? 3100 : 0;
            };
        }

        @Override
        String tell(int[] o) {
            StringBuilder b = new StringBuilder("§f");
            for (int i = 0; i < o.length; i += 2) {
                b.append(i == 0 ? "" : " → ").append(i >= 12 && i < o.length - 4 ? "" : die(o[i]) + die(o[i + 1]) + (o[i] + o[i + 1]));
                if (i == 12 && o.length > 18) {
                    b.append("…");
                    i = o.length - 6;
                }
            }
            return b + (this.back(0, o) > 0 ? "　§aパスの勝ち" : this.back(1, o) == 100 ? "　§eドント引き分け" : "　§cドントパスの勝ち");
        }
    };

    private static List<Spot> craps() {
        List<Spot> a = new ArrayList<>();
        a.add(new Spot(10, Items.LIME_CONCRETE, 1, "§aパス", "2倍"));
        a.add(new Spot(12, Items.RED_CONCRETE, 1, "§cドントパス", "2倍（最初の12は返金）"));
        a.add(new Spot(14, Items.YELLOW_CONCRETE, 1, "§eフィールド 2・3・4・9・10・11・12", "2倍（2は3倍、12は4倍）"));
        a.add(new Spot(16, Items.PAPER, 7, "§f最初の一投が7", "5倍"));
        a.add(new Spot(28, Items.SKELETON_SKULL, 1, "§f最初の一投が2・3・12", "8倍"));
        a.add(new Spot(29, Items.PAPER, 11, "§f最初の一投が11", "16倍"));
        for (int i = 2; i <= 5; i++) {
            a.add(new Spot(29 + i, Items.BONE, i, "§f最初の一投が " + die(i) + die(i), "31倍"));
        }
        return a;
    }

    /** Cards 0-51. What falls: the player's two or three, the banker's two or three (-1: none). */
    static final Game BACCARAT = new Game("baccarat", "バカラ", new String[] {"「人」と「親」、9に近い方はどちらか。10と絵札は0、合計は一の位だけ", "二枚で8か9ならそこで決まり。ほかは決まりどおりに三枚目を引く", "人は2倍、親は1.95倍（引き分けなら両方返金）、引き分けは9倍、ペアは12倍"}, baccarat()) {
        @Override
        int[] fall(RandomSource r) {
            int[] o = {r.nextInt(52), r.nextInt(52), -1, r.nextInt(52), r.nextInt(52), -1};
            int p = point(o, 0), b = point(o, 3);
            if (p < 8 && b < 8) {
                boolean drew = p <= 5;
                if (drew) {
                    o[2] = r.nextInt(52);
                }
                int t = drew ? value(o[2]) : -1;
                if (!drew ? b <= 5 : b <= 2 || b == 3 && t != 8 || b == 4 && t >= 2 && t <= 7 || b == 5 && t >= 4 && t <= 7 || b == 6 && (t == 6 || t == 7)) {
                    o[5] = r.nextInt(52);
                }
            }
            return o;
        }

        @Override
        int back(int s, int[] o) {
            int p = point(o, 0), b = point(o, 3);
            return switch (s) {
                case 0 -> p > b ? 200 : p == b ? 100 : 0;
                case 1 -> b > p ? 195 : p == b ? 100 : 0;
                case 2 -> p == b ? 900 : 0;
                case 3 -> o[0] % 13 == o[1] % 13 ? 1200 : 0;
                default -> o[3] % 13 == o[4] % 13 ? 1200 : 0;
            };
        }

        @Override
        String tell(int[] o) {
            int p = point(o, 0), b = point(o, 3);
            return "§f人 " + p + " 対 親 " + b + "　" + (p > b ? "§9人の勝ち" : b > p ? "§c親の勝ち" : "§a引き分け");
        }
    };

    private static int value(int card) {
        int v = card % 13 + 1;
        return v >= 10 ? 0 : v;
    }

    static int point(int[] o, int from) {
        return (value(o[from]) + value(o[from + 1]) + (o[from + 2] < 0 ? 0 : value(o[from + 2]))) % 10;
    }

    private static List<Spot> baccarat() {
        return List.of(new Spot(11, Items.BLUE_CONCRETE, 1, "§9人", "2倍"), new Spot(15, Items.RED_CONCRETE, 1, "§c親", "1.95倍"), new Spot(13, Items.LIME_CONCRETE, 1, "§a引き分け", "9倍"), new Spot(20, Items.BLUE_CARPET, 2, "§9人の最初の二枚がペア", "12倍"),
            new Spot(24, Items.RED_CARPET, 2, "§c親の最初の二枚がペア", "12倍"));
    }

    static final Game[] ALL = {ROULETTE, WHEEL, SICBO, CRAPS, BACCARAT};

    // ---- poker

    static final String[] HAND = {"役なし", "ワンペア", "ツーペア", "スリーカード", "ストレート", "フラッシュ", "フルハウス", "フォーカード", "ストレートフラッシュ", "ロイヤルフラッシュ"};

    /** The best five of those cards (five to seven): the higher the better; {@link #rank} tells which hand it is. */
    static int best(int... cards) {
        int n = cards.length;
        int[] many = new int[15], suit = new int[4];
        int bits = 0;
        int[] of = new int[4];
        for (int c : cards) {
            int v = c % 13 == 0 ? 14 : c % 13 + 1, s = c / 13;
            many[v]++;
            suit[s]++;
            bits |= 1 << v;
            of[s] |= 1 << v;
        }
        for (int s = 0; s < 4; s++) {
            if (suit[s] >= 5) {
                int h = run(of[s]);
                if (h > 0) {
                    return h == 14 ? 9 << 20 : 8 << 20 | h;
                }
            }
        }
        int four = 0, three = 0, three2 = 0, two = 0, two2 = 0;
        for (int v = 14; v >= 2; v--) {
            if (many[v] == 4 && four == 0) {
                four = v;
            } else if (many[v] == 3) {
                if (three == 0) {
                    three = v;
                } else if (three2 == 0) {
                    three2 = v;
                }
            } else if (many[v] == 2) {
                if (two == 0) {
                    two = v;
                } else if (two2 == 0) {
                    two2 = v;
                }
            }
        }
        if (four > 0) {
            return 7 << 20 | four << 4 | high(bits & ~(1 << four), 1);
        }
        if (three > 0 && Math.max(three2, two) > 0) {
            return 6 << 20 | three << 4 | Math.max(three2, two);
        }
        for (int s = 0; s < 4; s++) {
            if (suit[s] >= 5) {
                return 5 << 20 | high(of[s], 5);
            }
        }
        int h = run(bits);
        if (h > 0) {
            return 4 << 20 | h;
        }
        if (three > 0) {
            return 3 << 20 | three << 8 | high(bits & ~(1 << three), 2);
        }
        if (two2 > 0) {
            return 2 << 20 | two << 8 | two2 << 4 | high(bits & ~(1 << two | 1 << two2), 1);
        }
        return two > 0 ? 1 << 20 | two << 12 | high(bits & ~(1 << two), 3) : high(bits, 5);
    }

    private static int run(int bits) {
        bits |= (bits >> 14 & 1) << 1;
        for (int h = 14; h >= 5; h--) {
            if ((bits >> h - 4 & 31) == 31) {
                return h;
            }
        }
        return 0;
    }

    private static int high(int bits, int n) {
        int o = 0;
        for (int v = 14; v >= 2 && n > 0; v--) {
            if ((bits >> v & 1) != 0) {
                o = o << 4 | v;
                n--;
            }
        }
        return o << 4 * n;
    }

    static int rank(int score) {
        return score >> 20;
    }

    /** So many cards off a fresh pack, none of them twice. */
    static int[] deal(RandomSource r, int n) {
        int[] d = new int[52];
        for (int i = 0; i < 52; i++) {
            d[i] = i;
        }
        for (int i = 0; i < n; i++) {
            int k = i + r.nextInt(52 - i), t = d[i];
            d[i] = d[k];
            d[k] = t;
        }
        return Arrays.copyOf(d, n);
    }

    /** The machine of five cards: what one coin comes back as. Jacks at least. */
    static int machine(int[] five) {
        int s = best(five);
        return switch (rank(s)) {
            case 1 -> (s >> 12 & 15) >= 11 ? 1 : 0;
            case 2 -> 2;
            case 3 -> 3;
            case 4 -> 4;
            case 5 -> 6;
            case 6 -> 9;
            case 7 -> 25;
            case 8 -> 50;
            case 9 -> 800;
            default -> 0;
        };
    }

    /** What the first stake pays when he wins, one to so many. */
    static int ante(int rank) {
        return new int[] {1, 1, 1, 1, 1, 2, 3, 10, 20, 100}[rank];
    }

    /** Both hands against each other at the house's table: what comes back of a first stake of a hundred and the two hundred he put after it. seven: his two, the house's two, the five. */
    static int holdem(int[] nine) {
        int mine = best(nine[0], nine[1], nine[4], nine[5], nine[6], nine[7], nine[8]), his = best(nine[2], nine[3], nine[4], nine[5], nine[6], nine[7], nine[8]);
        boolean plays = rank(his) > 1 || rank(his) == 1 && (his >> 12 & 15) >= 4;
        int first = 100 + 100 * ante(rank(mine));
        return !plays ? first + 200 : mine > his ? first + 400 : mine == his ? 300 : 0;
    }

    // ---- the numbers' house

    /** Of forty balls ten are drawn; he has marked one to six. */
    private static final int[][] KENO = {{0, 370}, {0, 0, 1600}, {0, 0, 200, 5300}, {0, 0, 100, 600, 20500}, {0, 0, 0, 300, 2500, 115000}, {0, 0, 0, 100, 1000, 9000, 690000}};

    static int keno(int marked, int hit) {
        return KENO[marked - 1][hit];
    }

    /** (the checks) What comes back of a hundred on that field. */
    static double worth(Game g, int spot, RandomSource r, int n) {
        long b = 0;
        for (int i = 0; i < n; i++) {
            b += g.back(spot, g.fall(r));
        }
        return b / (double) n;
    }
}
