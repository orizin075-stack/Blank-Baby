package jp.oror.reborn.metro;

import java.util.Arrays;
import java.util.List;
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
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r119, SG-C20 C26) Five of the city's tables are in a cheat's hands every day. There, and nowhere else, a win may slip away under his fingers; but whenever it does he breaks out in a sweat, and the public record tells on which side of the city such a
 * table stands. Who names him has all he lost there back and a reward; who names an honest man pays for the trouble. Nobody is ruined by it: he only dares it with stakes of fifty at most.
 */
final class MetroCheat {
    static final int A_DAY = 5, REWARD = 500, TROUBLE = 100, MOST = 50;

    private MetroCheat() {
    }

    private static int day(ServerLevel l) {
        return (int) (l.getServer().overworld().getGameTime() / 24000) + 1;
    }

    /** The day's five, wherever they stand. */
    static List<MetroTables.Table> today(ServerLevel l) {
        List<MetroTables.Table> all = MetroTables.dice(l);
        RandomSource r = RandomSource.create(day(l) * 60013L + 5);
        java.util.Set<MetroTables.Table> five = new java.util.LinkedHashSet<>();
        while (five.size() < Math.min(A_DAY, all.size())) {
            five.add(all.get(r.nextInt(all.size())));
        }
        return List.copyOf(five);
    }

    private static boolean caught(ServerLevel l, BlockPos at) {
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        return c.getInt("CheatDay") == day(l) && Arrays.stream(c.getLongArray("Cheats")).anyMatch(k -> k == at.asLong());
    }

    static boolean crooked(ServerLevel l, MetroTables.Table t) {
        return !caught(l, t.at()) && today(l).contains(t);
    }

    /** A win was to be paid there: does it slip away? He sweats when it does. */
    static boolean slips(ServerLevel l, MetroTables.Table t) {
        return crooked(l, t) && l.getRandom().nextInt(100) < 45;
    }

    static void sweats(ServerLevel l, net.minecraft.world.entity.Entity dealer) {
        if (dealer != null) {
            l.sendParticles(ParticleTypes.SPLASH, dealer.getX(), dealer.getEyeY() + .3, dealer.getZ(), 14, .22, .12, .22, 0);
            l.playSound(null, dealer.blockPosition(), SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, SoundSource.NEUTRAL, 1F, 1.2F);
        }
    }

    /** What he has lost at that table today (a win makes it less). */
    static void lost(ServerLevel l, UUID id, BlockPos at, int n) {
        CompoundTag f = MetroLaw.of(l).file(id);
        if (f.getInt("LostDay") != day(l)) {
            f.putInt("LostDay", day(l));
            f.put("Lost", new CompoundTag());
        }
        CompoundTag q = f.getCompound("Lost");
        q.putInt(Long.toString(at.asLong()), q.getInt(Long.toString(at.asLong())) + n);
        f.put("Lost", q);
    }

    static MetroMenu.Choice button(int slot, ServerLevel l, MetroTables.Table t) {
        return new MetroMenu.Choice(slot, MetroMenu.icon(new ItemStack(Items.BELL), "§cイカサマだと訴える", "街には毎日" + A_DAY + "台、イカサマ師の卓がまぎれています", "勝ちが逃げる時、札師は冷や汗をかきます", "当たり：この卓で今日失った分と、賞金" + REWARD + "枚", "はずれ：迷惑料" + TROUBLE + "枚"), p -> accuse(p, l, t));
    }

    static boolean accuse(ServerPlayer p, ServerLevel l, MetroTables.Table t) {
        UUID id = p.getUUID();
        p.closeContainer();
        if (crooked(l, t)) {
            CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY), f = MetroLaw.of(l).file(id);
            long[] had = c.getInt("CheatDay") == day(l) ? c.getLongArray("Cheats") : new long[0], now = Arrays.copyOf(had, had.length + 1);
            now[had.length] = t.at().asLong();
            c.putInt("CheatDay", day(l));
            c.putLongArray("Cheats", now);
            int back = f.getInt("LostDay") == day(l) ? Math.max(0, f.getCompound("Lost").getInt(Long.toString(t.at().asLong()))) : 0;
            MetroChips.add(l, id, REWARD + back);
            MetroWorks.credit(l, p, 5);
            f.putInt("Unmasked", f.getInt("Unmasked") + 1);
            MetroLaw.of(l).setDirty();
            l.playSound(null, t.at(), SoundEvents.BELL_BLOCK, SoundSource.PLAYERS, 1.5F, 1F);
            l.players().forEach(q -> q.sendSystemMessage(Component.literal("§6【摘発】§e" + p.getGameProfile().getName() + "§f が「" + t.kind().name + "」の卓のイカサマを見破りました！　賞金 §e" + REWARD + "枚§f" + (back > 0 ? "、取り返した分 §e" + back + "枚" : ""))));
            return true;
        }
        int pay = Math.min(TROUBLE, MetroChips.has(l, id));
        MetroChips.add(l, id, -pay);
        l.playSound(null, t.at(), SoundEvents.VILLAGER_NO, SoundSource.PLAYERS, 1F, .8F);
        p.displayClientMessage(Component.literal("§7札師の手は、きれいでした……　迷惑料 " + pay + "枚"), true);
        return false;
    }

    /** What the public record says of those not yet found. */
    static String hint(ServerLevel l) {
        int[] n = new int[4];
        for (MetroTables.Table t : today(l)) {
            if (!caught(l, t.at())) {
                n[t.at().getZ() > 300 ? t.at().getX() < 0 ? 0 : 1 : t.at().getZ() < -300 ? 2 : 3]++;
            }
        }
        String[] w = {"ストリップ南の西側", "ストリップ南の東側", "旧市街のほう", "中央のあたり"};
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 4; i++) {
            b.append(n[i] > 0 ? (b.isEmpty() ? "" : "、") + w[i] + "に" + n[i] + "台" : "");
        }
        return b.isEmpty() ? "今日のイカサマ師は、もう残っていません" : b.toString();
    }

    /** (the checks) */
    static String trial(ServerPlayer p, ServerLevel l) {
        List<MetroTables.Table> five = today(l);
        MetroTables.Table t = five.get(0), honest = MetroTables.dice(l).stream().filter(q -> !five.contains(q)).findFirst().orElseThrow();
        UUID id = p.getUUID();
        MetroLaw.of(l).file(MetroLife.CITY).remove("CheatDay");
        int slip = 0;
        for (int i = 0; i < 1000; i++) {
            slip += slips(l, t) ? 1 : 0;
            slip += slips(l, honest) ? 100000 : 0;
        }
        MetroChips.add(l, id, 1000);
        lost(l, id, t.at(), 70);
        int had = MetroChips.has(l, id);
        boolean wrong = accuse(p, l, honest);
        int fee = had - MetroChips.has(l, id);
        boolean right = accuse(p, l, t);
        int got = MetroChips.has(l, id) - had + fee;
        boolean gone = !crooked(l, t);
        MetroLaw.of(l).file(MetroLife.CITY).remove("CheatDay");
        return five.size() < 4 || slip < 350 || slip > 550 || wrong || fee != TROUBLE || !right || got != REWARD + 70 || !gone ? five.size() + " tables, slips " + slip + ", wrong " + wrong + " fee " + fee + ", right " + right + " got " + got + ", gone " + gone : null;
    }
}
