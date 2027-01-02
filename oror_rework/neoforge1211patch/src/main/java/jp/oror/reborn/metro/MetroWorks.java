package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * (r118, SG-*) The cities' public works: counters in the streets of every quarter, each with its sign, used with the right hand. What each does is one of a few things done well: carry one across the city, sell, mend, heal, take a
 * gift, give a day's errands, tell the news, hold a bout or a race, play. Whoever is sought by the city is served by none but the road home.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroWorks {
    enum Kind { RIDE, SHOP, GIFT, MEND, REST, BOARD, NEWS, BOUT, RACE, CROWN, BANK, LEND, RISE, FLOAT, MUSIC, MATCH, WHEEL, DRAW, LINES, CAGE, KENO, TRADE, SHARES, PAWN, STALL, PRIZE, AUCTION, CUP, AUDIT, CARD, SUITE, DEED, MIRE, TOIL, PRESS, STONE, DEALER, KETTLE, GREEN, WATCH, ICE, LEAP, WELL, SUITS, RICH, LOUNGE, MART, GUIDE, DEN }

    /** One counter: its sign, where about it stands (the nearest free street), and (SHOP) its goods or (RACE) its course. */
    record Work(Metro m, Kind kind, String name, int x, int z, String of) {
        String id() {
            return this.m.id + "_" + this.name;
        }
    }

    static final Map<Metro, List<Work>> ALL = new EnumMap<>(Metro.class);
    /** Goods: thing*count=price (in the city's money). */
    private static final Map<String, String[]> GOODS = new HashMap<>();

    static {
        Metro p = Metro.PURGATORY, e = Metro.TERMINUS, c = Metro.JACKPOT;
        // the nether kingdom: SG-P06 P16 P46 P51 the lines; P08 P11 the altar; P15 P35 P45; P19 P23 P42 P61; P03 P22 P27; P31 P44 P59; P29 P48 P52 P55 P66; P53; P56
        ride(p, "黄金門駅", 0, 1010, "鍛金市場駅", 40, 480, "大鍛造区駅", -420, 60, "錬金区駅", 380, -210, "菌農区駅", 440, 300, "王国軍営駅", -440, -190, "燼河港駅", 560, 10, "地下貯蔵駅", -60, -500, "外交門駅", -90, -290, "黄金王宮前駅", 0, 190);
        add(p, Kind.LEND, "黄金門の装備貸与室", 24, 1000, "");
        add(p, Kind.GIFT, "黄金礼拝広場の祭壇", 105, 540, "");
        add(p, Kind.SHOP, "鍛金市場", -100, 520, "bazaar");
        add(p, Kind.SHOP, "黄金染工室", -170, 480, "dyes");
        add(p, Kind.SHOP, "王都厨房の給食炉", 410, 330, "kitchen");
        add(p, Kind.SHOP, "燼河の夜市筏", 580, 60, "rafts");
        add(p, Kind.MEND, "装甲職人の工房", -380, 130, "");
        add(p, Kind.TRADE, "鍛金市場の相場台", -76, 520, "");
        add(p, Kind.REST, "耐火薬浴場", 330, -240, "fire");
        add(p, Kind.REST, "軍医の仮診療堂", -120, -500, "");
        add(p, Kind.BOUT, "王国軍の稽古場", -500, -220, "");
        add(p, Kind.BOARD, "軍需配送盤", -20, -520, "");
        add(p, Kind.NEWS, "王令公告局", 10, 440, "");
        add(p, Kind.LINES, "軍需倉の在庫盤", 30, -540, "board");
        add(p, Kind.LINES, "黄金薬剤計量所", 350, -190, "scale");
        add(p, Kind.LINES, "前哨補給箱・軍営", -440, -130, "box");
        add(p, Kind.LINES, "前哨補給箱・黄金門", -30, 940, "box");
        add(p, Kind.LINES, "前哨補給箱・指揮所", -60, -440, "box");
        add(p, Kind.LINES, "前哨補給箱・菌農区", 320, 400, "box");
        add(p, Kind.LINES, "前哨補給箱・鍛造区", -380, 60, "box");
        add(p, Kind.RISE, "排熱塔の上昇気流", -330, 200, "");
        add(p, Kind.MUSIC, "烈焔楽隊の舞台", 60, 700, "drums");
        // the citadel: SG-E04 E12 E32 E33 E46 E65; E22; E14 E60; E17; E25 E45; E52; E21 E30 E48; E49 E54; E51
        ride(e, "南正門駅", 0, 1000, "真珠商業区停留所", -330, 150, "黒曜居住区停留所", -200, 560, "異相工房区停留所", 380, 330, "虚数学府停留所", -250, -430, "練兵区停留所", 480, -60, "東外郭浮島港", 720, 150, "外壁北観測域", -110, -720, "終焉宮前停留所", 0, 220);
        add(e, Kind.GIFT, "座標申告台", 14, 960, "");
        add(e, Kind.SHOP, "真珠商業区の市", -420, 90, "pearls");
        add(e, Kind.SHOP, "コーラス仕分け市", -300, 230, "chorus");
        add(e, Kind.SHOP, "流転する夜市", -180, 420, "night");
        add(e, Kind.MEND, "異相工房", 420, 480, "");
        add(e, Kind.TRADE, "真珠商業区の相場台", -440, 70, "");
        add(e, Kind.REST, "不眠の宿泊館", -260, 600, "");
        add(e, Kind.REST, "見守り亭", 700, 210, "");
        add(e, Kind.BOUT, "月蝕訓練広場", 520, 0, "");
        add(e, Kind.BOARD, "魔導院の依頼板", -190, -440, "");
        add(e, Kind.NEWS, "記録石の碑", 0, 300, "");
        add(e, Kind.RISE, "虚空風の吹き上げ", 760, 60, "");
        add(e, Kind.FLOAT, "重力の異なる広場", -310, -430, "");
        add(e, Kind.MUSIC, "転移音楽堂", -330, 600, "chimes");
        // the city that never sleeps: SG-C13 C37 C49 C56; C08 C09 C48; C12 C61; C18; C19; C21 C44 C65; C22 C40 C53; C36; C46 C52 C62
        ride(c, "大環状駅", 20, 1240, "王冠広場駅", 0, 128, "ストリップ中央駅", 23, 590, "ストリップ北駅", 23, -570, "旧市街駅", 0, -868, "金融区駅", 540, -470, "競技場駅", 640, 180, "水上競走駅", 920, -108, "競走苑駅", -690, -200, "空の港駅", 700, 646, "彩灯住宅駅", -800, 640, "百貨店前駅", 30, 226, "沼の館前駅", 30, -226, "氷上競技場駅", -30, -200);
        add(c, Kind.CROWN, "天運機関《ミリオン・クラウン》", 60, 120, "");
        add(c, Kind.MATCH, "賭博王との四番勝負の卓", 0, 0, "");
        add(c, Kind.DRAW, "王冠広場の大抽選", -20, 132, "");
        add(c, Kind.WHEEL, "大観覧車のりば", 214, 14, "");
        add(c, Kind.BANK, "連動クラウン銀行", 560, -440, "");
        add(c, Kind.CAGE, "両替所・王冠広場", 40, 132, "");
        add(c, Kind.CAGE, "両替所・ストリップ南", 23, 880, "");
        add(c, Kind.CAGE, "両替所・ストリップ中央", 23, 560, "");
        add(c, Kind.CAGE, "両替所・ストリップ北", 23, -420, "");
        add(c, Kind.CAGE, "両替所・旧市街", -14, -880, "");
        add(c, Kind.KENO, "数字の家（ケノ）", 14, -920, "");
        add(c, Kind.KENO, "数字の家・王冠広場", -24, 118, "");
        add(c, Kind.CUP, "札の大会・王冠広場", 36, 118, "");
        add(c, Kind.PRIZE, "景品交換所", -14, 118, "");
        add(c, Kind.AUDIT, "公開履歴盤", 24, 118, "");
        add(c, Kind.CARD, "今日の目標札・王冠広場", 14, 118, "");
        add(c, Kind.CARD, "今日の目標札・ストリップ", 23, 620, "");
        add(c, Kind.SUITE, "湖畔の迎賓ホテルの受付", -23, 460, "");
        add(c, Kind.SUITE, "ストリップ南のホテルの受付", -23, 820, "");
        add(c, Kind.SHARES, "株式取引所", 536, -440, "");
        add(c, Kind.DEED, "店と建物の売買窓口", 512, -440, "");
        add(c, Kind.TRADE, "商品取引所", 584, -440, "");
        add(c, Kind.PAWN, "旧市街の質屋", -14, -904, "");
        add(c, Kind.STALL, "委託市", 23, 700, "");
        add(c, Kind.AUCTION, "競売場", -23, 680, "");
        add(c, Kind.RACE, "水上競走場の投票所", 900, -112, "boats");
        add(c, Kind.RACE, "宝冠競走苑の投票所", -740, -70, "horses");
        add(c, Kind.BOUT, "闘技場の受付", 645, 130, "");
        add(c, Kind.SHOP, "万商大市場", -23, 720, "bazaar_night");
        add(c, Kind.SHOP, "旧市街の屋台", 14, -872, "stalls");
        add(c, Kind.SHOP, "記念売店", -10, 128, "trophies");
        add(c, Kind.REST, "湖畔の迎賓ホテル", -23, 440, "");
        add(c, Kind.REST, "再建窓口「無銭の間」", 520, -500, "poor");
        add(c, Kind.MEND, "刀剣と時計の修理店", 23, 760, "");
        add(c, Kind.BOARD, "都市連動の挑戦掲示板", -100, 90, "");
        add(c, Kind.NEWS, "王冠広場の大抽選盤", 20, 128, "");
        add(c, Kind.MUSIC, "大通りの楽団", 23, 340, "swing");
        // r121: each in its own house, where the plan has marked its desk; the dealer wherever he stands this time
        add(c, Kind.MIRE, "底なし沼の受付", 0, 0, "@mire_desk");
        add(c, Kind.TOIL, "ねじ工場の帳場", 0, 0, "@screws_desk");
        add(c, Kind.PRESS, "玉の型", 0, 0, "@screws_press");
        add(c, Kind.STONE, "石割り広場", 0, 0, "@stones_desk");
        add(c, Kind.DEALER, "……", 0, 0, "~");
        add(c, Kind.KETTLE, "舟小屋の釜", 0, 0, "@hut_desk");
        add(c, Kind.GREEN, "緑の家", 0, 0, "@green_desk");
        add(c, Kind.WATCH, "夜警の詰所", 0, 0, "@watch_desk");
        add(c, Kind.ICE, "氷上の舟の受付", 0, 0, "@ice_desk");
        add(c, Kind.LEAP, "跳び渡りの受付", 0, 0, "@leaps_desk");
        add(c, Kind.WELL, "度胸の井戸の受付", 0, 0, "@wells_desk");
        add(c, Kind.GUIDE, "街の案内所・大環状駅", 8, 1236, "");
        add(c, Kind.GUIDE, "街の案内所・王冠広場", -46, 122, "");
        add(c, Kind.GUIDE, "街の案内所・ストリップ", 23, 800, "");
        add(c, Kind.DEN, "格安！かならず当たる椀の店", 0, 0, "~den");
        add(c, Kind.LOUNGE, "会員ラウンジ", 0, 0, "@port_lounge");
        add(c, Kind.SUITS, "色合わせの卓・王冠広場", 44, 124, "");
        add(c, Kind.SUITS, "色合わせの卓・ストリップ南", 23, 650, "");
        add(c, Kind.SUITS, "色合わせの卓・旧市街", 14, -890, "");
        add(c, Kind.RICH, "長者番付", -36, 118, "");
        add(c, Kind.MART, "世界百貨店・総合案内", 0, 0, "@mart_desk");
        for (int i = 0; i < 6; i++) {
            add(c, Kind.MART, MetroMart.FLOOR[i], 0, 0, "@mart_floors#" + i);
        }
        goods("bazaar", "netherite_scrap*1=36", "gold_block*1=9", "golden_apple*1=10", "enchanted_golden_apple*1=180", "diamond*2=26", "magma_cream*4=5", "blaze_rod*4=9", "ghast_tear*1=12", "netherite_upgrade_smithing_template*1=90");
        goods("dyes", "golden_helmet*1=6", "golden_chestplate*1=9", "golden_leggings*1=8", "golden_boots*1=5", "red_dye*16=3", "orange_dye*16=3", "crimson_hyphae*32=5", "shroomlight*16=6", "gilded_blackstone*16=8");
        goods("kitchen", "cooked_porkchop*16=5", "cooked_beef*16=5", "mushroom_stew*1=1", "golden_carrot*16=9", "crimson_fungus*8=3", "honey_bottle*4=4", "baked_potato*32=5");
        goods("rafts", "crying_obsidian*8=7", "obsidian*16=8", "lodestone*1=40", "respawn_anchor*1=30", "spectral_arrow*32=8", "ancient_debris*1=34", "strider_spawn_egg*1=60", "saddle*1=12", "lava_bucket*1=6");
        goods("pearls", "ender_eye*4=5", "end_crystal*1=12", "shulker_shell*2=20", "ender_chest*1=10", "diamond*2=14", "experience_bottle*16=16", "elytra*1=160", "dragon_breath*4=16", "phantom_membrane*4=6");
        goods("chorus", "chorus_fruit*16=3", "popped_chorus_fruit*32=4", "purpur_block*64=5", "end_stone_bricks*64=5", "end_rod*16=5", "chorus_flower*2=6", "pearlescent_froglight*16=7");
        goods("night", "totem_of_undying*1=48", "enchanted_golden_apple*1=96", "echo_shard*2=24", "netherite_scrap*1=22", "nautilus_shell*2=9", "name_tag*2=6", "silence_armor_trim_smithing_template*1=120", "music_disc_5*1=40", "music_disc_pigstep*1=30");
        goods("bazaar_night", "diamond*2=26", "emerald*8=9", "enchanted_book*0=0", "experience_bottle*16=24", "totem_of_undying*1=70", "netherite_ingot*1=150", "golden_apple*2=18", "shulker_box*1=36", "firework_rocket*64=9");
        goods("stalls", "cookie*32=3", "cake*1=4", "pumpkin_pie*16=5", "golden_carrot*16=9", "honey_bottle*4=4", "cooked_salmon*16=5", "sweet_berries*32=3");
        goods("trophies", "sea_lantern*16=9", "ochre_froglight*16=8", "clock*1=5", "jukebox*1=9", "music_disc_creator*1=40", "painting*4=3", "gold_block*1=9", "beacon*1=400", "conduit*1=160");
    }

    private static void add(Metro m, Kind k, String name, int x, int z, String of) {
        ALL.computeIfAbsent(m, q -> new ArrayList<>()).add(new Work(m, k, name, x, z, of));
    }

    private static void ride(Metro m, Object... q) {
        for (int i = 0; i < q.length; i += 3) {
            add(m, Kind.RIDE, (String) q[i], (Integer) q[i + 1], (Integer) q[i + 2], "");
        }
    }

    private static void goods(String id, String... q) {
        GOODS.put(id, java.util.Arrays.stream(q).filter(s -> !s.endsWith("=0")).toArray(String[]::new));
    }

    private MetroWorks() {
    }

    // ---- where they stand

    private static final Map<String, BlockPos> AT = new HashMap<>();
    private static final Map<String, List<Entity>> SIGNS = new HashMap<>();
    private static final Map<Metro, BlockPos> MATCH = new EnumMap<>(Metro.class);
    private static final String SIGN = "oror_metro_work_";
    /** Which of the city's times it is: the dealer moves with it. */
    static int shift;

    /** The nearest free piece of street or square to where it is wanted, by the plan alone (nothing need be loaded). */
    static BlockPos at(MetroPlan plan, Work w) {
        if (w.kind == Kind.MATCH) {
            return null;
        }
        if (w.of.startsWith("@")) {
            String[] k = w.of.substring(1).split("#");                  // (a mark of several places: the one of that number)
            int[] m = plan.mark(k[0]);
            int i = k.length > 1 && m != null && m.length > 4 ? Integer.parseInt(k[1]) * 3 : 0;
            return m == null ? null : new BlockPos(m[1 + i], m[2 + i], m[3 + i]);
        }
        if (w.of.startsWith("~")) {
            return AT.computeIfAbsent(w.id() + shift, k -> w.kind == Kind.DEN ? MetroGuide.den(plan, shift) : MetroDealer.at(plan, shift));
        }
        if (AT.containsKey(w.id())) {
            return AT.get(w.id());
        }
        BlockPos p = seek(plan, w);
        AT.put(w.id(), p);
        return p;
    }

    private static BlockPos seek(MetroPlan plan, Work w) {
        {
            for (int r = 0; r < 90; r++) {
                for (int i = 0; i < Math.max(1, r * 8); i++) {
                    int side = r == 0 ? 0 : i / (2 * r), o = r == 0 ? 0 : i % (2 * r) - r;
                    int x = w.x + (side == 0 ? o : side == 1 ? r : side == 2 ? -o : -r), z = w.z + (side == 0 ? -r : side == 1 ? o : side == 2 ? r : -o);
                    if (open(plan, x, z)) {
                        return new BlockPos(x, plan.tile(x, z).h()[plan.index(x, z)] + 1, z);
                    }
                }
            }
            return null;
        }
    }

    /** Three by three of level paving with no drawing over it, and no other counter within six. */
    private static boolean open(MetroPlan plan, int x, int z) {
        int h = Integer.MIN_VALUE;
        for (int a = -1; a <= 1; a++) {
            for (int b = -1; b <= 1; b++) {
                MetroPlan.Tile t = plan.tile(x + a, z + b);
                if (t == null) {
                    return false;
                }
                int q = plan.index(x + a, z + b), k = t.k()[q];
                if (k != 4 && k != 5 && k != 1 || k == 4 && plan.name.equals("jackpot") && z > 100 && z < 170 && Math.abs(x) < 140 || wet(plan, t.c()[q]) || stands(plan, t.c()[q]) || h != Integer.MIN_VALUE && t.h()[q] != h || covered(plan, x + a, z + b)) {
                    return false;
                }
                h = t.h()[q];
            }
        }
        for (BlockPos o : AT.values()) {
            if (o != null && Math.abs(o.getX() - x) < 6 && Math.abs(o.getZ() - z) < 6 && Math.abs(o.getY() - h) < 3) {
                return false;
            }
        }
        return true;
    }

    /** Open ground to lay something down on: a street or a square (or, lawn, grass), three by three of it level and bare; null if it is none. */
    static BlockPos ground(MetroPlan plan, int x, int z, boolean lawn) {
        int h = Integer.MIN_VALUE;
        for (int a = -1; a <= 1; a++) {
            for (int b = -1; b <= 1; b++) {
                MetroPlan.Tile t = plan.tile(x + a, z + b);
                if (t == null) {
                    return null;
                }
                int q = plan.index(x + a, z + b), k = t.k()[q];
                if (k != (lawn ? 6 : 1) && (lawn || k != 4 && k != 5) || wet(plan, t.c()[q]) || stands(plan, t.c()[q]) || h != Integer.MIN_VALUE && t.h()[q] != h || covered(plan, x + a, z + b)) {
                    return null;
                }
                h = t.h()[q];
            }
        }
        return new BlockPos(x, h + 1, z);
    }

    private static boolean wet(MetroPlan plan, int column) {
        int[] w = plan.column(column);
        boolean floor = w.length == 0;
        for (int i = 0; i < w.length; i += 3) {
            if (w[i] <= 0 && w[i + 1] >= 0) {
                floor = plan.state(0, w[i + 2]).isSolid();
            }
        }
        return !floor;
    }

    /** Whether something of the ground's own stands there: a lamp, a rail, a palm. */
    private static boolean stands(MetroPlan plan, int column) {
        int[] w = plan.column(column);
        for (int i = 0; i < w.length; i += 3) {
            if (w[i + 1] > 0) {
                return true;
            }
        }
        return false;
    }

    private static boolean covered(MetroPlan plan, int x, int z) {
        for (int i : plan.about(x >> 4, z >> 4)) {
            int[] s = plan.span(i);
            if (x >= s[0] && x <= s[2] && z >= s[1] && z <= s[3]) {
                return true;
            }
        }
        return false;
    }

    private static final String[] FACE = {"compass", "gold_ingot", "bell", "anvil", "golden_apple", "writable_book", "filled_map", "iron_sword", "saddle", "nether_star", "gold_block", "golden_boots", "feather", "phantom_membrane", "note_block", "totem_of_undying", "minecart", "clock", "barrel", "gold_nugget", "knowledge_book", "scaffolding", "filled_map", "chest", "item_frame", "nether_star", "bell", "paper", "writable_book", "map", "oak_door", "emerald_block", "heavy_core", "iron_nugget", "piston", "tuff", "ender_eye", "cauldron", "glowstone_dust", "shield", "birch_boat", "rabbit_foot", "raw_gold", "lime_concrete", "golden_helmet", "amethyst_shard", "globe_banner_pattern", "recovery_compass", "flower_pot"};

    static void signs(ServerLevel l, MetroPlan plan, Metro m) {
        for (Work w : ALL.get(m)) {
            BlockPos p = at(plan, w);
            if (w.kind == Kind.MATCH) {                                 // (in the king's own hall, to one side: not a street)
                int[] h = MetroFight.hall(plan, 2);
                if (l.players().stream().noneMatch(q -> q.distanceToSqr(h[0], h[1], h[2]) < 90 * 90)) {
                    continue;
                }
                p = MATCH.computeIfAbsent(m, k -> MetroTaboo.spot(l, h, -Math.PI / 2, .42));
            }
            if (p == null) {
                continue;
            }
            boolean gone = w.kind == Kind.DEN && MetroGuide.shut(l);
            BlockPos at = p;
            List<Entity> have = SIGNS.computeIfAbsent(w.id(), k -> new ArrayList<>());
            have.removeIf(Entity::isRemoved);
            boolean near = l.players().stream().anyMatch(q -> q.distanceToSqr(at.getX(), at.getY(), at.getZ()) < (have.isEmpty() ? 48 * 48 : 72 * 72)) && (have.isEmpty() || have.get(0).blockPosition().distSqr(at) < 9);
            if (!near || gone || have.size() < 5) {
                have.forEach(Entity::discard);
                have.clear();
            }
            if (near && !gone && have.isEmpty() && l.isLoaded(p)) {
                have.addAll(stand(l, m, w, p));
            }
        }
    }

    /** One counter: its foot, its top, its picture, its name, and what one touches. */
    static List<Entity> stand(ServerLevel l, Metro m, Work w, BlockPos p) {
        List<Entity> have = new ArrayList<>();
        double x = p.getX() + .5, y = p.getY(), z = p.getZ() + .5;
        String foot = m == Metro.PURGATORY ? "polished_blackstone" : m == Metro.TERMINUS ? "purpur_block" : "smooth_quartz", top = m == Metro.TERMINUS ? "end_stone_bricks" : "gold_block";
        have.add(MetroTaboo.show(l, MetroTaboo.block(foot, -.4F, 0, -.4F, .8F, .9F, .8F, 1), x, y, z));
        have.add(MetroTaboo.show(l, MetroTaboo.block(top, -.48F, .9F, -.48F, .96F, .12F, .96F, 1), x, y, z));
        have.add(MetroTaboo.show(l, String.format(Locale.ROOT, "{id:\"minecraft:item_display\",item:{id:\"minecraft:%s\",count:1},billboard:\"vertical\",view_range:1f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[.7f,.7f,.7f]}}", FACE[Math.min(FACE.length - 1, w.kind.ordinal())]), x, y + 1.5, z));
        have.add(MetroTaboo.show(l, MetroTaboo.text("§e" + w.name + (MetroDeeds.owner(l, w).isEmpty() ? "" : " §7（主：" + MetroDeeds.owner(l, w) + "）"), .75F), x, y + 2.1, z));
        Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1.3f,height:2.2f,response:1b}", x, y, z);
        hand.addTag(SIGN + ALL.get(m).indexOf(w));
        have.add(hand);
        return have;
    }

    /** (the checks) What is wrong with the pictures over the counters: each kind has one of its own. */
    static String faces() {
        if (FACE.length != Kind.values().length) {
            return FACE.length + " pictures for " + Kind.values().length + " kinds of counters";
        }
        for (String q : FACE) {
            if (!net.minecraft.core.registries.BuiltInRegistries.ITEM.containsKey(net.minecraft.resources.ResourceLocation.withDefaultNamespace(q))) {
                return "no such picture: " + q;
            }
        }
        return null;
    }

    /** The sign over that counter is written anew. */
    static void relabel(String name) {
        ALL.values().forEach(a -> a.stream().filter(w -> w.name.equals(name)).forEach(w -> {
            List<Entity> have = SIGNS.get(w.id());
            if (have != null) {
                have.forEach(Entity::discard);
                have.clear();
            }
        }));
    }

    @SubscribeEvent
    public static void touch(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getTarget().getType() != EntityType.INTERACTION || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) {
            return;
        }
        for (String t : e.getTarget().getTags()) {
            if (t.startsWith(SIGN)) {
                Metro m = Metro.at(p.serverLevel());
                if (m != null) {
                    use(p, p.serverLevel(), ALL.get(m).get(Integer.parseInt(t.substring(SIGN.length()))));
                }
                e.setCanceled(true);
                return;
            }
        }
    }

    // ---- money and standing

    /** What this city takes: gold in the nether kingdom, pearls at the End; the city of play has money of its own (r121), and ten crowns of it are one of the others' coins. */
    static Item money(Metro m) {
        return m == Metro.TERMINUS ? Items.ENDER_PEARL : m == Metro.JACKPOT ? MetroCoin.ITEMS.get(10) : Items.GOLD_INGOT;
    }

    static String coin(Metro m) {
        return m == Metro.TERMINUS ? "真珠" : "金";
    }

    /** So many of its coins, as the city says it. */
    static String told(Metro m, int n) {
        return m == Metro.JACKPOT ? MetroCoin.told(n * 10L) : coin(m) + n;
    }

    /** What he has earned there: into his hands, or in the city of play into his account. */
    static void earn(ServerPlayer p, Metro m, int n) {
        if (m == Metro.JACKPOT) {
            MetroChips.add(Metro.JACKPOT.level(p.getServer()), p.getUUID(), n * MetroChips.BAR);
        } else {
            give(p, new ItemStack(money(m), n));
        }
    }

    static int purse(ServerPlayer p, Metro m) {
        return p.isCreative() ? 1 << 20 : m == Metro.JACKPOT ? MetroChips.worth(p, Metro.JACKPOT.level(p.getServer())) / MetroChips.BAR : p.getInventory().countItem(money(m));
    }

    static boolean pay(ServerPlayer p, Metro m, int n) {
        if (m == Metro.JACKPOT) {
            return p.isCreative() || MetroChips.take(p, Metro.JACKPOT.level(p.getServer()), n * MetroChips.BAR);
        }
        if (purse(p, m) < n) {
            p.displayClientMessage(Component.literal("§7" + coin(m) + "が足りません（" + n + "）"), true);
            return false;
        }
        if (!p.isCreative()) {
            p.getInventory().clearOrCountMatchingItems(s -> s.is(money(m)), n, p.inventoryMenu.getCraftSlots());
        }
        return true;
    }

    static void give(ServerPlayer p, ItemStack s) {
        while (!s.isEmpty()) {
            ItemStack q = s.split(Math.min(s.getCount(), s.getMaxStackSize()));
            if (!p.getInventory().add(q)) {
                p.drop(q, false);
            }
        }
    }

    /** 0 to 100: gifts, errands and bouts make it; a third of it is taken off every price in the hundred. */
    static int credit(ServerLevel l, UUID id) {
        return MetroLaw.of(l).file(id).getInt("Credit");
    }

    static void credit(ServerLevel l, ServerPlayer p, int by) {
        MetroLaw law = MetroLaw.of(l);
        CompoundTag f = law.file(p.getUUID());
        int was = f.getInt("Credit"), now = Math.clamp(was + by, 0, 100);
        f.putInt("Credit", now);
        law.setDirty();
        if (now / 20 > was / 20) {
            p.sendSystemMessage(Component.literal("§6《" + Metro.at(l).title + "》§f信用が上がった――どの店も §e" + now * 30 / 100 + "％引き"));
        }
    }

    static int price(ServerLevel l, ServerPlayer p, int n) {
        return Math.max(1, (int) Math.ceil(n * (1 - .003 * credit(l, p.getUUID()))));
    }

    private static void sound(ServerPlayer p, SoundEvent e, float pitch) {
        p.serverLevel().playSound(null, p.blockPosition(), e, SoundSource.PLAYERS, .8F, pitch);
    }

    private static ItemStack thing(String name, int n) {
        Item i = BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(name));
        return i == Items.AIR ? ItemStack.EMPTY : new ItemStack(i, n);
    }

    private static MetroPlan plan(ServerLevel l) {
        return ((MetroGenerator) l.getChunkSource().getGenerator()).plan();
    }

    // ---- what they do

    static void use(ServerPlayer p, ServerLevel l, Work w) {
        MetroLaw law = MetroLaw.of(l);
        boolean sought = law.sought(l, p.getUUID());
        if (sought && w.kind != Kind.RIDE && w.kind != Kind.WATCH) {
            p.displayClientMessage(Component.literal("§c追われている者には、どの窓口も口を閉ざす"), true);
            return;
        }
        switch (w.kind) {
            case RIDE -> rides(p, l, w, sought || law.alarm() > 2);
            case SHOP -> shop(p, l, w);
            case GIFT -> gift(p, l, w);
            case MEND -> mend(p, l, w);
            case REST -> rest(p, l, w);
            case BOARD -> MetroErrands.board(p, l, w);
            case NEWS -> news(p, l, w);
            case BOUT -> bout(p, l, w);
            case RACE -> MetroRace.bets(p, l, w);
            case CROWN -> MetroRace.crown(p, l, 0, 0);
            case BANK -> bank(p, l, w);
            case LEND -> lend(p, l);
            case RISE -> rise(p, l);
            case FLOAT -> {
                p.addEffect(new MobEffectInstance(MobEffects.JUMP, 600, 3, false, false));
                p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 600, 0, false, false));
                p.displayClientMessage(Component.literal("§d重力が軽くなった §f――30秒、高く跳べる"), true);
                sound(p, SoundEvents.BEACON_ACTIVATE, 1.6F);
            }
            case MUSIC -> MetroErrands.music(p, l, w);
            case MATCH -> MetroRace.match(p, l);
            case WHEEL -> MetroWheel.board(p, l);
            case DRAW -> MetroDraw.open(p, l, w);
            case LINES -> MetroLines.open(p, l, w);
            case CAGE -> MetroChips.cage(p, l, w);
            case KENO -> MetroMachines.numbers(p, l, null);
            case TRADE -> MetroTrade.exchange(p, l, w);
            case SHARES -> MetroTrade.shares(p, l, w);
            case PAWN -> MetroTrade.pawn(p, l, w);
            case STALL -> MetroTrade.stall(p, l, w, 0);
            case PRIZE -> MetroTrade.prizes(p, l, w);
            case AUCTION -> MetroAuction.open(p, l, w);
            case CUP -> MetroTourney.open(p, l, w);
            case AUDIT -> MetroAudit.open(p, l, w);
            case CARD -> MetroCard.open(p, l, w);
            case SUITE -> MetroCard.suite(p, l, w);
            case DEED -> MetroDeeds.open(p, l, w);
            case MIRE -> MetroMire.open(p, l);
            case TOIL -> MetroToil.desk(p, l);
            case PRESS -> MetroToil.press(p, l);
            case STONE -> MetroStones.open(p, l);
            case DEALER -> MetroDealer.open(p, l);
            case KETTLE -> MetroDealer.kettle(p, l);
            case GREEN -> MetroDealer.green(p, l);
            case WATCH -> MetroDealer.desk(p, l);
            case ICE -> MetroSport.ice(p, l);
            case LEAP -> MetroSport.leap(p, l);
            case WELL -> MetroWell.open(p, l);
            case SUITS -> MetroSuits.open(p, l);
            case RICH -> MetroBoard.rich(p, l);
            case LOUNGE -> MetroBoard.lounge(p, l);
            case GUIDE -> MetroGuide.open(p, l);
            case DEN -> MetroGuide.fake(p, l);
            case MART -> MetroMart.open(p, l, w.of.contains("#") ? w.of.substring(w.of.indexOf('#') + 1) : "");
        }
    }

    /** The nearest counter of that kind in the city he is in. */
    static BlockPos nearest(ServerPlayer p, Kind k) {
        MetroPlan plan = plan(p.serverLevel());
        return ALL.get(Metro.at(p.serverLevel())).stream().filter(w -> w.kind == k).map(w -> at(plan, w)).filter(java.util.Objects::nonNull).min(java.util.Comparator.comparingDouble(q -> q.distSqr(p.blockPosition()))).orElse(null);
    }

    /** /oror metro demo <what>: one of the city's things set going, for whoever wants to see it (the pictures). */
    static int demo(ServerPlayer p, String what) {
        ServerLevel l = p.serverLevel();
        if (Metro.at(l) != Metro.JACKPOT) {
            return 0;
        }
        MetroPlan plan = plan(l);
        MetroChips.add(l, p.getUUID(), 20000);
        switch (what) {
            case "mire" -> {
                MetroMire.done(l, "Pins");
                MetroMire.begin(p, l);
            }
            case "coins" -> MetroCoin.hand(p, 54321);
            case "toil" -> {
                int[] b = plan.mark("screws_bench");
                p.teleportTo(l, b[1] + .5, b[2] - 1, b[3] + 2.2, 180F, 24F);
                MetroToil.pull(p, l, new BlockPos(b[1], b[2], b[3]));
            }
            case "ice" -> MetroSport.now(p, l, plan);
            case "well" -> MetroWell.now(p, l, plan);
            case "jail" -> MetroDealer.jail(p, l, 20, "§b夜警「見学かい」");
            case "machine" -> MetroPlay.near(p, l);
            case "spin" -> MetroPlay.turns(p, l);
            case "martfloor" -> MetroMart.open(p, l, "2");
            case "martpage" -> MetroMart.shelf(p, l, "minecraft", 1);
            case "stone2" -> MetroStones.take(p, l, 1000, false, true);
            case "suits2" -> MetroSuits.now(p, l);
            default -> {
                return 0;
            }
        }
        return 1;
    }

    /** /oror metro counter <kind>: to the nearest counter of that kind, and what it lays before one. */
    static int visit(ServerPlayer p, String kind) {
        ServerLevel l = p.serverLevel();
        Metro m = Metro.at(l);
        if (m == null) {
            return 0;
        }
        for (Work w : ALL.get(m)) {
            BlockPos at = w.kind.name().equalsIgnoreCase(kind) ? at(plan(l), w) : null;
            if (at != null) {
                p.teleportTo(l, at.getX() + .5, at.getY() + .1, at.getZ() + 3.5, 180F, 8F);
                use(p, l, w);
                return 1;
            }
        }
        return 0;
    }

    private static void rides(ServerPlayer p, ServerLevel l, Work here, boolean shut) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int i = 0;
        for (Work w : ALL.get(here.m)) {
            if (w.kind != Kind.RIDE) {
                continue;
            }
            boolean home = i == 0, no = w == here || shut && !home;
            q.add(new MetroMenu.Choice(9 + i + i / 7 * 2 + 1, MetroMenu.icon(new ItemStack(no ? Items.GRAY_DYE : home ? Items.COMPASS : Items.ENDER_PEARL), (no ? "§8" : "§e") + w.name, w == here ? "いまここ" : no ? "警戒により停止中" : home ? "いつでも帰れます（追われていても）" : "選ぶとすぐに運びます"), r -> {
                BlockPos to = at(plan(l), w);
                if (no || to == null) {
                    return;
                }
                r.closeContainer();
                l.sendParticles(ParticleTypes.PORTAL, r.getX(), r.getY() + 1, r.getZ(), 40, .4, .8, .4, .3);
                r.teleportTo(l, to.getX() + 2.5, to.getY() + .1, to.getZ() + .5, r.getYRot(), 0);
                r.fallDistance = 0;
                l.playSound(null, to, SoundEvents.CHORUS_FRUIT_TELEPORT, SoundSource.PLAYERS, 1F, 1F);
                r.displayClientMessage(Component.literal("§e" + w.name), true);
            }));
            i++;
        }
        MetroMenu.open(p, here.name + "　行き先", 4, q);
    }

    private static void shop(ServerPlayer p, ServerLevel l, Work w) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        String[] g = GOODS.get(w.of);
        for (int i = 0; i < g.length; i++) {
            String[] a = g[i].split("[*=]");
            ItemStack s = thing(a[0], Integer.parseInt(a[1]));
            if (s.isEmpty()) {
                continue;
            }
            int full = price(l, p, Integer.parseInt(a[2])), cost = MetroDeeds.own(l, p.getUUID(), w) ? Math.max(1, full * 4 / 5) : full;
            q.add(new MetroMenu.Choice(9 + i, MetroMenu.icon(s, s.getHoverName().getString() + " ×" + s.getCount(), "§e" + told(w.m, cost), "選ぶと買います"), r -> {
                if (pay(r, w.m, cost)) {
                    give(r, s.copy());
                    sound(r, SoundEvents.VILLAGER_YES, 1F);
                    r.displayClientMessage(Component.literal("§f" + s.getHoverName().getString() + " ×" + s.getCount() + " §7を買った（" + told(w.m, cost) + "）"), true);
                }
            }));
        }
        q.add(new MetroMenu.Choice(22, MetroMenu.icon(new ItemStack(money(w.m)), "§e手持ち " + (p.isCreative() ? "∞" : told(w.m, purse(p, w.m))), "信用 " + credit(l, p.getUUID()) + "/100（" + credit(l, p.getUUID()) * 30 / 100 + "％引き）", "信用は、贈り物・依頼・稽古で上がります"), r -> {
        }));
        MetroMenu.open(p, w.name, 3, q);
    }

    private static void gift(ServerPlayer p, ServerLevel l, Work w) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        int[] n = {8, 32, 64};
        for (int i = 0; i < 3; i++) {
            int k = n[i];
            q.add(new MetroMenu.Choice(11 + i * 2, MetroMenu.icon(new ItemStack(money(w.m), k), "§e" + told(w.m, k) + "を贈る", "信用 ＋" + k / 8, "見返りは求めない贈り物です"), r -> {
                if (credit(l, r.getUUID()) >= 100) {
                    r.displayClientMessage(Component.literal("§6これ以上ないほど、信用されている"), true);
                } else if (pay(r, w.m, k)) {
                    credit(l, r, k / 8);
                    sound(r, SoundEvents.PIGLIN_CELEBRATE, 1F);
                    r.displayClientMessage(Component.literal("§6信用 " + credit(l, r.getUUID()) + "/100"), true);
                }
            }));
        }
        MetroMenu.open(p, w.name, 3, q);
    }

    private static void mend(ServerPlayer p, ServerLevel l, Work w) {
        ItemStack s = p.getMainHandItem();
        if (!s.isDamaged()) {
            p.displayClientMessage(Component.literal("§f傷んだ道具や鎧を§e手に持って§f触れると、直します"), true);
            return;
        }
        int cost = price(l, p, Math.max(1, (int) Math.ceil(s.getDamageValue() * (MetroDeeds.own(l, p.getUUID(), w) ? 9.6 : 12.0) / s.getMaxDamage())));
        if (pay(p, w.m, cost)) {
            s.setDamageValue(0);
            sound(p, SoundEvents.ANVIL_USE, 1F);
            p.displayClientMessage(Component.literal("§a新品同様に直った §7（" + told(w.m, cost) + "）"), true);
        }
    }

    private static void rest(ServerPlayer p, ServerLevel l, Work w) {
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        long now = l.getGameTime();
        if (w.of.equals("poor")) {                                      // SG-C65: whoever has lost everything begins again
            if (purse(p, w.m) >= 4) {
                p.displayClientMessage(Component.literal("§7ここは、賭けて何も残らなかった人のための窓口です"), true);
            } else if (f.getLong("Again") > now) {
                p.displayClientMessage(Component.literal("§7次の再起資金まで、あと" + (f.getLong("Again") - now) / 1200 + "分"), true);
            } else {
                f.putLong("Again", now + 12000);
                MetroLaw.of(l).setDirty();
                earn(p, w.m, 16);
                p.displayClientMessage(Component.literal("§e再起の資金 160クラウンを受け取った。§f焦らず、もう一度"), true);
            }
            return;
        }
        if (MetroTaboo.FIGHTS.values().stream().anyMatch(q -> q.l == l) || p.getLastHurtByMob() != null && p.tickCount - p.getLastHurtByMobTimestamp() < 200) {
            p.displayClientMessage(Component.literal("§7戦いのさなかに休むことはできない"), true);
            return;
        }
        p.setHealth(p.getMaxHealth());
        p.getFoodData().eat(20, 1F);
        for (Holder<MobEffect> e : List.copyOf(p.getActiveEffectsMap().keySet())) {
            if (!e.value().isBeneficial()) {
                p.removeEffect(e);
            }
        }
        if (w.of.equals("fire")) {
            p.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 9600, 0));
        }
        p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 1));
        l.sendParticles(ParticleTypes.HEART, p.getX(), p.getY() + 2, p.getZ(), 6, .5, .3, .5, 0);
        sound(p, SoundEvents.BREWING_STAND_BREW, 1.2F);
        p.displayClientMessage(Component.literal(w.of.equals("fire") ? "§6薬湯で癒えた §f――8分、火に焼かれない" : "§a傷も疲れも癒えた"), true);
    }

    private static void news(ServerPlayer p, ServerLevel l, Work w) {
        MetroLaw law = MetroLaw.of(l);
        MetroPlan plan = plan(l);
        List<MetroMenu.Choice> q = new ArrayList<>();
        q.add(new MetroMenu.Choice(4, MetroMenu.icon(new ItemStack(Items.BELL), "§e" + w.m.title + "　いまは「" + MetroLaw.ALARM[law.alarm()] + "」", "あなたの信用 " + credit(l, p.getUUID()) + "/100"), r -> {
        }));
        for (int role = 0, i = 0; role < 3; role++) {
            MetroBoss.Who b = MetroBoss.of(w.m, role);
            int[] h = b == null ? null : MetroFight.hall(plan, role);
            if (h == null) {
                continue;
            }
            long down = law.file(MetroLife.CITY).getLong("Down_" + b.id()) - l.getGameTime();
            int beat = law.file(p.getUUID()).getInt("Beat_" + b.id());
            q.add(new MetroMenu.Choice(11 + i * 3, MetroMenu.icon(new ItemStack(role == 2 ? Items.NETHER_STAR : role == 1 ? Items.NETHERITE_SWORD : Items.ENDER_EYE), "§6" + b.name(), "「" + b.word() + "」", "居場所：" + h[0] + ", " + h[1] + ", " + h[2],
                down > 0 ? "席を空けている（あと" + (down / 24000 + 1) + "日）" : "広間の中央で2秒しゃがむと挑める", "あなたが倒した回数：" + beat), r -> {
                }));
            List<MetroTaboo.Rule> t = MetroTaboo.of(b);
            for (int k = 0; k < t.size(); k++) {
                boolean won = law.file(p.getUUID()).getBoolean("Taboo_" + t.get(k).id());
                q.add(new MetroMenu.Choice(28 + i * 3 + k - (i > 0 ? 0 : 0), MetroMenu.icon(won ? new ItemStack(MetroRelic.ITEMS.get(t.get(k).id())) : new ItemStack(Items.BARRIER), (won ? "§d" : "§c") + "禁忌《" + t.get(k).act() + "》", t.get(k).what(), won ? "越えた――遺物《" + t.get(k).relic() + "》" : "手がかり：" + t.get(k).way()), r -> {
                }));
            }
            i++;
        }
        if (w.m == Metro.JACKPOT) {
            MetroWorks.chose(q, 8, new ItemStack(Items.NAME_TAG), "§7小耳にはさんだ話", "「……地下の連中、今日は『" + MetroShadow.WORD[MetroShadow.word(l)] + "』で通るらしいぜ」", r -> {
            });
        }
        MetroMenu.open(p, w.name, 6, q);
    }

    private static void bank(ServerPlayer p, ServerLevel l, Work w) {
        String[] g = {"diamond*1=8", "emerald*4=3", "netherite_scrap*1=20", "lapis_lazuli*32=4", "redstone*64=4", "iron_ingot*16=4", "copper_ingot*64=4", "ender_pearl*8=5", "quartz*64=6"};
        List<MetroMenu.Choice> q = new ArrayList<>();
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        long day = l.getServer().overworld().getDayTime() / 24000;
        int used = f.getLong("BankDay") == day ? f.getInt("BankUsed") : 0;
        for (int i = 0; i < g.length; i++) {
            String[] a = g[i].split("[*=]");
            int n = Integer.parseInt(a[1]), gold = Integer.parseInt(a[2]);
            ItemStack s = thing(a[0], n);
            q.add(new MetroMenu.Choice(9 + i, MetroMenu.icon(s, s.getHoverName().getString() + " ×" + n, "→ §e" + told(Metro.JACKPOT, gold), "一日に2,560クラウンぶんまで"), r -> {
                CompoundTag b = MetroLaw.of(l).file(r.getUUID());
                int had = b.getLong("BankDay") == day ? b.getInt("BankUsed") : 0;
                if (had + gold > 256) {
                    r.displayClientMessage(Component.literal("§7今日の両替は、ここまでです"), true);
                } else if (r.getInventory().countItem(s.getItem()) < n) {
                    r.displayClientMessage(Component.literal("§7手持ちが足りません"), true);
                } else {
                    r.getInventory().clearOrCountMatchingItems(x -> x.is(s.getItem()), n, r.inventoryMenu.getCraftSlots());
                    earn(r, Metro.JACKPOT, gold);
                    b.putLong("BankDay", day);
                    b.putInt("BankUsed", had + gold);
                    MetroLaw.of(l).setDirty();
                    sound(r, SoundEvents.CHAIN_PLACE, 1.6F);
                    r.displayClientMessage(Component.literal("§e" + told(Metro.JACKPOT, gold) + "に替えた §7（今日 " + (had + gold) * 10 + "/2560）"), true);
                }
            }));
        }
        q.add(new MetroMenu.Choice(22, MetroMenu.icon(new ItemStack(Items.GOLD_BLOCK), "§e今日の両替 " + used * 10 + "/2560", "賭けた総額 " + f.getInt("Staked") + "　払い戻し " + f.getInt("Won")), r -> {
        }));
        MetroMenu.open(p, w.name, 3, q);
    }

    private static void lend(ServerPlayer p, ServerLevel l) {
        if (MetroLaw.of(l).alarm() > 1) {
            p.displayClientMessage(Component.literal("§7警報のあいだ、貸し出しは止まっています"), true);
            return;
        }
        if (p.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).isEmpty()) {
            ItemStack s = new ItemStack(Items.GOLDEN_HELMET);
            s.set(DataComponents.CUSTOM_NAME, Component.literal("§e黄金門の貸し兜"));
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, s);
            p.displayClientMessage(Component.literal("§e黄金の兜を借りた §f――金をまとう者は、王国の客人"), true);
        } else {
            p.displayClientMessage(Component.literal("§f頭が空いていれば、金の兜を貸します §7（金の防具が一つあれば十分です）"), true);
        }
    }

    private static void rise(ServerPlayer p, ServerLevel l) {
        p.setDeltaMovement(p.getDeltaMovement().x, 2.6, p.getDeltaMovement().z);
        p.hurtMarked = true;
        p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 400, 0, false, false));
        l.sendParticles(ParticleTypes.CLOUD, p.getX(), p.getY(), p.getZ(), 40, .6, .2, .6, .3);
        sound(p, SoundEvents.WIND_CHARGE_BURST.value(), .8F);
    }

    // ---- a bout with the watch (SG-E22, P03, P27, C19): nobody dies of it

    static final Map<UUID, Bout> BOUTS = new HashMap<>();
    static final String SPAR = "oror_metro_spar";

    static final class Bout {
        final List<Mob> men = new ArrayList<>();
        Work w;
        int stage;
        long until;
    }

    private static void bout(ServerPlayer p, ServerLevel l, Work w) {
        if (BOUTS.containsKey(p.getUUID())) {
            p.displayClientMessage(Component.literal("§7稽古はもう始まっている"), true);
            return;
        }
        if (!pay(p, w.m, 2)) {
            return;
        }
        Bout b = new Bout();
        b.w = w;
        BOUTS.put(p.getUUID(), b);
        next(p, l, b);
    }

    private static void next(ServerPlayer p, ServerLevel l, Bout b) {
        b.stage++;
        b.men.clear();
        b.until = l.getGameTime() + 1800;
        BlockPos at = at(plan(l), b.w);
        for (int i = 0; i < b.stage; i++) {
            Mob m = MetroLife.guard(l, b.w.m, at.offset(i * 2 - b.stage + 1, 0, 3));
            if (m != null) {
                m.addTag(MetroLife.HELPER);
                m.addTag(SPAR);
                m.setTarget(p);
                b.men.add(m);
            }
        }
        p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket(5, 25, 10));
        p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket(Component.literal("§e第" + b.stage + "本")));
        sound(p, SoundEvents.NOTE_BLOCK_BELL.value(), 1F);
    }

    private static void bouts(ServerLevel l) {
        for (UUID id : List.copyOf(BOUTS.keySet())) {
            Bout b = BOUTS.get(id);
            ServerPlayer p = l.getServer().getPlayerList().getPlayer(id);
            if (p != null && p.level() != l && Metro.at(l) != b.w.m) {
                continue;
            }
            if (p == null || !p.isAlive() || p.level() != l || l.getGameTime() > b.until || p.distanceToSqr(at(plan(l), b.w).getCenter()) > 60 * 60) {
                over(b, id);
                continue;
            }
            b.men.removeIf(m -> !m.isAlive());
            b.men.forEach(m -> m.setTarget(p));
            if (b.men.isEmpty()) {
                int pay = 4 * b.stage;
                earn(p, b.w.m, pay);
                credit(l, p, b.stage);
                p.displayClientMessage(Component.literal("§a一本！ §f" + told(b.w.m, pay) + "・信用＋" + b.stage), true);
                if (b.stage >= 4) {
                    over(b, id);
                    p.sendSystemMessage(Component.literal("§6四本すべて取った。見事！"));
                } else {
                    p.setHealth(Math.min(p.getMaxHealth(), p.getHealth() + p.getMaxHealth() * .3F));
                    next(p, l, b);
                }
            }
        }
    }

    private static void over(Bout b, UUID id) {
        b.men.forEach(Entity::discard);
        BOUTS.remove(id);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void dying(LivingDeathEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && BOUTS.containsKey(p.getUUID()) && e.getSource().getEntity() instanceof Mob m && m.getTags().contains(SPAR)) {
            e.setCanceled(true);
            Bout b = BOUTS.get(p.getUUID());
            p.setHealth(p.getMaxHealth() * .5F);
            p.sendSystemMessage(Component.literal("§7参った――第" + b.stage + "本まで。稽古で命は取られない"));
            over(b, p.getUUID());
        }
    }

    /** Nobody but the two of them has anything to do with a bout. */
    @SubscribeEvent
    public static void meddling(LivingIncomingDamageEvent e) {
        if (e.getSource().getEntity() instanceof Mob m && m.getTags().contains(SPAR) && !(e.getEntity() instanceof ServerPlayer p && BOUTS.containsKey(p.getUUID()))) {
            e.setCanceled(true);
        }
    }

    // ---- the city against one who flies over it and is sought (SG-E14 E26, P12 P20, C29)

    private static final Map<UUID, Vec3> AIMED = new HashMap<>();

    private static void guns(ServerLevel l, Metro m) {
        for (ServerPlayer p : l.players()) {
            Vec3 a = AIMED.remove(p.getUUID());
            if (a != null) {                                            // where he was a second and a half ago, a little ahead
                l.sendParticles(ParticleTypes.EXPLOSION, a.x, a.y, a.z, 8, 1.6, 1.6, 1.6, 0);
                l.sendParticles(ParticleTypes.LARGE_SMOKE, a.x, a.y, a.z, 40, 1.8, 1.8, 1.8, .02);
                l.playSound(null, BlockPos.containing(a), SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, SoundSource.HOSTILE, 4F, .6F);
                for (LivingEntity t : l.getEntitiesOfClass(ServerPlayer.class, new net.minecraft.world.phys.AABB(a, a).inflate(5))) {
                    t.hurt(l.damageSources().explosion(null, null), 9);
                }
            }
            if (!p.isCreative() && !p.isSpectator() && (p.isFallFlying() || !p.onGround() && p.getY() > plan(l).tile(p.getBlockX(), p.getBlockZ()).h()[plan(l).index(p.getBlockX(), p.getBlockZ())] + 24) && MetroLaw.of(l).sought(l, p.getUUID())) {
                Vec3 to = p.position().add(p.getDeltaMovement().scale(26));
                AIMED.put(p.getUUID(), to);
                for (int i = 0; i < 40; i++) {
                    l.sendParticles(ParticleTypes.ELECTRIC_SPARK, to.x + Math.cos(i * .157) * 5, to.y, to.z + Math.sin(i * .157) * 5, 1, 0, 0, 0, 0);
                }
                p.displayClientMessage(Component.literal("§c［照準固定］ §f光の輪から離れろ"), true);
                l.playSound(null, p.blockPosition(), SoundEvents.CROSSBOW_LOADING_END.value(), SoundSource.HOSTILE, 2F, .6F);
            }
        }
    }

    @SubscribeEvent
    public static void tick(LevelTickEvent.Post e) {
        if (!(e.getLevel() instanceof ServerLevel l) || l.players().isEmpty()) {
            return;
        }
        Metro m = Metro.at(l);
        if (m == null || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return;
        }
        // (r119, seen on the robot before the release: a picture that was missing over one counter took the whole world down) what goes wrong in the city's business stays there, and is told in the log
        try {
            business(l, m, g);
        } catch (RuntimeException ex) {
            if (faults++ < 5 || faults % 1200 == 0) {
                org.slf4j.LoggerFactory.getLogger("OROR Metro").error("METRO-FAULT {} in {}", faults, m, ex);
            }
        }
    }

    /** How often something went wrong there (the checks ask). */
    static int faults;

    private static void business(ServerLevel l, Metro m, MetroGenerator g) {
        long now = l.getGameTime();
        MetroRace.tick(l, m);
        MetroWheel.tick(l, m);
        if (m == Metro.JACKPOT) {
            MetroDraw.tick(l);
            MetroTables.tick(l);
            MetroMachines.tick(l);
            MetroAuction.tick(l);
            MetroShadow.tick(l, g.plan());
            shift = MetroHouse.shift(l);
            MetroMire.tick(l, g.plan());
            MetroToil.tick(l, g.plan());
            MetroStones.tick(l, g.plan());
            MetroDealer.tick(l, g.plan());
            MetroSport.tick(l, g.plan());
            MetroWell.tick(l, g.plan());
            MetroBoard.tick(l);
            MetroRenew.tick(l);
            MetroGuide.tick(l);
            MetroMart.tick(l.getServer());
            MetroGuests.tick(l, g.plan());
            if (now % 40 == 31 && !MetroMart.ready()) {
                int[] d = g.plan().mark("mart_desk");
                if (d != null && l.players().stream().anyMatch(q -> q.distanceToSqr(d[1], d[2], d[3]) < 120 * 120)) {
                    MetroMart.want();
                }
            }
        } else if (m == Metro.PURGATORY) {
            MetroLines.tick(l, g.plan());
        } else {
            MetroBeacons.tick(l, g.plan());
        }
        MetroErrands.tick(l);
        if (now % 20 == 3) {
            signs(l, g.plan(), m);
            bouts(l);
        }
        if (now % 30 == 7) {
            guns(l, m);
        }
    }

    static void chose(List<MetroMenu.Choice> q, int slot, ItemStack icon, String name, String says, Consumer<ServerPlayer> does) {
        q.add(new MetroMenu.Choice(slot, MetroMenu.icon(icon, name, says.split("\n")), does));
    }
}
