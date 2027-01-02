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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * (r118, SG-C06 C12 C18) The races on the water and round the jewelled course, with five that really run, and the four gates of the Million Crown; and the four games against the king of play (GM-GK*), by which he is beaten without
 * a blow. Chances are told before the stake; what comes back is 95 to 97 parts of a hundred; nobody is asked for more than he lays down.
 */
final class MetroRace {
    private static final String[] BOATS = {"紅玉丸", "蒼海号", "白鷺号", "琥珀丸", "黒潮号"}, HORSES = {"ダイヤモンドラン", "ヨイノミョウジョウ", "キンノタテガミ", "シロガネ", "ハナフブキ"};
    private static final String[] BOAT = {"cherry", "oak", "birch", "acacia", "dark_oak"};
    /** The chance of each to win, in hundredths; the pay is 95 over it. */
    private static final int[] CHANCE = {34, 26, 19, 13, 8};

    private static final class Race {
        String of;
        int[] order;                                                   // which chance each of the five has today
        int first;
        double[] at = new double[5], pace = new double[5];
        int[] place = new int[5];
        int came, age;
        boolean on;
        final List<Entity> run = new ArrayList<>();
        final Map<UUID, int[]> bets = new HashMap<>();
        long starts;
    }

    private static final Map<String, Race> RACES = new HashMap<>();
    /** What one lays on a boat or a horse, in tens of crowns; the button goes through them. */
    private static final int[] STAKE = {2, 5, 20, 100, 500};
    private static final Map<UUID, Integer> STAKES = new HashMap<>();

    private MetroRace() {
    }

    private static Race race(ServerLevel l, String of) {
        return RACES.computeIfAbsent(of, k -> {
            Race r = new Race();
            r.of = k;
            draw(l, r);
            return r;
        });
    }

    private static void draw(ServerLevel l, Race r) {
        List<Integer> q = new ArrayList<>(List.of(0, 1, 2, 3, 4));
        java.util.Collections.shuffle(q, new java.util.Random(l.getRandom().nextLong()));
        r.order = q.stream().mapToInt(i -> i).toArray();
        r.on = false;
        r.starts = 0;
        r.bets.clear();
    }

    private static double pays(Race r, int i) {
        return Math.floor(950.0 / CHANCE[r.order[i]]) / 10;
    }

    /** What the folk on the stands have laid on that one: by its chances, and by whom they like today. */
    private static int folk(Race r, int i) {
        java.util.Random q = new java.util.Random(java.util.Arrays.hashCode(r.order) * 31L + i + r.of.hashCode());
        return (int) (CHANCE[r.order[i]] * (30 + q.nextInt(60))) / 10 * 10;
    }

    static void bets(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        Race r = race(l, w.of());
        String[] names = w.of().equals("boats") ? BOATS : HORSES;
        if (r.on) {
            p.displayClientMessage(Component.literal("§7いま走っています。次の発走をお待ちください"), true);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        int stake = Math.min(STAKE[STAKES.getOrDefault(p.getUUID(), 1)], MetroChips.most(p, l) / MetroChips.BAR);
        for (int i = 0; i < 5; i++) {
            int k = i;
            MetroWorks.chose(q, 11 + i, new ItemStack(new net.minecraft.world.level.ItemLike[] {Items.RED_WOOL, Items.BLUE_WOOL, Items.WHITE_WOOL, Items.ORANGE_WOOL, Items.BLACK_WOOL}[i]), "§e" + (i + 1) + "番　" + names[i], "勝つ見込み " + CHANCE[r.order[i]] + "％\n当たれば " + pays(r, i) + "倍\n§8観客の賭け " + String.format("%,d", folk(r, i)) + "枚§7\n選ぶと " + MetroCoin.told(stake * 10) + "を賭けます", t -> {
                if (r.on || r.bets.containsKey(t.getUUID())) {
                    t.displayClientMessage(Component.literal("§7賭けはもう受け付けました"), true);
                } else if (MetroWorks.pay(t, Metro.JACKPOT, stake)) {
                    r.bets.put(t.getUUID(), new int[] {k, stake});
                    if (r.starts == 0) {
                        r.starts = l.getGameTime() + 160;
                    }
                    t.closeContainer();
                    t.displayClientMessage(Component.literal("§e" + names[k] + "§fに" + MetroCoin.told(stake * 10) + "。§7まもなく発走"), true);
                }
            });
        }
        MetroWorks.chose(q, 22, MetroCoin.icon(stake * 10), "§e賭け " + MetroCoin.told(stake * 10), "押すたびに 20 → 50 → 200 → 1,000 → 5,000（客の位の上限まで）", t -> {
            STAKES.merge(t.getUUID(), 2, (a, b) -> (a + 1) % STAKE.length);
            bets(t, l, w);
        });
        MetroMenu.open(p, w.name(), 3, q);
    }

    /** What he has on a race, for his board; "" nothing. */
    static String laid(UUID id) {
        for (Race r : RACES.values()) {
            int[] b = r.bets.get(id);
            if (b != null) {
                return "§f賭け §e" + (r.of.equals("boats") ? BOATS : HORSES)[b[0]] + " §7" + b[1] * 10;
            }
        }
        return "";
    }

    /** Where on the course, a lane of five, at that part of the way round. */
    static Vec3 on(String of, double part, int lane) {
        double t = part * Math.PI * 2 - Math.PI / 2;
        if (of.equals("boats")) {
            return new Vec3(920.5 + (158 + (lane - 2) * 2.4) * Math.cos(t), 96, -289.5 + (98 + (lane - 2) * 2.4) * Math.sin(t));
        }
        double a = 146 + (lane - 2) * 1.9, b = 98 + (lane - 2) * 1.9, c = Math.cos(t), s = Math.sin(t);
        return new Vec3(-849.5 + a * Math.copySign(Math.pow(Math.abs(c), .72), c), 97, -199.5 + b * Math.copySign(Math.pow(Math.abs(s), .72), s));
    }

    static void tick(ServerLevel l, Metro m) {
        if (m != Metro.JACKPOT) {
            return;
        }
        long now = l.getGameTime();
        for (Race r : RACES.values()) {
            if (r.starts == 0) {
                continue;
            }
            if (!r.on) {
                if (now >= r.starts) {
                    start(l, r);
                } else if ((r.starts - now) % 20 == 0 && r.starts - now <= 60) {
                    tell(l, r, "§e発走まで " + (r.starts - now) / 20, true);
                    l.playSound(null, BlockPos.containing(on(r.of, 0, 2)), SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.RECORDS, 6F, 1F);
                }
                continue;
            }
            r.age++;
            String[] names = r.of.equals("boats") ? BOATS : HORSES;
            for (int i = 0; i < 5; i++) {
                double was = r.at[i];
                if (r.age % 25 == 1) {                                  // he who is to win holds back, and comes at the last
                    double left = 1 - was, due = (r.first == i ? 420 : 436 + 14 * ((r.order[i] + i) % 4)) - r.age;
                    r.pace[i] = due < 12 ? .0030 : left / due * (.86 + l.getRandom().nextDouble() * .28);
                }
                r.at[i] = r.came > 0 && was >= 1 ? was + .0012 : was + r.pace[i];
                if (was < 1 && r.at[i] >= 1) {
                    if (r.came == 0 && i != r.first) {                  // (the draw was made before they ran: the picture follows it)
                        r.at[i] = was;
                        continue;
                    }
                    r.place[i] = ++r.came;
                    if (r.came == 1) {
                        won(l, r, names[i]);
                    }
                }
                Entity e = r.run.get(i);
                Vec3 a = on(r.of, r.at[i], i), b = on(r.of, r.at[i] + .004, i);
                float yaw = (float) (Math.toDegrees(Math.atan2(b.z - a.z, b.x - a.x)) - 90);
                if (!e.isRemoved()) {
                    e.moveTo(a.x, a.y + (r.of.equals("boats") ? -.35 : 0), a.z, yaw, 0);
                    e.setYHeadRot(yaw);
                    if (e instanceof net.minecraft.world.entity.LivingEntity v) {
                        v.setYBodyRot(yaw);
                        v.walkAnimation.setSpeed(1.4F);
                    }
                    if (r.age % 3 == 0) {
                        l.sendParticles(r.of.equals("boats") ? ParticleTypes.SPLASH : ParticleTypes.POOF, a.x, a.y + .1, a.z, 2, .3, .1, .3, 0);
                    }
                }
            }
            if (r.age % 20 == 0 && r.came == 0) {
                int best = 0;
                for (int i = 1; i < 5; i++) {
                    best = r.at[i] > r.at[best] ? i : best;
                }
                tell(l, r, "§f先頭 §e" + names[best] + " §7（" + (int) Math.min(99, r.at[best] * 100) + "％）", true);
            }
            if (r.age > 560) {
                r.run.forEach(Entity::discard);
                r.run.clear();
                draw(l, r);
            }
        }
    }

    private static void start(ServerLevel l, Race r) {
        r.on = true;
        r.age = r.came = 0;
        int n = l.getRandom().nextInt(100), k = 0;
        while (n >= CHANCE[k]) {
            n -= CHANCE[k++];
        }
        for (int i = 0; i < 5; i++) {
            r.first = r.order[i] == k ? i : r.first;
        }
        String[] names = r.of.equals("boats") ? BOATS : HORSES;
        for (int i = 0; i < 5; i++) {
            r.at[i] = 0;
            Vec3 a = on(r.of, 0, i);
            r.run.add(MetroTaboo.show(l, r.of.equals("boats") ? "{id:\"minecraft:boat\",Type:\"" + BOAT[i] + "\",NoGravity:1b,Invulnerable:1b,CustomNameVisible:1b,CustomName:'\"" + names[i] + "\"'}"
                : String.format(Locale.ROOT, "{id:\"minecraft:horse\",Variant:%d,NoAI:1b,Tame:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:'\"%s\"',SaddleItem:{id:\"minecraft:saddle\",count:1}}", new int[] {3, 4, 1, 0, 2}[i], names[i]), a.x, a.y, a.z));
        }
        tell(l, r, "§6発走！", true);
        l.playSound(null, BlockPos.containing(on(r.of, 0, 2)), SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, SoundSource.RECORDS, 6F, 1F);
    }

    private static void won(ServerLevel l, Race r, String name) {
        tell(l, r, "§6一着　§l" + name, false);
        for (net.minecraft.world.entity.Mob m : MetroLife.all(l)) {     // (the folk have laid on it too)
            if (l.players().stream().anyMatch(q -> q.distanceToSqr(m) < 40 * 40) && m.position().distanceTo(r.of.equals("boats") ? new Vec3(920, 97, -290) : new Vec3(-850, 97, -200)) < 260) {
                boolean glad = l.getRandom().nextInt(100) < CHANCE[r.order[r.first]] + 15;
                l.sendParticles(glad ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.SMOKE, m.getX(), m.getEyeY() + .5, m.getZ(), 5, .3, .2, .3, 0);
                l.playSound(null, m.blockPosition(), glad ? SoundEvents.VILLAGER_CELEBRATE : SoundEvents.VILLAGER_NO, SoundSource.NEUTRAL, .7F, .9F + l.getRandom().nextFloat() * .3F);
            }
        }
        r.bets.forEach((id, b) -> {
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(id);
            CompoundTag f = MetroLaw.of(l).file(id);
            int won = b[0] == r.first ? (int) Math.floor(b[1] * pays(r, r.first)) : 0;
            f.putInt("Staked", f.getInt("Staked") + b[1]);
            f.putInt("Won", f.getInt("Won") + won);
            MetroLaw.of(l).setDirty();
            if (p == null) {
                return;
            }
            if (won > 0) {
                MetroWorks.earn(p, Metro.JACKPOT, won);
                p.displayClientMessage(Component.literal("§6的中！ " + MetroCoin.told(won * 10L)), true);
                l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1.2F);
                if (Metro.at(p.serverLevel()) == Metro.JACKPOT) {
                    MetroPlay.points(p, l, 3);
                }
            } else {
                p.displayClientMessage(Component.literal("§7はずれ――また次の一走で"), true);
            }
        });
    }

    private static void tell(ServerLevel l, Race r, String s, boolean bar) {
        Vec3 c = r.of.equals("boats") ? new Vec3(920, 97, -290) : new Vec3(-850, 97, -200);
        for (ServerPlayer p : l.players()) {
            if (r.bets.containsKey(p.getUUID()) || p.position().distanceTo(c) < 220) {
                p.displayClientMessage(Component.literal(s), bar);
            }
        }
    }

    // ---- the Million Crown (SG-C12): four gates; one may turn back after each

    private static final int[] GATE = {60, 50, 45, 40};

    /** What the stake is worth after so many gates. */
    static double worth(int gates) {
        double v = .97;
        for (int i = 0; i < gates; i++) {
            v *= 100.0 / GATE[i];
        }
        return gates == 0 ? 1 : v;
    }

    static void crown(ServerPlayer p, ServerLevel l, int gate, int stake) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        if (gate == 0) {
            int[] n = {4, 16, 48};
            for (int i = 0; i < 3; i++) {
                int k = n[i];
                MetroWorks.chose(q, 11 + i * 2, MetroCoin.icon(k * 10), "§e" + MetroCoin.told(k * 10) + "で挑む", "四つの関門――通る見込みは 60・50・45・40％\n一つ通るごとに引き返せます\n四つとも通れば §6" + String.format(Locale.ROOT, "%.1f", worth(4)) + "倍", t -> {
                    if (MetroWorks.pay(t, Metro.JACKPOT, k)) {
                        CompoundTag f = MetroLaw.of(l).file(t.getUUID());
                        f.putInt("Staked", f.getInt("Staked") + k);
                        MetroLaw.of(l).setDirty();
                        pass(t, l, 0, k);
                    }
                });
            }
        } else {
            int now = (int) Math.floor(stake * worth(gate));
            MetroWorks.chose(q, 11, new ItemStack(Items.CHEST), "§a引き返す　" + MetroCoin.told(now * 10L), "ここまでの分を受け取ります", t -> {
                t.closeContainer();
                pays(t, l, now, gate);
            });
            MetroWorks.chose(q, 13, new ItemStack(Items.NETHER_STAR, gate), "§6第" + gate + "の関門を越えた", new String[] {"", "選択", "確率の観測", "撤退の判断", "戴冠"}[gate], t -> {
            });
            MetroWorks.chose(q, 15, new ItemStack(Items.ENDER_EYE), "§c第" + (gate + 1) + "の関門へ", "通る見込み " + GATE[gate] + "％\n越えれば " + MetroCoin.told((int) Math.floor(stake * worth(gate + 1)) * 10L) + "\n越えられなければ すべて失います", t -> pass(t, l, gate, stake));
        }
        MetroMenu.open(p, "ミリオン・クラウン", 3, q);
    }

    private static void pass(ServerPlayer t, ServerLevel l, int gate, int stake) {
        boolean luck = MetroRelic.lucky(t);
        if (luck || t.getRandom().nextInt(100) < GATE[gate]) {
            l.playSound(null, t.blockPosition(), SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.PLAYERS, 1F, 1F + gate * .25F);
            if (gate == 3) {
                t.closeContainer();
                pays(t, l, (int) Math.floor(stake * worth(4)), 4);
                for (ServerPlayer o : l.players()) {
                    o.sendSystemMessage(Component.literal("§6《天運機関》" + t.getGameProfile().getName() + " が四つの関門を越え、戴冠した！"));
                }
                l.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, t.getX(), t.getY() + 3, t.getZ(), 200, 2, 2, 2, .4);
            } else {
                crown(t, l, gate + 1, stake);
            }
        } else {
            t.closeContainer();
            t.displayClientMessage(Component.literal("§7第" + (gate + 1) + "の関門で、輪は止まった……"), true);
            l.playSound(null, t.blockPosition(), SoundEvents.BEACON_DEACTIVATE, SoundSource.PLAYERS, 1F, .8F);
        }
    }

    private static void pays(ServerPlayer t, ServerLevel l, int n, int gate) {
        MetroWorks.earn(t, Metro.JACKPOT, n);
        CompoundTag f = MetroLaw.of(l).file(t.getUUID());
        f.putInt("Won", f.getInt("Won") + n);
        MetroLaw.of(l).setDirty();
        t.displayClientMessage(Component.literal("§6" + MetroCoin.told(n * 10L) + "を受け取った"), true);
        MetroPlay.points(t, l, gate * 2);
    }

    // ---- the four games against the king of play: three of them, and he takes off his hat

    private static final String[] HAND = {"石", "紙", "鋏"};

    static final class Match {
        int game, won, lost, a, b;
        final int[] seen = new int[3];
    }

    static final Map<UUID, Match> MATCHES = new HashMap<>();

    static void match(ServerPlayer p, ServerLevel l) {
        MetroBoss.Who w = MetroBoss.ALL.get("luck_king");
        long down = MetroLaw.of(l).file(MetroLife.CITY).getLong("Down_luck_king");
        if (down > l.getGameTime()) {
            p.displayClientMessage(Component.literal("§7賭博王は、いま席を空けています"), true);
            return;
        }
        Match m = MATCHES.computeIfAbsent(p.getUUID(), k -> deal(p.getRandom(), new Match()));
        List<MetroMenu.Choice> q = new ArrayList<>();
        String score = "あなた " + m.won + " － " + m.lost + " 賭博王　（先に三つ）";
        MetroWorks.chose(q, 4, new ItemStack(Items.TOTEM_OF_UNDYING), "§6正式四番勝負", score + "\n「" + w.word() + "」\n賭け金はいりません。負けても失うものはありません", t -> {
        });
        switch (m.game % 4) {
            case 0 -> {                                                 // high or low: he shows his card
                MetroWorks.chose(q, 13, new ItemStack(Items.PAPER, m.a), "§f王の札は " + MetroPlay.card(m.a), "次の札は、これより高いか低いか（同じ札なら引き直し）", t -> {
                });
                MetroWorks.chose(q, 11, new ItemStack(Items.LIME_CONCRETE), "§a高い", "見込み " + (13 - m.a) * 100 / 12 + "％", t -> judge(t, l, m, m.b > m.a, "札は " + MetroPlay.card(m.b)));
                MetroWorks.chose(q, 15, new ItemStack(Items.RED_CONCRETE), "§c低い", "見込み " + (m.a - 1) * 100 / 12 + "％", t -> judge(t, l, m, m.b < m.a, "札は " + MetroPlay.card(m.b)));
            }
            case 1 -> {                                                 // twenty-one, against what he stands on
                MetroWorks.chose(q, 13, new ItemStack(Items.BONE, Math.min(64, m.a)), "§fあなたの目 " + m.a, "王は " + m.b + " で止まっている。二十一を超えたら負け", t -> {
                });
                MetroWorks.chose(q, 11, new ItemStack(Items.DISPENSER), "§a賽をもう一つ", "一から六が足される", t -> {
                    m.a += 1 + t.getRandom().nextInt(6);
                    if (m.a > 21) {
                        judge(t, l, m, false, "合わせて " + m.a + "――振りすぎた");
                    } else {
                        match(t, l);
                    }
                });
                MetroWorks.chose(q, 15, new ItemStack(Items.BARRIER), "§eここで止まる", "王の " + m.b + " を超えていれば勝ち", t -> judge(t, l, m, m.a > m.b, m.a + " 対 " + m.b));
            }
            case 2 -> {                                                 // stone, paper, shears: he leans to what one has played most
                MetroWorks.chose(q, 13, new ItemStack(Items.PLAYER_HEAD), "§f読み合い", "王は、あなたがこれまで一番多く出した手を読んでいる\n出した手：石" + m.seen[0] + "・紙" + m.seen[1] + "・鋏" + m.seen[2], t -> {
                });
                for (int i = 0; i < 3; i++) {
                    int k = i;
                    MetroWorks.chose(q, 20 + i * 2, new ItemStack(new net.minecraft.world.level.ItemLike[] {Items.COBBLESTONE, Items.PAPER, Items.SHEARS}[i]), "§e" + HAND[i], "", t -> {
                        int most = 0;
                        for (int j = 1; j < 3; j++) {
                            most = m.seen[j] > m.seen[most] ? j : most;
                        }
                        int his = t.getRandom().nextInt(100) < 55 ? (most + 1) % 3 : t.getRandom().nextInt(3);
                        m.seen[k]++;
                        if (his == k) {
                            t.displayClientMessage(Component.literal("§7あいこ（" + HAND[k] + "）"), true);
                            match(t, l);
                        } else {
                            judge(t, l, m, (k - his + 3) % 3 == 1, HAND[k] + " 対 " + HAND[his]);
                        }
                    });
                }
            }
            default -> {                                                // the hidden crown: three cups, one opened
                for (int i = 0; i < 3; i++) {
                    int k = i;
                    boolean open = m.b == i;
                    MetroWorks.chose(q, 11 + i * 2, new ItemStack(open ? Items.BUCKET : Items.DECORATED_POT), open ? "§7空の杯" : k == m.seen[0] % 3 ? "§e最初に選んだ杯" : "§fもう一つの杯", open ? "王が開けて見せた" : "冠は、残る二つのどちらかにある\n選び直すか、信じるか", t -> {
                        if (!open) {
                            judge(t, l, m, m.a == k, m.a == k ? "冠があった" : "空だった");
                        }
                    });
                }
            }
        }
        MetroMenu.open(p, "賭博王との四番勝負", 3, q);
    }

    private static Match deal(RandomSource r, Match m) {
        switch (m.game % 4) {
            case 0 -> {
                m.a = 2 + r.nextInt(11);
                do {
                    m.b = 1 + r.nextInt(13);
                } while (m.b == m.a);
            }
            case 1 -> {
                m.a = 6 + r.nextInt(6);
                m.b = 15 + r.nextInt(4);
            }
            case 2 -> {
            }
            default -> {                                                // which he first pointed at: seen[0]; where it is: a; the empty one shown: b
                m.seen[0] = r.nextInt(3);
                m.a = r.nextInt(3);
                do {
                    m.b = r.nextInt(3);
                } while (m.b == m.a || m.b == m.seen[0]);
            }
        }
        return m;
    }

    private static void judge(ServerPlayer p, ServerLevel l, Match m, boolean won, String said) {
        m.won += won ? 1 : 0;
        m.lost += won ? 0 : 1;
        m.game++;
        p.sendSystemMessage(Component.literal((won ? "§a勝ち　" : "§c負け　") + "§f" + said + "　§7（" + m.won + "－" + m.lost + "）"));
        l.playSound(null, p.blockPosition(), won ? SoundEvents.PLAYER_LEVELUP : SoundEvents.VILLAGER_NO, SoundSource.PLAYERS, .8F, 1F);
        if (m.won < 3 && m.lost < 3) {
            deal(p.getRandom(), m);
            match(p, l);
            return;
        }
        p.closeContainer();
        MATCHES.remove(p.getUUID());
        MetroLaw law = MetroLaw.of(l);
        CompoundTag f = law.file(p.getUUID());
        long day = l.getServer().overworld().getDayTime() / 24000;
        if (m.won >= 3) {
            boolean anew = f.getLong("MatchDay") != day + 1;
            f.putLong("MatchDay", day + 1);
            f.putInt("Match", f.getInt("Match") + 1);
            law.setDirty();
            MetroFight.title(p, "§6賭博王に勝った", "§f「見事。その運と眼に、帽子を取ろう」", 10, 80, 30);
            if (anew) {                                                 // (its prize once a day)
                MetroWorks.earn(p, Metro.JACKPOT, 128);
                MetroWorks.give(p, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 1));
                MetroWorks.credit(l, p, 10);
            }
            l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1.5F, 1F);
        } else {
            MetroFight.title(p, "§7賭博王の勝ち", "§f「また来るといい。卓はいつでも空けてある」", 10, 60, 20);
        }
    }
}
