package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;
import net.minecraft.core.component.DataComponentPatch;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArrowItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.EnchantedBookItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.PotionItem;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ShieldItem;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.EntityBlock;
import net.neoforged.fml.ModList;

/**
 * (r121, the user: "出来れば世界中のアイテムが売ってる売店も追加") The World's Emporium: six floors with every thing there is, of every mod, as the creative player's shelves show it; out of the shelves are kept only what is not for the world (an operator's tools, what there is but one of). What a thing
 * costs is reckoned from what it is made of, down to the ore, and three times that; what cannot be made is priced by its kind and rarity. The shelves are filled a little at a time, when somebody first comes near, so that nobody feels it.
 */
final class MetroMart {
    static final String[] FLOOR = {"1階　食べ物・花と種", "2階　建材と家具", "3階　武器と防具", "4階　道具と機械", "5階　薬と魔法", "6階　素材と宝"};
    private static final Item[] FACE = {Items.BREAD, Items.BRICKS, Items.IRON_SWORD, Items.CRAFTER, Items.POTION, Items.DIAMOND};
    private static final Pattern NEVER = Pattern.compile("(^|_)(creative|debug|dev|admin|cheat|command|operator|infinite|infinity|unobtainable|placeholder|dummy|spawner|bedrock|barrier|jigsaw|structure|gamemaster|null|error|missing|wip)(_|$)");
    private static final Set<String> NOT = Set.of("minecraft:light", "minecraft:end_portal_frame", "minecraft:trial_spawner", "minecraft:vault", "minecraft:petrified_oak_slab", "minecraft:knowledge_book", "minecraft:farmland", "minecraft:dirt_path", "minecraft:air", "minecraft:player_head", "minecraft:reinforced_deepslate");
    /** What the raw things are worth, in thousandths of a crown (ten crowns a bar of gold; the exchange's own prices where it deals in them). */
    private static final Map<Item, Long> RAW = new HashMap<>();

    static {
        raw("cobblestone 40 dirt 40 sand 60 red_sand 70 gravel 60 stone 80 deepslate 70 cobbled_deepslate 50 granite 60 diorite 60 andesite 60 tuff 60 calcite 100 netherrack 30 end_stone 120 basalt 60 blackstone 80 soul_sand 120 soul_soil 120 clay_ball 120 obsidian 1500 crying_obsidian 2600 ice 150 snowball 40"
            + " coal 600 charcoal 600 raw_iron 2300 iron_ingot 2500 raw_copper 600 copper_ingot 700 raw_gold 9000 gold_ingot 10000 redstone 700 lapis_lazuli 1250 quartz 950 diamond 80000 emerald 7500 netherite_scrap 200000 ancient_debris 200000 amethyst_shard 1600 flint 120 glowstone_dust 800"
            + " ender_pearl 6250 blaze_rod 12500 ghast_tear 60000 nether_star 12000000 shulker_shell 90000 elytra 9000000 dragon_egg 90000000 dragon_head 4000000 dragon_breath 20000 heart_of_the_sea 2500000 trident 3000000 totem_of_undying 480000 echo_shard 180000 nautilus_shell 60000 heavy_core 9000000 phantom_membrane 15000"
            + " magma_cream 9000 slime_ball 3000 honeycomb 1500 honey_bottle 3000 leather 2200 feather 400 string 400 bone 500 rotten_flesh 150 spider_eye 700 gunpowder 1700 rabbit_hide 500 rabbit_foot 9000 ink_sac 600 glow_ink_sac 1800 turtle_scute 12000 armadillo_scute 9000 prismarine_shard 900 prismarine_crystals 1800 chorus_fruit 950"
            + " wheat 550 wheat_seeds 60 carrot 350 potato 300 beetroot 300 sugar_cane 250 apple 800 melon_slice 150 pumpkin 700 cocoa_beans 500 egg 600 milk_bucket 9000 water_bucket 8000 lava_bucket 12000 beef 1400 porkchop 1400 chicken 1000 mutton 1200 rabbit 1100 cod 900 salmon 1000 tropical_fish 2500 pufferfish 2500 sweet_berries 250 glow_berries 400 kelp 100"
            + " bamboo 80 cactus 200 nether_wart 900 crimson_fungus 600 warped_fungus 600 brown_mushroom 500 red_mushroom 500 vine 300 lily_pad 500 sponge 60000 wet_sponge 60000 cobweb 3000 name_tag 45000 saddle 90000 enchanted_golden_apple 1400000 experience_bottle 9000 wither_skeleton_skull 700000 skeleton_skull 120000 zombie_head 120000 creeper_head 200000 piglin_head 200000"
            + " breeze_rod 45000 ominous_bottle 30000 trial_key 30000 ominous_trial_key 180000 iron_horse_armor 30000 golden_horse_armor 90000 diamond_horse_armor 700000 bell 130000 sniffer_egg 900000 torchflower_seeds 9000 pitcher_pod 9000 sculk 500 sculk_catalyst 60000 sculk_shrieker 90000 sculk_sensor 20000 budding_amethyst 300000 netherite_upgrade_smithing_template 900000");
    }

    private static void raw(String s) {
        String[] a = s.split(" ");
        for (int i = 0; i < a.length; i += 2) {
            Item t = BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(a[i]));
            if (t != Items.AIR) {
                RAW.put(t, Long.parseLong(a[i + 1]));
            }
        }
    }

    /** One thing on the shelves: what one of it costs in thousandths of a crown, on which floor it lies, and of which mod. */
    record Ware(ItemStack thing, long price, int floor, String of) {
    }

    private record Key(Item item, DataComponentPatch what) {
    }

    private record Made(int out, int count, int[][] from) {
    }

    private static final List<Ware> SHELF = new ArrayList<>();
    private static final Map<String, List<List<Ware>>> BY_MOD = new LinkedHashMap<>();
    /** How far the filling is: 0 not begun, 1 the recipes read, 2 prices reckoned, 3 the shelves filled, 4 open. */
    private static int stage, at, passes;
    private static List<RecipeHolder<?>> recipes;
    private static List<Made> made;
    private static long[] value;
    private static List<CreativeModeTab> tabs;
    private static Set<Key> seen;
    private static boolean wanted;
    private static long spent;
    private static final Map<UUID, Integer> MANY = new HashMap<>();

    private MetroMart() {
    }

    static boolean ready() {
        return stage == 4;
    }

    static int size() {
        return SHELF.size();
    }

    static void want() {
        wanted = true;
    }

    /** A few thousandths of a second of it at a time. */
    static void tick(MinecraftServer s) {
        if (!wanted || stage == 4) {
            return;
        }
        long t = System.nanoTime();
        while (stage < 4 && System.nanoTime() - t < 3_000_000) {
            step(s);
        }
        spent += System.nanoTime() - t;
    }

    private static void step(MinecraftServer s) {
        switch (stage) {
            case 0 -> {
                recipes = new ArrayList<>(s.getRecipeManager().getRecipes());
                made = new ArrayList<>();
                at = 0;
                stage = 1;
            }
            case 1 -> {
                for (int n = 0; n < 40 && at < recipes.size(); n++) {
                    read(s, recipes.get(at++));
                }
                if (at >= recipes.size()) {
                    recipes = null;
                    value = new long[BuiltInRegistries.ITEM.size()];
                    Arrays.fill(value, Long.MAX_VALUE);
                    boolean[] comes = new boolean[value.length];
                    made.forEach(m -> comes[m.out] = true);
                    for (Item i : BuiltInRegistries.ITEM) {
                        int id = BuiltInRegistries.ITEM.getId(i);
                        Long v = RAW.get(i);
                        value[id] = v != null ? v : comes[id] ? Long.MAX_VALUE : guess(i);
                    }
                    at = passes = 0;
                    stage = 2;
                }
            }
            case 2 -> {
                for (int n = 0; n < 400 && at < made.size(); n++) {
                    reckon(made.get(at++));
                }
                if (at >= made.size()) {
                    at = 0;
                    if (++passes == 8) {                                // (what goes only round in circles)
                        for (Item i : BuiltInRegistries.ITEM) {
                            int id = BuiltInRegistries.ITEM.getId(i);
                            value[id] = value[id] == Long.MAX_VALUE ? guess(i) : value[id];
                        }
                    }
                    if (passes >= 12) {
                        made = null;
                        for (Item i : BuiltInRegistries.ITEM) {         // (what is hammered together at the smith's table tells no ingredients: diamond and netherite)
                            ResourceLocation id = BuiltInRegistries.ITEM.getKey(i);
                            Item from = id.getNamespace().equals("minecraft") && id.getPath().startsWith("netherite_") && i.getDefaultInstance().isDamageableItem() ? BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(id.getPath().replace("netherite_", "diamond_"))) : Items.AIR;
                            if (from != Items.AIR) {
                                value[BuiltInRegistries.ITEM.getId(i)] = (value[BuiltInRegistries.ITEM.getId(from)] + value[BuiltInRegistries.ITEM.getId(Items.NETHERITE_INGOT)] + RAW.get(Items.NETHERITE_UPGRADE_SMITHING_TEMPLATE) / 3) * 23 / 20;
                            }
                        }
                        tabs = new ArrayList<>();
                        BuiltInRegistries.CREATIVE_MODE_TAB.forEach(tabs::add);
                        seen = new HashSet<>();
                        stage = 3;
                    }
                }
            }
            default -> {
                if (at < tabs.size()) {
                    shelve(s, tabs.get(at++));
                    return;
                }
                SHELF.sort(Comparator.comparing(Ware::of, Comparator.comparing(q -> q.equals("minecraft") ? "" : q)));
                for (Ware w : SHELF) {
                    BY_MOD.computeIfAbsent(w.of, k -> new ArrayList<>(List.of(new ArrayList<>(), new ArrayList<>(), new ArrayList<>(), new ArrayList<>(), new ArrayList<>(), new ArrayList<>()))).get(w.floor).add(w);
                }
                tabs = null;
                seen = null;
                value = null;
                stage = 4;
                org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-MART {\"things\":{},\"mods\":{},\"ms\":{}}", SHELF.size(), BY_MOD.size(), spent / 1_000_000);
            }
        }
    }

    private static void read(MinecraftServer s, RecipeHolder<?> h) {
        try {
            ItemStack out = h.value().getResultItem(s.registryAccess());
            List<Ingredient> in = h.value().getIngredients();
            if (out == null || out.isEmpty() || in.isEmpty() || RAW.containsKey(out.getItem())) {
                return;
            }
            List<int[]> a = new ArrayList<>();
            for (Ingredient i : in) {
                ItemStack[] q = i.isEmpty() ? new ItemStack[0] : i.getItems();
                if (q.length > 0) {
                    a.add(Arrays.stream(q).limit(24).mapToInt(x -> BuiltInRegistries.ITEM.getId(x.getItem())).distinct().toArray());
                }
            }
            if (!a.isEmpty()) {
                made.add(new Made(BuiltInRegistries.ITEM.getId(out.getItem()), out.getCount(), a.toArray(int[][]::new)));
            }
        } catch (RuntimeException | LinkageError e) {
            // (some mod's own kind of recipe that cannot be asked here: its thing is priced by its look)
        }
    }

    private static void reckon(Made m) {
        long sum = 0;
        for (int[] a : m.from) {
            long least = Long.MAX_VALUE;
            for (int i : a) {
                least = Math.min(least, value[i]);
            }
            if (least == Long.MAX_VALUE) {
                return;
            }
            sum += least;
        }
        value[m.out] = Math.min(value[m.out], Math.max(1, sum * 23 / 20 / m.count));
    }

    /** What a thing that nobody can make may be worth: by its rarity, what it does in the hand, and what it is. */
    private static long guess(Item i) {
        ItemStack s = i.getDefaultInstance();
        Rarity r = s.getRarity();
        long v = i instanceof BlockItem ? 3000 : 12000;
        v = r == Rarity.EPIC ? 4000000 : r == Rarity.RARE ? 600000 : r == Rarity.UNCOMMON ? 120000 : v;
        v += power(s);
        return i instanceof SpawnEggItem ? Math.max(v, 1500000) : v;
    }

    private static long power(ItemStack s) {
        long v = 0;
        try {
            for (var e : s.getAttributeModifiers().modifiers()) {
                double n = e.modifier().amount();
                if (e.attribute().equals(Attributes.ATTACK_DAMAGE) && n > 2) {
                    v += (long) (n * n * 1500);
                } else if (e.attribute().equals(Attributes.ARMOR) && n > 0) {
                    v += (long) (n * n * 9000);
                }
            }
        } catch (RuntimeException | LinkageError e) {
            return v;
        }
        return v + (s.isDamageableItem() ? s.getMaxDamage() * 40L : 0);
    }

    static boolean barred(ItemStack s) {
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(s.getItem());
        if (s.isEmpty() || NOT.contains(id.toString()) || id.getNamespace().startsWith("oror") || NEVER.matcher(id.getPath()).find()) {
            return true;
        }
        if (s.getItem() instanceof SpawnEggItem) {
            return !id.getNamespace().equals("minecraft") || id.getPath().matches("(ender_dragon|wither|warden|elder_guardian|iron_golem|villager)_spawn_egg");
        }
        return s.getItem() instanceof net.minecraft.world.item.GameMasterBlockItem;
    }

    private static int floor(ItemStack s, ResourceLocation id) {
        Item i = s.getItem();
        if (s.has(DataComponents.FOOD) || i instanceof BlockItem b && b.getBlock() instanceof BushBlock || id.getPath().endsWith("_seeds")) {
            return 0;
        }
        if (i instanceof PotionItem || i instanceof EnchantedBookItem || s.is(Items.TIPPED_ARROW) || id.getNamespace().matches(".*(spell|magic|mahou|arcane|mana|occult|ars_).*")) {
            return 4;
        }
        if (i instanceof ArmorItem || i instanceof ShieldItem || i instanceof ProjectileWeaponItem || i instanceof ArrowItem || id.getNamespace().matches("tacz|superbwarfare") || !(i instanceof DiggerItem) && power(s) > s.getMaxDamage() * 40L + 30000) {
            return 2;
        }
        if (i instanceof BlockItem b) {
            return b.getBlock() instanceof EntityBlock || id.getNamespace().startsWith("create") || b.getBlock() instanceof net.minecraft.world.level.block.DiodeBlock || b.getBlock() instanceof net.minecraft.world.level.block.BaseRailBlock ? 3 : 1;
        }
        return s.isDamageableItem() || i instanceof DiggerItem || s.getMaxStackSize() == 1 ? 3 : 5;
    }

    private static void shelve(MinecraftServer s, CreativeModeTab t) {
        if (t.getType() != CreativeModeTab.Type.CATEGORY || BuiltInRegistries.CREATIVE_MODE_TAB.getKey(t).getPath().equals("op_blocks")) {
            return;
        }
        List<ItemStack> all;
        try {
            if (!t.hasAnyItems()) {
                t.buildContents(new CreativeModeTab.ItemDisplayParameters(s.getWorldData().enabledFeatures(), false, s.registryAccess()));
            }
            all = new ArrayList<>(t.getDisplayItems());
        } catch (RuntimeException | LinkageError e) {
            return;                                                     // (a shelf that only a client can fill)
        }
        for (ItemStack q : all) {
            if (q.isEmpty() || barred(q) || !seen.add(new Key(q.getItem(), q.getComponentsPatch()))) {
                continue;
            }
            ItemStack one = q.copyWithCount(1);
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(q.getItem());
            long v = value[BuiltInRegistries.ITEM.getId(q.getItem())];
            v = Math.max(v, power(one) / 3);
            v += extras(one);
            if (id.toString().equals("tacz:modern_kinetic_gun")) {
                v = Math.max(v, 900000);
            }
            SHELF.add(new Ware(one, Math.max(v * 3, MetroTrade.worth(one) * 1400L), floor(one, id), id.getNamespace()));
        }
    }

    /** What is written into it beyond what it is: spells on a blade, a brew in a bottle. */
    private static long extras(ItemStack s) {
        long v = 0;
        for (var e : List.of(s.getOrDefault(DataComponents.ENCHANTMENTS, net.minecraft.world.item.enchantment.ItemEnchantments.EMPTY), s.getOrDefault(DataComponents.STORED_ENCHANTMENTS, net.minecraft.world.item.enchantment.ItemEnchantments.EMPTY))) {
            for (var q : e.entrySet()) {
                v += q.getKey().is(net.minecraft.tags.EnchantmentTags.CURSE) ? 9000 : (long) (45000 * Math.pow(1.7, q.getIntValue() - 1) * (q.getKey().is(net.minecraft.tags.EnchantmentTags.TREASURE) ? 4 : 1));
            }
        }
        var p = s.get(DataComponents.POTION_CONTENTS);
        return p == null ? v : v + (s.is(Items.TIPPED_ARROW) ? 3000 : 30000) * (p.hasEffects() ? 1 : 0);
    }

    // ---- at the counter

    static int cost(Ware w, int n) {
        return (int) Math.min(1_000_000_000L, Math.max(1, (w.price * n + 999) / 1000));
    }

    private static int many(UUID id, ItemStack s) {
        return Math.min(MANY.getOrDefault(id, 1), s.getMaxStackSize());
    }

    private static String mod(String ns) {
        return ns.equals("minecraft") ? "マインクラフト" : ModList.get().getModContainerById(ns).map(c -> c.getModInfo().getDisplayName()).orElse(ns);
    }

    static void open(ServerPlayer p, ServerLevel l, String floor) {
        want();
        if (!ready()) {
            MetroHouse.bar(p, "§e開店の準備中――棚に品を並べています（" + new int[] {0, 20, 45, 70, 100}[stage] + "％）");
            return;
        }
        if (!floor.isEmpty()) {
            mods(p, l, Integer.parseInt(floor), 0);
            return;
        }
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 6; i++) {
            int f = i;
            MetroWorks.chose(q, 10 + i + (i > 2 ? 1 : 0), new ItemStack(FACE[i]), "§e" + FLOOR[i], String.format("%,d", SHELF.stream().filter(w -> w.floor == f).count()) + "品目", t -> mods(t, l, f, 0));
        }
        MetroWorks.chose(q, 4, new ItemStack(Items.GLOBE_BANNER_PATTERN), "§6世界百貨店　§f" + String.format("%,d", SHELF.size()) + "品目", "世界のすべての品を、" + BY_MOD.size() + "の産地から\n値段は、材料から計算した値の3倍\n§8この世に一つの品と、管理者の道具だけは置いていません", t -> {
        });
        MetroWorks.chose(q, 20, new ItemStack(Items.SPYGLASS), "§b名前で探す", "押すと、チャットに探し方が出ます\n/oror mart ダイヤ　のように", t -> {
            t.closeContainer();
            t.sendSystemMessage(Component.literal("§b[ここを押して、続けて品の名前を打ってください]").withStyle(x -> x.withClickEvent(new ClickEvent(ClickEvent.Action.SUGGEST_COMMAND, "/oror mart "))));
        });
        ItemStack held = p.getMainHandItem();
        MetroWorks.chose(q, 24, held.isEmpty() ? new ItemStack(Items.GRAY_DYE) : held.copy(), held.isEmpty() ? "§7手に持った品と同じ物を探す" : "§a手に持っている品と同じ物を探す", "", t -> {
            Item i = t.getMainHandItem().getItem();
            page(t, l, "同じ品", SHELF.stream().filter(w -> w.thing.is(i)).toList(), 0, () -> open(t, l, ""));
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.open(p, "世界百貨店", 3, q);
    }

    /** (the pictures) The first shelf of that mod on that floor. */
    static void shelf(ServerPlayer p, ServerLevel l, String mod, int floor) {
        if (ready() && BY_MOD.containsKey(mod)) {
            page(p, l, mod(mod), BY_MOD.get(mod).get(floor), 0, () -> open(p, l, ""));
        }
    }

    private static void mods(ServerPlayer p, ServerLevel l, int floor, int from) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        List<String> of = BY_MOD.entrySet().stream().filter(e -> !e.getValue().get(floor).isEmpty()).map(Map.Entry::getKey).toList();
        for (int i = 0; i < 45 && from + i < of.size(); i++) {
            String m = of.get(from + i);
            List<Ware> w = BY_MOD.get(m).get(floor);
            MetroWorks.chose(q, i, w.get(0).thing.copy(), "§e" + mod(m), w.size() + "品目", t -> page(t, l, mod(m), w, 0, () -> mods(t, l, floor, from)));
        }
        MetroWorks.chose(q, 49, new ItemStack(FACE[floor]), "§6" + FLOOR[floor], "産地を選んでください", t -> {
        });
        MetroWorks.chose(q, 46, new ItemStack(Items.OAK_DOOR), "§f売り場の案内へ戻る", "", t -> open(t, l, ""));
        turn(q, from > 0, from + 45 < of.size(), t -> mods(t, l, floor, from - 45), t -> mods(t, l, floor, from + 45));
        MetroMenu.redo(p, "世界百貨店", 6, q);
    }

    private static void turn(List<MetroMenu.Choice> q, boolean back, boolean on, java.util.function.Consumer<ServerPlayer> b, java.util.function.Consumer<ServerPlayer> f) {
        if (back) {
            MetroWorks.chose(q, 45, new ItemStack(Items.ARROW), "§f前の棚", "", b);
        }
        if (on) {
            MetroWorks.chose(q, 53, new ItemStack(Items.ARROW), "§f次の棚", "", f);
        }
    }

    private static void page(ServerPlayer p, ServerLevel l, String title, List<Ware> all, int from, Runnable back) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int purse = MetroChips.worth(p, l);
        for (int i = 0; i < 45 && from + i < all.size(); i++) {
            Ware w = all.get(from + i);
            int n = many(p.getUUID(), w.thing), cost = cost(w, n);
            ItemStack s = w.thing.copyWithCount(n);
            List<Component> says = new ArrayList<>(s.getOrDefault(DataComponents.LORE, ItemLore.EMPTY).lines());
            says.add(Component.literal("§r" + (cost <= purse ? "§e" : "§c") + MetroCoin.told(cost) + (n > 1 ? "§7（" + n + "個）" : "") + (w.price < 1000 && n == 1 ? "　§8まとめて買うほど得" : "")));
            s.set(DataComponents.LORE, new ItemLore(says));
            q.add(new MetroMenu.Choice(i, s, t -> {
                if (buy(t, l, w, many(t.getUUID(), w.thing))) {
                    page(t, l, title, all, from, back);
                }
            }));
        }
        MetroWorks.chose(q, 46, new ItemStack(Items.OAK_DOOR), "§f戻る", "", t -> back.run());
        int n = MANY.getOrDefault(p.getUUID(), 1);
        MetroWorks.chose(q, 48, new ItemStack(Items.BUNDLE, n), "§f一度に買う数：§e" + n, "押すたびに 1 → 16 → 64", t -> {
            MANY.merge(t.getUUID(), 16, (a, b) -> a == 1 ? 16 : a == 16 ? 64 : 1);
            page(t, l, title, all, from, back);
        });
        q.add(MetroChips.purse(49, p, l));
        MetroWorks.chose(q, 51, new ItemStack(Items.PAPER), "§f" + title, (from / 45 + 1) + "／" + ((all.size() + 44) / 45) + "枚目の棚　全" + all.size() + "品目", t -> {
        });
        turn(q, from > 0, from + 45 < all.size(), t -> page(t, l, title, all, from - 45, back), t -> page(t, l, title, all, from + 45, back));
        MetroMenu.redo(p, "世界百貨店", 6, q);
    }

    static boolean buy(ServerPlayer p, ServerLevel l, Ware w, int n) {
        if (!MetroChips.free(p, l) || !MetroChips.take(p, l, cost(w, n))) {
            return false;
        }
        MetroWorks.give(p, w.thing.copyWithCount(n));
        MetroCard.did(l, p.getUUID(), "buy", 1);
        MetroHouse.sound(p, SoundEvents.VILLAGER_YES, 1.1F);
        MetroHouse.bar(p, "§f" + w.thing.getHoverName().getString() + (n > 1 ? " ×" + n : "") + " §7を買った（" + MetroCoin.told(cost(w, n)) + "）");
        return true;
    }

    /** /oror mart <words>: for whoever stands by one of its counters. */
    static int seek(ServerPlayer p, String words) {
        ServerLevel l = p.serverLevel();
        net.minecraft.core.BlockPos at = Metro.at(l) != Metro.JACKPOT ? null : MetroWorks.nearest(p, MetroWorks.Kind.MART);
        if (at == null || at.distSqr(p.blockPosition()) > 90 * 90) {
            MetroHouse.bar(p, "§7世界百貨店の中で使えます（不夜賭都・大通り）");
            return 0;
        }
        if (!ready()) {
            open(p, l, "");
            return 0;
        }
        String s = words.toLowerCase(Locale.ROOT).trim();
        List<Ware> found = SHELF.stream().filter(w -> w.thing.getHoverName().getString().toLowerCase(Locale.ROOT).contains(s) || BuiltInRegistries.ITEM.getKey(w.thing.getItem()).toString().contains(s.replace(' ', '_'))).limit(900).toList();
        if (found.isEmpty()) {
            MetroHouse.bar(p, "§7「" + words + "」は見つかりませんでした");
            return 0;
        }
        page(p, l, "「" + words + "」", found, 0, () -> open(p, l, ""));
        return found.size();
    }

    /** Another world: other recipes, other shelves. */
    static void over() {
        SHELF.clear();
        BY_MOD.clear();
        MANY.clear();
        stage = at = passes = 0;
        wanted = false;
        spent = 0;
        recipes = null;
        made = null;
        value = null;
        tabs = null;
        seen = null;
    }

    private static Ware of(Item i) {
        return SHELF.stream().filter(w -> w.thing.is(i) && w.thing.getComponentsPatch().isEmpty()).findFirst().orElse(null);
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l) {
        List<String> bad = new ArrayList<>();
        want();
        for (int i = 0; i < 2000000 && !ready(); i++) {
            step(l.getServer());
        }
        if (!ready() || SHELF.size() < 1100) {
            bad.add("the emporium has " + SHELF.size() + " things, stage " + stage);
            return bad;
        }
        StringBuilder b = new StringBuilder();
        Item[] some = {Items.COBBLESTONE, Items.BREAD, Items.IRON_INGOT, Items.DIAMOND, Items.DIAMOND_SWORD, Items.NETHERITE_INGOT, Items.NETHERITE_CHESTPLATE, Items.BEACON, Items.ELYTRA, Items.PISTON, Items.BOOKSHELF, Items.GOLDEN_APPLE, Items.ENDER_CHEST, Items.TNT, Items.TORCH};
        for (Item i : some) {
            Ware w = of(i);
            b.append(BuiltInRegistries.ITEM.getKey(i).getPath()).append('=').append(w == null ? "none" : w.price / 1000.0).append(' ');
            if (w == null || w.price < 3 || w.price > 900_000_000L) {
                bad.add("the emporium's price of " + i + ": " + (w == null ? "none" : w.price));
            }
        }
        for (int i = 0; i < MetroTrade.GOODS.length; i++) {             // nothing may be bought here to be sold with gain at any exchange
            Ware w = of(MetroTrade.GOODS[i].item());
            for (Metro m : Metro.values()) {
                double most = MetroTrade.price(m, i, 800, false) * (m == Metro.TERMINUS ? 6.0 : 10.0) / MetroTrade.GOODS[i].lot();
                if (w == null || MetroTrade.GOODS[i].dear()[m.ordinal()] > 0 && w.price / 1000.0 < most) {
                    bad.add(MetroTrade.GOODS[i].item() + " costs " + (w == null ? "nothing" : w.price / 1000.0) + " and sells for " + most + " in " + m);
                }
            }
        }
        if (of(Items.NETHERITE_CHESTPLATE).price < of(Items.NETHERITE_INGOT).price + of(Items.DIAMOND_CHESTPLATE).price) {
            bad.add("netherite is cheaper made than raw");
        }
        if (SHELF.stream().anyMatch(w -> barred(w.thing)) || SHELF.stream().anyMatch(w -> w.thing.is(Items.COMMAND_BLOCK) || w.thing.is(Items.BARRIER))) {
            bad.add("the emporium sells what it should not");
        }
        int[] per = new int[6];
        SHELF.forEach(w -> per[w.floor]++);
        org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-MART-PRICES {} floors {} dearest {}", b, Arrays.toString(per), SHELF.stream().sorted(Comparator.comparingLong(w -> -w.price)).limit(8).map(w -> BuiltInRegistries.ITEM.getKey(w.thing.getItem()) + "=" + w.price / 1000).toList());
        MetroChips.add(l, p.getUUID(), 100000);
        p.getInventory().clearContent();
        int had = MetroChips.has(l, p.getUUID());
        Ware w = of(Items.DIAMOND);
        if (!buy(p, l, w, 16) || p.getInventory().countItem(Items.DIAMOND) != 16 || MetroChips.has(l, p.getUUID()) != had - cost(w, 16)) {
            bad.add("sixteen diamonds: " + p.getInventory().countItem(Items.DIAMOND) + " for " + (had - MetroChips.has(l, p.getUUID())));
        }
        open(p, l, "2");
        MetroMenu.last.get(0).does().accept(p);
        if (MetroMenu.last.size() < 20) {
            bad.add("the third floor shows " + MetroMenu.last.size() + " things");
        }
        p.getInventory().clearContent();
        return bad;
    }
}
