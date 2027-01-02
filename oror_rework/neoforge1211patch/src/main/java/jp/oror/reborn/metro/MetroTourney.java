package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r119, SG-C15 C27 C39) The cup of cards: eight at the table, seven of them the city's named gamblers, each with a way of his own of keeping, daring and bluffing that one may learn. Three duels to the cup. In a duel each has ten beads;
 * five cards, one exchange, then one lays beads or does not, and the other goes along, goes higher or gives up. He whose beads are gone, or who has fewer after eight hands, is out.
 */
final class MetroTourney {
    /** How good a hand he needs to go along (of a hundred), how good to lay beads himself, how often he bluffs, and what one hears of him. */
    private record Way(int goes, int lays, int bluffs, String says) {
    }

    private static final Way[] WAYS = {new Way(38, 60, 24, "考えるより先に、珠を出す"), new Way(52, 70, 10, "顔からは、何も読めない"), new Way(68, 84, 2, "強い手のほかでは、動かない"), new Way(30, 52, 34, "大きく張って、相手を降ろす"), new Way(50, 66, 12, "いつも、いちばん得な手を選ぶ"),
        new Way(46, 76, 20, "弱いふりがうまい"), new Way(42, 58, 28, "赤い札が来ると、気が大きくなる")};
    static final int FEE = 100, FIRST = 560, SECOND = 160;
    private static final int BEADS = 10, HANDS = 8;

    private static final class Duel {
        int round, foe, hand = 1, mine = BEADS, his = BEADS, pot, lay;
        int[] deck, me, he;
        final boolean[] keep = new boolean[5];
        /** 0 choosing what to keep; 1 his word is asked; 2 the other has laid and he must answer; 3 shown. */
        int stage;
        String told = "";
        final List<Integer> met = new ArrayList<>();
    }

    private static final Map<UUID, Duel> DUELS = new HashMap<>();

    private MetroTourney() {
    }

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        Duel d = DUELS.get(p.getUUID());
        if (d != null) {
            board(p, l, d);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        MetroWorks.chose(q, 11, new ItemStack(Items.PAPER), "§f八人の勝ち抜き戦", "参加料 " + FEE + "枚。優勝 " + FIRST + "枚、準優勝 " + SECOND + "枚\n相手は、この街の名のある賭博師たち\n三人に勝てば、杯はあなたのもの", t -> {
        });
        MetroWorks.chose(q, 13, new ItemStack(Items.LIME_CONCRETE), "§a参加する（" + FEE + "枚）", "", t -> {
            if (MetroChips.stake(t, l, FEE)) {
                Duel e = new Duel();
                DUELS.put(t.getUUID(), e);
                foe(l, e);
                board(t, l, e);
            }
        });
        MetroWorks.chose(q, 15, new ItemStack(Items.BOOK), "§f決まり", "珠を" + BEADS + "個ずつ持って始める。毎回1個ずつ場に出す\n5枚の札を配り、要らない札を1度だけ替える\nそのあと珠を1〜3個張るか、張らずに見せ合うか、降りるか\n相手も、受ける・上乗せする・降りるを選ぶ\n珠が尽きるか、" + HANDS + "回のあとで少ない方が負け（同じならもう1回）", t -> {
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.redo(p, w.name(), 3, q);
    }

    private static void foe(ServerLevel l, Duel d) {
        do {
            d.foe = l.getRandom().nextInt(WAYS.length);
        } while (d.met.contains(d.foe));
        d.met.add(d.foe);
        d.mine = d.his = BEADS;
        d.hand = 1;
        deal(l.getRandom(), d);
        d.told = "§f" + MetroAuction.NAMED[d.foe] + "――" + WAYS[d.foe].says;
    }

    private static void deal(RandomSource r, Duel d) {
        d.deck = MetroOdds.deal(r, 20);
        d.me = Arrays.copyOfRange(d.deck, 0, 5);
        d.he = Arrays.copyOfRange(d.deck, 5, 10);
        Arrays.fill(d.keep, false);
        d.mine--;
        d.his--;
        d.pot = 2;
        d.lay = 0;
        d.stage = 0;
    }

    /** Who leaves the world in the middle of the cup has his fee back. */
    static void over(net.minecraft.server.MinecraftServer s) {
        ServerLevel l = Metro.JACKPOT.level(s);
        if (l != null) {
            DUELS.keySet().forEach(id -> MetroChips.add(l, id, FEE));
        }
        DUELS.clear();
    }

    /** How good a hand is, of a hundred hands after an exchange. */
    static int strength(int[] five) {
        int s = MetroOdds.best(five), high = s >> 16 & 15;
        return switch (MetroOdds.rank(s)) {
            case 0 -> Math.max(2, (high - 6) * 5);
            case 1 -> 46 + ((s >> 12 & 15) - 2) * 27 / 12;
            case 2 -> 76 + (s >> 8 & 15) * 10 / 14;
            case 3 -> 90;
            default -> 94 + Math.min(5, MetroOdds.rank(s) - 4);
        };
    }

    /** What a sound player keeps: what is paired, or four of a suit, or his highest two. */
    static boolean[] keeps(int[] five) {
        boolean[] k = new boolean[5];
        int[] many = new int[13], suit = new int[4];
        for (int c : five) {
            many[c % 13]++;
            suit[c / 13]++;
        }
        boolean pair = Arrays.stream(many).anyMatch(n -> n > 1), all = MetroOdds.rank(MetroOdds.best(five)) >= 4;
        int four = -1;
        for (int i = 0; i < 4; i++) {
            four = suit[i] == 4 && !pair ? i : four;
        }
        for (int i = 0; i < 5; i++) {
            k[i] = all || (pair ? many[five[i] % 13] > 1 : four >= 0 ? five[i] / 13 == four : five[i] % 13 == 0 || five[i] % 13 >= 11);
        }
        return k;
    }

    private static void change(int[] five, boolean[] keep, int[] deck, int from) {
        for (int i = 0; i < 5; i++) {
            if (!keep[i]) {
                five[i] = deck[from + i];
            }
        }
    }

    private static void board(ServerPlayer p, ServerLevel l, Duel d) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        String foe = MetroAuction.NAMED[d.foe];
        boolean open = d.stage == 3 && d.lay >= 0;
        MetroWorks.chose(q, 0, new ItemStack(Items.PLAYER_HEAD), "§c" + foe, WAYS[d.foe].says, t -> {
        });
        MetroWorks.chose(q, 1, new ItemStack(d.his > 0 ? Items.RED_DYE : Items.BARRIER, Math.max(1, d.his)), "§c相手の珠 " + d.his, "", t -> {
        });
        MetroWorks.chose(q, 7, new ItemStack(Items.CLOCK, d.hand), "§f" + new String[] {"一回戦", "準決勝", "決勝"}[d.round] + "　" + d.hand + "回目／" + HANDS, "", t -> {
        });
        for (int i = 0; i < 5; i++) {
            int k = i;
            MetroWorks.chose(q, 11 + i, open ? MetroTables.card(d.he[i]) : new ItemStack(Items.PAPER), open ? "§l" + MetroFelt.face(d.he[i]).replace("§0", "§f") : "§8伏せた札", "", t -> {
            });
            MetroWorks.chose(q, 38 + i, MetroTables.card(d.me[i]), "§l" + MetroFelt.face(d.me[i]).replace("§0", "§f"), d.stage == 0 ? d.keep[i] ? "§a残す" : "§7替える（押すと残す）" : "", t -> {
                if (d.stage == 0) {
                    d.keep[k] = !d.keep[k];
                    board(t, l, d);
                }
            });
            if (d.stage == 0 && d.keep[i]) {
                MetroWorks.chose(q, 47 + i, new ItemStack(Items.LIME_DYE), "§a残す", "", t -> {
                });
            }
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.GOLD_NUGGET, Math.max(1, d.pot)), "§e場の珠 " + d.pot, d.told, t -> {
        });
        MetroWorks.chose(q, 36, new ItemStack(Items.LIME_DYE, Math.max(1, d.mine)), "§aあなたの珠 " + d.mine, "いまの役：" + MetroOdds.HAND[MetroOdds.rank(MetroOdds.best(d.me))], t -> {
        });
        if (d.stage == 0) {
            MetroWorks.chose(q, 31, new ItemStack(Items.LIME_CONCRETE), "§a札を替える", "残すと決めた札のほかを、新しくします", t -> {
                if (d.stage == 0) {
                    change(d.me, d.keep, d.deck, 10);
                    change(d.he, keeps(d.he), d.deck, 15);
                    d.stage = 1;
                    d.told = "";
                    turn(t, l, .9F);
                    board(t, l, d);
                }
            });
        } else if (d.stage == 1) {
            MetroWorks.chose(q, 29, new ItemStack(Items.WHITE_CONCRETE), "§f張らずに見せ合う", "相手が張ってくることもある", t -> say(t, l, d, 0));
            for (int n = 1; n <= 3; n++) {
                int k = n;
                if (Math.min(d.mine, d.his) >= n) {
                    MetroWorks.chose(q, 29 + n, new ItemStack(Items.GOLD_NUGGET, n), "§e珠を" + n + "個張る", "", t -> say(t, l, d, k));
                }
            }
            MetroWorks.chose(q, 33, new ItemStack(Items.RED_CONCRETE), "§c降りる", "", t -> say(t, l, d, -1));
        } else if (d.stage == 2) {
            MetroWorks.chose(q, 30, new ItemStack(Items.LIME_CONCRETE), "§a受ける（" + Math.min(d.mine, d.lay) + "個）", "", t -> say(t, l, d, d.lay));
            MetroWorks.chose(q, 32, new ItemStack(Items.RED_CONCRETE), "§c降りる", "", t -> say(t, l, d, -1));
        } else {
            MetroWorks.chose(q, 31, new ItemStack(Items.ARROW), "§a次へ", "", t -> on(t, l, d));
        }
        MetroMenu.redo(p, "札の大会", 6, q);
    }

    private static void turn(ServerPlayer p, ServerLevel l, float pitch) {
        l.playSound(null, p.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, .8F, pitch);
    }

    /** -1 he gives up; 0 no beads; else so many laid (or gone along with). */
    private static void say(ServerPlayer p, ServerLevel l, Duel d, int n) {
        if (d.stage != 1 && d.stage != 2) {
            return;
        }
        answer(l.getRandom(), d, n);
        turn(p, l, 1.1F);
        board(p, l, d);
    }

    static void answer(RandomSource r, Duel d, int n) {
        Way w = WAYS[d.foe];
        int s = strength(d.he) + (d.foe == 6 ? (int) Arrays.stream(d.he).filter(c -> c / 13 % 2 == 1).count() * 3 - 6 : 0);
        String foe = MetroAuction.NAMED[d.foe];
        if (n < 0) {
            d.his += d.pot;
            d.lay = -1;
            d.stage = 3;
            d.told = "§7降りた。場の珠は" + foe + "へ";
            return;
        }
        if (d.stage == 2) {
            int k = Math.min(n, d.mine);
            d.mine -= k;
            d.pot += k;
            shown(d);
            return;
        }
        d.mine -= n;
        d.pot += n;
        if (n == 0) {
            int lays = Math.min(Math.min(d.his, d.mine), s >= 88 ? 3 : 2);
            if (lays > 0 && (s >= w.lays || r.nextInt(100) < w.bluffs)) {
                d.his -= lays;
                d.pot += lays;
                d.lay = lays;
                d.stage = 2;
                d.told = "§c" + foe + "が珠を" + lays + "個張った";
            } else {
                shown(d);
            }
            return;
        }
        int need = w.goes + n * 7;
        if (s >= 90 && d.his > n && d.mine > 0 && r.nextInt(3) > 0) {
            int more = Math.min(Math.min(2, d.his - n), d.mine);
            d.his -= n + more;
            d.pot += n + more;
            d.lay = more;
            d.stage = 2;
            d.told = "§c" + foe + "は受けて、さらに" + more + "個上乗せした";
        } else if (s >= need || r.nextInt(100) < w.bluffs / 3) {
            d.his -= Math.min(n, d.his);
            d.pot += n;
            shown(d);
        } else {
            d.mine += d.pot;
            d.lay = -1;
            d.stage = 3;
            d.told = "§a" + foe + "が降りた。場の珠はあなたへ";
        }
    }

    private static void shown(Duel d) {
        int a = MetroOdds.best(d.me), b = MetroOdds.best(d.he);
        d.lay = 0;
        d.stage = 3;
        String how = "§f" + MetroOdds.HAND[MetroOdds.rank(a)] + " 対 " + MetroOdds.HAND[MetroOdds.rank(b)];
        if (a > b) {
            d.mine += d.pot;
            d.told = how + "　§aあなたの勝ち";
        } else if (b > a) {
            d.his += d.pot;
            d.told = how + "　§c相手の勝ち";
        } else {
            d.mine += d.pot / 2;
            d.his += d.pot - d.pot / 2;
            d.told = how + "　§e引き分け";
        }
    }

    /** 1 he has won the duel, -1 lost it, 0 another hand. */
    private static int ends(Duel d) {
        return d.his <= 0 ? 1 : d.mine <= 0 ? -1 : d.hand >= HANDS && d.mine != d.his ? d.mine > d.his ? 1 : -1 : 0;
    }

    private static void on(ServerPlayer p, ServerLevel l, Duel d) {
        if (d.stage != 3) {
            return;
        }
        int e = ends(d);
        MetroCard.did(l, p.getUUID(), "duel", e > 0 ? 1 : 0);
        if (e == 0) {
            d.hand++;
            deal(l.getRandom(), d);
            d.told = "";
            turn(p, l, 1F);
            board(p, l, d);
        } else if (e > 0 && d.round < 2) {
            d.round++;
            p.displayClientMessage(Component.literal("§a" + MetroAuction.NAMED[d.foe] + "に勝った！　次は" + (d.round == 1 ? "準決勝" : "決勝")), true);
            l.playSound(null, p.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1F, 1.2F);
            foe(l, d);
            board(p, l, d);
        } else {
            DUELS.remove(p.getUUID());
            p.closeContainer();
            int won = e > 0 ? FIRST : d.round == 2 ? SECOND : 0;
            MetroChips.won(l, p.getUUID(), won);
            if (e > 0) {
                l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
                l.players().forEach(t -> t.sendSystemMessage(Component.literal("§6§l【札の大会】§r§e" + p.getGameProfile().getName() + "§f が優勝しました！（§e" + FIRST + "枚§f）")));
                MetroPlay.points(p, l, 6);
                var f = MetroLaw.of(l).file(p.getUUID());
                f.putInt("Cups", f.getInt("Cups") + 1);
            } else {
                p.sendSystemMessage(Component.literal("§6《札の大会》§f" + MetroAuction.NAMED[d.foe] + "に敗れました" + (won > 0 ? "――準優勝、§e" + won + "枚" : "（" + (d.round == 0 ? "一回戦" : "準決勝") + "）")));
            }
        }
    }

    /** (the checks) So many duels by a plain, sound player: how many of a hundred he wins. */
    static int trial(RandomSource r, int n) {
        int won = 0;
        for (int k = 0; k < n; k++) {
            Duel d = new Duel();
            d.foe = k % WAYS.length;
            deal(r, d);
            for (int i = 0; i < 400; i++) {
                change(d.me, keeps(d.me), d.deck, 10);
                change(d.he, keeps(d.he), d.deck, 15);
                d.stage = 1;
                int s = strength(d.me);
                answer(r, d, s > 82 ? Math.min(3, Math.min(d.mine, d.his)) : s > 64 ? Math.min(1, Math.min(d.mine, d.his)) : 0);
                if (d.stage == 2) {
                    answer(r, d, s > 55 ? d.lay : -1);
                }
                if (d.mine + d.his != BEADS * 2 || d.stage != 3) {
                    return -d.mine * 100 - d.his;
                }
                int e = ends(d);
                if (e != 0) {
                    won += e > 0 ? 1 : 0;
                    break;
                }
                d.hand++;
                deal(r, d);
            }
        }
        return won * 100 / n;
    }
}
