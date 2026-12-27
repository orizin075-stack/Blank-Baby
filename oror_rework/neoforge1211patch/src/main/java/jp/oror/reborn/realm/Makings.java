package jp.oror.reborn.realm;

import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.event.OnDatapackSyncEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;

/**
 * (r117, the user: "クリエイトの施設見学して大体のアイテムを採掘生産できるように") What a thing is made of, all the way down to what comes out of the ground, off the fields, the herds, the woods and the hunt. The game's own recipes are
 * read once (the workbench's, the furnaces', the stonecutter's, and every machine of Create: crushing, milling, pressing, mixing, washing, cutting, deploying, filling, the assemblies done step by step), beside the game, on
 * a thread of their own; each thing gets the least labour by which it can be had, and the way to it. So whatever mod a thing is of: if it can be made at all from what the land gives, the villagers know how. What only a god,
 * a chest or a command gives has no way here, and stays so.
 */
public final class Makings {
    /** One way to a thing: so many of it at once, out of one of each of these, by that craft. */
    record Way(Item out, int many, Item[][] of, String how, ResourceLocation id) {
    }

    /** One step of a plan. */
    public record Step(String how, Item out, int many) {
    }

    /** What an order comes to: its steps from the first to the last, what must be brought in for it, and all the labour of it. */
    public record Plan(Item what, int many, List<Step> steps, Map<Item, Integer> raw, double labour) {
    }

    private static volatile Makings now;
    private static volatile boolean busy;
    final Map<Item, Double> cost = new HashMap<>();
    final Map<Item, Way> best = new HashMap<>();
    private final Map<Item, List<Way>> known = new HashMap<>();
    /** What is brought in as it is, and by whom. */
    final Map<Item, String> land = new HashMap<>();
    int recipes, unread;
    long took;

    private Makings() {
    }

    /** null: not reckoned yet (a second or two after the world begins). */
    public static Makings of(ServerLevel l) {
        if (now == null && !busy) {
            busy = true;
            Collection<RecipeHolder<?>> all = new ArrayList<>(l.getServer().getRecipeManager().getRecipes());
            RegistryAccess reg = l.registryAccess();
            Thread t = new Thread(() -> {
                try {
                    Makings m = new Makings();
                    long t0 = System.nanoTime();
                    m.reckon(all, reg);
                    m.took = (System.nanoTime() - t0) / 1_000_000;
                    now = m;
                    Realms.LOG.info("MAKINGS {\"recipes\":{},\"unread\":{},\"land\":{},\"can\":{},\"ms\":{}}", m.recipes, m.unread, m.land.size(), m.cost.size(), m.took);
                } catch (RuntimeException ex) {
                    Realms.LOG.error("MAKINGS", ex);
                } finally {
                    busy = false;
                }
            }, "OROR Makings");
            t.setDaemon(true);
            t.setPriority(Thread.MIN_PRIORITY);
            t.start();
        }
        return now;
    }

    // ------------------------------------------------------------------------------------- what the land gives
    private void gives(String who, double labour, Item... what) {
        for (Item i : what) {
            if (i != Items.AIR && labour < cost.getOrDefault(i, Double.MAX_VALUE)) {
                cost.put(i, labour);
                land.put(i, who);
            }
        }
    }

    private void gives(String who, double labour, TagKey<Item> what) {
        for (var h : BuiltInRegistries.ITEM.getTagOrEmpty(what)) {
            gives(who, labour, h.value());
        }
    }

    private static Item item(String id) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
    }

    private void land() {
        String dug = "採掘", wood = "伐採", field = "畑", herd = "牧場", hunt = "狩り", road = "交易";
        gives(dug, 1, Items.DIRT, Items.COBBLESTONE, Items.COBBLED_DEEPSLATE, Items.GRAVEL, Items.SAND, Items.ANDESITE, Items.DIORITE, Items.GRANITE, Items.TUFF);
        gives(dug, 1.5, Items.CLAY_BALL, Items.RED_SAND, Items.CALCITE, Items.DRIPSTONE_BLOCK, Items.MUD);
        gives(dug, 3, Items.COAL, Items.FLINT, Items.ICE, Items.SNOWBALL, Items.POINTED_DRIPSTONE);
        gives(dug, 4, Items.RAW_COPPER);
        gives(dug, 7, Items.RAW_IRON, item("create:raw_zinc"));
        gives(dug, 5, Items.REDSTONE);
        gives(dug, 9, Items.LAPIS_LAZULI, Items.AMETHYST_SHARD);
        gives(dug, 14, Items.RAW_GOLD);
        gives(dug, 16, Items.OBSIDIAN);
        gives(dug, 90, Items.EMERALD);
        gives(dug, 110, Items.DIAMOND);
        gives(dug, 12, Tags.Items.RAW_MATERIALS);                        // (whatever ores the other mods have laid in the ground)
        gives(dug, 1.5, Tags.Items.COBBLESTONES);
        gives(dug, 1.5, Tags.Items.SANDS);
        gives(wood, 4, ItemTags.LOGS);
        gives(wood, 2, ItemTags.LEAVES);
        gives(wood, 4, ItemTags.SAPLINGS);
        gives(wood, 3, Items.VINE, Items.MOSS_BLOCK, Items.HANGING_ROOTS, Items.BAMBOO, Items.STICK, Items.APPLE);
        gives(field, 2, Tags.Items.CROPS);
        gives(field, 1.5, Tags.Items.SEEDS);
        gives(field, 3, Tags.Items.MUSHROOMS);
        gives(field, 3, ItemTags.FLOWERS);
        gives(field, 3, Items.SUGAR_CANE, Items.CACTUS, Items.PUMPKIN, Items.MELON_SLICE, Items.SWEET_BERRIES, Items.GLOW_BERRIES, Items.KELP, Items.LILY_PAD, Items.SHORT_GRASS, Items.FERN, Items.COCOA_BEANS, Items.SEAGRASS, Items.HONEYCOMB);
        gives(field, 1, Items.WATER_BUCKET);
        gives(herd, 4, ItemTags.WOOL);
        gives(herd, 5, Items.LEATHER, Items.BEEF, Items.PORKCHOP, Items.MUTTON, Items.CHICKEN, Items.RABBIT, Items.RABBIT_HIDE, Items.COD, Items.SALMON, Items.INK_SAC);
        gives(herd, 3, Items.FEATHER, Items.EGG);
        gives(herd, 9, Items.HONEY_BOTTLE);
        gives(hunt, 5, Items.STRING, Items.BONE, Items.ROTTEN_FLESH);
        gives(hunt, 9, Items.GUNPOWDER, Items.SPIDER_EYE, Items.SLIME_BALL, Items.GLOW_INK_SAC, Items.TROPICAL_FISH, Items.PUFFERFISH);
        gives(hunt, 45, Items.ENDER_PEARL, Items.PHANTOM_MEMBRANE, Items.TURTLE_SCUTE, Items.ARMADILLO_SCUTE);
        gives(road, 3, Items.NETHERRACK, Items.BLACKSTONE, Items.BASALT, Items.SOUL_SAND, Items.SOUL_SOIL, Items.CRIMSON_FUNGUS, Items.WARPED_FUNGUS, Items.CRIMSON_ROOTS, Items.WARPED_ROOTS, Items.NETHER_SPROUTS, Items.SHROOMLIGHT,
            Items.NETHER_WART, Items.NETHER_WART_BLOCK, Items.WARPED_WART_BLOCK, Items.WEEPING_VINES, Items.TWISTING_VINES);
        gives(road, 10, Items.QUARTZ, Items.GLOWSTONE_DUST, Items.MAGMA_BLOCK, Items.END_STONE, Items.PRISMARINE_SHARD, Items.PRISMARINE_CRYSTALS, Items.CHORUS_FRUIT, Items.LAVA_BUCKET);
        gives(road, 55, Items.BLAZE_ROD, Items.GHAST_TEAR, Items.BREEZE_ROD);
        gives(road, 160, Items.SHULKER_SHELL, Items.NAUTILUS_SHELL, Items.WITHER_SKELETON_SKULL);
        gives(road, 700, Items.ANCIENT_DEBRIS);
        // stones and gems of other mods that lie in the ground as ores of their own
        for (Item i : BuiltInRegistries.ITEM) {
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(i);
            if (new ItemStack(i).is(Tags.Items.GEMS) && !cost.containsKey(i) && (BuiltInRegistries.ITEM.containsKey(id.withSuffix("_ore")) || BuiltInRegistries.ITEM.containsKey(id.withPath("deepslate_" + id.getPath() + "_ore")))) {
                gives(dug, 70, i);
            }
        }
    }

    // ------------------------------------------------------------------------------------- how things are made
    private static final Map<String, String> CRAFTS = Map.ofEntries(Map.entry("smelting", "精錬"), Map.entry("blasting", "精錬"), Map.entry("smoking", "燻製"), Map.entry("campfire_cooking", "焼く"), Map.entry("stonecutting", "石切り"),
        Map.entry("smithing", "鍛冶"), Map.entry("crushing", "破砕"), Map.entry("milling", "石臼"), Map.entry("pressing", "プレス"), Map.entry("compacting", "圧縮"), Map.entry("mixing", "ミキサー"), Map.entry("splashing", "水洗い"),
        Map.entry("haunting", "魂の風"), Map.entry("cutting", "丸鋸"), Map.entry("deploying", "取り付け"), Map.entry("item_application", "取り付け"), Map.entry("filling", "充填"), Map.entry("emptying", "抜き取り"),
        Map.entry("sequenced_assembly", "順送り組立"), Map.entry("mechanical_crafting", "機械組立"), Map.entry("sandpaper_polishing", "研磨"));
    /** What a stroke of that craft costs beside its stuff. */
    private static double stroke(String how) {
        return switch (how) {
            case "石切り" -> 0.4;
            case "組立" -> 0.8;
            case "精錬", "燻製", "焼く" -> 1.5;
            case "順送り組立" -> 12;
            default -> 1.2;
        };
    }

    private void reckon(Collection<RecipeHolder<?>> all, RegistryAccess reg) {
        land();
        List<Way> ways = new ArrayList<>(all.size());
        for (RecipeHolder<?> h : all) {
            try {
                Way w = way(h.id(), h.value(), reg);
                if (w != null) {
                    ways.add(w);
                }
            } catch (RuntimeException | LinkageError | ReflectiveOperationException ex) {
                unread++;                                               // (one that can only be told with a world before it)
            }
        }
        recipes = ways.size();
        for (Way w : ways) {
            known.computeIfAbsent(w.out, k -> new ArrayList<>()).add(w);
        }
        // the least labour of each, over and over till nothing gets less
        for (int round = 0; round < 40; round++) {
            boolean less = false;
            for (Way w : ways) {
                double sum = stroke(w.how);
                for (Item[] any : w.of) {
                    double least = Double.MAX_VALUE;
                    for (Item i : any) {
                        least = Math.min(least, cost.getOrDefault(i, Double.MAX_VALUE));
                    }
                    sum = least == Double.MAX_VALUE ? least : sum + least;
                    if (sum == Double.MAX_VALUE) {
                        break;
                    }
                }
                if (sum == Double.MAX_VALUE) {
                    continue;
                }
                double each = sum / w.many;
                if (each < cost.getOrDefault(w.out, Double.MAX_VALUE) * 0.9999) {
                    cost.put(w.out, each);
                    best.put(w.out, w);
                    land.remove(w.out);
                    less = true;
                }
            }
            if (!less) {
                break;
            }
        }
    }

    private static final Set<String> FREE = Set.of("water", "flowing_water", "lava", "flowing_lava", "milk", "honey", "chocolate");

    private Way way(ResourceLocation id, Recipe<?> r, RegistryAccess reg) throws ReflectiveOperationException {
        ResourceLocation type = BuiltInRegistries.RECIPE_TYPE.getKey(r.getType());
        String kind = type == null ? "" : type.getPath(), how = CRAFTS.getOrDefault(kind, "組立");
        if (type == null || !kind.equals("crafting") && !CRAFTS.containsKey(kind) || r.isSpecial() && !type.getNamespace().equals("create")) {      // (r117: every recipe of Create's machines calls itself special: brass and all that is made of it could not be made)
            return null;                                                // (altars, rituals, brewings of other mods are not for them)
        }
        ItemStack out = r.getResultItem(reg);
        if (out == null || out.isEmpty()) {
            return null;
        }
        List<Item[]> of = new ArrayList<>();
        int many = out.getCount();
        if (kind.equals("sequenced_assembly")) {
            Object first = r.getClass().getMethod("getIngredient").invoke(r);
            add(of, (Ingredient) first);
            int loops = (Integer) r.getClass().getMethod("getLoops").invoke(r);
            for (Object s : (List<?>) r.getClass().getMethod("getSequence").invoke(r)) {
                Recipe<?> one = (Recipe<?>) s.getClass().getMethod("getRecipe").invoke(s);
                List<Ingredient> in = one.getIngredients();
                for (int i = 1; i < in.size(); i++) {                   // (the first is the thing itself, half made)
                    for (int k = 0; k < loops; k++) {
                        add(of, in.get(i));
                    }
                }
                if (!fluids(one)) {
                    return null;
                }
            }
        } else {
            List<Ingredient> in = r.getIngredients();
            if (in.isEmpty()) {
                return null;
            }
            for (Ingredient i : in) {
                if (!i.isEmpty()) {
                    if (!add(of, i)) {
                        return null;
                    }
                }
            }
            if (type.getNamespace().equals("create") && !fluids(r)) {
                return null;
            }
        }
        for (Item[] any : of) {                                         // (a block of nine out of nine and back: harmless; a thing out of itself: no way)
            if (any.length == 1 && any[0] == out.getItem()) {
                return null;
            }
        }
        return of.isEmpty() ? null : new Way(out.getItem(), Math.max(1, many), of.toArray(new Item[0][]), how, id);
    }

    private static boolean add(List<Item[]> of, Ingredient i) {
        ItemStack[] any = i.getItems();
        if (any.length == 0 || any.length == 1 && any[0].is(Items.BARRIER)) {
            return false;
        }
        of.add(Arrays.stream(any).map(ItemStack::getItem).distinct().toArray(Item[]::new));
        return true;
    }

    private static Method fluid;

    /** Only such as run from a spring, a cow or a hive. */
    private static boolean fluids(Recipe<?> r) throws ReflectiveOperationException {
        for (Class<?> c = r.getClass(); fluid == null && c != null; c = c.getSuperclass()) {
            try {
                fluid = c.getMethod("getFluidIngredients");
            } catch (NoSuchMethodException none) {
                // farther up
            }
        }
        if (fluid == null || !fluid.getDeclaringClass().isInstance(r)) {
            return true;
        }
        for (Object f : (List<?>) fluid.invoke(r)) {
            boolean free = false;
            if (f instanceof net.neoforged.neoforge.fluids.crafting.SizedFluidIngredient s) {
                for (var st : s.getFluids()) {
                    free |= FREE.contains(BuiltInRegistries.FLUID.getKey(st.getFluid()).getPath());
                }
            }
            if (!free) {
                return false;
            }
        }
        return true;
    }

    /** For the check: why it cannot be made (the first way to it, and what is wanting there). */
    String why(Item i) {
        List<Way> w = known.get(i);
        if (w == null) {
            return "no recipe";
        }
        StringBuilder b = new StringBuilder(w.get(0).id.toString()).append(" wants");
        for (Item[] any : w.get(0).of) {
            if (Arrays.stream(any).noneMatch(cost::containsKey)) {
                b.append(' ').append(BuiltInRegistries.ITEM.getKey(any[0]));
            }
        }
        return b.toString();
    }

    // ------------------------------------------------------------------------------------- one order
    public boolean can(Item i) {
        return cost.containsKey(i);
    }

    public double labour(Item i) {
        return cost.getOrDefault(i, Double.MAX_VALUE);
    }

    /** The cheapest of what will do there. */
    private Item pick(Item[] any) {
        Item b = any[0];
        for (Item i : any) {
            b = cost.getOrDefault(i, Double.MAX_VALUE) < cost.getOrDefault(b, Double.MAX_VALUE) ? i : b;
        }
        return b;
    }

    /** How so many of it are made; null: nobody here knows a way. */
    public Plan plan(Item what, int many) {
        if (!can(what)) {
            return null;
        }
        Map<Item, Integer> raw = new LinkedHashMap<>(), left = new HashMap<>();
        Map<Item, int[]> made = new LinkedHashMap<>();
        Deque<Object[]> todo = new ArrayDeque<>();
        todo.push(new Object[] {what, many, 0});
        double labour = 0;
        Map<Item, Integer> deep = new HashMap<>();
        for (int n = 0; !todo.isEmpty() && n < 6000; n++) {
            Object[] t = todo.poll();
            Item i = (Item) t[0];
            int want = (Integer) t[1], d = (Integer) t[2], had = Math.min(want, left.getOrDefault(i, 0));
            left.merge(i, -had, Integer::sum);
            want -= had;
            if (want <= 0) {
                continue;
            }
            Way w = best.get(i);
            if (w == null || d > 40) {
                raw.merge(i, want, Integer::sum);
                labour += want * cost.getOrDefault(i, 0.0);
                continue;
            }
            int times = (want + w.many - 1) / w.many;
            left.merge(i, times * w.many - want, Integer::sum);
            made.computeIfAbsent(i, k -> new int[1])[0] += times * w.many;
            deep.merge(i, d, Math::max);
            labour += times * stroke(w.how);
            Map<Item, Integer> of = new LinkedHashMap<>();
            for (Item[] any : w.of) {
                of.merge(pick(any), times, Integer::sum);
            }
            for (var e : of.entrySet()) {
                todo.add(new Object[] {e.getKey(), e.getValue(), d + 1});
            }
        }
        List<Step> steps = new ArrayList<>();
        made.entrySet().stream().sorted((a, b) -> deep.get(b.getKey()) - deep.get(a.getKey())).forEach(e -> steps.add(new Step(best.get(e.getKey()).how, e.getKey(), e.getValue()[0])));
        return new Plan(what, many, steps, raw, labour);
    }

    /** Of each mod: how many of its things can be made here, and how many there are. */
    Map<String, int[]> census() {
        Map<String, int[]> out = new TreeMap<>();
        for (Item i : BuiltInRegistries.ITEM) {
            int[] n = out.computeIfAbsent(BuiltInRegistries.ITEM.getKey(i).getNamespace(), k -> new int[2]);
            n[0] += can(i) ? 1 : 0;
            n[1]++;
        }
        return out;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses")
    public static final class Again {
        private Again() {
        }

        /** The recipes were read anew. */
        @SubscribeEvent
        public static void reload(OnDatapackSyncEvent e) {
            if (e.getPlayer() == null) {
                now = null;
            }
        }

        @SubscribeEvent
        public static void stopped(ServerStoppedEvent e) {
            now = null;
        }
    }
}
