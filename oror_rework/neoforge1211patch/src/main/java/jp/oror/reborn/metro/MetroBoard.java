package jp.oror.reborn.metro;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.numbers.BlankFormat;
import net.minecraft.network.protocol.game.ClientboundResetScorePacket;
import net.minecraft.network.protocol.game.ClientboundSetDisplayObjectivePacket;
import net.minecraft.network.protocol.game.ClientboundSetObjectivePacket;
import net.minecraft.network.protocol.game.ClientboundSetScorePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.scores.DisplaySlot;
import net.minecraft.world.scores.Objective;
import net.minecraft.world.scores.Scoreboard;
import net.minecraft.world.scores.criteria.ObjectiveCriteria;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

/**
 * (r121) The little board at the side of the picture, for whoever is in the city of play: his chips, his standing among the others, what he has running. It is sent to him alone, and only the lines that have changed; whoever does not want it puts it away
 * (/oror board). And what goes with money among people: the list of the rich, chips given from hand to hand, the lounge.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroBoard {
    private static final String NAME = "oror_city";
    private static final Map<UUID, String[]> SENT = new HashMap<>();
    private static final Objective OBJECTIVE = new Objective(new Scoreboard(), NAME, ObjectiveCriteria.DUMMY, Component.literal("§6§l不夜賭都"), ObjectiveCriteria.RenderType.INTEGER, false, BlankFormat.INSTANCE);

    private MetroBoard() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("board").executes(c -> turn(c.getSource()))).then(Commands.literal("mart").then(Commands.argument("words", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(c -> MetroMart.seek(c.getSource().getPlayerOrException(), com.mojang.brigadier.arguments.StringArgumentType.getString(c, "words"))))).then(Commands.literal("pocket").executes(c -> {
            ServerPlayer p = c.getSource().getPlayerOrException();
            if (Metro.at(p.serverLevel()) != Metro.JACKPOT) {
                return 0;
            }
            MetroDealer.carried(p, p.serverLevel());
            return 1;
        })));
    }

    private static int turn(CommandSourceStack s) throws CommandSyntaxException {
        ServerPlayer p = s.getPlayerOrException();
        ServerLevel l = Metro.JACKPOT.level(p.getServer());
        if (l == null) {
            return 0;
        }
        toggle(p, l);
        return 1;
    }

    private static void toggle(ServerPlayer p, ServerLevel l) {
        CompoundTag f = MetroHouse.file(l, p.getUUID());
        f.putBoolean("NoBoard", !f.getBoolean("NoBoard"));
        MetroHouse.kept(l);
        if (f.getBoolean("NoBoard")) {
            away(p);
        }
        MetroHouse.bar(p, f.getBoolean("NoBoard") ? "§7情報板をしまいました（/oror board で戻せます）" : "§e情報板を出しました");
    }

    private static void away(ServerPlayer p) {
        if (SENT.remove(p.getUUID()) != null) {
            p.connection.send(new ClientboundSetObjectivePacket(OBJECTIVE, ClientboundSetObjectivePacket.METHOD_REMOVE));
        }
    }

    @SubscribeEvent
    public static void leaves(PlayerEvent.PlayerChangedDimensionEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && e.getFrom() == Metro.JACKPOT.key) {
            away(p);
        }
    }

    @SubscribeEvent
    public static void gone(PlayerEvent.PlayerLoggedOutEvent e) {
        SENT.remove(e.getEntity().getUUID());
    }

    /** What stands on it for him now; an empty line is not shown. */
    static String[] lines(ServerPlayer p, ServerLevel l) {
        UUID id = p.getUUID();
        int rank = MetroChips.rank(l, id);
        List<Rich> rich = all(l);
        int place = 1;
        while (place <= rich.size() && !id.equals(rich.get(place - 1).id)) {
            place++;
        }
        int owes = MetroChips.owes(l, id), tickets = MetroDraw.held(id, l);
        long term = MetroDealer.term(l, id), duty = MetroDealer.onDuty(l, id);
        String doing = MetroSport.doing(id);
        return new String[] {"§fクラウン §e§l" + String.format("%,d", MetroChips.has(l, id)) + "枚", "§7" + MetroChips.TITLE[rank] + "　" + (rich.size() > 1 ? place + "位／" + rich.size() + "人" : ""), owes > 0 ? "§c借り " + owes + "枚" : "",
            "§f抽選 §b" + MetroHouse.time(MetroDraw.PERIOD - l.getGameTime() % MetroDraw.PERIOD / 20 * 20) + (tickets > 0 ? " §7券" + tickets + "枚" : ""), "§f大当たり §6" + String.format("%,d", MetroMachines.pot(l)), "§f沼 §6" + String.format("%,d", MetroMire.pot(l)),
            MetroRace.laid(id), doing == null ? "" : "§b" + doing, duty > 0 ? "§b夜警 " + MetroHouse.time(duty / 20 * 20) : "", term > 0 ? "§7留置場 " + term / 20 + "秒" : MetroLaw.of(l).sought(l, id) ? "§c追われている" : "", MetroDealer.banned(l, id) > 0 ? "§5隠し物あり" : ""};
    }

    static void tick(ServerLevel l) {
        if (l.getGameTime() % 20 != 5) {
            return;
        }
        boolean other = l.getServer().getScoreboard().getDisplayObjective(DisplaySlot.SIDEBAR) != null;
        for (ServerPlayer p : l.players()) {
            CompoundTag f = MetroHouse.file(l, p.getUUID());
            if (!f.getString("Name").equals(p.getGameProfile().getName())) {
                f.putString("Name", p.getGameProfile().getName());
                MetroHouse.kept(l);
            }
            if (other || f.getBoolean("NoBoard")) {
                away(p);
                continue;
            }
            String[] now = lines(p, l), was = SENT.get(p.getUUID());
            if (was == null) {
                p.connection.send(new ClientboundSetObjectivePacket(OBJECTIVE, ClientboundSetObjectivePacket.METHOD_ADD));
                p.connection.send(new ClientboundSetDisplayObjectivePacket(DisplaySlot.SIDEBAR, OBJECTIVE));
                was = new String[now.length];
                java.util.Arrays.fill(was, "");
            }
            for (int i = 0; i < now.length; i++) {
                if (!now[i].equals(was[i])) {
                    p.connection.send(now[i].isEmpty() ? new ClientboundResetScorePacket("line" + i, NAME) : new ClientboundSetScorePacket("line" + i, NAME, now.length - i, Optional.of(Component.literal(now[i])), Optional.empty()));
                }
            }
            SENT.put(p.getUUID(), now);
        }
    }

    // ---- the list of the rich, and gifts

    private record Rich(String name, int has, UUID id) {
    }

    /** Players and regulars of the city, the richest first. */
    private static List<Rich> all(ServerLevel l) {
        List<Rich> a = new ArrayList<>();
        MetroLaw.of(l).rich().forEach(e -> a.add(new Rich(e.getValue().getString("Name"), e.getValue().getInt("Chips"), e.getKey())));
        for (int i = 0; i < MetroGuests.REGULAR.length; i++) {
            a.add(new Rich(MetroGuests.REGULAR[i], MetroGuests.regular(l, i), null));
        }
        a.sort((x, y) -> Integer.compare(y.has, x.has));
        return a;
    }

    static void rich(ServerPlayer p, ServerLevel l) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        List<Rich> all = all(l);
        Item[] crown = {Items.NETHERITE_HELMET, Items.DIAMOND_HELMET, Items.GOLDEN_HELMET};
        for (int i = 0; i < Math.min(9, all.size()); i++) {
            Rich r = all.get(i);
            CompoundTag f = r.id == null ? new CompoundTag() : MetroHouse.file(l, r.id);
            MetroWorks.chose(q, 9 + i, new ItemStack(i < 3 ? crown[i] : Items.LEATHER_HELMET), (p.getUUID().equals(r.id) ? "§a" : r.id == null ? "§f" : "§e") + (i + 1) + "位　" + r.name + "　" + String.format("%,d", r.has) + "枚",
                r.id == null ? "この街の常連。賭場の席で、ときどき会える" : "これまでの賭け " + String.format("%,d", f.getInt("Laid")) + "枚\n一度の最高 " + String.format("%,d", f.getInt("Best")) + "枚" + (f.getInt("Mires") > 0 ? "\n§6底なし沼を破った者" : ""), t -> {
                });
        }
        int k = 0;
        for (ServerPlayer o : l.players()) {
            if (o != p && k < 7) {
                MetroWorks.chose(q, 19 + k++, new ItemStack(Items.PAPER), "§d" + o.getGameProfile().getName() + " に贈り札を渡す", "押すと、いくら渡すかを選べる", t -> gift(t, l, o.getUUID()));
            }
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.BOOK), "§6長者番付", "口座のクラウンの多い順\n下の札から、この街にいる人へクラウンを贈れます", t -> {
        });
        MetroWorks.chose(q, 8, new ItemStack(Items.ITEM_FRAME), "§f画面わきの情報板を" + (MetroHouse.file(l, p.getUUID()).getBoolean("NoBoard") ? "出す" : "しまう"), "/oror board でも", t -> {
            toggle(t, l);
            rich(t, l);
        });
        MetroWorks.chose(q, 0, new ItemStack(Items.BUNDLE), "§f隠しポケットの中を見る", "/oror pocket でも", t -> MetroDealer.carried(t, l));
        MetroMenu.open(p, "長者番付", 3, q);
    }

    private static void gift(ServerPlayer p, ServerLevel l, UUID to) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int[] s = {100, 1000, 10000};
        for (int i = 0; i < 3; i++) {
            int n = s[i];
            MetroWorks.chose(q, 11 + i * 2, MetroCoin.icon(n), "§e" + n + "枚を贈る", "", t -> give(t, l, to, n));
        }
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "贈り札", 3, q);
    }

    static boolean give(ServerPlayer p, ServerLevel l, UUID to, int n) {
        if (!MetroChips.free(p, l)) {
            return false;
        }
        if (MetroChips.has(l, p.getUUID()) < n) {
            MetroHouse.bar(p, "§7口座に" + n + "枚ありません");
            return false;
        }
        MetroChips.add(l, p.getUUID(), -n);
        MetroChips.add(l, to, n);
        ServerPlayer o = MetroHouse.guest(l, to);
        MetroHouse.say(o, "§d" + p.getGameProfile().getName() + " から贈り札――§e" + n + "枚");
        MetroHouse.sound(o, SoundEvents.PLAYER_LEVELUP, 1.4F);
        MetroHouse.bar(p, "§d" + n + "枚を贈りました");
        return true;
    }

    // ---- the lounge

    private record Drink(String name, Item icon, int price, net.minecraft.core.Holder<MobEffect> does, int ticks, int level, String says) {
    }

    private static final Drink[] DRINKS = {new Drink("夜明けの珈琲", Items.BROWN_DYE, 30, MobEffects.MOVEMENT_SPEED, 6000, 0, "足どりが軽くなる（5分）"), new Drink("琥珀の一杯", Items.HONEY_BOTTLE, 60, MobEffects.DAMAGE_RESISTANCE, 6000, 0, "少しのことでは動じない（5分）"),
        new Drink("青い星", Items.LIGHT_BLUE_DYE, 60, MobEffects.NIGHT_VISION, 12000, 0, "夜の隅まで見える（10分）"), new Drink("跳ね兎のソーダ", Items.LIME_DYE, 60, MobEffects.JUMP, 3600, 1, "高く跳べる（3分）。跳び渡りの館では、始める前に抜ける"), new Drink("冠の杯", Items.GOLDEN_CARROT, 200, MobEffects.REGENERATION, 1200, 1, "傷がふさがっていく（1分）")};

    static void lounge(ServerPlayer p, ServerLevel l) {
        int rank = MetroChips.rank(l, p.getUUID());
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < DRINKS.length; i++) {
            Drink d = DRINKS[i];
            int price = rank >= 2 ? 0 : d.price;
            MetroWorks.chose(q, 11 + i, new ItemStack(d.icon), "§e" + d.name + "　" + (price == 0 ? "ご招待" : price + "枚"), d.says, t -> {
                if (price == 0 || MetroChips.take(t, l, price)) {
                    t.addEffect(new MobEffectInstance(d.does, d.ticks, d.level, false, false, true));
                    MetroHouse.sound(t, SoundEvents.GENERIC_DRINK, 1F);
                    MetroHouse.bar(t, "§f" + d.name + "――" + d.says);
                }
            });
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.BELL), "§d給仕の小声", "今日だけの話をひとつ（一日一度）", t -> {
            if (!MetroHouse.daily(l, t.getUUID(), "Word", 1)) {
                MetroHouse.bar(t, "§7「今日の話は、もうしましたよ」");
                return;
            }
            net.minecraft.core.BlockPos at = MetroDealer.at(MetroHouse.plan(l), MetroHouse.shift(l));
            String quarter = MetroHouse.plan(l).quarter(at.getX(), at.getZ());
            MetroHouse.say(t, switch (l.getRandom().nextInt(3)) {
                case 0 -> "§d給仕§f「黒い外套の人なら、" + (quarter.isEmpty() ? "街なか" : quarter) + "の、" + at.getX() / 50 * 50 + ", " + at.getZ() / 50 * 50 + " あたりで見ましたよ」";
                case 1 -> "§d給仕§f「緑の家の買い値、いまは1つ" + MetroDealer.rate(l) + "枚だそうです」";
                default -> "§d給仕§f「底なし沼は、もう" + String.format("%,d", MetroMire.pot(l)) + "枚。……釘と、玉と、風と、しみ。四つだと聞きました」";
            });
        });
        MetroWorks.chose(q, 4, new ItemStack(Items.AMETHYST_SHARD), "§f空の港・会員ラウンジ", rank >= 2 ? "金の客からは、飲み物はすべてご招待" : "金の客になると、飲み物はすべてご招待", t -> {
        });
        MetroMenu.open(p, "会員ラウンジ", 3, q);
    }

    static void over() {
        SENT.clear();
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID(), o = new UUID(121L, 1L);
        MetroHouse.file(l, id).putString("Name", "OrorTester");
        MetroHouse.file(l, o).putString("Name", "Other");
        MetroHouse.file(l, o).putInt("Chips", 7);
        MetroHouse.file(l, id).remove("Debt");
        MetroChips.add(l, id, 1000);
        int had = MetroChips.has(l, id);
        boolean gave = give(p, l, o, 100);
        if (!gave || MetroChips.has(l, id) != had - 100 || MetroChips.has(l, o) != 107) {
            bad.add("the gift: " + gave + ", " + had + " -> " + MetroChips.has(l, id) + ", the other has " + MetroChips.has(l, o));
        }
        String[] s = lines(p, l);
        if (s.length != 11 || !s[0].contains(String.format("%,d", had - 100)) || !s[3].contains(":")) {
            bad.add("the board: " + String.join(" | ", s));
        }
        rich(p, l);
        if (MetroMenu.last.size() < 5) {
            bad.add("the list of the rich has " + MetroMenu.last.size() + " entries");
        }
        lounge(p, l);
        MetroMenu.last.get(1).does().accept(p);
        if (!p.hasEffect(MobEffects.DAMAGE_RESISTANCE)) {
            bad.add("the drink does nothing");
        }
        p.removeAllEffects();
        MetroLaw.of(l).forget(o);
        return bad;
    }
}
