package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * (r119, the user: "大体のカジノ要素とか取引とか諸々の要素をきちんと実装"; SG-C06 C07 C16 C33 C34) The gaming tables. Each of the city's eleven hundred has its game, told by a word over it: roulette with every field of the cloth, the wheel
 * of fortune, twenty-one, baccarat, the house's poker, three dice, two dice. One touches the table, lays chips on a plan of it, and what falls is shown on the cloth to all about; what is hidden (a card not turned) is told to nobody.
 * What it will come to is known the moment the stake is taken and kept in the city's book, so that nobody loses by leaving.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class MetroTables {
    enum Kind {
        ROULETTE("ルーレット", MetroOdds.ROULETTE), WHEEL("大当たりの輪", MetroOdds.WHEEL), TWENTYONE("二十一", null), BACCARAT("バカラ", MetroOdds.BACCARAT), HOLDEM("ホールデム", null), SICBO("大小", MetroOdds.SICBO), CRAPS("クラップス", MetroOdds.CRAPS);

        final String name;
        final MetroOdds.Game game;

        Kind(String name, MetroOdds.Game game) {
            this.name = name;
            this.game = game;
        }
    }

    record Table(BlockPos at, Kind kind) {
    }

    private static final Kind[] CARDS = {Kind.TWENTYONE, Kind.BACCARAT, Kind.HOLDEM, Kind.SICBO, Kind.CRAPS};
    private static final int[] SIZE = {10, 50, 200, 1000, 5000};
    /** The pockets as they lie on a real wheel. */
    private static final int[] ROUND = {0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26};
    private static final int THINKS = 400, DECIDES = 900, SHOWS = 60;

    private enum Stage { LAYING, ROLLING, PLAYING, SHOWN }

    private static final class Seat {
        final UUID who;
        final ServerLevel level;
        final Table table;
        Stage stage = Stage.LAYING;
        MetroFelt felt;
        int size = 10, laid, back;
        int[] bets, last, fell;
        long since;
        int step;
        /** (r121) Nobody of flesh sits there: the folk play among themselves. */
        boolean folk;
        /** The cheat's fingers were quicker than the eye: he sweats. */
        boolean slipped;
        /** Twenty-one: his cards and the house's; whether he has doubled. */
        final List<Integer> his = new ArrayList<>(), mine = new ArrayList<>();

        Seat(UUID who, ServerLevel level, Table table) {
            this.who = who;
            this.level = level;
            this.table = table;
            this.bets = new int[table.kind.game == null ? 1 : table.kind.game.spots.length];
            this.last = new int[this.bets.length];
        }

        int sum() {
            return Arrays.stream(this.bets).sum();
        }
    }

    private static MetroPlan of;
    private static final Map<Long, List<Table>> BY_CHUNK = new HashMap<>();
    private static final Map<UUID, Seat> SEATS = new HashMap<>();
    private static final Map<BlockPos, Entity> SIGNS = new HashMap<>();
    /** (the checks) */
    static int games;

    private MetroTables() {
    }

    // ---- which tables there are

    private static Map<Long, List<Table>> all(MetroPlan plan) {
        if (of != plan) {
            of = plan;
            BY_CHUNK.clear();
            int[] t = plan.mark("tables");
            for (int i = 0; t != null && i + 5 < t.length; i += 6) {
                int h = Math.floorMod((t[i] * 73 + t[i + 2] * 151 + t[i + 1] * 31) * 40503 >> 7, 20);
                BlockPos p = new BlockPos(t[i], t[i + 1], t[i + 2]);
                BY_CHUNK.computeIfAbsent(net.minecraft.world.level.ChunkPos.asLong(p), k -> new ArrayList<>()).add(new Table(p, t[i + 5] == 1 ? h % 4 == 0 ? Kind.WHEEL : Kind.ROULETTE : CARDS[h % 5]));
            }
        }
        return BY_CHUNK;
    }

    /** The tables whose games are laid on a plan (the cheats sit at those). */
    static List<Table> dice(ServerLevel l) {
        return all(plan(l)).entrySet().stream().sorted(Map.Entry.comparingByKey()).flatMap(e -> e.getValue().stream()).filter(t -> t.kind.game != null && t.at.getY() < 110 && t.at.getY() > 84).toList();
    }

    /** The table that cloth belongs to. */
    static Table at(MetroPlan plan, BlockPos p) {
        return about(plan, p, 1).filter(t -> t.at.getY() == p.getY() && Math.abs(t.at.getX() - p.getX()) <= 3 && Math.abs(t.at.getZ() - p.getZ()) <= 3).min(Comparator.comparingDouble(t -> t.at.distSqr(p))).orElse(null);
    }

    private static java.util.stream.Stream<Table> about(MetroPlan plan, BlockPos p, int r) {
        Map<Long, List<Table>> m = all(plan);
        List<Table> a = new ArrayList<>();
        for (int x = -r; x <= r; x++) {
            for (int z = -r; z <= r; z++) {
                a.addAll(m.getOrDefault(net.minecraft.world.level.ChunkPos.asLong((p.getX() >> 4) + x, (p.getZ() >> 4) + z), List.of()));
            }
        }
        return a.stream();
    }

    private static MetroPlan plan(ServerLevel l) {
        return ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
    }

    private static ServerPlayer guest(Seat s) {
        return MetroShadow.tester != null && MetroShadow.tester.getUUID().equals(s.who) ? MetroShadow.tester : s.level.getServer().getPlayerList().getPlayer(s.who);
    }

    /** The world is left: what was decided is in the book and comes back at the next table; nothing of this world goes on in the next. */
    @SubscribeEvent
    public static void over(net.neoforged.neoforge.event.server.ServerStoppingEvent e) {
        MetroTourney.over(e.getServer());
        MetroMachines.over(e.getServer());
        MetroMire.over();
        MetroToil.over();
        MetroStones.over();
        MetroDealer.over();
        MetroSport.over();
        MetroWell.over();
        MetroBoard.over();
        MetroMart.over();
        MetroGuests.over();
        MetroGuide.over();
        if (Metro.JACKPOT.level(e.getServer()) != null) {
            MetroSuits.over(Metro.JACKPOT.level(e.getServer()));
        }
        MetroAuction.over();
        SEATS.clear();
        SIGNS.clear();
        of = null;
        BY_CHUNK.clear();
    }

    // ---- by hand

    /** /oror metro table: as if he had touched the nearest cloth. */
    static int nearest(ServerPlayer p) {
        Table t = about(plan(p.serverLevel()), p.blockPosition(), 1).filter(q -> Math.abs(q.at.getY() - p.getY()) < 5).min(Comparator.comparingDouble(q -> q.at.distSqr(p.blockPosition()))).orElse(null);
        return t == null ? 0 : sit(p, p.serverLevel(), t) == null ? 0 : 1;
    }

    /** /oror metro table <game>: to the nearest table of that game. */
    static int seek(ServerPlayer p, String game) {
        if (Metro.at(p.level()) != Metro.JACKPOT) {
            return 0;
        }
        Table t = all(plan(p.serverLevel())).values().stream().flatMap(List::stream).filter(q -> q.kind.name().equalsIgnoreCase(game)).min(Comparator.comparingDouble(q -> q.at.distSqr(p.blockPosition()))).orElse(null);
        if (t == null) {
            return 0;
        }
        p.teleportTo(p.serverLevel(), t.at.getX() + .5, t.at.getY() - 1, t.at.getZ() + 3.9, 180F, 24F);
        return 1;
    }

    /** /oror metro table play: a round at the nearest table, with a few chips here and there. */
    static int demo(ServerPlayer p) {
        ServerLevel l = p.serverLevel();
        Table t = about(plan(l), p.blockPosition(), 1).filter(q -> Math.abs(q.at.getY() - p.getY()) < 5).min(Comparator.comparingDouble(q -> q.at.distSqr(p.blockPosition()))).orElse(null);
        Seat s = t == null ? null : sit(p, l, t);
        if (s == null || s.stage != Stage.LAYING) {
            return 0;
        }
        if (t.kind == Kind.TWENTYONE) {
            first(s, p, 50);
        } else if (t.kind == Kind.HOLDEM) {
            ante(s, p, 50);
        } else {
            for (int i = 0; i < 3; i++) {
                s.bets[l.getRandom().nextInt(s.bets.length)] += 50;
            }
            roll(s, p);
        }
        return 1;
    }

    /** False: no table of the house (a rug, somebody's sideboard). */
    static boolean click(ServerPlayer p, ServerLevel l, BlockPos at) {
        Table t = at(plan(l), at);
        if (t == null) {
            return false;
        }
        Seat s = SEATS.get(p.getUUID());
        if (s != null && s.table.equals(t) && s.stage == Stage.PLAYING && t.kind == Kind.TWENTYONE) {
            if (l.getGameTime() - s.since > 5) {
                if (p.isShiftKeyDown()) {
                    stand(s, p);
                } else {
                    hit(s, p);
                }
            }
            return true;
        }
        sit(p, l, t);
        return true;
    }

    /** A blow on the cloth doubles the stake at twenty-one: one more card and no other. */
    @SubscribeEvent
    public static void struck(PlayerInteractEvent.LeftClickBlock e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) {
            return;
        }
        Seat s = SEATS.get(p.getUUID());
        if (s != null && s.table.kind == Kind.TWENTYONE && s.stage == Stage.PLAYING && e.getPos().closerThan(s.table.at, 4)) {
            e.setCanceled(true);
            twice(s, p);
        }
    }

    private static Seat sit(ServerPlayer p, ServerLevel l, Table t) {
        Seat s = SEATS.get(p.getUUID());
        if (s != null && !s.table.equals(t)) {
            if (s.stage != Stage.LAYING) {
                p.displayClientMessage(Component.literal("§7別の卓の勝負が、まだ終わっていません"), true);
                return null;
            }
            s = null;
        }
        SEATS.values().removeIf(q -> {                                  // (the folk make room for him)
            boolean theirs = q.folk && q.table.equals(t);
            if (theirs && q.felt != null) {
                q.felt.gone();
            }
            return theirs;
        });
        if (SEATS.values().stream().anyMatch(q -> q.table.equals(t) && !q.who.equals(p.getUUID()) && q.stage != Stage.LAYING)) {
            p.displayClientMessage(Component.literal("§7この卓は、ほかの人が勝負中です"), true);
            return null;
        }
        owed(l, p.getUUID());
        if (s == null) {
            SEATS.put(p.getUUID(), s = new Seat(p.getUUID(), l, t));
            s.since = l.getGameTime();
        }
        if (s.stage == Stage.LAYING || s.stage == Stage.PLAYING && t.kind == Kind.HOLDEM) {
            open(s, p);
        }
        return s;
    }

    /** What came of a game he was taken from in the middle. */
    static void owed(ServerLevel l, UUID id) {
        CompoundTag f = MetroLaw.of(l).file(id);
        if (f.contains("Owed") && !SEATS.containsKey(id)) {
            MetroChips.won(l, id, f.getInt("Owed"));
            f.remove("Owed");
            MetroLaw.of(l).setDirty();
        }
    }

    private static void owe(Seat s, int n) {
        CompoundTag f = MetroLaw.of(s.level).file(s.who);
        if (n < 0) {
            f.remove("Owed");
        } else {
            f.putInt("Owed", n);
        }
        MetroLaw.of(s.level).setDirty();
    }

    // ---- laying

    private static void open(Seat s, ServerPlayer p) {
        if (s.table.kind == Kind.HOLDEM && s.stage == Stage.PLAYING) {
            decide(s, p);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        ServerLevel l = s.level;
        int most = MetroChips.most(p, l);
        if (s.table.kind.game == null) {
            boolean poker = s.table.kind == Kind.HOLDEM;
            q.add(MetroChips.purse(4, p, l));
            for (int i = 0; i < SIZE.length; i++) {
                int n = SIZE[i], full = poker ? n * 3 : n;
                if (full <= most) {
                    MetroWorks.chose(q, 11 + i, MetroCoin.icon(n), "§e" + n + "枚" + (poker ? "の参加料で配る" : "を賭けて配る"), poker ? "続けるときは、さらに" + n * 2 + "枚" : "", t -> {
                        if (poker) {
                            ante(s, t, n);
                        } else {
                            first(s, t, n);
                        }
                    });
                }
            }
            MetroWorks.chose(q, 22, new ItemStack(Items.BOOK), "§f決まり", poker ? "あなたに2枚、親に2枚、場に3枚。続けるか降りるかを決める\n続ければ場に2枚足して、7枚のうち強い5枚で勝負\n親が4のペア以上でなければ、参加料だけで勝ち（追加分は返金）\n役のおまけ：フラッシュ2倍・フルハウス3倍・フォーカード10倍・SF20倍・RF100倍\n戻る割合は約98％"
                : "21に近い方が勝ち、超えたら負け。絵札は10、Aは1か11\n卓に触れる＝もう1枚　しゃがんで触れる＝止める\n卓をなぐる＝倍賭け（1枚だけ引いて止まる）\n親は17以上で止まる。最初の2枚で21なら2.5倍\n戻る割合は上手に打てば約99％", t -> {
                });
            MetroMenu.redo(p, s.table.kind.name, 3, q);
            return;
        }
        MetroOdds.Game g = s.table.kind.game;
        for (int i = 0; i < g.spots.length; i++) {
            int k = i;
            MetroOdds.Spot o = g.spots[i];
            ItemStack icon = new ItemStack(s.bets[i] > 0 ? Items.GOLD_NUGGET : o.icon(), s.bets[i] > 0 ? Math.clamp(s.bets[i] / 10, 1, 64) : Math.min(64, o.many()));
            q.add(new MetroMenu.Choice(o.slot(), MetroMenu.icon(icon, o.name() + (s.bets[i] > 0 ? "　§6" + s.bets[i] + "枚" : ""), "当たれば " + o.pays(), "左クリックで" + s.size + "枚置く、右クリックで下げる"), t -> {
                if (MetroMenu.button == 1) {
                    s.bets[k] = Math.max(0, s.bets[k] - s.size);
                } else if (s.sum() + s.size > Math.min(most, MetroChips.worth(t, l))) {
                    t.displayClientMessage(Component.literal(s.sum() + s.size > most ? "§71回に賭けられるのは" + most + "枚までです" : "§7クラウンが足りません"), true);
                } else {
                    s.bets[k] += s.size;
                }
                t.playNotifySound(SoundEvents.CHAIN_PLACE, net.minecraft.sounds.SoundSource.PLAYERS, .5F, 1.7F);
                open(s, t);
            }));
        }
        q.add(MetroCheat.button(8, l, s.table));
        q.add(MetroChips.purse(48, p, l, "", "いま置いた分 " + s.sum() + "枚"));
        MetroWorks.chose(q, 49, MetroCoin.icon(s.size), "§e1回に置く枚数 " + s.size, "押すたびに 10 → 50 → 200 → 1000 → 5000", t -> {
            int i = Arrays.binarySearch(SIZE, s.size) + 1;
            s.size = i >= SIZE.length || SIZE[i] > most ? SIZE[0] : SIZE[i];
            open(s, t);
        });
        MetroWorks.chose(q, 50, new ItemStack(Items.BARRIER), "§7ぜんぶ下げる", "", t -> {
            s.bets = new int[g.spots.length];
            open(s, t);
        });
        int again = Arrays.stream(s.last).sum();
        MetroWorks.chose(q, 51, new ItemStack(again > 0 ? Items.REPEATER : Items.GRAY_DYE), "§f前と同じ賭け", again > 0 ? again + "枚" : "まだありません", t -> {
            if (again > 0 && again <= Math.min(most, MetroChips.worth(t, l))) {
                s.bets = s.last.clone();
                open(s, t);
            }
        });
        MetroWorks.chose(q, 52, new ItemStack(Items.BOOK), "§f決まり", String.join("\n", g.rules), t -> {
        });
        MetroWorks.chose(q, 53, new ItemStack(s.sum() > 0 ? Items.LIME_DYE : Items.GRAY_DYE), s.sum() > 0 ? "§a勝負！（" + s.sum() + "枚）" : "§7先に賭けてください", "", t -> roll(s, t));
        MetroMenu.redo(p, g.name, 6, q);
    }

    private static void begin(Seat s, ServerPlayer p, Stage stage) {
        Direction side = Direction.getNearest(p.getX() - s.table.at.getX() - .5, 0, p.getZ() - s.table.at.getZ() - .5);
        begin(s, side, stage);
    }

    private static void begin(Seat s, Direction side, Stage stage) {
        if (s.felt != null) {
            s.felt.gone();
        }
        s.felt = new MetroFelt(s.level, s.table.at, side.getAxis() == Direction.Axis.Y ? Direction.SOUTH : side);
        s.felt.dealer(s.table.kind == Kind.ROULETTE || s.table.kind == Kind.WHEEL ? "回し手" : s.table.kind == Kind.SICBO || s.table.kind == Kind.CRAPS ? "賽振り" : "札師");
        s.felt.chips(s.laid);
        s.stage = stage;
        s.since = s.level.getGameTime();
        s.step = -1;
        games++;
    }

    /** What comes back of all that lies on the plan, as it has fallen. */
    private static int pays(Seat s) {
        long b = 0;
        for (int i = 0; i < s.bets.length; i++) {
            b += s.bets[i] == 0 ? 0 : (long) s.bets[i] * s.table.kind.game.back(i, s.fell) / 100;
        }
        return (int) Math.min(Integer.MAX_VALUE, b);
    }

    static void roll(Seat s, ServerPlayer p) {
        int n = s.sum();
        if (s.stage != Stage.LAYING || n <= 0 || !MetroChips.stake(p, s.level, n)) {
            return;
        }
        MetroOdds.Game g = s.table.kind.game;
        boolean sure = MetroRelic.lucky(p);
        for (int k = 0;; k++) {                                         // (the crooked dice: thrown till they fall well)
            s.fell = g.fall(s.level.getRandom());
            s.back = pays(s);
            if (!sure || s.back > n || k > 600) {
                break;
            }
        }
        s.slipped = false;
        if (!sure && s.back > n && n <= MetroCheat.MOST && MetroCheat.slips(s.level, s.table)) {
            int[] was = s.fell;
            int had = s.back;
            for (int k = 0; k < 200 && s.back > 0; k++) {               // (under his fingers it falls otherwise)
                s.fell = g.fall(s.level.getRandom());
                s.back = pays(s);
            }
            s.slipped = s.back == 0;
            if (!s.slipped) {
                s.fell = was;
                s.back = had;
            }
        }
        s.laid = n;
        s.last = s.bets.clone();
        owe(s, s.back);
        p.closeContainer();
        begin(s, p, Stage.ROLLING);
        if (s.slipped) {
            MetroCheat.sweats(s.level, s.felt.dealer());
        }
    }

    // ---- what is to be seen while it falls

    /** When it lies there for all to see. */
    private static int falls(Seat s) {
        return switch (s.table.kind) {
            case ROULETTE, WHEEL -> 62;
            case SICBO -> 34;
            case CRAPS -> 12 + 12 * Math.min(6, s.fell.length / 2);
            default -> s.fell[5] >= 0 ? 62 : s.fell[2] >= 0 ? 48 : 36;
        };
    }

    private static final int[] TICKS = {0, 2, 4, 6, 8, 11, 14, 18, 22, 27, 33, 40, 48, 57};

    private static void show(Seat s, int t) {
        MetroFelt f = s.felt;
        int step = s.step;
        switch (s.table.kind) {
            case ROULETTE, WHEEL -> {
                int k = Arrays.binarySearch(TICKS, t);
                if (k >= 0) {
                    boolean w = s.table.kind == Kind.WHEEL;
                    int end = w ? s.fell[0] : 0;
                    for (int i = 0; !w && i < 37; i++) {
                        end = ROUND[i] == s.fell[0] ? i : end;
                    }
                    int left = TICKS.length - k, at = Math.floorMod(end + left * (w ? 3 : 5), w ? 7 : 37);
                    f.say("§7◁ " + (w ? MetroOdds.sign(at) : MetroOdds.wheel(ROUND[at])) + " §7▷", 1.7F);
                    f.sound(SoundEvents.NOTE_BLOCK_HAT.value(), 1.9F - k * .08F);
                }
            }
            case SICBO -> {
                if (t % 5 == 0) {
                    f.say("§7（鐘の中で、賽が鳴る）", .9F);
                    f.sound(SoundEvents.BONE_BLOCK_HIT, .8F + (t % 3) * .2F);
                }
            }
            case CRAPS -> {
                int k = Math.min(t / 12, s.fell.length / 2 - 1);
                if (k > step) {
                    s.step = k;
                    int i = s.fell.length > 12 && k >= 5 ? s.fell.length - 2 : k * 2;
                    f.say("§f" + MetroOdds.die(s.fell[i]) + MetroOdds.die(s.fell[i + 1]) + " " + (s.fell[i] + s.fell[i + 1]) + (k == 0 && s.fell.length > 2 ? "　§e点は" + (s.fell[0] + s.fell[1]) : ""), 1.3F);
                    f.sound(SoundEvents.BONE_BLOCK_BREAK, 1.2F);
                }
            }
            default -> {                                                // the cards one by one: his, the house's, his, the house's, and the third ones
                int k = t < 8 ? 1 : t < 16 ? 2 : t < 24 ? 3 : t < 36 ? 4 : t < 48 ? 5 : 6;
                if (k > step) {
                    s.step = k;
                    int[] o = s.fell, a = k >= 5 && o[2] >= 0 ? new int[] {o[0], o[1], o[2]} : k >= 3 ? new int[] {o[0], o[1]} : new int[] {o[0]}, b = k >= 6 && o[5] >= 0 || o[2] < 0 && k >= 5 && o[5] >= 0 ? new int[] {o[3], o[4], o[5]} : k >= 4 ? new int[] {o[3], o[4]}
                        : k >= 2 ? new int[] {o[3]} : new int[0];
                    f.clear();
                    f.row(2, a, "§9人");
                    f.row(0, b, "§c親");
                    f.sound(SoundEvents.BOOK_PAGE_TURN, 1.2F);
                }
            }
        }
    }

    /** A round of the folk's own: the same wheel, the same dice, the same cards; what they have laid is their affair (MetroGuests). False if somebody plays there. */
    static boolean folk(ServerLevel l, Table t, Direction side, int laid) {
        if (SEATS.values().stream().anyMatch(q -> q.table.equals(t))) {
            return false;
        }
        Seat s = new Seat(UUID.nameUUIDFromBytes(("folk" + t.at.toShortString()).getBytes(java.nio.charset.StandardCharsets.UTF_8)), l, t);
        s.folk = true;
        s.laid = laid;
        if (t.kind.game != null) {
            s.fell = t.kind.game.fall(l.getRandom());
        } else {                                                        // (two hands against each other: 0 to 4 in the middle, 5 6 the one's, 7 8 the other's; at twenty-one as many as each takes)
            s.fell = MetroOdds.deal(l.getRandom(), 9);
            for (int k = 0; k < 9; k++) {
                if (t.kind == Kind.TWENTYONE) {
                    List<Integer> to = k % 2 == 0 ? s.his : s.mine;
                    if (to.size() < 2 || count(to) < (k % 2 == 0 ? 15 : 17)) {
                        to.add(s.fell[k]);
                    }
                }
            }
        }
        SEATS.put(s.who, s);
        begin(s, side, Stage.ROLLING);
        return true;
    }

    /** Twenty-one and hold'em as the folk play them: laid open one after the other. */
    private static void open(Seat s, int t) {
        int k = t / 10;
        if (k <= s.step) {
            return;
        }
        s.step = k;
        MetroFelt f = s.felt;
        f.clear();
        if (s.table.kind == Kind.TWENTYONE) {
            f.row(2, s.his.stream().limit(k + 1).mapToInt(i -> i).toArray(), "§f" + count(s.his.subList(0, Math.min(s.his.size(), k + 1))));
            f.row(0, s.mine.stream().limit(k).mapToInt(i -> i).toArray(), k > 0 ? "§f" + count(s.mine.subList(0, Math.min(s.mine.size(), k))) : null);
        } else {
            f.row(1, Arrays.copyOf(s.fell, Math.min(5, k + 1)), null);
            f.row(2, new int[] {s.fell[5], s.fell[6]}, null);
            f.row(0, k < 5 ? new int[] {-1, -1} : new int[] {s.fell[7], s.fell[8]}, null);
        }
        f.sound(SoundEvents.BOOK_PAGE_TURN, 1.2F);
    }

    /** What a hundred come back as for one of the folk: on that field, or (no fields) for the hand nearest to him. */
    private static int back(Seat s, int spot) {
        if (s.table.kind.game != null) {
            return s.table.kind.game.back(Math.floorMod(spot, s.table.kind.game.spots.length), s.fell);
        }
        if (s.table.kind == Kind.TWENTYONE) {
            return pays(s.his, s.mine, 100);
        }
        int[] a = Arrays.copyOf(s.fell, 7), b = Arrays.copyOf(s.fell, 7);
        b[5] = s.fell[7];
        b[6] = s.fell[8];
        int q = Integer.compare(MetroOdds.best(a), MetroOdds.best(b));
        return q > 0 ? 200 : q == 0 ? 100 : 0;
    }

    private static void settle(Seat s, String told) {
        if (s.folk) {
            s.stage = Stage.SHOWN;
            s.since = s.level.getGameTime();
            MetroGuests.fell(s.level, s.table, i -> back(s, i));
            return;
        }
        ServerPlayer p = guest(s);
        owe(s, -1);
        MetroChips.won(s.level, s.who, s.back);
        MetroAudit.note(s.level, s.who, s.table.kind.name(), s.laid, s.back, told);
        s.stage = Stage.SHOWN;
        s.since = s.level.getGameTime();
        s.felt.crowd(s.laid, s.back);
        MetroCheat.lost(s.level, s.who, s.table.at, s.laid - s.back);
        if (p != null) {
            p.displayClientMessage(Component.literal(told + "　" + (s.back > s.laid ? "§6払い戻し " + s.back + "枚（+" + (s.back - s.laid) + "）" : s.back == s.laid ? "§e返金" : s.back > 0 ? "§7払い戻し " + s.back + "枚" : "§7はずれ") + "　§8残り" + MetroChips.has(s.level, s.who)), true);
            if (s.back > s.laid) {
                MetroPlay.points(p, s.level, Math.min(6, 1 + s.back / Math.max(1, s.laid) / 2));
            }
        }
        s.bets = new int[s.bets.length];
    }

    // ---- twenty-one

    private static void first(Seat s, ServerPlayer p, int n) {
        if (s.stage != Stage.LAYING || !MetroChips.stake(p, s.level, n)) {
            return;
        }
        RandomSource r = s.level.getRandom();
        s.laid = n;
        s.his.clear();
        s.mine.clear();
        for (int i = 0; i < 2; i++) {
            s.mine.add(r.nextInt(52));
            s.his.add(r.nextInt(52));
        }
        owe(s, 0);
        p.closeContainer();
        begin(s, p, Stage.PLAYING);
        lay(s, false);
        if (count(s.mine) == 21) {
            stand(s, p);
        }
    }

    /** 0-51; what it counts: an ace eleven, or one where eleven is too much. */
    static int count(List<Integer> hand) {
        int n = 0, aces = 0;
        for (int c : hand) {
            int v = Math.min(10, c % 13 + 1);
            n += v;
            aces += v == 1 ? 1 : 0;
        }
        return aces > 0 && n <= 11 ? n + 10 : n;
    }

    /** What comes back of a stake, when both have done. */
    static int pays(List<Integer> mine, List<Integer> his, int stake) {
        int a = count(mine), b = count(his);
        boolean first = mine.size() == 2 && a == 21, second = his.size() == 2 && b == 21;
        return a > 21 ? 0 : first && !second ? stake + (stake * 3 + 1) / 2 : second && !first ? 0 : b > 21 || a > b ? stake * 2 : a == b ? stake : 0;
    }

    private static void lay(Seat s, boolean open) {
        s.felt.clear();
        s.felt.row(0, open ? s.his.stream().mapToInt(i -> i).toArray() : new int[] {s.his.get(0), -1}, "§7親 " + (open ? count(s.his) : count(s.his.subList(0, 1)) + "＋？"));
        s.felt.row(2, s.mine.stream().mapToInt(i -> i).toArray(), "§fあなた " + count(s.mine));
        s.felt.sound(SoundEvents.BOOK_PAGE_TURN, 1.1F);
    }

    private static void hit(Seat s, ServerPlayer p) {
        s.mine.add(s.level.getRandom().nextInt(52));
        s.since = s.level.getGameTime();
        lay(s, false);
        if (count(s.mine) >= 21) {
            stand(s, p);
        }
    }

    private static void twice(Seat s, ServerPlayer p) {
        if (s.mine.size() != 2) {
            p.displayClientMessage(Component.literal("§7倍賭けは、最初の2枚のときだけです"), true);
        } else if (MetroChips.stake(p, s.level, s.laid)) {
            s.laid *= 2;
            s.felt.chips(s.laid);
            s.mine.add(s.level.getRandom().nextInt(52));
            stand(s, p);
        }
    }

    static void stand(Seat s, ServerPlayer p) {
        RandomSource r = s.level.getRandom();
        boolean sure = p != null && MetroRelic.lucky(p) && count(s.mine) <= 21;
        int shown = s.his.get(0);
        for (int k = 0;; k++) {                                         // (the crooked dice: dealt again till it is a hit)
            while (count(s.mine) <= 21 && count(s.his) < 17) {
                s.his.add(r.nextInt(52));
            }
            s.back = pays(s.mine, s.his, s.laid);
            if (!sure || s.back > s.laid || k > 400) {
                break;
            }
            s.his.clear();
            s.his.add(shown);
            s.his.add(r.nextInt(52));
        }
        lay(s, true);
        int a = count(s.mine), b = count(s.his);
        settle(s, "§f" + a + " 対 " + b + (a > 21 ? "　§721を超えました" : ""));
    }

    // ---- the house's poker

    private static void ante(Seat s, ServerPlayer p, int n) {
        if (s.stage != Stage.LAYING || MetroChips.worth(p, s.level) < n * 3) {
            p.displayClientMessage(Component.literal("§7続けるときのために、参加料の3倍のクラウンがいります"), true);
            return;
        }
        if (!MetroChips.stake(p, s.level, n)) {
            return;
        }
        s.laid = n;
        boolean sure = MetroRelic.lucky(p);
        for (int k = 0; k < 400; k++) {
            s.fell = MetroOdds.deal(s.level.getRandom(), 9);
            if (!sure || MetroOdds.holdem(s.fell) > 300) {
                break;
            }
        }
        owe(s, 0);
        begin(s, p, Stage.PLAYING);
        table(s, 3, false);
        decide(s, p);
    }

    private static void table(Seat s, int five, boolean open) {
        s.felt.clear();
        s.felt.row(1, Arrays.copyOfRange(s.fell, 4, 4 + five), null);
        s.felt.row(0, open ? new int[] {s.fell[2], s.fell[3]} : new int[] {-1, -1}, "§7親");
        s.felt.row(2, open ? new int[] {s.fell[0], s.fell[1]} : new int[] {-1, -1}, "§fあなた");
        s.felt.sound(SoundEvents.BOOK_PAGE_TURN, 1.1F);
    }

    static ItemStack card(int c) {
        return new ItemStack(c / 13 % 2 == 1 ? Items.RED_DYE : Items.BLACK_DYE, c % 13 + 1);
    }

    /** His two cards are told to him alone. */
    private static void decide(Seat s, ServerPlayer p) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int[] o = s.fell;
        int now = MetroOdds.best(o[0], o[1], o[4], o[5], o[6]);
        for (int i = 0; i < 2; i++) {
            MetroWorks.chose(q, 3 + i * 2, card(o[i]), "§lあなたの札 " + MetroFelt.face(o[i]).replace("§0", "§f"), "", t -> {
            });
        }
        for (int i = 0; i < 3; i++) {
            MetroWorks.chose(q, 12 + i, card(o[4 + i]), "場の札 " + MetroFelt.face(o[4 + i]).replace("§0", "§f"), "", t -> {
            });
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.NAME_TAG), "§eいまの役：" + MetroOdds.HAND[MetroOdds.rank(now)], "", t -> {
        });
        MetroWorks.chose(q, 20, new ItemStack(Items.LIME_CONCRETE), "§a続ける（あと" + s.laid * 2 + "枚）", "場に2枚足して、親と勝負", t -> {
            if (s.stage == Stage.PLAYING && MetroChips.stake(t, s.level, s.laid * 2)) {
                s.back = (int) ((long) s.laid * MetroOdds.holdem(o) / 100);
                s.laid *= 3;
                owe(s, s.back);
                s.felt.chips(s.laid);
                s.stage = Stage.ROLLING;
                s.since = s.level.getGameTime();
                s.step = 0;
                t.closeContainer();
            }
        });
        MetroWorks.chose(q, 24, new ItemStack(Items.RED_CONCRETE), "§c降りる", "参加料" + s.laid + "枚を失う", t -> {
            if (s.stage == Stage.PLAYING) {
                t.closeContainer();
                fold(s);
            }
        });
        MetroMenu.redo(p, "ホールデム", 3, q);
    }

    private static void fold(Seat s) {
        s.back = 0;
        table(s, 3, false);
        settle(s, "§7降りた");
    }

    private static void river(Seat s, int t) {
        int k = t < 10 ? 0 : t < 24 ? 1 : 2;
        if (k > s.step) {
            s.step = k;
            table(s, 3 + k, false);
        }
        if (t >= 40) {
            table(s, 5, true);
            int[] o = s.fell;
            int mine = MetroOdds.best(o[0], o[1], o[4], o[5], o[6], o[7], o[8]), his = MetroOdds.best(o[2], o[3], o[4], o[5], o[6], o[7], o[8]);
            boolean plays = MetroOdds.rank(his) > 1 || MetroOdds.rank(his) == 1 && (his >> 12 & 15) >= 4;
            settle(s, "§fあなた《" + MetroOdds.HAND[MetroOdds.rank(mine)] + "》 対 親《" + MetroOdds.HAND[MetroOdds.rank(his)] + "》" + (plays ? "" : "（親は勝負できず）"));
        }
    }

    // ---- by the clock

    static void tick(ServerLevel l) {
        long now = l.getGameTime();
        if (!SEATS.isEmpty()) {
            SEATS.values().removeIf(s -> s.level == l && over(s, now));
        }
        if (now % 20 == 5) {
            signs(l);
        }
    }

    private static boolean over(Seat s, long now) {
        ServerPlayer p = guest(s);
        boolean here = p != null && p.level() == s.level && p.distanceToSqr(s.table.at.getX() + .5, s.table.at.getY(), s.table.at.getZ() + .5) < 100;
        int t = (int) (now - s.since);
        switch (s.stage) {
            case LAYING -> {
                return !here || !(p.containerMenu instanceof MetroMenu) && t > 1200;
            }
            case ROLLING -> {
                if (s.folk && s.table.kind.game == null) {
                    if (t < 70) {
                        open(s, t);
                    } else {
                        settle(s, "");
                    }
                } else if (s.table.kind == Kind.HOLDEM) {
                    river(s, t);
                } else if (t < falls(s)) {
                    show(s, t);
                } else {
                    MetroOdds.Game g = s.table.kind.game;
                    if (s.table.kind != Kind.BACCARAT) {
                        s.felt.say(g.tell(s.fell), .95F);
                    }
                    settle(s, g.tell(s.fell));
                }
            }
            case PLAYING -> {
                if (s.table.kind == Kind.HOLDEM) {
                    if (!here || t > DECIDES) {
                        if (here) {
                            p.closeContainer();
                        }
                        fold(s);
                    }
                } else if (!here || t >= THINKS) {
                    stand(s, p);
                } else if (t % 20 == 0) {
                    int left = (THINKS - t) / 20;
                    p.displayClientMessage(Component.literal("§eもう1枚＝触れる　§b止める＝しゃがんで触れる" + (s.mine.size() == 2 ? "　§6倍賭け＝なぐる" : "") + "　§7" + "▮".repeat(Math.max(0, left / 2)) + "▯".repeat(Math.max(0, 10 - left / 2))), true);
                }
            }
            default -> {
                if (t >= SHOWS) {
                    s.felt.gone();
                    s.felt = null;
                    s.stage = Stage.LAYING;
                    s.since = now;
                    if (!here) {
                        return true;
                    }
                    if (p.containerMenu == p.inventoryMenu && p.distanceToSqr(s.table.at.getX() + .5, s.table.at.getY(), s.table.at.getZ() + .5) < 30 && !MetroTaboo.trial) {
                        open(s, p);                                     // (another round, if he still stands there)
                    }
                }
            }
        }
        return false;
    }

    /** (the checks) The folk's round at that table, from its beginning to its end at once. */
    static void folkThrough(Table t) {
        Seat s = SEATS.values().stream().filter(q -> q.folk && q.table.equals(t)).findFirst().orElse(null);
        for (int i = 0; s != null && i < 400 && SEATS.containsKey(s.who); i++) {
            if (over(s, s.since + i)) {
                SEATS.remove(s.who);
            }
            if (s.stage == Stage.SHOWN && i > 0) {
                s.since = s.level.getGameTime() - i;
            }
        }
    }

    /** The tables about a place, on the same floor. */
    static List<Table> near(MetroPlan plan, BlockPos p, int far) {
        return about(plan, p, (far >> 4) + 1).filter(t -> Math.abs(t.at.getY() - p.getY()) < 4 && t.at.distSqr(p) < far * far).toList();
    }

    /** The name of each table's game over it, for the six nearest to each guest. */
    private static void signs(ServerLevel l) {
        Map<BlockPos, Table> want = new HashMap<>();
        MetroPlan plan = plan(l);
        for (ServerPlayer p : l.players()) {
            about(plan, p.blockPosition(), 1).filter(t -> Math.abs(t.at.getY() - p.getY()) < 5 && t.at.distSqr(p.blockPosition()) < 13 * 13).sorted(Comparator.comparingDouble(t -> t.at.distSqr(p.blockPosition()))).limit(6).forEach(t -> want.put(t.at, t));
        }
        SIGNS.entrySet().removeIf(e -> {
            if (!want.containsKey(e.getKey()) || e.getValue().isRemoved()) {
                e.getValue().discard();
                return true;
            }
            return false;
        });
        want.forEach((at, t) -> {
            if (!SIGNS.containsKey(at) && l.isLoaded(at)) {
                SIGNS.put(at, MetroTaboo.show(l, MetroTaboo.text("§e" + t.kind.name, .7F), at.getX() + .5, at.getY() + 2.35, at.getZ() + .5));
            }
        });
    }

    // ---- the checks

    /** What lies on all tables now. */
    static int shown() {
        return SEATS.values().stream().mapToInt(s -> s.felt == null ? 0 : s.felt.pieces()).sum();
    }

    /** One of each kind, by the plan. */
    static Map<Kind, Table> samples(MetroPlan plan) {
        Map<Kind, Table> m = new java.util.EnumMap<>(Kind.class);
        all(plan).values().forEach(a -> a.forEach(t -> m.putIfAbsent(t.kind, t)));
        return m;
    }

    static int count(MetroPlan plan) {
        return all(plan).values().stream().mapToInt(List::size).sum();
    }

    /** He lays ten on the first field (or asks for cards) and it is played to its end; what he had before, and after. */
    static String play(ServerPlayer p, ServerLevel l, Table t) {
        int had = MetroChips.has(l, p.getUUID());
        Seat s = sit(p, l, t);
        if (s == null) {
            return t.kind + ": no seat";
        }
        if (t.kind == Kind.TWENTYONE) {
            first(s, p, 10);
            if (s.stage == Stage.PLAYING) {
                stand(s, p);
            }
        } else if (t.kind == Kind.HOLDEM) {
            ante(s, p, 10);
            MetroMenu.last.stream().filter(c -> c.slot() == 20).findFirst().ifPresent(c -> c.does().accept(p));
            for (int i = 0; i <= 40 && s.stage == Stage.ROLLING; i++) {
                river(s, i);
            }
        } else {
            s.bets[0] = 10;
            roll(s, p);
            for (int i = 0; i < falls(s); i++) {
                show(s, i);
            }
            settle(s, t.kind.game.tell(s.fell));
        }
        int now = MetroChips.has(l, p.getUUID()), pieces = s.felt == null ? 0 : s.felt.pieces();
        boolean ok = s.stage == Stage.SHOWN && now == had - s.laid + s.back && pieces > 1 && !MetroLaw.of(l).file(p.getUUID()).contains("Owed");
        if (s.felt != null) {
            s.felt.gone();
        }
        SEATS.remove(p.getUUID());
        return ok ? null : t.kind + ": " + s.stage + ", had " + had + ", laid " + s.laid + ", back " + s.back + ", has " + now + ", pieces " + pieces;
    }
}
