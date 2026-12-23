package jp.oror.reborn.people;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.realm.Realm;
import jp.oror.reborn.realm.Realms;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.EnchantmentTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.EnchantmentInstance;
import net.minecraft.world.item.enchantment.ItemEnchantments;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * (r113, the user: "あと王国の施設には実際にそういった役割があるように") What each of the people does for one. A talk is a page of
 * choices the server keeps; a choice is carried out here, checked again (near enough, able to pay), and the next page shown.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Services {
    record Option(String label, String hint, boolean on, Consumer<ServerPlayer> act) {
    }

    static final class Page {
        final PersonEntity who;
        final int serial;
        String line;
        final List<Option> options = new ArrayList<>();

        Page(PersonEntity who, int serial, String line) {
            this.who = who;
            this.serial = serial;
            this.line = line;
        }

        Page add(String label, String hint, boolean on, Consumer<ServerPlayer> act) {
            options.add(new Option(label, hint, on, act));
            return this;
        }

        /** For so many emeralds. */
        Page buy(ServerPlayer p, String label, String hint, int cost, Consumer<ServerPlayer> act) {
            boolean can = p.isCreative() || purse(p) >= cost;
            return add(label + "　" + (cost == 0 ? "（無料）" : "（エメラルド" + cost + "）"), can ? hint : hint + "　※手持ちが足りません", can, q -> {
                if (pay(q, cost)) {
                    act.accept(q);
                }
            });
        }
    }

    private static final Map<UUID, Page> OPEN = new HashMap<>();
    private static int serial;
    public static int talks, served;

    private Services() {
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        OPEN.clear();
    }

    static boolean speaking(Player p, PersonEntity who) {
        Page q = OPEN.get(p.getUUID());
        return q != null && q.who == who;
    }

    // ------------------------------------------------------------------------------------- the talk
    public static void open(ServerPlayer p, PersonEntity who) {
        talks++;
        letter(p, who);
        show(p, page(p, who, who.line()));
    }

    static Page fresh(PersonEntity who, String line) {
        return new Page(who, ++serial, line);
    }

    static void show(ServerPlayer p, Page page) {
        OPEN.put(p.getUUID(), page);
        PacketDistributor.sendToPlayer(p, new PeopleNet.Talk(page.serial, page.who.getId(), page.who.folk.title(), page.who.folk.name(), page.line,
            page.options.stream().map(o -> new PeopleNet.Choice(o.label, o.hint, o.on)).toList()));
    }

    static void close(ServerPlayer p) {
        OPEN.remove(p.getUUID());
        PacketDistributor.sendToPlayer(p, new PeopleNet.Talk(0, -1, "", "", "", List.of()));
    }

    static void chosen(ServerPlayer p, int page, int index) {
        Page q = OPEN.get(p.getUUID());
        if (q == null || q.serial != page) {
            return;
        }
        if (index < 0) {
            OPEN.remove(p.getUUID());
            return;
        }
        if (!q.who.isAlive() || q.who.distanceToSqr(p) > 100 || index >= q.options.size() || !q.options.get(index).on) {
            close(p);
            return;
        }
        served++;
        q.options.get(index).act.accept(p);
        // the same page again, unless the choice led to another or away
        if (OPEN.get(p.getUUID()) == q) {
            show(p, page(p, q.who, q.line));
        }
    }

    static void say(ServerPlayer p, PersonEntity who, String line) {
        Page q = OPEN.get(p.getUUID());
        if (q != null) {
            q.line = line;
        }
        p.displayClientMessage(Component.literal(who.folk.name() + "「" + line + "」").withStyle(ChatFormatting.GRAY), false);
    }

    // ------------------------------------------------------------------------------------- paying, giving
    static int purse(ServerPlayer p) {
        return p.getInventory().countItem(Items.EMERALD) + p.getInventory().countItem(Items.EMERALD_BLOCK) * 9;
    }

    static boolean pay(ServerPlayer p, int n) {
        if (p.isCreative() || n <= 0) {
            return true;
        }
        if (purse(p) < n) {
            p.displayClientMessage(Component.literal("エメラルドが足りません（" + n + "必要）").withStyle(ChatFormatting.RED), true);
            return false;
        }
        int loose = Math.min(n, p.getInventory().countItem(Items.EMERALD));
        p.getInventory().clearOrCountMatchingItems(s -> s.is(Items.EMERALD), loose, p.inventoryMenu.getCraftSlots());
        int rest = n - loose;
        if (rest > 0) {
            int blocks = (rest + 8) / 9;
            p.getInventory().clearOrCountMatchingItems(s -> s.is(Items.EMERALD_BLOCK), blocks, p.inventoryMenu.getCraftSlots());
            give(p, new ItemStack(Items.EMERALD, blocks * 9 - rest));
        }
        p.level().playSound(null, p.blockPosition(), SoundEvents.VILLAGER_YES, SoundSource.NEUTRAL, 0.5F, 1.1F);
        return true;
    }

    static void give(ServerPlayer p, ItemStack s) {
        while (!s.isEmpty()) {
            ItemStack one = s.split(s.getMaxStackSize());
            if (!p.getInventory().add(one) && !one.isEmpty()) {
                p.drop(one, false);
            }
        }
    }

    private static ItemStack st(Item i, int n) {
        return new ItemStack(i, n);
    }

    private static void feel(ServerPlayer p, Holder<MobEffect> e, int seconds, int level) {
        p.addEffect(new MobEffectInstance(e, seconds * 20, level, false, true));
    }

    private static void glad(ServerPlayer p) {
        p.serverLevel().sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX(), p.getY() + 1, p.getZ(), 14, 0.5, 0.7, 0.5, 0);
        p.level().playSound(null, p.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.5F, 1.4F);
    }

    /** Once a day for a player: true if it may be, and then it has been. */
    static boolean daily(ServerPlayer p, String what, boolean take) {
        CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
        long day = p.serverLevel().getServer().overworld().getDayTime() / 24000;
        if (d.getLong("Day_" + what) == day + 1) {
            return false;
        }
        if (take) {
            d.putLong("Day_" + what, day + 1);
        }
        return true;
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", path);
    }

    /** A compass that points there, named. */
    static ItemStack compass(ServerLevel l, BlockPos to, String name, String lore) {
        ItemStack c = new ItemStack(Items.COMPASS);
        c.set(DataComponents.LODESTONE_TRACKER, new LodestoneTracker(java.util.Optional.of(GlobalPos.of(l.dimension(), to)), false));
        c.set(DataComponents.CUSTOM_NAME, Component.literal(name).withStyle(s -> s.withItalic(false).withColor(ChatFormatting.GOLD)));
        c.set(DataComponents.LORE, new net.minecraft.world.item.component.ItemLore(List.of(Component.literal(lore).withStyle(ChatFormatting.GRAY))));
        return c;
    }

    static String way(BlockPos a, BlockPos b) {
        double t = Math.toDegrees(Math.atan2(b.getX() - a.getX(), -(b.getZ() - a.getZ())));
        return new String[] {"北", "北東", "東", "南東", "南", "南西", "西", "北西"}[Math.floorMod((int) Math.round(t / 45), 8)] + "へ" + (int) Math.sqrt(a.distSqr(b)) + "ブロック";
    }

    /** The nearest of OROR's grounds of that kind ("_citadel": a god's; else: the dungeons), or null. */
    static com.mojang.datafixers.util.Pair<BlockPos, String> nearest(ServerLevel l, BlockPos from, boolean gods) {
        var reg = l.registryAccess().registryOrThrow(Registries.STRUCTURE);
        List<Holder<Structure>> want = new ArrayList<>();
        reg.holders().forEach(h -> {
            String p = h.key().location().getPath();
            if (h.key().location().getNamespace().equals("oror_supreme_bosses") && (gods ? p.endsWith("_citadel") : List.of("sword_sanctum", "forbidden_laboratory", "tragedy_theatre", "trader_exchange", "illager_fortress", "illager_city").contains(p))) {
                want.add(h);
            }
        });
        if (want.isEmpty()) {
            return null;
        }
        var f = l.getChunkSource().getGenerator().findNearestMapStructure(l, HolderSet.direct(want), from, 48, false);
        return f == null ? null : com.mojang.datafixers.util.Pair.of(f.getFirst(), f.getSecond().unwrapKey().map(k -> k.location().getPath()).orElse("?"));
    }

    static String structureName(String path) {
        if (path.endsWith("_citadel")) {
            return Component.translatable("entity.oror_supreme_bosses." + path.replace("_citadel", "")).getString() + "の神域";
        }
        return switch (path) {
            case "sword_sanctum" -> "剣聖の霊廟";
            case "forbidden_laboratory" -> "禁忌の研究所";
            case "tragedy_theatre" -> "悲劇の劇場";
            case "trader_exchange" -> "行商人の交易所";
            case "illager_fortress" -> "邪悪な村人の砦";
            case "illager_city" -> "邪悪な村人の都";
            default -> path;
        };
    }

    /** A letter for this one (the courier's errand). */
    private static void letter(ServerPlayer p, PersonEntity who) {
        CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
        if (!d.getString("Letter").equals(who.folk.id())) {
            return;
        }
        d.remove("Letter");
        give(p, st(Items.EMERALD, 14));
        p.giveExperiencePoints(60);
        Guild.points(p, 6);
        p.displayClientMessage(Component.literal(who.folk.name() + "に手紙を届けた　（エメラルド14・経験値・ギルド功績6）").withStyle(ChatFormatting.GREEN), false);
        glad(p);
    }

    // ------------------------------------------------------------------------------------- what each does
    static Page page(ServerPlayer p, PersonEntity who, String line) {
        Page q = fresh(who, line);
        ServerLevel l = p.serverLevel();
        ItemStack held = p.getMainHandItem();
        switch (who.folk.id()) {
            case "mirei" -> Guild.page(p, q);
            case "gozo" -> Arena.page(p, q);
            case "hanaen" -> q
                .buy(p, "竜胆の煮込み", "8分間　攻撃力上昇・再生", 8, x -> { x.getFoodData().eat(20, 1F); feel(x, MobEffects.DAMAGE_BOOST, 480, 0); feel(x, MobEffects.REGENERATION, 120, 0); glad(x); })
                .buy(p, "黄金の炊き込み", "8分間　体力の盾・満腹", 12, x -> { x.getFoodData().eat(20, 1F); feel(x, MobEffects.ABSORPTION, 480, 2); feel(x, MobEffects.HEALTH_BOOST, 480, 1); glad(x); })
                .buy(p, "旅の弁当", "金のニンジン8・焼いた牛肉16", 5, x -> { give(x, st(Items.GOLDEN_CARROT, 8)); give(x, st(Items.COOKED_BEEF, 16)); })
                .buy(p, "村へ炊き出し", "近くの村人みんなに食べ物を配る（子どもが生まれやすくなる）", 16, x -> {
                    int n = 0;
                    for (Villager v : l.getEntitiesOfClass(Villager.class, new AABB(who.blockPosition()).inflate(48, 16, 48))) {
                        v.getInventory().addItem(st(Items.BREAD, 12));
                        l.sendParticles(ParticleTypes.HEART, v.getX(), v.getY() + 2, v.getZ(), 3, .3, .2, .3, 0);
                        n++;
                    }
                    say(x, who, n + "人に行き渡ったよ。いい食べっぷりだ。");
                });
            case "shirin" -> {
                int worn = held.isDamageableItem() ? held.getDamageValue() : 0, cost = worn == 0 ? 0 : 1 + worn * 14 / Math.max(1, held.getMaxDamage());
                q.add(worn == 0 ? "修理　（直すところのある道具を手に持って）" : "「" + held.getHoverName().getString() + "」を修理　（エメラルド" + cost + "）", "耐久をすべて戻す", worn > 0 && (p.isCreative() || purse(p) >= cost), x -> {
                    if (pay(x, cost)) {
                        x.getMainHandItem().setDamageValue(0);
                        l.playSound(null, who.blockPosition(), SoundEvents.ANVIL_USE, SoundSource.NEUTRAL, 1F, 1F);
                        say(x, who, "……うん。もう、泣いてない。");
                    }
                });
                ItemEnchantments en = held.getOrDefault(DataComponents.ENCHANTMENTS, ItemEnchantments.EMPTY);
                int times = p.getMainHandItem().getOrDefault(DataComponents.CUSTOM_DATA, net.minecraft.world.item.component.CustomData.EMPTY).copyTag().getInt("OrorReforged");
                int price = 24 + times * 24;
                q.add(en.isEmpty() ? "鍛え直し　（エンチャントのある装備を手に持って）" : "「" + held.getHoverName().getString() + "」を鍛え直す　（エメラルド" + price + "）", "ついているエンチャントのひとつを一段上げる（上限+2まで。回数を重ねるほど高くなる）",
                    !en.isEmpty() && !held.is(Items.ENCHANTED_BOOK) && times < 5 && (p.isCreative() || purse(p) >= price), x -> reforge(x, who, price));
                q.buy(p, "鍛冶師の包み", "鉄インゴット16・金床1", 20, x -> { give(x, st(Items.IRON_INGOT, 16)); give(x, st(Items.ANVIL, 1)); });
            }
            case "qualia" -> q
                .add("経験を瓶に詰める", "経験値レベル5ぶんを、経験値の瓶10本に（レベル15以上。いまレベル" + p.experienceLevel + "）", p.experienceLevel >= 15, x -> { x.giveExperienceLevels(-5); give(x, st(Items.EXPERIENCE_BOTTLE, 10)); })
                .buy(p, "研究成果の写し", "めずらしいエンチャントの本を一冊（何が出るかは彼女次第）", 18, x -> { give(x, book(x)); say(x, who, "当たりかはずれかは、使ってみてから……ふあ。"); })
                .buy(p, "付呪の下ごしらえ", "ラピスラズリ24・本6", 6, x -> { give(x, st(Items.LAPIS_LAZULI, 24)); give(x, st(Items.BOOK, 6)); });
            case "byakuto" -> q
                .add("診察を受ける　（無料）", "体力を全快し、悪い効果をすべて取り除く", true, x -> { x.setHealth(x.getMaxHealth()); cure(x); glad(x); say(x, who, "はい、おしまい。……次は、怪我をする前に来なさい。"); })
                .buy(p, "丈夫な身体の処方", "20分間　最大体力+8", 14, x -> { feel(x, MobEffects.HEALTH_BOOST, 1200, 1); x.heal(8); glad(x); })
                .buy(p, "往診かばん", "治癒のポーション3本", 12, x -> give(x, potions("strong_healing", 3)));
            case "rurika" -> q
                .buy(p, "駿足の薬 ×3", "移動速度上昇（長時間）", 9, x -> give(x, potions("long_swiftness", 3)))
                .buy(p, "剛力の薬 ×3", "攻撃力上昇（長時間）", 12, x -> give(x, potions("long_strength", 3)))
                .buy(p, "耐火の薬 ×3", "火炎耐性（長時間）", 9, x -> give(x, potions("long_fire_resistance", 3)))
                .buy(p, "暗視の薬 ×3", "暗視（長時間）", 7, x -> give(x, potions("long_night_vision", 3)))
                .buy(p, "落下の薬 ×3", "低速落下（長時間）", 7, x -> give(x, potions("long_slow_falling", 3)))
                .buy(p, "なぞの調合", "何が出るかはお楽しみ（10分間。だいたい良い効果）", 6, x -> {
                    var f = List.of(MobEffects.MOVEMENT_SPEED, MobEffects.DAMAGE_BOOST, MobEffects.JUMP, MobEffects.INVISIBILITY, MobEffects.LUCK, MobEffects.DAMAGE_RESISTANCE, MobEffects.CONFUSION, MobEffects.GLOWING);
                    feel(x, f.get(x.getRandom().nextInt(f.size())), 600, 1);
                    say(x, who, "どう？　どう？　顔色は……うん、紫じゃない！");
                });
            case "grete" -> q
                .add("鍛錬に付き合う　（一日一度）", "10分間　攻撃力上昇・採掘速度上昇、経験値", daily(p, "train", false), x -> { if (daily(x, "train", true)) { feel(x, MobEffects.DAMAGE_BOOST, 600, 1); feel(x, MobEffects.DIG_SPEED, 600, 1); x.giveExperiencePoints(80); x.causeFoodExhaustion(16); glad(x); say(x, who, "いい汗！　その筋肉、もう魔法よ！"); } })
                .buy(p, "お茶会", "満腹・再生2分・10分間　跳躍力上昇", 5, x -> { x.getFoodData().eat(20, 1F); feel(x, MobEffects.REGENERATION, 120, 0); feel(x, MobEffects.JUMP, 600, 1); glad(x); });
            case "juno" -> {
                BlockPos at = bed(p);
                q.buy(p, "家に静けさの封印", at == null ? "※寝床（リスポーン地点）を決めてから来てください" : "寝床のまわり48ブロックに、7日のあいだ敵が湧かなくなる", 32, x -> {
                    BlockPos b = bed(x);
                    if (b == null) {
                        give(x, st(Items.EMERALD, 32));
                        return;
                    }
                    PeopleData d = PeopleData.get(l);
                    CompoundTag z = new CompoundTag();
                    z.putInt("X", b.getX());
                    z.putInt("Z", b.getZ());
                    z.putLong("Until", l.getServer().overworld().getGameTime() + 168000);
                    d.quiet.add(z);
                    d.setDirty();
                    say(x, who, "閉じた。七日は開かない。……鍵は、僕が持ってる。");
                });
                q.buy(p, "封じの鎖", "鎖16・鉄の扉2・トリップワイヤーフック4", 6, x -> { give(x, st(Items.CHAIN, 16)); give(x, st(Items.IRON_DOOR, 2)); give(x, st(Items.TRIPWIRE_HOOK, 4)); });
            }
            case "leohart" -> q
                .buy(p, "迷宮への羅針盤", "いちばん近い迷宮や砦を指す羅針盤", 12, x -> guide(x, who, false, 12))
                .buy(p, "神域への羅針盤", "いちばん近い神の座を指す羅針盤", 24, x -> guide(x, who, true, 24))
                .buy(p, "旅の道具", "松明64・はしご16・梯子代わりの足場32・矢32", 8, x -> { give(x, st(Items.TORCH, 64)); give(x, st(Items.LADDER, 16)); give(x, st(Items.SCAFFOLDING, 32)); give(x, st(Items.ARROW, 32)); });
            case "chiho" -> q
                .buy(p, "種もみ袋", "小麦・ニンジン・ジャガイモ・ビートの種 各16", 4, x -> { give(x, st(Items.WHEAT_SEEDS, 16)); give(x, st(Items.CARROT, 16)); give(x, st(Items.POTATO, 16)); give(x, st(Items.BEETROOT_SEEDS, 16)); })
                .buy(p, "よく効く肥料", "骨粉48", 6, x -> give(x, st(Items.BONE_MEAL, 48)))
                .add("収穫を売る", "手持ちの小麦・ニンジン・ジャガイモ・ビート・カボチャ・スイカを買い取り（24個でエメラルド1）", true, x -> sell(x, who, s -> s.is(Items.WHEAT) || s.is(Items.CARROT) || s.is(Items.POTATO) || s.is(Items.BEETROOT) || s.is(Items.PUMPKIN) || s.is(Items.MELON) || s.is(Items.MELON_SLICE), 24));
            case "lyselia" -> q
                .buy(p, "改良種の詰め合わせ", "トーチフラワーの種4・ウツボカズラの鞘4・甘い実16・グロウベリー16", 14, x -> { give(x, st(Items.TORCHFLOWER_SEEDS, 4)); give(x, st(Items.PITCHER_POD, 4)); give(x, st(Items.SWEET_BERRIES, 16)); give(x, st(Items.GLOW_BERRIES, 16)); })
                .buy(p, "つがいの家畜", "牛・羊・豚・鶏のスポーンエッグから、どれか2つ", 16, x -> { Item[] e = {Items.COW_SPAWN_EGG, Items.SHEEP_SPAWN_EGG, Items.PIG_SPAWN_EGG, Items.CHICKEN_SPAWN_EGG}; give(x, st(e[x.getRandom().nextInt(4)], 2)); })
                .buy(p, "名もない果実", "金のリンゴ1（名前は食べた人がつけていい）", 12, x -> give(x, st(Items.GOLDEN_APPLE, 1)));
            case "fioretta" -> {
                long kinds = p.getInventory().items.stream().filter(s -> s.is(ItemTags.FLOWERS)).map(ItemStack::getItem).distinct().count();
                q.add("花の標本を渡す　（一日一度）", "ちがう種類の花を8種、ひとつずつ → エメラルド24・経験値（いま" + kinds + "種）", kinds >= 8 && daily(p, "flowers", false), x -> {
                    List<Item> took = new ArrayList<>();
                    for (ItemStack s : x.getInventory().items) {
                        if (took.size() < 8 && s.is(ItemTags.FLOWERS) && !took.contains(s.getItem())) {
                            took.add(s.getItem());
                            s.shrink(1);
                        }
                    }
                    if (took.size() == 8 && daily(x, "flowers", true)) {
                        give(x, st(Items.EMERALD, 24));
                        x.giveExperiencePoints(120);
                        Guild.points(x, 5);
                        say(x, who, "……完璧な標本。ありがとう。学名に、あなたの名前を入れておく。");
                    }
                });
                q.buy(p, "珍しい花の束", "ウィザーローズ1・スズラン4・ヤグルマギク4・スポアブロッサム2", 14, x -> { give(x, st(Items.WITHER_ROSE, 1)); give(x, st(Items.LILY_OF_THE_VALLEY, 4)); give(x, st(Items.CORNFLOWER, 4)); give(x, st(Items.SPORE_BLOSSOM, 2)); });
            }
            case "shiori" -> q
                .buy(p, "一輪を生けてもらう", "15分間　幸運（戦利品がすこし良くなる）", 8, x -> { feel(x, MobEffects.LUCK, 900, 1); glad(x); say(x, who, "これで、よろしいでしょう。……よい顔に、なられました。"); })
                .buy(p, "桜の一揃い", "サクラの苗木4・ピンクの花びら32・飾り壺2", 12, x -> { give(x, st(Items.CHERRY_SAPLING, 4)); give(x, st(Items.PINK_PETALS, 32)); give(x, st(Items.DECORATED_POT, 2)); });
            case "sephilia" -> q
                .buy(p, "世界の苗木", "全種類の苗木を4本ずつ", 16, x -> { for (Item i : new Item[] {Items.OAK_SAPLING, Items.SPRUCE_SAPLING, Items.BIRCH_SAPLING, Items.JUNGLE_SAPLING, Items.ACACIA_SAPLING, Items.DARK_OAK_SAPLING, Items.CHERRY_SAPLING, Items.MANGROVE_PROPAGULE}) give(x, st(i, 4)); })
                .buy(p, "緑の祝福", "20分間　空腹がゆるやか・体力がじわじわ回復", 14, x -> { feel(x, MobEffects.SATURATION, 4, 0); feel(x, MobEffects.REGENERATION, 1200, 0); glad(x); })
                .buy(p, "苔の庭", "苔ブロック32・ツツジ8・開花したツツジ8", 7, x -> { give(x, st(Items.MOSS_BLOCK, 32)); give(x, st(Items.AZALEA, 8)); give(x, st(Items.FLOWERING_AZALEA, 8)); });
            case "sakuma" -> q
                .buy(p, "きのこ鍋 ×6", "きのこシチュー6杯", 4, x -> { for (int i = 0; i < 6; i++) give(x, st(Items.MUSHROOM_STEW, 1)); })
                .buy(p, "原木と菌床", "菌糸16・茶色と赤のきのこ 各16", 8, x -> { give(x, st(Items.MYCELIUM, 16)); give(x, st(Items.BROWN_MUSHROOM, 16)); give(x, st(Items.RED_MUSHROOM, 16)); })
                .add("きのこを売る", "手持ちのきのこを買い取り（16個でエメラルド1）", true, x -> sell(x, who, s -> s.is(Items.BROWN_MUSHROOM) || s.is(Items.RED_MUSHROOM) || s.is(Items.CRIMSON_FUNGUS) || s.is(Items.WARPED_FUNGUS), 16));
            case "serephia" -> q
                .buy(p, "解毒の胞子", "悪い効果をすべて消し、10分間　毒が効きにくい身体に", 8, x -> { cure(x); feel(x, MobEffects.DAMAGE_RESISTANCE, 600, 0); glad(x); })
                .buy(p, "分解の研究", "手に持った装備のエンチャントを経験値に戻す（装備は残る）", 4, x -> {
                    int xp = unbind(x.getMainHandItem());
                    x.giveExperiencePoints(xp);
                    say(x, who, xp > 0 ? "ほどけました。これは、もとあなたのものです。" : "ほどけるものが、ありませんでした。……お代はお返しします。");
                    if (xp == 0) give(x, st(Items.EMERALD, 4));
                })
                .buy(p, "毒の標本", "弱化・毒のスプラッシュ用にどうぞ（毒のポーション3）", 6, x -> give(x, potions("strong_poison", 3)));
            case "orvio" -> q
                .buy(p, "光る茸の詰め合わせ", "シュルームライト16・真紅と歪んだキノコ 各8", 10, x -> { give(x, st(Items.SHROOMLIGHT, 16)); give(x, st(Items.CRIMSON_FUNGUS, 8)); give(x, st(Items.WARPED_FUNGUS, 8)); })
                .buy(p, "異郷の土", "真紅のナイリウム8・歪んだナイリウム8・ネザーウォート16", 12, x -> { give(x, st(Items.CRIMSON_NYLIUM, 8)); give(x, st(Items.WARPED_NYLIUM, 8)); give(x, st(Items.NETHER_WART, 16)); })
                .buy(p, "暗闇を怖がらない目", "30分間　暗視", 6, x -> { feel(x, MobEffects.NIGHT_VISION, 1800, 0); glad(x); });
            case "phronophoros" -> {
                GlobalPos died = p.getLastDeathLocation().orElse(null);
                q.add("最後に倒れた場所へ　（エメラルド16）", died == null ? "まだ倒れたことがない" : "そこへ送ってもらう", died != null && purse(p) + (p.isCreative() ? 99 : 0) >= 16, x -> { if (pay(x, 16)) go(x, died.dimension(), died.pos()); });
                BlockPos b = bed(p);
                q.buy(p, "寝床へ", b == null ? "※リスポーン地点が決まっていません" : "自分の寝床へ送ってもらう", 6, x -> { if (b != null) go(x, x.getRespawnDimension(), b.above()); else give(x, st(Items.EMERALD, 6)); });
                for (Realm r : Realms.get(l.getServer().overworld()).all()) {
                    if (!r.dark() && r.stage() >= 1) {
                        String n = Realms.name(l.getServer().overworld(), r);
                        q.buy(p, n + "へ", r.title() + "　" + way(p.blockPosition(), r.center), 10, x -> go(x, Level.OVERWORLD, r.center));
                    }
                }
                q.buy(p, "朝を呼ぶ", "世界の時刻を、次の朝へ", 20, x -> { ServerLevel o = l.getServer().overworld(); o.setDayTime((o.getDayTime() / 24000 + 1) * 24000 + 200); });
                q.buy(p, "夜を呼ぶ", "世界の時刻を、次の夜へ", 20, x -> { ServerLevel o = l.getServer().overworld(); long d = o.getDayTime() / 24000 * 24000 + 13000; o.setDayTime(d > o.getDayTime() ? d : d + 24000); });
            }
            case "axiom" -> {
                int rc = held.getOrDefault(DataComponents.REPAIR_COST, 0);
                q.buy(p, "修繕費の式を約す", rc == 0 ? "※手に持った装備は、もう約せない" : "「" + held.getHoverName().getString() + "」の金床の追加コストを0に戻す", 14, x -> { if (x.getMainHandItem().getOrDefault(DataComponents.REPAIR_COST, 0) > 0) { x.getMainHandItem().set(DataComponents.REPAIR_COST, 0); say(x, who, "……うん。これで、割り切れる。"); } else give(x, st(Items.EMERALD, 14)); });
                q.buy(p, "呪いの符号を引く", "手に持った装備から、束縛や消滅などの呪いを消す", 20, x -> { if (!uncurse(x.getMainHandItem())) { give(x, st(Items.EMERALD, 20)); say(x, who, "呪い、なかったよ。お代は返す。"); } else say(x, who, "消えた。証明、おわり。"); });
                q.add("今日の数え上げ", "倒した魔物 " + p.getStats().getValue(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.MOB_KILLS)) + "　歩いた距離 " + p.getStats().getValue(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.WALK_ONE_CM)) / 100000 + "km　倒れた回数 "
                    + p.getStats().getValue(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.DEATHS)), false, x -> { });
            }
            case "mangan" -> q.add("今日のお願い　（一日ひとつ・無料）", daily(p, "wish", false) ? "何が叶うかは、夢しだい" : "今日のぶんは、もう叶えた", daily(p, "wish", false), x -> {
                if (daily(x, "wish", true)) {
                    int k = x.getRandom().nextInt(100);
                    if (k < 25) { x.giveExperienceLevels(8); } else if (k < 45) { give(x, st(Items.EMERALD, 20)); } else if (k < 60) { give(x, st(Items.DIAMOND, 4)); } else if (k < 72) { give(x, st(Items.GOLDEN_APPLE, 3)); } else if (k < 84) { give(x, book(x)); }
                    else if (k < 93) { feel(x, MobEffects.LUCK, 1200, 2); feel(x, MobEffects.REGENERATION, 300, 1); } else if (k < 98) { give(x, st(Items.TOTEM_OF_UNDYING, 1)); } else { give(x, st(Items.ENCHANTED_GOLDEN_APPLE, 1)); }
                    glad(x);
                    say(x, who, "ほら、叶った。――目が覚めても、消えないよ。");
                }
            });
            case "verinoea" -> {
                q.buy(p, "世界の観測", "近くの神域・迷宮・育った村を、まとめて教わる", 16, x -> observe(x, who));
                boolean can = held.is(Items.WRITTEN_BOOK) || held.is(Items.FILLED_MAP) || held.is(Items.ENCHANTED_BOOK) || held.is(ItemTags.BANNERS);
                q.buy(p, "複製", can ? "「" + held.getHoverName().getString() + "」をもうひとつ" : "※本・地図・旗・エンチャントの本を手に持って", held.is(Items.ENCHANTED_BOOK) ? 48 : 6, x -> { ItemStack h = x.getMainHandItem(); if (can && !h.isEmpty()) give(x, h.copyWithCount(1)); else give(x, st(Items.EMERALD, 6)); });
            }
            case "metsuen" -> {
                boolean has = PeopleData.get(l).of(p.getUUID()).getBoolean("Ward");
                q.add("ひとつの終わりを遠ざける　（エメラルド40・一日一度）", has ? "もう、ひとつ預かっている" : "次に倒れるとき、一度だけ踏みとどまる（体力半分で復帰）", !has && daily(p, "ward", false) && (p.isCreative() || purse(p) >= 40), x -> {
                    if (daily(x, "ward", true) && pay(x, 40)) {
                        PeopleData.get(l).of(x.getUUID()).putBoolean("Ward", true);
                        l.sendParticles(ParticleTypes.WHITE_ASH, x.getX(), x.getY() + 1, x.getZ(), 80, 1, 1, 1, 0);
                        say(x, who, "ひとつ、預かりました。……大切に、使ってください。");
                    }
                });
                q.add("苦しみを終わらせる　（無料）", "悪い効果と、身につけた装備の呪いをすべて消す", true, x -> { cure(x); for (ItemStack s : x.getArmorSlots()) uncurse(s); uncurse(x.getMainHandItem()); uncurse(x.getOffhandItem()); say(x, who, "もう、痛くないでしょう。"); });
            }
            case "noel" -> {
                q.buy(p, "勇ましい一曲", "まわりのみんなに5分間　移動速度・攻撃力上昇", 6, x -> song(l, who, MobEffects.MOVEMENT_SPEED, MobEffects.DAMAGE_BOOST));
                q.buy(p, "やすらぎの一曲", "まわりのみんなに5分間　再生・耐性", 6, x -> song(l, who, MobEffects.REGENERATION, MobEffects.DAMAGE_RESISTANCE));
                q.add("うわさを聞く　（無料）", "近ごろの世界のこと", true, x -> rumour(x, who));
            }
            case "togo" -> {
                ServerLevel o = l.getServer().overworld();
                for (Realm r : Realms.get(o).all()) {
                    if (!r.dark()) {
                        q.buy(p, Realms.name(o, r) + "に木と人手を送る", "いま「" + r.title() + "」。建材600ブロックぶん、発展が早まる", 24, x -> { Realms.help(o, r, 600); say(x, who, "よしきた。若いのを三人つけて、材木ごと送っとくぜ。"); });
                    }
                }
                q.buy(p, "普請の束", "オークの原木64・石レンガ64・ガラス32", 10, x -> { give(x, st(Items.OAK_LOG, 64)); give(x, st(Items.STONE_BRICKS, 64)); give(x, st(Items.GLASS, 32)); });
                q.buy(p, "瓦と漆喰", "深層岩タイル64・石英ブロック32・白いテラコッタ64", 14, x -> { give(x, st(Items.DEEPSLATE_TILES, 64)); give(x, st(Items.QUARTZ_BLOCK, 32)); give(x, st(Items.WHITE_TERRACOTTA, 64)); });
            }
            case "tomari" -> {
                q.buy(p, "一泊する", "体力・満腹度が全快。夜なら朝まで眠る（一人のとき）", 6, x -> {
                    x.setHealth(x.getMaxHealth());
                    x.getFoodData().eat(20, 1F);
                    cure(x);
                    feel(x, MobEffects.HEALTH_BOOST, 600, 0);
                    ServerLevel o = l.getServer().overworld();
                    if (o.isNight() && o.players().size() <= 1) {
                        o.setDayTime((o.getDayTime() / 24000 + 1) * 24000 + 200);
                    }
                    x.resetStat(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.TIME_SINCE_REST));
                    glad(x);
                    say(x, who, "よく眠れたかい。朝ごはん、冷めないうちにね。");
                });
                q.buy(p, "ここを拠点にする", "倒れたとき、この宿で目を覚ます", 10, x -> { x.setRespawnPosition(l.dimension(), who.blockPosition(), 0, true, true); say(x, who, "部屋はとっとくよ。いつ帰ってきてもいいようにね。"); });
                q.buy(p, "あったかいスープ", "ビートルートスープ3・パン8", 3, x -> { for (int i = 0; i < 3; i++) give(x, st(Items.BEETROOT_SOUP, 1)); give(x, st(Items.BREAD, 8)); });
            }
            case "kinsei" -> bank(p, q);
            case "lunaria" -> {
                q.buy(p, "神の座を占う", "いちばん近い神域の名と方角、そこを指す羅針盤", 20, x -> guide(x, who, true, 20));
                q.add("今日の運勢　（一日一度・無料）", "大吉なら幸運、凶でも避け方を教わる", daily(p, "luck", false), x -> {
                    if (daily(x, "luck", true)) {
                        int k = x.getRandom().nextInt(6);
                        if (k == 5) { feel(x, MobEffects.UNLUCK, 300, 0); feel(x, MobEffects.DAMAGE_RESISTANCE, 900, 0); } else { feel(x, MobEffects.LUCK, 600 + k * 200, Math.max(0, 2 - k / 2)); }
                        say(x, who, new String[] {"大吉。欲しいものが、向こうから歩いてくる日。", "中吉。右手より、左手の道。", "吉。箱は、奥から開けて。", "小吉。橋の上では立ち止まらないこと。", "末吉。今日は、よく食べて。", "凶。……でも、盾が一枚ついてくる。悪くないでしょう？"}[k]);
                    }
                });
            }
            case "iroha" -> q
                .buy(p, "絵を二枚", "絵画2・額縁2", 5, x -> { give(x, st(Items.PAINTING, 2)); give(x, st(Items.ITEM_FRAME, 2)); })
                .buy(p, "絵の具ぜんぶ", "全16色の染料を8つずつ", 14, x -> { for (net.minecraft.world.item.DyeColor c : net.minecraft.world.item.DyeColor.values()) give(x, st(net.minecraft.world.item.DyeItem.byColor(c), 8)); })
                .buy(p, "きらきらを塗る", "手に持った物を、エンチャントのように光らせる（見た目だけ）", 10, x -> { x.getMainHandItem().set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true); say(x, who, "はい、展示品！　触っていいよ！"); });
            case "homura" -> q
                .buy(p, "灯りの束", "ランタン16・キャンドル16・焚き火4", 6, x -> { give(x, st(Items.LANTERN, 16)); give(x, st(Items.CANDLE, 16)); give(x, st(Items.CAMPFIRE, 4)); })
                .add("火を分けてもらう　（一日一度・無料）", "15分間　火炎耐性、松明16", daily(p, "fire", false), x -> { if (daily(x, "fire", true)) { feel(x, MobEffects.FIRE_RESISTANCE, 900, 0); give(x, st(Items.TORCH, 16)); say(x, who, "えへへ、ほめたら、よく燃えたよ！"); } });
            case "genzo" -> q
                .add("魚を売る", "手持ちの魚を買い取り（4匹でエメラルド1）", true, x -> sell(x, who, s -> s.is(ItemTags.FISHES), 4))
                .buy(p, "源蔵の竿", "入れ食いIII・宝釣りIIIの釣竿", 24, x -> { ItemStack r = st(Items.FISHING_ROD, 1); enchant(x, r, "lure", 3); enchant(x, r, "luck_of_the_sea", 3); enchant(x, r, "unbreaking", 3); r.set(DataComponents.CUSTOM_NAME, Component.literal("源蔵の竿")); give(x, r); })
                .buy(p, "釣り場の話", "30分間　幸運・水中呼吸", 6, x -> { feel(x, MobEffects.LUCK, 1800, 0); feel(x, MobEffects.WATER_BREATHING, 1800, 0); say(x, who, "ぬしはな、橋の影が好きなんじゃ。……内緒じゃぞ。"); });
            case "mitsuba" -> q
                .buy(p, "蜜の瓶 ×6", "ハチミツ入りの瓶6", 5, x -> give(x, st(Items.HONEY_BOTTLE, 6)))
                .buy(p, "巣箱ひとそろい", "養蜂箱1・ハニカム8・ミツバチのスポーンエッグ2", 14, x -> { give(x, st(Items.BEEHIVE, 1)); give(x, st(Items.HONEYCOMB, 8)); give(x, st(Items.BEE_SPAWN_EGG, 2)); })
                .buy(p, "ろうそくの材料", "ハニカム16・糸16", 6, x -> { give(x, st(Items.HONEYCOMB, 16)); give(x, st(Items.STRING, 16)); });
            case "sawarabi" -> {
                CompoundTag d = PeopleData.get(l).of(p.getUUID());
                String to = d.getString("Letter");
                Folk f = Folk.ALL.get(to);
                q.add(f == null ? "配達を手伝う　（一日一度）" : "配達中：" + f.title() + "・" + f.name() + "へ", f == null ? "王都の誰かに手紙を届ける → エメラルド14・経験値・ギルド功績" : place(f), f == null && daily(p, "letter", false), x -> {
                    if (daily(x, "letter", true)) {
                        List<Folk> all = Folk.ALL.values().stream().filter(k -> !k.id().equals("sawarabi")).toList();
                        Folk k = all.get(x.getRandom().nextInt(all.size()));
                        PeopleData.get(l).of(x.getUUID()).putString("Letter", k.id());
                        CitadelSites.Site s = CitadelSites.capital();
                        if (s != null) {
                            give(x, compass(l.getServer().overworld(), s.toWorld(k.x(), k.y(), k.z()), "宛名：" + k.name(), "早蕨便。届けたら話しかける"));
                        }
                        say(x, who, k.title() + "の" + k.name() + "さんまで！　" + place(k));
                    }
                });
                q.buy(p, "荷物を送る", "持ち物（手もとの9枠以外）を、入るだけエンダーチェストへ送る", 3, x -> {
                    int n = 0;
                    for (int i = 9; i < 36; i++) {
                        ItemStack s = x.getInventory().getItem(i);
                        if (!s.isEmpty()) {
                            int was = s.getCount();
                            ItemStack left = x.getEnderChestInventory().addItem(s.copy());
                            x.getInventory().setItem(i, left);
                            n += was - left.getCount();
                        }
                    }
                    say(x, who, n + "個、お送りしました！　今度は転んでません！");
                });
            }
            case "clemens" -> q
                .buy(p, "祝福を受ける", "15分間　耐性・再生・幸運", 10, x -> { feel(x, MobEffects.DAMAGE_RESISTANCE, 900, 0); feel(x, MobEffects.REGENERATION, 180, 0); feel(x, MobEffects.LUCK, 900, 0); glad(x); })
                .buy(p, "解呪", "身につけた物すべての呪いを解く", 14, x -> { boolean any = uncurse(x.getMainHandItem()) | uncurse(x.getOffhandItem()); for (ItemStack s : x.getArmorSlots()) any |= uncurse(s); say(x, who, any ? "迷い子は、帰っていったよ。" : "呪いはなかった。それは、よいことだ。"); })
                .add("祈る　（一日一度・無料）", "悪い効果を消し、経験値をすこし授かる", daily(p, "pray", false), x -> { if (daily(x, "pray", true)) { cure(x); x.giveExperiencePoints(50); glad(x); } });
            case "kuro" -> {
                int v = value(held);
                q.add(v == 0 ? "買い取り　（売りたい物を手に持って）" : "「" + held.getHoverName().getString() + "」×" + held.getCount() + "を売る　→　エメラルド" + v, "装備・遺物・エンチャント品を高く買う", v > 0, x -> { int k = value(x.getMainHandItem()); if (k > 0) { x.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY); give(x, st(Items.EMERALD, k)); say(x, who, "毎度。傷のぶんは、まけといたよ。"); } });
                long day = l.getServer().overworld().getDayTime() / 24000;
                Item[] curio = {Items.NAUTILUS_SHELL, Items.ECHO_SHARD, Items.HEART_OF_THE_SEA, Items.ANCIENT_DEBRIS, Items.WITHER_SKELETON_SKULL, Items.DISC_FRAGMENT_5, Items.SNIFFER_EGG, Items.OMINOUS_TRIAL_KEY, Items.TRIAL_KEY, Items.BREEZE_ROD, Items.GHAST_TEAR, Items.SHULKER_SHELL, Items.PHANTOM_MEMBRANE, Items.TURTLE_SCUTE, Items.NETHERITE_SCRAP, Items.HEAVY_CORE};
                int[] price = {6, 14, 40, 20, 28, 6, 24, 26, 12, 8, 10, 22, 3, 6, 18, 90};
                for (int i = 0; i < 3; i++) {
                    int k = Math.floorMod((int) (day * 7 + i * 5 + day / 3), curio.length);
                    q.buy(p, "本日の出物：" + new ItemStack(curio[k]).getHoverName().getString(), "日替わり。出どころは聞かないこと", price[k], x -> give(x, st(curio[k], 1)));
                }
            }
            default -> {
            }
        }
        q.add("話を聞く", "もうすこし、話してみる", true, x -> say(x, who, who.line()));
        q.add("また今度", "", true, Services::close);
        return q;
    }

    static String place(Folk f) {
        return "ギルドや施設の並ぶ王都の" + (Math.abs(f.x()) > Math.abs(f.z()) ? f.x() > 0 ? "東" : "西" : f.z() > 0 ? "南" : "北") + "側にいる";
    }

    // ------------------------------------------------------------------------------------- how
    private static void cure(ServerPlayer p) {
        for (MobEffectInstance e : List.copyOf(p.getActiveEffects())) {
            if (!e.getEffect().value().isBeneficial()) {
                p.removeEffect(e.getEffect());
            }
        }
        p.clearFire();
        p.setTicksFrozen(0);
    }

    private static BlockPos bed(ServerPlayer p) {
        return p.getRespawnPosition();
    }

    private static void go(ServerPlayer p, net.minecraft.resources.ResourceKey<Level> dim, BlockPos at) {
        ServerLevel to = p.server.getLevel(dim);
        if (to == null) {
            return;
        }
        to.getChunk(at);
        BlockPos q = PeopleKeeper.stand(to, at);
        if (q == null) {
            q = at;
        }
        close(p);
        p.level().playSound(null, p.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1F, 0.7F);
        p.teleportTo(to, q.getX() + .5, q.getY(), q.getZ() + .5, p.getYRot(), p.getXRot());
        to.sendParticles(ParticleTypes.REVERSE_PORTAL, p.getX(), p.getY() + 1, p.getZ(), 60, 0.4, 0.8, 0.4, 0.2);
        to.playSound(null, q, SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1F, 1.2F);
    }

    private static ItemStack potions(String id, int n) {
        ItemStack out = ItemStack.EMPTY;
        var h = BuiltInRegistries.POTION.getHolder(ResourceLocation.withDefaultNamespace(id)).orElse(null);
        if (h != null) {
            out = net.minecraft.world.item.alchemy.PotionContents.createItemStack(Items.POTION, h);
            out.setCount(n);
        }
        return out;
    }

    private static ItemStack book(ServerPlayer p) {
        var reg = p.registryAccess().registryOrThrow(Registries.ENCHANTMENT);
        List<Holder.Reference<Enchantment>> all = new ArrayList<>();
        reg.holders().forEach(h -> {
            if (!h.is(EnchantmentTags.CURSE)) {
                all.add(h);
            }
        });
        Holder<Enchantment> e = all.get(p.getRandom().nextInt(all.size()));
        return EnchantedBookItem.createForEnchantment(new EnchantmentInstance(e, e.value().getMaxLevel()));
    }

    private static void enchant(ServerPlayer p, ItemStack s, String id, int level) {
        p.registryAccess().registryOrThrow(Registries.ENCHANTMENT).getHolder(ResourceLocation.withDefaultNamespace(id)).ifPresent(h -> s.enchant(h, level));
    }

    private static void reforge(ServerPlayer p, PersonEntity who, int price) {
        ItemStack h = p.getMainHandItem();
        ItemEnchantments en = h.getOrDefault(DataComponents.ENCHANTMENTS, ItemEnchantments.EMPTY);
        List<Holder<Enchantment>> can = new ArrayList<>();
        for (var x : en.entrySet()) {
            int most = x.getKey().value().getMaxLevel();
            if (most > 1 && x.getIntValue() < most + 2 && !x.getKey().is(EnchantmentTags.CURSE)) {
                can.add(x.getKey());
            }
        }
        if (can.isEmpty()) {
            say(p, who, "これ以上は、折れる。……もう、充分。");
            return;
        }
        if (!pay(p, price)) {
            return;
        }
        Holder<Enchantment> e = can.get(p.getRandom().nextInt(can.size()));
        EnchantmentHelper.updateEnchantments(h, m -> m.set(e, m.getLevel(e) + 1));
        net.minecraft.world.item.component.CustomData.update(DataComponents.CUSTOM_DATA, h, t -> t.putInt("OrorReforged", t.getInt("OrorReforged") + 1));
        p.level().playSound(null, who.blockPosition(), SoundEvents.SMITHING_TABLE_USE, SoundSource.NEUTRAL, 1F, 1F);
        say(p, who, "六本、ぜんぶ使った。「" + Enchantment.getFullname(e, EnchantmentHelper.getItemEnchantmentLevel(e, h)).getString() + "」。いい音。");
    }

    private static boolean uncurse(ItemStack s) {
        if (s.isEmpty()) {
            return false;
        }
        boolean[] any = {false};
        EnchantmentHelper.updateEnchantments(s, m -> m.removeIf(h -> {
            boolean c = h.is(EnchantmentTags.CURSE);
            any[0] |= c;
            return c;
        }));
        return any[0];
    }

    private static int unbind(ItemStack s) {
        if (s.isEmpty() || s.is(Items.ENCHANTED_BOOK)) {
            return 0;
        }
        int[] xp = {0};
        EnchantmentHelper.updateEnchantments(s, m -> m.removeIf(h -> {
            if (h.is(EnchantmentTags.CURSE)) {
                return false;
            }
            xp[0] += h.value().getMinCost(m.getLevel(h));
            return true;
        }));
        return xp[0];
    }

    private static void sell(ServerPlayer p, PersonEntity who, java.util.function.Predicate<ItemStack> what, int per) {
        int n = 0;
        for (ItemStack s : p.getInventory().items) {
            n += what.test(s) ? s.getCount() : 0;
        }
        int pay = n / per;
        if (pay == 0) {
            say(p, who, "もうすこし集まったら、持っておいで。");
            return;
        }
        p.getInventory().clearOrCountMatchingItems(what, pay * per, p.inventoryMenu.getCraftSlots());
        give(p, st(Items.EMERALD, pay));
        say(p, who, pay * per + "個、確かに。エメラルド" + pay + "だよ。");
    }

    private static int value(ItemStack s) {
        if (s.isEmpty() || s.is(Items.EMERALD) || s.is(Items.EMERALD_BLOCK)) {
            return 0;
        }
        String id = BuiltInRegistries.ITEM.getKey(s.getItem()).toString();
        boolean many = s.getMaxStackSize() > 1;                        // (what comes in heaps is not worth its colour)
        double v = switch (s.getRarity()) {
            case EPIC -> many ? 18 : 26;
            case RARE -> many ? 4 : 9;
            case UNCOMMON -> many ? 0.4 : 3;
            default -> s.isDamageableItem() ? 0.6 + s.getMaxDamage() / 900.0 : 0.04;
        };
        for (var e : s.getOrDefault(DataComponents.ENCHANTMENTS, ItemEnchantments.EMPTY).entrySet()) {
            v += e.getIntValue() * 0.9;
        }
        if (id.startsWith("oror")) {
            v *= 1.5;
        }
        if (s.isDamageableItem()) {
            v *= 1 - 0.6 * s.getDamageValue() / Math.max(1, s.getMaxDamage());
        }
        return (int) Math.min(256, v * s.getCount());
    }

    private static void guide(ServerPlayer p, PersonEntity who, boolean gods, int back) {
        ServerLevel o = p.server.overworld();
        var f = nearest(o, p.level() == o ? p.blockPosition() : o.getSharedSpawnPos(), gods);
        if (f == null) {
            give(p, st(Items.EMERALD, back));
            say(p, who, "……このあたりには、なさそうだ。お代は返すよ。");
            return;
        }
        String n = structureName(f.getSecond());
        give(p, compass(o, f.getFirst(), n + "への羅針盤", way(p.blockPosition(), f.getFirst())));
        say(p, who, n + "だ。" + way(p.blockPosition(), f.getFirst()) + "（X " + f.getFirst().getX() + "　Z " + f.getFirst().getZ() + "）。気をつけて。");
    }

    private static void observe(ServerPlayer p, PersonEntity who) {
        ServerLevel o = p.server.overworld();
        for (boolean g : new boolean[] {true, false}) {
            var f = nearest(o, p.blockPosition(), g);
            if (f != null) {
                p.displayClientMessage(Component.literal((g ? "【神域】" : "【迷宮・砦】") + structureName(f.getSecond()) + "　" + way(p.blockPosition(), f.getFirst()) + "　X " + f.getFirst().getX() + " Z " + f.getFirst().getZ()).withStyle(ChatFormatting.AQUA), false);
            }
        }
        for (Realm r : Realms.get(o).all()) {
            p.displayClientMessage(Component.literal((r.dark() ? "【敵の拠点】" : "【村】") + Realms.name(o, r) + "　" + r.title() + "　" + way(p.blockPosition(), r.center)).withStyle(r.dark() ? ChatFormatting.RED : ChatFormatting.GREEN), false);
        }
        say(p, who, "以上が、いま見えているすべて。続きは、あなたが見せて。");
    }

    private static void song(ServerLevel l, PersonEntity who, Holder<MobEffect> a, Holder<MobEffect> b) {
        for (ServerPlayer x : l.getEntitiesOfClass(ServerPlayer.class, who.getBoundingBox().inflate(24))) {
            feel(x, a, 300, 0);
            feel(x, b, 300, 0);
        }
        l.sendParticles(ParticleTypes.NOTE, who.getX(), who.getY() + 2, who.getZ(), 30, 2, 1, 2, 1);
        for (int i = 0; i < 4; i++) {
            l.playSound(null, who.blockPosition(), SoundEvents.NOTE_BLOCK_HARP.value(), SoundSource.RECORDS, 1.5F, new float[] {0.75F, 0.95F, 1.13F, 1.5F}[i]);
        }
    }

    private static void rumour(ServerPlayer p, PersonEntity who) {
        ServerLevel o = p.server.overworld();
        List<String> s = new ArrayList<>(List.of("神の座には、三つの試練があるそうだよ。門が開くまで、封印には触れられないとか。", "結界に閉じこめられたら、しゃがんで動かないこと。四隅の楔を砕くのも手だってさ。", "闘技場の豪蔵は、昔、素手で獣王を投げたんだって。本人しか言ってないけど。",
            "夢の女神さまは、公園の湖の小島にいるよ。お願いは、一日ひとつだけ。", "ギルドの受付のミレイさん、報告書の字がすごくきれい。……怒らせると、もっときれい。"));
        for (Realm r : Realms.get(o).all()) {
            s.add(r.dark() ? "邪悪な村人の" + r.title() + "が、" + way(p.blockPosition(), r.center) + "の先にあるらしい。" : Realms.name(o, r) + "は、いま「" + r.title() + "」だって。ずいぶん大きくなったよねえ。");
        }
        say(p, who, s.get(p.getRandom().nextInt(s.size())));
    }

    // ------------------------------------------------------------------------------------- the money changer
    private static void bank(ServerPlayer p, Page q) {
        CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
        long day = p.server.overworld().getDayTime() / 24000, last = d.getLong("BankDay");
        int has = d.getInt("Bank");
        if (last > 0 && day > last && has > 0) {
            // one in a hundred a day, a month at the most at once
            int more = (int) Math.min(200, has * 0.01 * Math.min(30, day - last));
            has += more;
            d.putInt("Bank", has);
            if (more > 0) {
                p.displayClientMessage(Component.literal("利息　エメラルド" + more).withStyle(ChatFormatting.GREEN), false);
            }
        }
        d.putLong("BankDay", day);
        int hand = purse(p), now = has;
        q.add("お預かり高　エメラルド" + now, "倒れても失われない。一日に百分の一の利息がつく", false, x -> { });
        for (int n : new int[] {16, 64, 100000}) {
            int k = Math.min(n, hand);
            q.add(n > 9999 ? "すべて預ける" : n + "を預ける", "手持ち " + hand, k > 0 && (n > 9999 || hand >= n), x -> { int z = Math.min(k, purse(x)); if (!x.isCreative() && z > 0 && pay(x, z)) { CompoundTag t = PeopleData.get(x.serverLevel()).of(x.getUUID()); t.putInt("Bank", t.getInt("Bank") + z); } });
        }
        for (int n : new int[] {16, 64, 256}) {
            q.add(n + "を引き出す", "", now >= n, x -> { CompoundTag t = PeopleData.get(x.serverLevel()).of(x.getUUID()); if (t.getInt("Bank") >= n) { t.putInt("Bank", t.getInt("Bank") - n); give(x, st(Items.EMERALD, n)); } });
        }
    }

    // ------------------------------------------------------------------------------------- what lasts
    /** Juno's quiet places: nothing hostile comes of itself there. */
    @SubscribeEvent
    public static void quiet(FinalizeSpawnEvent e) {
        if (!(e.getEntity() instanceof net.minecraft.world.entity.monster.Enemy) || !(e.getLevel() instanceof ServerLevel l) || l.dimension() != Level.OVERWORLD
            || e.getSpawnType() != net.minecraft.world.entity.MobSpawnType.NATURAL && e.getSpawnType() != net.minecraft.world.entity.MobSpawnType.PATROL) {
            return;
        }
        PeopleData d = PeopleData.get(l);
        if (d.quiet.isEmpty()) {
            return;
        }
        long now = l.getGameTime();
        for (int i = d.quiet.size() - 1; i >= 0; i--) {
            CompoundTag z = d.quiet.getCompound(i);
            if (z.getLong("Until") < now) {
                d.quiet.remove(i);
                d.setDirty();
            } else if (Math.abs(z.getInt("X") - e.getX()) < 48 && Math.abs(z.getInt("Z") - e.getZ()) < 48) {
                e.setSpawnCancelled(true);
                e.setCanceled(true);
                return;
            }
        }
    }

    /** The one end put off. */
    @SubscribeEvent(priority = net.neoforged.bus.api.EventPriority.LOW)
    public static void ward(LivingDeathEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && !Arena.fighting(p)) {
            CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
            if (d.getBoolean("Ward")) {
                d.remove("Ward");
                e.setCanceled(true);
                p.setHealth(p.getMaxHealth() / 2);
                cure(p);
                feel(p, MobEffects.DAMAGE_RESISTANCE, 6, 3);
                feel(p, MobEffects.REGENERATION, 10, 1);
                p.serverLevel().sendParticles(ParticleTypes.WHITE_ASH, p.getX(), p.getY() + 1, p.getZ(), 200, 1.5, 1.5, 1.5, 0);
                p.level().playSound(null, p.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 1F, 0.6F);
                p.displayClientMessage(Component.literal("滅焉媛命が、ひとつの終わりを遠ざけた").withStyle(ChatFormatting.WHITE), false);
            }
        }
    }
}
