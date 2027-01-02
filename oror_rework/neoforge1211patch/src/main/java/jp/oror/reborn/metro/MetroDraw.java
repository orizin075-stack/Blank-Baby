package jp.oror.reborn.metro;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r118, SG-C40 C61: the great clock of the draw on the Crown Square) Every ten minutes three figures are drawn before the tower for all to see. A ticket is two of gold and has a number from 000 to 999: the last figure right pays 7, the last
 * two 50, all three 800, which is 94 parts of a hundred, and that is written on the counter. The draw is made and kept before the wheels turn; who is not there finds his winnings at the counter when he comes back.
 */
final class MetroDraw {
    static final int PERIOD = 12000, PRICE = 2, MOST = 10;
    private static final int X = 0, Y = 126, Z = 150, SHOW = 170;
    private static Entity clock;
    private static final Entity[] WHEELS = new Entity[3];
    private static int drawn = -1;

    private MetroDraw() {
    }

    static int pays(int ticket, int number) {
        return ticket == number ? 800 : ticket % 100 == number % 100 ? 50 : ticket % 10 == number % 10 ? 7 : 0;
    }

    /** The draw a ticket bought now is for. In its last three seconds none is sold. */
    private static int next(ServerLevel l) {
        return (int) (l.getGameTime() / PERIOD) + 1;
    }

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        collect(p, l);
        long left = PERIOD - l.getGameTime() % PERIOD;
        int[] mine = tickets(p.getUUID(), l);
        List<MetroMenu.Choice> q = new ArrayList<>();
        MetroWorks.chose(q, 4, new ItemStack(Items.CLOCK), "§e次の大抽選まで " + time(left), "1枚 金" + PRICE + "本、1回に" + MOST + "枚まで\n下1けたが一致（10回に1回）… 金7本\n下2けた（100回に1回）… 金50本\n3けた全部（1000回に1回）… 金800本\n戻る割合 94％"
            + (l.getServer() == null ? "" : "\n前回の番号 " + last(l)), t -> {
            });
        for (int[] c : new int[][] {{11, 1}, {13, 5}, {15, 10}}) {
            MetroWorks.chose(q, c[0], new ItemStack(Items.PAPER, c[1]), "§fおまかせ " + c[1] + "枚", "金" + c[1] * PRICE + "本", t -> {
                buy(t, l, c[1]);
                open(t, l, w);
            });
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.NAME_TAG), "§aあなたの抽選券 " + mine.length + "枚", mine.length == 0 ? "まだありません" : numbers(mine), t -> {
        });
        MetroMenu.open(p, w.name(), 3, q);
    }

    private static String numbers(int[] of) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < of.length; i++) {
            b.append(i == 0 ? "" : i % 5 == 0 ? "\n" : "　").append(String.format(Locale.ROOT, "%03d", of[i]));
        }
        return b.toString();
    }

    private static String time(long ticks) {
        return String.format(Locale.ROOT, "%d:%02d", ticks / 1200, ticks / 20 % 60);
    }

    private static String last(ServerLevel l) {
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        return c.contains("Draw") ? String.format(Locale.ROOT, "%03d", c.getInt("Draw")) : "―";
    }

    private static int[] tickets(UUID id, ServerLevel l) {
        CompoundTag f = MetroLaw.of(l).file(id);
        return f.getInt("DrawFor") == next(l) ? f.getIntArray("DrawHas") : new int[0];
    }

    static int held(UUID id, ServerLevel l) {
        return tickets(id, l).length;
    }

    static void buy(ServerPlayer p, ServerLevel l, int n) {
        int[] has = tickets(p.getUUID(), l);
        if (PERIOD - l.getGameTime() % PERIOD < 60 || has.length + n > MOST) {
            p.displayClientMessage(Component.literal(has.length + n > MOST ? "§71回に" + MOST + "枚までです" : "§7まもなく抽選です。次の回をお待ちください"), true);
            return;
        }
        if (!MetroWorks.pay(p, Metro.JACKPOT, n * PRICE)) {
            return;
        }
        int[] now = Arrays.copyOf(has, has.length + n);
        for (int i = has.length; i < now.length; i++) {
            now[i] = l.getRandom().nextInt(1000);
        }
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        f.putInt("DrawFor", next(l));
        f.putIntArray("DrawHas", now);
        f.putInt("Staked", f.getInt("Staked") + n * PRICE);
        MetroLaw.of(l).setDirty();
        l.playSound(null, p.blockPosition(), SoundEvents.VILLAGER_WORK_CARTOGRAPHER, SoundSource.PLAYERS, 1F, 1.2F);
    }

    /** What his tickets of draws gone by have won, if he has not been told yet. */
    static void collect(ServerPlayer p, ServerLevel l) {
        MetroLaw law = MetroLaw.of(l);
        CompoundTag f = law.file(p.getUUID()), c = law.file(MetroLife.CITY);
        int owed = f.getInt("DrawOwed");
        if (owed > 0) {                                                 // (r118: from a game he left in the middle)
            f.remove("DrawOwed");
            law.setDirty();
            MetroWorks.give(p, new ItemStack(Items.GOLD_INGOT, owed));
            p.displayClientMessage(Component.literal("§6お預かりしていた勝ち分、金" + owed + "本をお返しします"), false);
        }
        int of = f.getInt("DrawFor");
        int[] has = f.getIntArray("DrawHas");
        if (has.length == 0 || of >= next(l) || drawn >= 0 && of == c.getInt("DrawAt")) {
            return;
        }
        String k = "Draw_" + of;
        f.remove("DrawHas");
        law.setDirty();
        if (!c.contains(k)) {                                           // (nobody was in the city when it was due: the stake goes back)
            MetroWorks.give(p, new ItemStack(Items.GOLD_INGOT, has.length * PRICE));
            p.displayClientMessage(Component.literal("§7留守のあいだ抽選は開かれませんでした。券の代金をお返しします"), false);
            return;
        }
        int won = 0;
        for (int t : has) {
            won += pays(t, c.getInt(k));
        }
        String n = String.format(Locale.ROOT, "%03d", c.getInt(k));
        if (won > 0) {
            f.putInt("Won", f.getInt("Won") + won);
            MetroWorks.give(p, new ItemStack(Items.GOLD_INGOT, won));
            p.displayClientMessage(Component.literal("§6§l大抽選 " + n + "　当たり！ 金" + won + "本"), false);
            l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1.2F);
        } else {
            p.displayClientMessage(Component.literal("§7大抽選 " + n + "　あなたの券は外れました"), false);
        }
    }

    static void tick(ServerLevel l) {
        long now = l.getGameTime(), left = PERIOD - now % PERIOD;
        boolean near = l.players().stream().anyMatch(p -> p.distanceToSqr(X, Y, Z) < 130 * 130);
        if (left == PERIOD && !l.players().isEmpty()) {
            CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
            int number = l.getRandom().nextInt(1000), at = (int) (now / PERIOD);
            c.putInt("Draw", number);
            c.putInt("DrawAt", at);
            c.putInt("Draw_" + at, number);
            c.remove("Draw_" + (at - 500));
            MetroLaw.of(l).setDirty();
            drawn = 0;
        }
        if (left == 1200 && !l.players().isEmpty()) {
            l.players().forEach(p -> p.displayClientMessage(Component.literal("§e王冠広場の大抽選まで、あと1分"), true));
        }
        if (drawn >= 0) {
            show(l, near);
            if (++drawn > SHOW) {
                drawn = -1;
                for (int i = 0; i < 3; i++) {
                    if (WHEELS[i] != null) {
                        WHEELS[i].discard();
                        WHEELS[i] = null;
                    }
                }
            }
        }
        if (drawn >= 0 || !near || !l.isLoaded(net.minecraft.core.BlockPos.containing(X, Y, Z))) {
            if (clock != null) {
                clock.discard();
                clock = null;
            }
        } else if (now % 20 == 0) {
            String s = "§6王冠広場の大抽選\n§e" + time(left) + "\n§7前回 " + last(l);
            if (clock == null || clock.isRemoved()) {
                clock = MetroTaboo.show(l, MetroTaboo.text(s, 7F).replace("view_range:1.2f", "view_range:3f"), X + .5, Y, Z + .5);
            } else {
                say(clock, s);
            }
        }
    }

    /** The three wheels: they stop from the left, the last one slowly. */
    private static void show(ServerLevel l, boolean near) {
        int number = MetroLaw.of(l).file(MetroLife.CITY).getInt("Draw");
        int[] fig = {number / 100, number / 10 % 10, number % 10}, stop = {50, 85, 130};
        for (int i = 0; i < 3 && near; i++) {
            boolean still = drawn >= stop[i];
            if (drawn % (drawn > 95 ? 5 : 3) != 0 && drawn != stop[i]) {
                continue;
            }
            String s = (still ? "§e§l" : "§f") + (still ? fig[i] : (fig[i] + drawn * 7 + i * 3) % 10);
            if (WHEELS[i] == null || WHEELS[i].isRemoved()) {
                WHEELS[i] = MetroTaboo.show(l, MetroTaboo.text(s, 26F).replace("view_range:1.2f", "view_range:3f"), X + .5 + (i - 1) * 7, Y, Z + .5);
            } else {
                say(WHEELS[i], s);
            }
            l.playSound(null, X, Y, Z, drawn == stop[i] ? SoundEvents.BELL_BLOCK : SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.RECORDS, 5F, drawn == stop[i] ? .8F + i * .2F : 1.4F);
        }
        if (drawn == 135) {
            for (int i = 0; i < 40 && near; i++) {
                double a = i * Math.PI / 20;
                l.sendParticles(ParticleTypes.FIREWORK, X + .5 + Math.cos(a) * 12, Y + 4, Z + .5 + Math.sin(a) * 6, 3, .3, .3, .3, .12);
            }
        }
        if (drawn == 140) {
            String n = String.format(Locale.ROOT, "%03d", number);
            drawn = -1;
            l.players().forEach(p -> {
                p.displayClientMessage(Component.literal("§6王冠広場の大抽選　§e§l" + n), true);
                collect(p, l);
            });
            drawn = 140;
        }
    }

    private static void say(Entity e, String s) {
        try {
            CompoundTag all = e.saveWithoutId(new CompoundTag());
            String j = Component.Serializer.toJson(Component.literal(s), net.minecraft.core.RegistryAccess.EMPTY).replace("\\", "\\\\").replace("'", "\\'");
            all.merge(TagParser.parseTag("{text:'" + j + "'}"));
            e.load(all);
        } catch (CommandSyntaxException ex) {
            throw new IllegalStateException(s, ex);
        }
    }
}
