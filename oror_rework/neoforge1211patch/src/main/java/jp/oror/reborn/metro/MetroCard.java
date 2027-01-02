package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * (r119, SG-C17 C35 C44 C11) What gives a day in the City that Never Sleeps its shape. A card of five tasks out of the games and the trade, new every day; all five are a stamp, and ten stamps a title and a prize. And a suite of one's own in any of the
 * hotels: bought once, with a strongroom that is the same whichever desk one asks at.
 */
final class MetroCard {
    /** What is counted, how often, its look, and how it is told (# the number). */
    private record Task(String what, int many, Item icon, String says) {
    }

    private static final Task[] ALL = {new Task("play:ROULETTE", 8, Items.RED_CONCRETE, "ルーレットを#回"), new Task("win:ROULETTE", 2, Items.RED_CONCRETE, "ルーレットで#回勝つ"), new Task("win:TWENTYONE", 3, Items.BLACK_DYE, "二十一で#回勝つ"), new Task("win:BACCARAT", 3, Items.BLUE_CONCRETE, "バカラで#回勝つ"),
        new Task("win:HOLDEM", 2, Items.RED_DYE, "ホールデムで#回勝つ"), new Task("win:SICBO", 3, Items.BONE, "大小で#回勝つ"), new Task("win:CRAPS", 3, Items.BONE_MEAL, "クラップスで#回勝つ"), new Task("play:WHEEL", 6, Items.NETHER_STAR, "大当たりの輪を#回"), new Task("play:REELS", 15, Items.BELL, "回胴機を#回"),
        new Task("win:REELS", 3, Items.BELL, "回胴機で#回当てる"), new Task("play:CARDS", 10, Items.PAPER, "ビデオポーカーを#回"), new Task("play:KENO", 6, Items.WHITE_CONCRETE, "ケノを#回"), new Task("five", 1, Items.GOLD_BLOCK, "どれかの遊びで、賭けの5倍以上を引き当てる"), new Task("laid", 600, Items.GOLD_NUGGET, "合わせて#枚を賭ける"),
        new Task("deal", 3, Items.SCAFFOLDING, "相場で#口、売り買いする"), new Task("share", 20, Items.FILLED_MAP, "株を#株、売り買いする"), new Task("duel", 1, Items.PLAYER_HEAD, "札の大会で、#人に勝つ"), new Task("bid", 1, Items.BELL, "競売で、#度でも声を上げる"), new Task("folk", 4, Items.EMERALD, "住民と#回、売り買いする")};
    private static final int EACH = 60, WHOLE = 400;

    private MetroCard() {
    }

    private static int day(ServerLevel l) {
        return (int) (l.getServer().overworld().getGameTime() / 24000) + 1;
    }

    /** The day's five, the same for everybody: none of the same kind twice. */
    static int[] today(int day) {
        RandomSource r = RandomSource.create(day * 91193L + 7);
        int[] t = new int[5];
        String seen = "";
        for (int i = 0; i < 5; i++) {
            String kind;
            do {
                t[i] = i < 3 ? r.nextInt(14) : 12 + r.nextInt(ALL.length - 12);
                kind = ALL[t[i]].what.replaceAll(".*:", "");
            } while (seen.contains("," + kind + ","));
            seen += "," + kind + ",";
        }
        return t;
    }

    /** He has done so much of that. */
    static void did(ServerLevel l, UUID id, String what, int n) {
        ServerLevel city = Metro.at(l) == Metro.JACKPOT ? l : Metro.JACKPOT.level(l.getServer());
        if (city == null || n <= 0) {
            return;
        }
        CompoundTag f = MetroLaw.of(city).file(id);
        int day = day(city);
        int[] t = today(day), has = f.getInt("CardDay") == day ? f.getIntArray("Card") : new int[5];
        has = has.length == 5 ? has : new int[5];
        boolean all = true, now = false;
        ServerPlayer p = l.getServer().getPlayerList().getPlayer(id);
        for (int i = 0; i < 5; i++) {
            Task q = ALL[t[i]];
            if (q.what.equals(what) && has[i] < q.many) {
                has[i] = Math.min(q.many, has[i] + n);
                if (has[i] == q.many) {
                    now = true;
                    MetroChips.add(city, id, EACH);
                    if (p != null) {
                        p.sendSystemMessage(Component.literal("§6《今日の目標札》§f" + told(q) + "　§a達成　§e+" + EACH + "枚"));
                        l.playSound(null, p.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, .7F, 1.4F);
                    }
                }
            }
            all &= has[i] >= q.many;
        }
        f.putInt("CardDay", day);
        f.putIntArray("Card", has);
        if (all && now) {
            int stamps = f.getInt("Stamps") + 1;
            f.putInt("Stamps", stamps);
            MetroChips.add(city, id, WHOLE);
            if (p != null) {
                p.sendSystemMessage(Component.literal("§6§l《今日の目標札》五つすべて達成！§r　§e+" + WHOLE + "枚§f、印 " + stamps + "個目"));
                l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
                if (stamps % 10 == 0) {
                    MetroWorks.give(p, new ItemStack(Items.NETHERITE_INGOT, 2));
                    MetroWorks.give(p, new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 2));
                    l.getServer().getPlayerList().broadcastSystemMessage(Component.literal("§6【不夜賭都】§e" + p.getGameProfile().getName() + "§f が印を" + stamps + "個集め、「夜の名士」と呼ばれるようになりました"), false);
                }
            }
        }
        MetroLaw.of(city).setDirty();
    }

    private static String told(Task q) {
        return q.says.replace("#", Integer.toString(q.many));
    }

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        int day = day(l);
        int[] t = today(day), has = f.getInt("CardDay") == day && f.getIntArray("Card").length == 5 ? f.getIntArray("Card") : new int[5];
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 5; i++) {
            Task k = ALL[t[i]];
            boolean done = has[i] >= k.many;
            MetroWorks.chose(q, 11 + i, new ItemStack(done ? Items.LIME_CONCRETE : k.icon), (done ? "§a" : "§e") + told(k), done ? "達成（+" + EACH + "枚）" : has[i] + "／" + k.many + "　達成で+" + EACH + "枚", x -> {
            });
        }
        int stamps = f.getInt("Stamps");
        MetroWorks.chose(q, 4, new ItemStack(Items.PAPER), "§f今日の目標札", "日が替わると、新しい5つになります\n五つすべてで +" + WHOLE + "枚と印1個", x -> {
        });
        MetroWorks.chose(q, 22, new ItemStack(Items.RED_DYE, Math.clamp(stamps, 1, 64)), "§c印 " + stamps + "個", stamps >= 10 ? "§6夜の名士" : "10個ごとに、ネザライト2個とエンチャントの金リンゴ2個", x -> {
        });
        q.add(MetroChips.purse(26, p, l));
        MetroMenu.open(p, w.name(), 3, q);
    }

    // ---- a suite of one's own

    private static final int[] ROOMS = {4000, 12000};
    private static final String[] NAME = {"客室", "続き部屋"};

    static void suite(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        int has = f.getInt("Suite");
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 2; i++) {
            int k = i;
            if (has > i) {
                MetroWorks.chose(q, 11 + i * 2, new ItemStack(i == 0 ? Items.CHEST : Items.ENDER_CHEST), "§a金庫" + (i + 1) + "を開ける", "どのホテルの受付からでも、同じ金庫です（54個分）", t -> vault(t, l, k));
            } else if (has == i) {
                MetroWorks.chose(q, 11 + i * 2, new ItemStack(Items.OAK_DOOR), "§e" + NAME[i] + "を買う：" + ROOMS[i] + "枚", "54個分の金庫つき。一度買えば、ずっとあなたの部屋です", t -> {
                    if (MetroChips.free(t, l) && f.getInt("Suite") == k && MetroChips.take(t, l, ROOMS[k])) {
                        f.putInt("Suite", k + 1);
                        MetroLaw.of(l).setDirty();
                        l.playSound(null, t.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 1F, 1F);
                        suite(t, l, w);
                    }
                });
            }
        }
        if (has > 0) {
            MetroWorks.chose(q, 15, new ItemStack(Items.RED_BED), "§d部屋で休む", "体力と満腹度が戻り、10分のあいだ幸運がつきます", t -> {
                t.heal(t.getMaxHealth());
                t.getFoodData().eat(20, 1F);
                t.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.LUCK, 12000, 0, false, false));
                l.playSound(null, t.blockPosition(), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, 1F, 1F);
                t.closeContainer();
            });
        }
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, w.name(), 3, q);
    }

    /** The strongroom: a chest's window; what lies in it is written into the city's book whenever it changes. */
    static void vault(ServerPlayer p, ServerLevel l, int k) {
        UUID id = p.getUUID();
        SimpleContainer c = vault(l, id, k);
        p.openMenu(new SimpleMenuProvider((i, inv, q) -> new ChestMenu(MenuType.GENERIC_9x6, i, inv, c, 6) {
            @Override
            public boolean stillValid(Player x) {
                return x.isAlive() && x.level() == l;
            }
        }, Component.literal("あなたの部屋の金庫" + (k + 1))));
    }

    static SimpleContainer vault(ServerLevel l, UUID id, int k) {
        HolderLookup.Provider r = l.registryAccess();
        SimpleContainer c = new SimpleContainer(54);
        ListTag a = MetroLaw.of(l).file(id).getList("Vault" + k, Tag.TAG_COMPOUND);
        for (Tag t : a) {
            CompoundTag q = (CompoundTag) t;
            c.setItem(Math.clamp(q.getInt("At"), 0, 53), ItemStack.parseOptional(r, q.getCompound("Item")));
        }
        c.addListener(x -> {
            ListTag b = new ListTag();
            for (int i = 0; i < 54; i++) {
                if (!c.getItem(i).isEmpty()) {
                    CompoundTag q = new CompoundTag();
                    q.putInt("At", i);
                    q.put("Item", c.getItem(i).save(r));
                    b.add(q);
                }
            }
            MetroLaw.of(l).file(id).put("Vault" + k, b);
            MetroLaw.of(l).setDirty();
        });
        return c;
    }

    // ---- the checks

    static List<String> trial(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        UUID id = p.getUUID();
        for (int d = 1; d < 400; d++) {
            int[] t = today(d);
            if (java.util.Arrays.stream(t).distinct().count() != 5) {
                bad.add("the card of day " + d + ": " + java.util.Arrays.toString(t));
                break;
            }
        }
        int had = MetroChips.has(l, id), was = MetroLaw.of(l).file(id).getInt("Stamps");
        MetroLaw.of(l).file(id).remove("CardDay");
        for (int i : today(day(l))) {
            did(l, id, ALL[i].what, ALL[i].many + 3);
            did(l, id, ALL[i].what, 5);
        }
        int got = MetroChips.has(l, id) - had;
        if (got != EACH * 5 + WHOLE || MetroLaw.of(l).file(id).getInt("Stamps") != was + 1) {
            bad.add("the card: " + got + " chips, stamps " + was + " -> " + MetroLaw.of(l).file(id).getInt("Stamps"));
        }
        SimpleContainer c = vault(l, id, 0);
        c.clearContent();
        ItemStack s = new ItemStack(Items.DIAMOND, 37);
        c.setItem(17, s.copy());
        SimpleContainer again = vault(l, id, 0);
        if (!ItemStack.matches(again.getItem(17), s) || again.countItem(Items.DIAMOND) != 37) {
            bad.add("the strongroom kept " + again.getItem(17));
        }
        again.setItem(17, ItemStack.EMPTY);
        if (!vault(l, id, 0).isEmpty()) {
            bad.add("the strongroom is not empty");
        }
        return bad;
    }
}
