package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** (r118, SG-E12 E25 E45, P32 P34 P49 P52, C36 C53 C62) The day's errands of a city: four of them, other ones every day, the same for all; and its musicians. */
final class MetroErrands {
    /** thing*count=pay,credit|who asks for it and what for */
    private static final String[][] ASKED = {{
        "coal*32=6,3|大鍛造区より：炉にくべる石炭", "iron_ingot*24=9,4|装甲工房より：盾の張り替え", "gold_nugget*64=8,4|宝飾工より：箔に打つ金の粒", "crimson_fungus*16=5,3|厨房より：発酵蔵の仕込み", "bone*32=5,3|菌農区より：苗床の肥やし",
        "blaze_powder*12=10,5|錬金区より：薬の火種", "porkchop*24=7,3|王国軍より：兵の夕餉", "string*24=5,3|救護隊より：包帯と縫い糸", "leather*16=7,4|厩舎より：鞍の革", "nether_wart*24=8,4|薬剤計量所より：前線の薬", "magma_cream*6=9,5|耐火薬浴場より：湯に溶く軟膏", "quartz*32=8,4|王令公告局より：板を磨く石"
    }, {
        "chorus_fruit*24=5,3|仕分け市より：荷の不足ぶん", "glass_bottle*24=4,3|学府より：試料の瓶", "book*8=6,4|書庫より：写本の紙束", "amethyst_shard*24=7,4|工房より：反響の結晶", "paper*48=5,3|停留所より：転移券の用紙", "redstone*48=6,3|座標灯の補修に",
        "obsidian*8=7,4|外壁より：補修の石", "gunpowder*24=7,4|練兵区より：訓練弾の火薬", "pumpkin*16=4,3|来訪者の面のために", "phantom_membrane*4=8,5|浮島港より：帆の継ぎ当て", "lapis_lazuli*32=6,4|魔導院より：術式の墨", "bread*24=4,3|宿泊館より：客の朝食"
    }, {
        "white_wool*24=6,3|卓の張り替えに", "paper*48=5,3|札と領収書の紙", "wheat*48=6,3|市場の粉屋より", "egg*32=5,3|菓子職人より", "sugar*48=6,3|菓子職人より", "copper_ingot*32=7,4|鋳造所より：公認チップの地金", "glass*48=6,3|回廊の窓に", "beef*24=7,3|料理人より：今夜の宴",
        "cocoa_beans*32=6,3|喫茶より", "slime_ball*12=8,4|昇降機の油さしに", "firework_rocket*16=6,4|祝祭の仕込みに", "leather*16=7,4|椅子の張り替えに"
    }};

    private MetroErrands() {
    }

    static void board(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        long day = l.getServer().overworld().getDayTime() / 24000;
        String[] all = ASKED[w.m().ordinal()];
        List<Integer> four = new ArrayList<>();
        Random r = new Random(day * 31 + w.m().ordinal() * 7919L);
        while (four.size() < 4) {
            int i = r.nextInt(all.length);
            if (!four.contains(i)) {
                four.add(i);
            }
        }
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        int done = f.getLong("ErrandDay") == day ? f.getInt("ErrandDone") : 0;
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int k = 0; k < 4; k++) {
            String[] a = all[four.get(k)].split("[*=,|]");
            Item i = BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace(a[0]));
            int n = Integer.parseInt(a[1]), pay = Integer.parseInt(a[2]), credit = Integer.parseInt(a[3]), bit = 1 << k;
            ItemStack s = new ItemStack(i, n);
            boolean over = (done & bit) != 0;
            MetroWorks.chose(q, 10 + k * 2, over ? new ItemStack(Items.LIME_DYE) : s, (over ? "§a済 " : "§e") + s.getHoverName().getString() + " ×" + n, a[4] + "\n報酬：" + MetroWorks.coin(w.m()) + pay + "・信用＋" + credit + "\n" + (over ? "ありがとうございました" : "手持ち " + p.getInventory().countItem(i) + "　選ぶと納めます"), t -> {
                CompoundTag g = MetroLaw.of(l).file(t.getUUID());
                int had = g.getLong("ErrandDay") == day ? g.getInt("ErrandDone") : 0;
                if ((had & bit) != 0 || t.getInventory().countItem(i) < n) {
                    t.displayClientMessage(Component.literal((had & bit) != 0 ? "§7その依頼は、もう済んでいます" : "§7まだ足りません（" + t.getInventory().countItem(i) + "/" + n + "）"), true);
                    return;
                }
                t.getInventory().clearOrCountMatchingItems(x -> x.is(i), n, t.inventoryMenu.getCraftSlots());
                g.putLong("ErrandDay", day);
                g.putInt("ErrandDone", had | bit);
                MetroLaw.of(l).setDirty();
                MetroWorks.give(t, new ItemStack(MetroWorks.money(w.m()), pay));
                MetroWorks.credit(l, t, credit);
                l.playSound(null, t.blockPosition(), SoundEvents.VILLAGER_WORK_CARTOGRAPHER, SoundSource.PLAYERS, 1F, 1.2F);
                board(t, l, w);
            });
        }
        MetroWorks.chose(q, 22, new ItemStack(Items.CLOCK), "§f今日の依頼", "毎日入れ替わります\n信用 " + MetroWorks.credit(l, p.getUUID()) + "/100", t -> {
        });
        MetroMenu.open(p, w.name(), 3, q);
    }

    // ---- the musicians

    private record Tune(BlockPos at, String of, long from) {
    }

    private static final List<Tune> PLAYING = new ArrayList<>();
    /** Semitones over F#3, a step of four ticks each; '.' is a rest. */
    private static final int[][] DRUMS = {{0, 0, -1, 0, 7, -1, 0, -1, 0, 0, -1, 0, 7, 7, 5, -1, 0, 0, -1, 0, 8, -1, 7, -1, 5, 5, 3, 3, 0, -1, 0, -1}, {0, -1, 0, 0, 0, -1, 0, 0, 0, -1, 0, 0, 0, 0, 0, 0}};
    private static final int[][] CHIMES = {{12, -1, 19, -1, 16, -1, 23, -1, 21, -1, 19, -1, 16, -1, 14, -1, 12, -1, 16, -1, 19, -1, 24, -1, 23, -1, 19, -1, 12, -1, -1, -1}, {0, -1, -1, -1, 4, -1, -1, -1, 7, -1, -1, -1, 4, -1, -1, -1}};
    private static final int[][] SWING = {{12, -1, 14, 16, -1, 19, 21, -1, 19, 16, -1, 14, 12, -1, 9, -1, 12, -1, 14, 16, -1, 21, 19, -1, 16, 14, -1, 12, 14, -1, 12, -1}, {0, -1, 4, -1, 7, -1, 9, -1, 10, -1, 9, -1, 7, -1, 4, -1}};

    static void music(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        BlockPos at = MetroWorks.at(((MetroGenerator) l.getChunkSource().getGenerator()).plan(), w);
        if (PLAYING.stream().noneMatch(t -> t.at.equals(at))) {
            PLAYING.add(new Tune(at, w.of(), l.getGameTime()));
            p.displayClientMessage(Component.literal("§d♪ " + w.name() + "が奏ではじめた"), true);
        }
    }

    static void tick(ServerLevel l) {
        if (PLAYING.isEmpty() || l.getGameTime() % 4 != 0) {
            return;
        }
        PLAYING.removeIf(t -> {
            if (!l.isLoaded(t.at)) {
                return true;
            }
            int step = (int) ((l.getGameTime() - t.from) / 4);
            int[][] q = t.of.equals("drums") ? DRUMS : t.of.equals("chimes") ? CHIMES : SWING;
            if (step >= 64) {
                return true;
            }
            var lead = t.of.equals("drums") ? SoundEvents.NOTE_BLOCK_DIDGERIDOO : t.of.equals("chimes") ? SoundEvents.NOTE_BLOCK_CHIME : SoundEvents.NOTE_BLOCK_PLING;
            var low = t.of.equals("drums") ? SoundEvents.NOTE_BLOCK_BASEDRUM : t.of.equals("chimes") ? SoundEvents.NOTE_BLOCK_HARP : SoundEvents.NOTE_BLOCK_BASS;
            for (int k = 0; k < 2; k++) {
                int n = q[k][step % q[k].length];
                if (n >= 0) {
                    l.playSound(null, t.at, (k == 0 ? lead : low).value(), SoundSource.RECORDS, 2F, (float) Math.pow(2, (n - 12) / 12.0));
                    l.sendParticles(ParticleTypes.NOTE, t.at.getX() + .5 + (n - 12) * .12, t.at.getY() + 2.6 + k * .4, t.at.getZ() + .5, 0, n / 24.0, 0, 0, 1);
                }
            }
            return false;
        });
    }
}
