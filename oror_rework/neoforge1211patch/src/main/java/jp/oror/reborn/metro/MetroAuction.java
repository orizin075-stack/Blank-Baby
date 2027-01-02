package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.EnchantmentHelper;

/**
 * (r119, SG-C43) The glass vault's sale: one lot after another under the hammer, against the named gamblers of the city, each of whom has settled beforehand how far he will go and goes no further. What one bids is set aside and comes back
 * the moment one is outbid. Lots: what a rich city leaves about, and what was never fetched from the pawnshop. Eight lots a day.
 */
final class MetroAuction {
    static final String[] NAMED = {"早撃ちのリク", "笑わないノア", "石橋のオトワ", "大波のガロ", "計算屋のミレ", "三日月のセト", "赤札のユズ"};
    private static final int A_DAY = 8, CALLS = 120;

    private static final class Lot {
        ItemStack thing;
        int price, worth;
        /** -1 nobody yet, 0-6 one of the named, 7 a guest. */
        int leads = -1;
        UUID guest;
        String name = "";
        final int[] far = new int[NAMED.length];
        long since, next;
        boolean over;
        final List<String> told = new ArrayList<>();
    }

    private static Lot now;
    private static final List<Entity> SHOWN = new ArrayList<>();
    private static BlockPos at;

    private MetroAuction() {
    }

    private static CompoundTag book(ServerLevel l) {
        return MetroLaw.of(l).file(MetroLife.CITY);
    }

    /** Something that comes under the hammer one of these days. */
    static void lot(ServerLevel l, CompoundTag thing) {
        ListTag a = book(l).getList("Lots", Tag.TAG_COMPOUND);
        if (a.size() < 40) {
            a.add(thing.copy());
            book(l).put("Lots", a);
            MetroLaw.of(l).setDirty();
        }
    }

    private static final String[] THINGS = {"elytra", "trident", "totem_of_undying", "enchanted_golden_apple", "nether_star", "netherite_ingot", "mace", "heart_of_the_sea", "music_disc_otherside", "music_disc_pigstep", "music_disc_relic", "silence_armor_trim_smithing_template", "spire_armor_trim_smithing_template",
        "ward_armor_trim_smithing_template", "flow_armor_trim_smithing_template", "dragon_head", "recovery_compass", "sniffer_egg", "conduit", "shulker_box"},
        ARMS = {"diamond_sword", "diamond_pickaxe", "diamond_axe", "diamond_helmet", "diamond_chestplate", "diamond_leggings", "diamond_boots", "netherite_sword", "netherite_chestplate", "bow", "crossbow"};

    private static ItemStack thing(ServerLevel l, RandomSource r) {
        ListTag a = book(l).getList("Lots", Tag.TAG_COMPOUND);
        if (!a.isEmpty() && r.nextInt(3) > 0) {
            ItemStack s = ItemStack.parseOptional(l.registryAccess(), a.getCompound(0));
            a.remove(0);
            if (!s.isEmpty()) {
                return s;
            }
        }
        int k = r.nextInt(10);
        if (k < 4) {
            return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(THINGS[r.nextInt(THINGS.length)])));
        }
        ItemStack s = new ItemStack(k < 7 ? Items.BOOK : BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(ARMS[r.nextInt(ARMS.length)])));
        return EnchantmentHelper.enchantItem(r, s, 26 + r.nextInt(14), l.registryAccess(), l.registryAccess().registryOrThrow(Registries.ENCHANTMENT).getTag(net.minecraft.tags.EnchantmentTags.ON_RANDOM_LOOT).map(t -> t));
    }

    /** False where the day's lots are sold. */
    private static boolean next(ServerLevel l) {
        CompoundTag c = book(l);
        int day = (int) (l.getGameTime() / 24000) + 1, n = c.getInt("AucDay") == day ? c.getInt("AucSold") : 0;
        if (n >= A_DAY) {
            return false;
        }
        c.putInt("AucDay", day);
        c.putInt("AucSold", n + 1);
        MetroLaw.of(l).setDirty();
        RandomSource r = l.getRandom();
        Lot o = new Lot();
        o.thing = thing(l, r);
        o.worth = Math.max(40, MetroTrade.worth(o.thing));
        o.price = Math.max(10, round(o.worth * 35 / 100));
        o.since = l.getGameTime();
        o.next = o.since + 60;
        for (int i = 0; i < o.far.length; i++) {                        // three or four of them want it at all
            o.far[i] = r.nextInt(7) < 4 ? (int) (o.worth * (.45 + r.nextDouble() * .7)) : 0;
        }
        o.told.add("§7第" + (n + 1) + "の品：" + o.thing.getHoverName().getString());
        now = o;
        show(l);
        return true;
    }

    private static int round(int n) {
        int q = n >= 10000 ? 500 : n >= 2000 ? 100 : n >= 500 ? 20 : 5;
        return Math.max(q, (n + q - 1) / q * q);
    }

    private static int step(int price) {
        return round(price + Math.max(5, price * 8 / 100));
    }

    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        refund(l, p);
        at = p.blockPosition();
        if (now == null && !next(l)) {
            p.displayClientMessage(Component.literal("§7今日の" + A_DAY + "品は、すべて売れました。また明日"), true);
            return;
        }
        board(p, l, w);
    }

    /** A bid that stood when the world was closed. */
    static void refund(ServerLevel l, ServerPlayer p) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        if (f.contains("AucHeld") && (now == null || !p.getUUID().equals(now.guest))) {
            MetroChips.add(l, p.getUUID(), f.getInt("AucHeld"));
            f.remove("AucHeld");
        }
    }

    private static void board(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        Lot o = now;
        if (o == null) {
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        boolean mine = p.getUUID().equals(o.guest);
        int left = (int) Math.max(0, CALLS - (l.getGameTime() - o.since)) / 20, bid = o.leads < 0 ? o.price : step(o.price);
        q.add(new MetroMenu.Choice(4, o.thing.copy(), t -> {
        }));
        MetroWorks.chose(q, 13, new ItemStack(mine ? Items.LIME_CONCRETE : Items.GOLD_BLOCK), "§e" + o.price + "枚", o.leads < 0 ? "まだ、だれも声を上げていません" : mine ? "§aあなたが一番手です" : "一番手：" + o.name, t -> {
        });
        MetroWorks.chose(q, 22, new ItemStack(Items.CLOCK, Math.max(1, left)), o.over ? "§6落札！" : "§f槌が下りるまで " + left + "秒", String.join("\n", o.told.subList(Math.max(0, o.told.size() - 5), o.told.size())), t -> {
        });
        if (!o.over) {
            int[] by = {bid, step(bid), round(bid * 3 / 2)};
            for (int i = 0; i < 3; i++) {
                int n = by[i];
                MetroWorks.chose(q, 20 - i, new ItemStack(mine ? Items.GRAY_DYE : Items.EMERALD, i + 1), (mine ? "§8" : "§a") + n + "枚で声を上げる", mine ? "いまは、あなたの番ではありません" : "超えられたら、すぐに戻ります", t -> {
                    bid(t, l, o, n);
                    board(t, l, w);
                });
            }
        }
        q.add(MetroChips.purse(24, p, l));
        MetroWorks.chose(q, 26, new ItemStack(Items.BOOK), "§f決まり", "街の名のある賭博師たちが、相手になります\nそれぞれ、ここまでと決めた額があり、そこで降ります\n" + CALLS / 20 + "秒だれも上げなければ落札。1日" + A_DAY + "品", t -> {
        });
        MetroMenu.redo(p, w.name(), 3, q);
    }

    private static boolean bid(ServerPlayer t, ServerLevel l, Lot o, int n) {
        if (o != now || o.over || t.getUUID().equals(o.guest) || n < (o.leads < 0 ? o.price : step(o.price)) || !MetroChips.take(t, l, n)) {
            return false;
        }
        outbid(l, o);
        o.leads = NAMED.length;
        o.guest = t.getUUID();
        o.name = t.getGameProfile().getName();
        MetroLaw.of(l).file(o.guest).putInt("AucHeld", n);
        said(l, o, n);
        MetroCard.did(l, t.getUUID(), "bid", 1);
        return true;
    }

    private static void said(ServerLevel l, Lot o, int n) {
        o.price = n;
        o.since = l.getGameTime();
        o.next = o.since + 24 + l.getRandom().nextInt(56);
        o.told.add("§f" + o.name + "：§e" + n + "枚");
        l.playSound(null, at, SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.PLAYERS, .8F, o.leads == NAMED.length ? 1.4F : .9F);
        show(l);
    }

    private static void outbid(ServerLevel l, Lot o) {
        if (o.guest != null) {
            CompoundTag f = MetroLaw.of(l).file(o.guest);
            MetroChips.add(l, o.guest, f.getInt("AucHeld"));
            f.remove("AucHeld");
            o.guest = null;
        }
    }

    private static void show(ServerLevel l) {
        SHOWN.forEach(Entity::discard);
        SHOWN.clear();
        if (now == null || at == null || !l.isLoaded(at)) {
            return;
        }
        Entity e = MetroTaboo.show(l, "{id:\"minecraft:item_display\",billboard:\"vertical\",view_range:.6f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.1f,1.1f,1.1f]}}", at.getX() + .5, at.getY() + 3.1, at.getZ() + .5);
        if (e instanceof net.minecraft.world.entity.Display.ItemDisplay d) {
            CompoundTag all = e.saveWithoutId(new CompoundTag());
            all.put("item", now.thing.save(l.registryAccess()));
            d.load(all);
        }
        SHOWN.add(e);
        SHOWN.add(MetroTaboo.show(l, MetroTaboo.text("§f" + now.thing.getHoverName().getString() + "\n§e" + now.price + "枚　§7" + (now.leads < 0 ? "――" : now.name), .9F), at.getX() + .5, at.getY() + 4.1, at.getZ() + .5));
    }

    static void over() {
        now = null;
        at = null;
        SHOWN.clear();
    }

    static void tick(ServerLevel l) {
        Lot o = now;
        if (o == null || l.getGameTime() % 4 != 1) {
            return;
        }
        long t = l.getGameTime();
        List<ServerPlayer> near = l.players().stream().filter(p -> at != null && p.blockPosition().closerThan(at, 24)).toList();
        if (o.over) {
            if (t - o.since > 60) {
                now = null;
                show(l);
                near.stream().filter(p -> p.containerMenu instanceof MetroMenu m && m.titled("競売場")).forEach(p -> open(p, l, new MetroWorks.Work(Metro.JACKPOT, MetroWorks.Kind.AUCTION, "競売場", 0, 0, "")));
            }
            return;
        }
        if (t >= o.next) {
            named(l, o);
        }
        if (t - o.since >= CALLS) {
            hammer(l, o);
        } else if (t % 20 == 1) {
            int left = (int) (CALLS - (t - o.since)) / 20;
            if (left <= 2) {
                near.forEach(p -> p.displayClientMessage(Component.literal("§e" + o.price + "枚――" + (left == 2 ? "一声" : left == 1 ? "二声" : "三声") + "……"), true));
            }
            near.stream().filter(p -> p.containerMenu instanceof MetroMenu m && m.titled("競売場")).forEach(p -> board(p, l, new MetroWorks.Work(Metro.JACKPOT, MetroWorks.Kind.AUCTION, "競売場", 0, 0, "")));
        }
    }

    /** One of the named goes higher, if any will. */
    private static void named(ServerLevel l, Lot o) {
        int bid = o.leads < 0 ? o.price : step(o.price), n = 0;
        for (int i = 0; i < NAMED.length; i++) {
            n += i != o.leads && o.far[i] >= bid ? 1 : 0;
        }
        o.next = l.getGameTime() + 30;
        if (n == 0) {
            return;
        }
        int k = l.getRandom().nextInt(n);
        for (int i = 0; i < NAMED.length; i++) {
            if (i != o.leads && o.far[i] >= bid && k-- == 0) {
                outbid(l, o);
                o.leads = i;
                o.name = NAMED[i];
                said(l, o, bid);
                return;
            }
        }
    }

    private static void hammer(ServerLevel l, Lot o) {
        o.over = true;
        o.since = l.getGameTime();
        String what = o.thing.getHoverName().getString();
        if (o.guest != null) {
            MetroLaw.of(l).file(o.guest).remove("AucHeld");
            MetroLaw.of(l).setDirty();
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(o.guest);
            p = p == null && MetroShadow.tester != null && MetroShadow.tester.getUUID().equals(o.guest) ? MetroShadow.tester : p;
            if (p != null) {
                MetroWorks.give(p, o.thing.copy());
                p.sendSystemMessage(Component.literal("§6《競売場》§f" + what + " を §e" + o.price + "枚§f で落札しました"));
            } else {                                                    // (he has gone: it waits for him at his own stall)
                CompoundTag c = new CompoundTag();
                c.put("Item", o.thing.save(l.registryAccess()));
                c.putUUID("Of", o.guest);
                c.putString("Name", o.name);
                c.putInt("Ask", 1_000_000);
                ListTag b = book(l).getList("Shelf", Tag.TAG_COMPOUND);
                b.add(c);
                book(l).put("Shelf", b);
            }
        }
        o.told.add(o.leads < 0 ? "§7買い手がつきませんでした" : "§6" + o.name + " が " + o.price + "枚で落札");
        l.playSound(null, at, SoundEvents.ANVIL_PLACE, SoundSource.PLAYERS, .5F, 1.5F);
    }

    /** (the checks) One lot sold to the named without a guest, one that he takes by going high, one in which he is outbid. */
    static List<String> trial(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        at = p.blockPosition();
        long paid = 0, worth = 0;
        int sold = 0;
        for (int k = 0; k < 60; k++) {
            book(l).remove("AucDay");
            if (!next(l)) {
                bad.add("no lot");
                return bad;
            }
            for (int i = 0; i < 200; i++) {
                named(l, now);
            }
            if (now.thing.isEmpty()) {
                bad.add("an empty lot");
            }
            sold += now.leads >= 0 ? 1 : 0;
            paid += now.leads >= 0 ? now.price : 0;
            worth += now.leads >= 0 ? now.worth : 0;
        }
        MetroChips.add(l, p.getUUID(), 200000);
        int had = MetroChips.has(l, p.getUUID());
        book(l).remove("AucDay");
        next(l);
        Lot o = now;
        boolean first = bid(p, l, o, o.price);
        int held = had - MetroChips.has(l, p.getUUID());
        o.far[0] = o.price * 9;
        named(l, o);
        if (!first || held != MetroLaw.of(l).file(p.getUUID()).getInt("AucHeld") && o.guest != null || MetroChips.has(l, p.getUUID()) != had || o.guest != null) {
            bad.add("outbid: " + first + ", held " + held + ", has " + MetroChips.has(l, p.getUUID()) + " of " + had);
        }
        java.util.Arrays.fill(o.far, 0);
        p.getInventory().clearContent();
        int pay = step(o.price);
        boolean again = bid(p, l, o, pay);
        MetroShadow.tester = p;
        hammer(l, o);
        MetroShadow.tester = null;
        if (!again || MetroChips.has(l, p.getUUID()) != had - pay || !ItemStack.isSameItem(p.getInventory().getItem(0), o.thing)) {
            bad.add("the hammer: " + again + ", " + o.thing + " against " + p.getInventory().getItem(0) + ", paid " + (had - MetroChips.has(l, p.getUUID())) + " of " + pay);
        }
        if (sold < 40 || paid * 100 / Math.max(1, worth) < 50 || paid > worth * 1.15) {
            bad.add("the named bought " + sold + " of 60 for " + paid + " of " + worth);
        }
        now = null;
        show(l);
        book(l).remove("AucDay");
        MetroChips.add(l, p.getUUID(), -MetroChips.has(l, p.getUUID()));
        p.getInventory().clearContent();
        return bad;
    }
}
