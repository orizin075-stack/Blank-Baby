package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * (r118, SG-C07 C16 C33 C34) Twenty-one at the real tables of the city: a dealer stands up on the other side, the cards lie large over the cloth for everybody to see, the stake in chips beside them. A click on the table: one more card; sneaking:
 * it is enough; who thinks longer than twenty seconds has had enough. The dealer's second card is nobody's to see, and is told to no machine, before it is turned. He draws to seventeen; twenty-one out of two cards pays two and a half.
 */
final class MetroTable {
    private static final int THINKS = 400, SHOWS = 90;
    private static final String[] SUIT = {"§0♠", "§c♥", "§0♣", "§c♦"};

    private static final class Game {
        UUID who;
        ServerLevel level;
        BlockPos middle;
        Direction side;                                                 // from the table to him
        int stake, since, told = -1, won;
        boolean over;
        final List<Integer> his = new ArrayList<>(), mine = new ArrayList<>();
        final List<Entity> shown = new ArrayList<>();
        Entity dealer;
    }

    private static final Map<BlockPos, Game> GAMES = new HashMap<>();

    private MetroTable() {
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

    private static int card(RandomSource r) {
        return r.nextInt(52);
    }

    /** What comes back of a stake, when both have done. */
    static int pays(List<Integer> mine, List<Integer> his, int stake) {
        int a = count(mine), b = count(his);
        boolean first = mine.size() == 2 && a == 21, second = his.size() == 2 && b == 21;
        return a > 21 ? 0 : first && !second ? stake + (stake * 3 + 1) / 2 : second && !first ? 0 : b > 21 || a > b ? stake * 2 : a == b ? stake : 0;
    }

    private static BlockPos middle(ServerLevel l, BlockPos at) {
        int x0 = 0, x1 = 0, z0 = 0, z1 = 0;
        while (x0 > -5 && cloth(l, at.offset(x0 - 1, 0, 0))) {
            x0--;
        }
        while (x1 < 5 && cloth(l, at.offset(x1 + 1, 0, 0))) {
            x1++;
        }
        while (z0 > -5 && cloth(l, at.offset(0, 0, z0 - 1))) {
            z0--;
        }
        while (z1 < 5 && cloth(l, at.offset(0, 0, z1 + 1))) {
            z1++;
        }
        return at.offset(Math.floorDiv(x0 + x1, 2), 0, Math.floorDiv(z0 + z1, 2));
    }

    private static boolean cloth(ServerLevel l, BlockPos p) {
        BlockState s = l.getBlockState(p);
        return s.is(Blocks.GREEN_CARPET) || s.is(Blocks.RED_CARPET) || s.is(Blocks.BLACK_CARPET);
    }

    /** /oror metro table: as if he had touched the nearest cloth. */
    static int nearest(ServerPlayer p) {
        for (BlockPos q : BlockPos.withinManhattan(p.blockPosition(), 6, 2, 6)) {
            if (cloth(p.serverLevel(), q) && p.serverLevel().getBlockState(q.below()).is(net.minecraft.tags.BlockTags.PLANKS)) {
                click(p, p.serverLevel(), q.immutable());
                return 1;
            }
        }
        return 0;
    }

    static void click(ServerPlayer p, ServerLevel l, BlockPos at) {
        BlockPos mid = middle(l, at);
        Game g = GAMES.get(mid);
        if (g != null && !g.who.equals(p.getUUID())) {
            p.displayClientMessage(Component.literal("§7この卓は、ほかの人が勝負中です"), true);
            return;
        }
        if (g != null) {
            if (!g.over && l.getGameTime() - g.since > 5) {
                if (p.isShiftKeyDown()) {
                    stand(g, p);
                } else {
                    g.mine.add(card(l.getRandom()));
                    g.since = (int) l.getGameTime();
                    sound(g, 1.2F);
                    lay(g);
                    if (count(g.mine) >= 21) {
                        stand(g, p);
                    }
                }
            }
            return;
        }
        if (GAMES.values().stream().anyMatch(q -> q.who.equals(p.getUUID()))) {
            p.displayClientMessage(Component.literal("§7別の卓の勝負が、まだ終わっていません"), true);
            return;
        }
        int stake = Math.max(1, Math.min(16, p.getMainHandItem().is(Items.GOLD_INGOT) ? p.getMainHandItem().getCount() : 1));
        if (p.isShiftKeyDown()) {
            p.sendSystemMessage(Component.literal("§e二十一§f　21に近い方が勝ち、超えたら負け。絵札は10、Aは1か11。卓に触れる＝もう1枚、しゃがんで触れる＝止める（20秒で自動で止まる）。親は17以上で止まる。勝ち2倍・引き分けは返金・最初の2枚で21なら2.5倍。賭けは手に持った金の延べ棒（1〜16本）"));
            return;
        }
        if (!MetroWorks.pay(p, Metro.JACKPOT, stake)) {
            return;
        }
        g = new Game();
        g.who = p.getUUID();
        g.level = l;
        g.middle = mid;
        g.side = Direction.getNearest(p.getX() - mid.getX() - .5, 0, p.getZ() - mid.getZ() - .5);
        g.stake = stake;
        g.since = (int) l.getGameTime();
        RandomSource r = l.getRandom();
        g.mine.add(card(r));
        g.his.add(card(r));
        g.mine.add(card(r));
        g.his.add(card(r));
        GAMES.put(mid, g);
        dealer(g);
        sound(g, 1F);
        lay(g);
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        f.putInt("Staked", f.getInt("Staked") + stake);
        MetroLaw.of(l).setDirty();
        if (count(g.mine) == 21) {
            stand(g, p);
        }
    }

    /** One of the house, across the cloth from him. */
    private static void dealer(Game g) {
        for (int k = 2; k < 5; k++) {
            BlockPos q = g.middle.relative(g.side.getOpposite(), k).below();
            if (g.level.getBlockState(q).getCollisionShape(g.level, q).max(Direction.Axis.Y) < .1 && g.level.getBlockState(q.above()).getCollisionShape(g.level, q.above()).isEmpty()   // (the great halls are carpeted)
                && g.level.getBlockState(q.below()).isFaceSturdy(g.level, q.below(), Direction.UP)) {
                g.dealer = MetroTaboo.show(g.level, String.format(Locale.ROOT, "{id:\"minecraft:villager\",NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:'\"札師\"',VillagerData:{type:\"minecraft:swamp\",profession:\"minecraft:none\",level:1},Rotation:[%.1ff,0f]}",
                    g.side.toYRot()), q.getX() + .5, q.getY(), q.getZ() + .5);
                if (g.dealer instanceof Mob m) {
                    m.setYBodyRot(g.side.toYRot());
                    m.setYHeadRot(g.side.toYRot());
                }
                return;
            }
        }
    }

    private static String face(int c) {
        return SUIT[c / 13] + MetroPlay.card(c % 13 + 1);
    }

    /** All that lies there, laid anew: his two rows of cards, the count, the chips. */
    private static void lay(Game g) {
        g.shown.forEach(Entity::discard);
        g.shown.clear();
        Direction along = g.side.getClockWise();
        double x = g.middle.getX() + .5, y = g.middle.getY(), z = g.middle.getZ() + .5;
        for (int row = 0; row < 2; row++) {
            List<Integer> h = row == 0 ? g.his : g.mine;
            for (int i = 0; i < h.size(); i++) {
                boolean hid = row == 0 && i == 1 && !g.over;
                double a = (i - (h.size() - 1) / 2.0) * .82, b = row == 0 ? -.75 : .55;
                String t = MetroTaboo.text(hid ? "§4 ▒ " : face(h.get(i)), 1.9F).replace("background:1610612736", hid ? "background:-5636096" : "background:-1");
                g.shown.add(MetroTaboo.show(g.level, t, x + along.getStepX() * a + g.side.getStepX() * b, y + (row == 0 ? 1.15 : .5), z + along.getStepZ() * a + g.side.getStepZ() * b));
            }
            String n = row == 0 ? "§7親 " + (g.over ? count(g.his) : count(g.his.subList(0, 1)) + "＋？") : "§fあなた " + count(g.mine);
            g.shown.add(MetroTaboo.show(g.level, MetroTaboo.text(n, .9F), x + g.side.getStepX() * (row == 0 ? -.75 : .55) , y + (row == 0 ? 1.75 : .2), z + g.side.getStepZ() * (row == 0 ? -.75 : .55)));
        }
        String[] chip = {"red_concrete", "blue_concrete", "yellow_concrete"};
        for (int i = 0; i < 1 + Math.min(2, g.stake / 5); i++) {        // (the more he lays, the higher it stands)
            float h = .07F * Math.min(6, g.stake - i * 5) * (g.over && g.won > g.stake ? 2 : 1);
            g.shown.add(MetroTaboo.show(g.level, MetroTaboo.block(chip[i], -.14F, 0, -.14F, .28F, Math.max(.07F, h), .28F, 1F), x + along.getStepX() * (1.35 + i * .34) + g.side.getStepX() * .3, y + .07, z + along.getStepZ() * (1.35 + i * .34) + g.side.getStepZ() * .3));
        }
    }

    private static void sound(Game g, float pitch) {
        g.level.playSound(null, g.middle, SoundEvents.BOOK_PAGE_TURN, SoundSource.BLOCKS, 1.2F, pitch);
    }

    private static void stand(Game g, ServerPlayer p) {
        g.over = true;
        g.since = (int) g.level.getGameTime();
        RandomSource r = g.level.getRandom();
        boolean sure = p != null && MetroRelic.lucky(p) && count(g.mine) <= 21;
        List<Integer> open = List.copyOf(g.his);
        for (int k = 0;; k++) {                                         // (the crooked dice: dealt again till it is a hit)
            if (count(g.mine) <= 21) {
                while (count(g.his) < 17) {
                    g.his.add(card(r));
                }
            }
            g.won = pays(g.mine, g.his, g.stake);
            if (!sure || g.won > g.stake || k > 400) {
                break;
            }
            g.his.clear();
            g.his.add(open.get(0));
            g.his.add(card(r));
        }
        lay(g);
        ServerLevel l = g.level;
        CompoundTag f = MetroLaw.of(l).file(g.who);
        f.putInt("Won", f.getInt("Won") + g.won);
        MetroLaw.of(l).setDirty();
        if (p == null) {
            f.putInt("DrawOwed", f.getInt("DrawOwed") + g.won);         // (he went away in the middle: it waits for him at the counter of the draw)
            return;
        }
        int a = count(g.mine), b = count(g.his);
        if (g.won > 0) {
            MetroWorks.give(p, new net.minecraft.world.item.ItemStack(Items.GOLD_INGOT, g.won));
        }
        p.displayClientMessage(Component.literal("§f" + a + " 対 " + b + "　" + (a > 21 ? "§721を超えました" : g.won > g.stake ? "§6勝ち！ " + g.won + "本の払い戻し" : g.won == g.stake ? "§e引き分け（返金）" : "§7親の勝ち")), true);
        if (g.won > g.stake) {
            MetroPlay.points(p, l, Math.min(6, 1 + g.won / Math.max(1, g.stake) / 2));
            l.playSound(null, g.middle, g.stake >= 8 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, .8F, 1.3F);
            l.sendParticles(ParticleTypes.WAX_ON, g.middle.getX() + .5, g.middle.getY() + 1.2, g.middle.getZ() + .5, 24, .8, .4, .8, .1);
        }
        for (Mob m : MetroLife.all(l)) {                                // those who look on
            if (m.distanceToSqr(g.middle.getX() + .5, g.middle.getY(), g.middle.getZ() + .5) < 81) {
                l.sendParticles(g.won > g.stake ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.SMOKE, m.getX(), m.getEyeY() + .5, m.getZ(), 5, .3, .2, .3, 0);
                if (g.won > g.stake && g.stake >= 4) {
                    l.playSound(null, m.blockPosition(), SoundEvents.VILLAGER_CELEBRATE, SoundSource.NEUTRAL, .7F, .9F + l.getRandom().nextFloat() * .3F);
                }
            }
        }
    }

    /** (the checks) What lies and stands at all tables now; and: he has had enough. */
    static int shown() {
        return GAMES.values().stream().mapToInt(g -> g.shown.size() + (g.dealer == null ? 0 : 100)).sum();
    }

    static void enough(ServerPlayer p) {
        GAMES.values().stream().filter(g -> !g.over && g.who.equals(p.getUUID())).toList().forEach(g -> stand(g, p));
    }

    static void tick(ServerLevel l) {
        long now = l.getGameTime();
        GAMES.values().removeIf(g -> {
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(g.who);
            boolean here = p != null && p.level() == l && p.distanceToSqr(g.middle.getX() + .5, g.middle.getY(), g.middle.getZ() + .5) < 100;
            long gone = now - g.since;
            if (!g.over) {
                if (gone >= THINKS || !here && !MetroTaboo.trial) {
                    stand(g, p);
                } else if (here && gone % 20 == 0) {
                    int left = (int) ((THINKS - gone) / 20);
                    p.displayClientMessage(Component.literal("§eもう1枚＝卓に触れる　§b止める＝しゃがんで触れる　§7" + "▮".repeat(Math.max(0, left / 2)) + "▯".repeat(Math.max(0, 10 - left / 2))), true);
                }
                return false;
            }
            if (gone < SHOWS) {
                return false;
            }
            g.shown.forEach(Entity::discard);
            if (g.dealer != null) {
                g.dealer.discard();
            }
            return true;
        });
    }

    /** (the checks) What comes back of a hundred staked, to one who stands at seventeen as the house does. */
    static double worth(RandomSource r, int hands) {
        long back = 0;
        for (int i = 0; i < hands; i++) {
            List<Integer> a = new ArrayList<>(List.of(card(r), card(r))), b = new ArrayList<>(List.of(card(r), card(r)));
            while (count(a) < 17) {
                a.add(card(r));
            }
            while (count(a) <= 21 && count(b) < 17) {
                b.add(card(r));
            }
            back += pays(a, b, 10);
        }
        return back * 10.0 / hands;
    }
}
