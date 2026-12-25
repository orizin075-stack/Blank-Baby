package jp.oror.reborn.realm;

import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.level.biome.Biome;

/**
 * (r113, the user: "城や建物は国や地域ごとにレパートリーを大砲とかはもっと増やして", "銃もね") What the land makes of those who build on it: their houses and their castle (structure/growth/
 * &lt;id&gt;), the guns their smiths make, the great guns on their walls, their machines. A realm has its own from the day it is founded and keeps it.
 */
record Style(String id, String name, String[][] guns, String[] cannons, String[] tanks, String[] helis, String[] beasts) {
    static final Map<String, Style> ALL = new java.util.LinkedHashMap<>();
    /** The one a realm from before this has: the first. */
    static final Style FOLK, DARK;

    private static Style s(String id, String name, String[][] guns, String cannons, String tanks, String helis, String beasts) {
        Style s = new Style(id, name, guns, cannons.split(" "), tanks.split(" "), helis.split(" "), beasts.isEmpty() ? new String[0] : beasts.split(" "));
        ALL.put(id, s);
        return s;
    }

    static {
        // guns: by the smithy's tier, five of them. What a version of Superb Warfare has not is passed over.
        FOLK = s("folk", "西の国", new String[][] {{"glock_17", "m_1911", "m_870"}, {"mp_5", "vector", "marlin"}, {"m_4", "hk_416", "mk_14"}, {"awm", "m_98b", "aa_12"}, {"m_60", "ntw_20", "m_2_hb"}},
            "mle_1934 hpj_11 mk_42 tow bl_132", "m_1a_2 bradley lav_25 fh_77bw", "ah_6", "");
        s("folk_wa", "和の国", new String[][] {{"m_1911", "marlin", "hunting_rifle"}, {"k_98", "m_1897", "mp_5"}, {"mk_14", "m_4", "k_98"}, {"awm", "sentinel", "m_98b"}, {"m_60", "ntw_20", "devotion"}},
            "mk_42 hpj_11 tow mle_1934 bl_132", "lav_ad yx_100 fh_77bw", "ah_6", "");
        // (r114, the user: "和風やるんだったらできれば江戸と平安両方作ってほしいかな") the realm of the isles is Edo's; this one the court's
        s("folk_heian", "雅の国", new String[][] {{"m_1911", "hunting_rifle", "marlin"}, {"k_98", "hunting_rifle", "mp_5"}, {"k_98", "mk_14", "m_4"}, {"sentinel", "awm", "m_98b"}, {"ntw_20", "m_60", "devotion"}},
            "hpj_11 mk_42 mle_1934 tow bl_132", "yx_100 lav_ad fh_77bw", "ah_6", "");
        s("folk_kara", "華の国", new String[][] {{"homemade_shotgun", "hanyang_88", "glock_17"}, {"hanyang_88", "sks", "mp_5"}, {"qbz_95", "hanyang_88_re", "ak_47"}, {"qbz_191", "svd", "qbz_95"}, {"rpk", "ql_1031", "minigun"}},
            "hpj_11 bl_132 mk_42 tow mle_1934", "ztz_99a plz_05 yx_100", "mi_28", "");
        s("folk_sand", "砂の国", new String[][] {{"mp_443", "homemade_shotgun", "glock_18"}, {"ak_47", "sks", "m_870"}, {"ak_47", "rpk", "m_79"}, {"svd", "ak_12", "rpg"}, {"rpk", "m_2_hb", "minigun"}},
            "bl_132 tow mle_1934 hpj_11 mk_42", "t_90a sodayo_pick_up_hmg sodayo_pick_up_rocket bmp_2", "mi_28", "");
        s("folk_terra", "赤土の国", new String[][] {{"m_1911", "m_1897", "marlin"}, {"marlin", "hunting_rifle", "k_98"}, {"mk_14", "m_4", "sks"}, {"m_98b", "m_870", "trachelium"}, {"m_60", "minigun", "ntw_20"}},
            "tow mk_42 hpj_11 bl_132 mle_1934", "bradley lav_150 sodayo_pick_up_tow", "ah_6", "");
        s("folk_snow", "北の国", new String[][] {{"mp_443", "mosin_nagant", "m_1911"}, {"mosin_nagant", "sks", "k_98"}, {"ak_12", "ak_47", "svd"}, {"svd", "mosin_nagant", "awm"}, {"rpk", "m_60", "ntw_20"}},
            "mle_1934 bl_132 hpj_11 mk_42 tow", "t_90a bmp_2 plz_05", "mi_28", "");
        s("folk_jungle", "密林の国", new String[][] {{"glock_17", "m_870", "hunting_rifle"}, {"mp_5", "aa_12", "m_79"}, {"m_4", "aa_12", "qbz_95"}, {"m_60", "m_79", "hk_416"}, {"m_60", "minigun", "devotion"}},
            "tow hpj_11 bl_132 mk_42 mle_1934", "lav_150 lav_25 bmp_2", "ah_6", "");
        DARK = s("dark", "闇の国", new String[][] {{"mp_443", "homemade_shotgun"}, {"vector", "mp_5", "ak_47"}, {"ak_47", "sks", "m_79"}, {"rpk", "svd", "aa_12"}, {"rpk", "rpg", "m_60"}},
            "mle_1934 bl_132 hpj_11 tow mk_42", "bmp_2 sodayo_pick_up_hmg t_90a", "mi_28", "ravager ravager cave_spider");
        s("dark_ash", "灰の国", new String[][] {{"glock_18", "homemade_shotgun"}, {"ak_47", "m_870"}, {"ak_47", "rpk", "m_79"}, {"aa_12", "rpg", "ak_12"}, {"minigun", "rpg", "rpk"}},
            "bl_132 tow hpj_11 mle_1934 mk_42", "sodayo_pick_up_rocket sodayo_pick_up_hmg t_90a", "mi_28", "hoglin ravager hoglin");
        s("dark_ice", "氷の国", new String[][] {{"mp_443", "mosin_nagant"}, {"mosin_nagant", "sks"}, {"ak_12", "svd"}, {"svd", "rpk", "awm"}, {"ntw_20", "rpk", "m_60"}},
            "mk_42 mle_1934 hpj_11 bl_132 tow", "t_90a bmp_2 lav_150", "mi_28", "polar_bear ravager polar_bear");
    }

    boolean dark() {
        return this.id.startsWith("dark");
    }

    static Style of(Realm r) {
        Style s = ALL.get(r.style);
        return s != null && s.dark() == r.dark ? s : r.dark ? DARK : FOLK;
    }

    /** What the land there would make of them. Where it leaves the choice, one country is not as the next. */
    static String at(ServerLevel l, BlockPos p, boolean dark, java.util.UUID id) {
        Holder<Biome> b = l.getBiome(p);
        String n = b.unwrapKey().map(k -> k.location().getPath()).orElse("");
        boolean cold = b.is(BiomeTags.HAS_IGLOO) || b.is(BiomeTags.IS_TAIGA) || n.contains("snow") || n.contains("frozen") || n.contains("ice") || n.contains("taiga") || n.contains("grove") || b.value().getBaseTemperature() < 0.2F;
        boolean sand = b.is(BiomeTags.HAS_DESERT_PYRAMID) || n.contains("desert") || n.contains("dune");
        boolean red = b.is(BiomeTags.IS_BADLANDS) || b.is(BiomeTags.IS_SAVANNA) || n.contains("mesa") || n.contains("canyon") || n.contains("steppe");
        if (dark) {
            return cold ? "dark_ice" : sand || red || n.contains("volcan") || n.contains("basalt") ? "dark_ash" : "dark";
        }
        if (cold) {
            return "folk_snow";
        }
        if (sand) {
            return "folk_sand";
        }
        if (red) {
            return "folk_terra";
        }
        if (b.is(BiomeTags.IS_JUNGLE) && !n.contains("bamboo") || n.contains("swamp") || n.contains("mangrove") || n.contains("marsh") || n.contains("rainforest")) {
            return "folk_jungle";
        }
        if (n.contains("bamboo") || n.contains("meadow") || n.contains("peaks") || n.contains("cliff")) {
            return "folk_kara";
        }
        if (n.contains("cherry") || n.contains("blossom") || n.contains("sakura") || n.contains("maple")) {
            return Math.floorMod(id.hashCode(), 2) == 0 ? "folk_heian" : "folk_wa";
        }
        return List.of("folk", "folk_wa", "folk_kara", "folk_heian", "folk", "folk_wa", "folk_kara", "folk_heian", "folk").get(Math.floorMod(id.hashCode(), 9));
    }

    String[] tier(int t) {
        return this.guns[Math.max(0, Math.min(this.guns.length - 1, t))];
    }
}
