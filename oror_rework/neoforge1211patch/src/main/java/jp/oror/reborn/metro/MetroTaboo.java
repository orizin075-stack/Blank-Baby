package jp.oror.reborn.metro;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.waza.WazaEngine;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.ProjectileImpactEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import org.joml.Vector3f;

/**
 * (r118, chapter 9: TABOO-*) The twenty-four taboos. Three things stand in each great one's hall that nobody may touch; who does all the same (three seconds of sneaking before it, told beforehand what it means) has him in his last
 * wrath, under a rule of its own, and a thing of his own if he wins. Every rule has a way through: devices in the hall (a second's sneaking at them), a moment after his blow, a place to stand; every danger is shown by its shape,
 * a sound and a word before it comes, and no block of the city is touched.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroTaboo {
    /** act: what is done; what: what comes of it; way: how it is got through; device: the word over the hall's devices (none: ""). */
    public record Rule(String id, String boss, String act, String relic, String what, String way, String device, int devices) {
    }

    public static final Map<String, Rule> ALL = new LinkedHashMap<>();

    static {
        rule("em01", "end_mage", "原初虚空典の強奪", "虚空の断章", "八つの影が本体とともに撃つ", "足もとに塵が舞うのが本体。断界標で転移を止める", "断界標", 3);
        rule("em02", "end_mage", "座標核の抜き取り", "星界羅針盤", "重力が裏返り、正面からの弾は返される", "近づくか横から。座標核で重力を戻す", "座標核", 3);
        rule("em03", "end_mage", "異界の亀裂の封を解く", "界裂の刃芯", "三分かけて足場が消えていく", "中央は最後まで残る。速く倒す", "", 0);
        rule("eg01", "end_general", "王殺しの大剣を抜く", "滅城の大剣", "鎧を捨てた将軍が三倍の速さになる", "壁ぎわで突進をよけると、剣が壁に刺さる", "", 0);
        rule("eg02", "end_general", "血誓碑を砕く", "戦鬼の籠手", "近衛が尽きず、将軍は傷をふさぐ", "軍旗と門を止めると、二十秒援軍が来ない", "軍旗", 3);
        rule("eg03", "end_general", "紫雷の炉を引き抜く", "紫雷の心臓", "打たれるたびに雷がたまり、百で落ちる", "絶縁柱のそばで雷が抜ける", "絶縁柱", 4);
        rule("ek01", "end_king", "偽王の冠をかぶる", "簒奪者の王冠", "王が真の姿になり、臣下の幻も現れる", "幻は一人ずつ。先に倒す", "", 0);
        rule("ek02", "end_king", "始祖の逆鱗を剥ぐ", "始祖の黒鱗", "一撃ごとに命の割合と鎧の耐久を削る", "よけて、背と横から攻めると深く入る", "", 0);
        rule("ek03", "end_king", "虚空の玉座を壊す", "王剣・黎明", "床が区画ごとに奈落へ変わる", "光る区画から離れる。上昇流で逃げられる", "上昇流", 4);
        rule("pm01", "hell_mage", "三連炉心の安全弁を壊す", "太陽の心臓", "耐火の効かない熱が毎秒身を焼く", "冷却床で涼む。三つとも動かすと炉が止まる。金の防具も熱をしのぐ", "冷却弁", 3);
        rule("pm02", "hell_mage", "禁制の賢者釜を倒す", "不死鳥の聖杯", "倒れても三度、全快して立ち上がる", "立つたびに速く重くなる。最後まで気を抜かない", "", 0);
        rule("pm03", "hell_mage", "地脈の溶岩の栓を抜く", "紅蓮の戦鎚", "二分で溶岩の気が天井まで上がる", "排熱弁で下げる。高い所へ", "排熱弁", 4);
        rule("pg01", "hell_general", "未調整の金鎚を奪う", "破界の黄金鎚", "盾は砕け、十倍の力で飛ばされる", "突進を柱や壁に当てさせると、よろめく", "", 0);
        rule("pg02", "hell_general", "闘技場の溶岩水門を開く", "王家の黄金杯", "外側から灼熱が迫り、中央だけが残る", "堰を閉じると押し返せる", "堰", 4);
        rule("pg03", "hell_general", "狂戦士の秘薬樽を割る", "狂戦士の腕輪", "傷つくほど強くなり、何にもひるまない", "三割を切ってからが勝負。距離を取って削りきる", "", 0);
        rule("pk01", "hell_king", "中央国庫の黄金錠を壊す", "尽きざる黄金嚢", "兵が尽きず、王は金の林檎をかじる", "召集の鐘を止める。かじる所を打つと吐き出す", "召集の鐘", 3);
        rule("pk02", "hell_king", "王笏の予備の宝玉を抜く", "覇王の宝玉", "王ひとりが将軍を超え、強化はすべて消される", "薬に頼らず、技のあとの隙を打つ", "", 0);
        rule("pk03", "hell_king", "古代契約炉に血を捧げる", "真紅の王鎧", "王と四人の近衛の命がつながる", "四人を五秒のうちに倒すか、契約炉を三つ切る", "契約炉", 3);
        rule("gk01", "luck_king", "マスタークラウンを奪う", "黒金の無限クラウン", "攻撃を読んでよけ、打ち返してくる", "技を出したあとの隙は読めない", "", 0);
        rule("gk02", "luck_king", "命の天秤の卓につく", "天運の権利書", "打たれるたび、破った人の金（最大64個）が王の命になる", "金を持たずに挑めば取られない", "", 0);
        rule("gk03", "luck_king", "禁制の測定器をつける", "神眼のモノクル", "十二秒ごとに全域へ札が降り、傷も治らない", "三つの安全な輪に入る", "", 0);
        rule("mg01", "luck_mad", "心臓のルーレットの針を抜く", "混沌の聖杯", "八秒ごとに運命が回る。怪人にも当たる", "出目の予告を見てよける", "", 0);
        rule("mg02", "luck_mad", "悪魔の白紙契約に名を書く", "運命歪曲のダイス", "百八十秒の賭け。賽が互いの命を削る", "時間切れまでに半分を切らせれば勝ち", "", 0);
        rule("mg03", "luck_mad", "深淵のスロットを力ずくで回す", "破戒の王冠", "怪人が三人に分かれる。三人とも本物", "まとめて巻き込むか、一人ずつ倒す", "", 0);
    }

    /** How each fights when no taboo is broken (GM-*): of the same make, but nothing of it is past bearing. */
    public static final Map<String, Rule> MANNERS = new LinkedHashMap<>();

    static {
        manner("end_mage", "三つの座標核が、大魔導士の力を支えている", "核を止めると技が弱まる（40秒）。転移して着いた一瞬が隙", "座標核", 3);
        manner("end_general", "一騎打ち。援軍は来ない", "始まりにしゃがんで礼をすると、礼が返る。隠れ続けると背後に来る", "", 0);
        manner("end_king", "形が変わるたび、障壁をまとう", "三本の共鳴柱を鳴らすと、障壁が割れてよろめく", "共鳴柱", 3);
        manner("hell_mage", "三連炉心の熱が、少しずつ体にたまる", "冷却弁のそばで冷める。大魔導士のそばで弁を開くと、炉が爆ぜてよろめく", "冷却弁", 3);
        manner("hell_general", "重い突進。盾兵は二度だけ助けに来る", "突進を柱や壁に当てさせると、大きくよろめく", "", 0);
        manner("hell_king", "近衛が三度まで駆けつける。尽きれば王が前に出る", "軍旗を倒すと、近衛の足並みが乱れる", "軍旗", 2);
        manner("luck_king", "同じ手を続けると読まれる", "武器を持ち替えるか、技のあとの隙を打つ", "", 0);
        manner("luck_mad", "二十秒ごとに運命が回る。誰に当たるかは公平", "出目を見て、輪から離れる", "", 0);
    }

    private static void manner(String boss, String what, String way, String device, int devices) {
        MANNERS.put(boss, new Rule("m_" + boss, boss, "", "", what, way, device, devices));
    }

    private static void rule(String id, String boss, String act, String relic, String what, String way, String device, int devices) {
        ALL.put(id, new Rule(id, boss, act, relic, what, way, device, devices));
    }

    static List<Rule> of(MetroBoss.Who w) {
        return ALL.values().stream().filter(r -> r.boss.equals(w.id())).toList();
    }

    static final class Device {
        final BlockPos at;
        long ready;
        boolean spent;

        Device(BlockPos at) {
            this.at = at;
        }
    }

    static final class Fight {
        final Rule r;
        final MetroBoss b;
        final ServerLevel l;
        final int[] h;
        final UUID by;
        int age, worked, lives, taken;
        long quiet, stuck, warned;
        double reach, max;
        Vec3 mark = Vec3.ZERO;
        int face;
        final List<Device> devices = new ArrayList<>();
        final List<Entity> shown = new ArrayList<>(), bodies = new ArrayList<>();
        final List<Vec3> circles = new ArrayList<>();
        final Map<UUID, Float> charge = new HashMap<>();
        final boolean[] gone = new boolean[8];
        Entity sheet;

        Fight(Rule r, MetroBoss b, ServerLevel l, int[] h, UUID by) {
            this.r = r;
            this.b = b;
            this.l = l;
            this.h = h;
            this.by = by;
            this.max = Math.min(h[3], h[4]);
            this.reach = this.max;
        }

        boolean quiet() {
            return this.quiet > this.l.getGameTime();
        }
    }

    static final Map<UUID, Fight> FIGHTS = new HashMap<>();
    /** The three things of a hall, as they are shown while somebody is near: by the great one's name. */
    private static final Map<String, List<BlockPos>> PLACES = new HashMap<>();
    private static final Map<String, List<Entity>> THINGS = new HashMap<>();
    private static final Map<UUID, Integer> ASKED = new HashMap<>();
    /** (the checks) One tagged oror_metro_foe counts as a player. */
    static boolean trial;
    static final String SHOWN = "oror_metro_show";
    private static final float[][] HUE = {{.75F, .4F, 1F}, {1F, .45F, .1F}, {1F, .82F, .25F}};

    private MetroTaboo() {
    }

    // ---- the things, before they are touched

    /** Free floor in the hall, that way from its middle. */
    static BlockPos spot(ServerLevel l, int[] h, double turn, double part) {
        for (int k = 0; k < 40; k++) {
            double a = turn + (k % 5 - 2) * .06, r = Math.min(h[3], h[4]) * (part - (k / 5) * .07);
            int x = h[0] + (int) Math.round(Math.cos(a) * r), z = h[2] + (int) Math.round(Math.sin(a) * r);
            for (int y = h[1] + 3; y >= h[1] - 3; y--) {
                BlockPos p = new BlockPos(x, y, z);
                if (l.getBlockState(p.below()).isFaceSturdy(l, p.below(), net.minecraft.core.Direction.UP) && clear(l, p)) {
                    return p;
                }
            }
        }
        return new BlockPos(h[0], h[1], h[2]);
    }

    private static boolean clear(ServerLevel l, BlockPos p) {
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, 0, -1), p.offset(1, 3, 1))) {
            if (!l.getBlockState(q).getCollisionShape(l, q).isEmpty() || !l.getFluidState(q).isEmpty()) {
                return false;
            }
        }
        return true;
    }

    static List<BlockPos> places(ServerLevel l, MetroBoss.Who w, int[] h) {
        return PLACES.computeIfAbsent(w.id(), k -> {
            List<BlockPos> q = new ArrayList<>();
            for (int i = 0; i < 3; i++) {
                q.add(spot(l, h, Math.PI / 2 + (i - 1) * 1.25, .72));
            }
            return q;
        });
    }

    static Entity show(ServerLevel l, String snbt, double x, double y, double z) {
        try {
            CompoundTag t = TagParser.parseTag(snbt);
            Entity e = EntityType.loadEntityRecursive(t, l, q -> {
                q.moveTo(x, y, z, 0, 0);
                return q;
            });
            if (e != null) {
                e.addTag(SHOWN);
                l.addFreshEntity(e);
            }
            return e;
        } catch (CommandSyntaxException ex) {
            throw new IllegalStateException(snbt, ex);
        }
    }

    static String text(String s, float size) {
        String j = Component.Serializer.toJson(Component.literal(s), net.minecraft.core.RegistryAccess.EMPTY).replace("\\", "\\\\").replace("'", "\\'");
        return String.format(Locale.ROOT, "{id:\"minecraft:text_display\",text:'%s',alignment:\"center\",billboard:\"center\",background:1610612736,view_range:1.2f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[%.2ff,%.2ff,%.2ff]}}", j, size, size, size);
    }

    static String block(String name, float x, float y, float z, float w, float t, float d, float range) {
        return String.format(Locale.ROOT, "{id:\"minecraft:block_display\",block_state:{Name:\"minecraft:%s\"},view_range:%.1ff,teleport_duration:20,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[%.3ff,%.3ff,%.3ff],scale:[%.3ff,%.3ff,%.3ff]}}", name, range, x, y, z, w, t, d);
    }

    /** Every half second for each great one's hall with a player in it. */
    static void things(ServerLevel l, MetroBoss.Who w, int[] h, List<ServerPlayer> near) {
        boolean busy = MetroFight.there(l, w, h) != null;
        List<Entity> have = THINGS.computeIfAbsent(w.id(), k -> new ArrayList<>());
        have.removeIf(Entity::isRemoved);
        if (near.isEmpty() || busy) {
            have.forEach(Entity::discard);
            have.clear();
            return;
        }
        List<Rule> rules = of(w);
        List<BlockPos> at = places(l, w, h);
        long now = l.getGameTime();
        if (have.isEmpty()) {
            for (int i = 0; i < rules.size(); i++) {
                BlockPos p = at.get(i);
                Rule r = rules.get(i);
                String foot = w.city() == Metro.PURGATORY ? "polished_blackstone" : w.city() == Metro.TERMINUS ? "purpur_block" : "smooth_quartz", cap = w.city() == Metro.PURGATORY ? "gold_block" : w.city() == Metro.TERMINUS ? "end_stone_bricks" : "gold_block";
                have.add(show(l, block(foot, -.5F, 0, -.5F, 1, .25F, 1, 1.2F), p.getX() + .5, p.getY(), p.getZ() + .5));
                have.add(show(l, block(foot, -.3F, .25F, -.3F, .6F, .75F, .6F, 1.2F), p.getX() + .5, p.getY(), p.getZ() + .5));
                have.add(show(l, block(cap, -.42F, 1, -.42F, .84F, .16F, .84F, 1.2F), p.getX() + .5, p.getY(), p.getZ() + .5));
                have.add(show(l, String.format(Locale.ROOT, "{id:\"minecraft:item_display\",item:{id:\"oror_supreme_bosses:taboo_%s\",count:1},billboard:\"vertical\",view_range:1.2f,brightness:{sky:15,block:15},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[.9f,.9f,.9f]}}", r.id), p.getX() + .5, p.getY() + 1.75, p.getZ() + .5));
                have.add(show(l, text("§c§l禁忌§r\n§f" + r.act, .7F), p.getX() + .5, p.getY() + 2.5, p.getZ() + .5));
            }
            have.removeIf(java.util.Objects::isNull);
        }
        CompoundTag c = MetroLaw.of(l).file(MetroLife.CITY);
        boolean rests = c.getLong("Down_" + w.id()) > now;
        for (ServerPlayer p : near) {
            for (int i = 0; i < rules.size(); i++) {
                BlockPos q = at.get(i);
                if (p.distanceToSqr(q.getX() + .5, q.getY(), q.getZ() + .5) > 9) {
                    continue;
                }
                Rule r = rules.get(i);
                if (rests || p.isSpectator()) {
                    p.displayClientMessage(Component.literal("§7" + w.name() + "のいない今は、ただの遺物だ"), true);
                } else if (!p.isShiftKeyDown()) {
                    ASKED.remove(p.getUUID());
                    p.displayClientMessage(Component.literal(now / 40 % 2 == 0 ? "§c禁忌《" + r.act + "》§f――" + r.what : "§e" + r.way + "　§7（しゃがみ続けて3秒で破る）"), true);
                } else {
                    int n = ASKED.merge(p.getUUID(), 1, Integer::sum);
                    p.displayClientMessage(Component.literal("§4" + "■".repeat(Math.min(6, n)) + "§8" + "□".repeat(Math.max(0, 6 - n)) + " §c" + r.act), true);
                    l.playSound(null, q, SoundEvents.NOTE_BLOCK_BASEDRUM.value(), SoundSource.HOSTILE, 1.5F, .5F + n * .1F);
                    if (n >= 6) {
                        ASKED.remove(p.getUUID());
                        broken(l, w, h, r, p);
                        return;
                    }
                }
            }
        }
    }

    /** The taboo is broken: he comes, in his last wrath. */
    static Fight broken(ServerLevel l, MetroBoss.Who w, int[] h, Rule r, ServerPlayer p) {
        THINGS.getOrDefault(w.id(), List.of()).forEach(Entity::discard);
        MetroBoss b = MetroFight.call(l, w, h, p);
        if (b == null) {
            return null;
        }
        Fight f = new Fight(r, b, l, h, p == null ? MetroLife.CITY : p.getUUID());
        FIGHTS.put(b.getUUID(), f);
        b.taboo = r.id;
        b.called("〔禁忌〕");
        MetroLaw law = MetroLaw.of(l);
        law.raise(l, 6);
        String who = p == null ? "だれか" : p.getGameProfile().getName();
        for (ServerPlayer q : l.players()) {
            q.sendSystemMessage(Component.literal("§4§l禁忌§r§c　" + who + "が《" + r.act + "》を行った。§7" + w.name() + "の広間とその周りから離れるか、力を合わせよ"));
            if (q.distanceToSqr(b) < 160 * 160) {
                MetroFight.title(q, "§4" + r.act, "§f" + r.way, 10, 70, 20);
            }
        }
        l.playSound(null, b.blockPosition(), SoundEvents.WARDEN_ROAR, SoundSource.HOSTILE, 4F, .6F);
        begin(f);
        return f;
    }

    /** He is called without a taboo: his own manner of fighting. */
    static Fight met(ServerLevel l, MetroBoss.Who w, int[] h, MetroBoss b, ServerPlayer p) {
        Fight f = new Fight(MANNERS.get(w.id()), b, l, h, p == null ? MetroLife.CITY : p.getUUID());
        FIGHTS.put(b.getUUID(), f);
        begin(f);
        return f;
    }

    private static void begin(Fight f) {
        Rule r = f.r;
        ServerLevel l = f.l;
        int[] h = f.h;
        for (int i = 0; i < r.devices; i++) {
            BlockPos at = spot(l, h, i * Math.PI * 2 / r.devices + .45, .5);
            f.devices.add(new Device(at));
            f.shown.add(show(l, block("lodestone", -.35F, 0, -.35F, .7F, .9F, .7F, 1.6F), at.getX() + .5, at.getY(), at.getZ() + .5));
            f.shown.add(show(l, text("§b§l" + r.device + "§r\n§fしゃがんで動かす", .8F), at.getX() + .5, at.getY() + 1.7, at.getZ() + .5));
        }
        start(f);
    }

    // ---- the rules as they begin

    private static void start(Fight f) {
        MetroBoss b = f.b;
        switch (f.r.id) {
            case "eg01" -> {
                b.haste = 1.9;
                b.getAttribute(Attributes.ARMOR).setBaseValue(0);
                b.heft = 1.4F;
            }
            case "ek01" -> {
                b.getAttribute(Attributes.SCALE).setBaseValue(1.35);
                life(b, 3);
                b.heft = 1.3F;
            }
            case "pm02" -> f.lives = 3;
            case "pm03" -> {
                f.reach = -1;
                f.sheet = sheet(f, "orange_stained_glass", -1);
            }
            case "pg01" -> b.heft = 1.5F;
            case "pk02" -> {
                b.heft = 1.6F;
                b.haste = 1.3;
            }
            case "pk03" -> f.lives = 1;
            case "mg03" -> {
                life(b, .5F);
                for (int i = 0; i < 2; i++) {
                    MetroBoss q = MetroBoss.TYPES.get(f.r.boss).create(f.l);
                    q.moveTo(b.getX() + (i * 2 - 1) * 6, b.getY(), b.getZ() + 2, 0, 0);
                    q.restrictTo(new BlockPos(f.h[0], f.h[1], f.h[2]), (int) f.max);
                    life(q, .5F);
                    q.setTarget(b.getTarget());
                    f.l.addFreshEntity(q);
                    f.bodies.add(q);
                }
            }
            default -> {
            }
        }
        b.pace();
    }

    private static void life(MetroBoss b, float by) {
        b.getAttribute(Attributes.MAX_HEALTH).setBaseValue(b.who.life() * by);
        b.setHealth(b.getMaxHealth());
    }

    private static Entity sheet(Fight f, String name, double up) {
        float r = (float) f.max * 1.4F;
        Entity e = show(f.l, block(name, -r, 0, -r, r * 2, .05F, r * 2, 6), f.h[0] + .5, f.h[1] + up, f.h[2] + .5);
        f.shown.add(e);
        return e;
    }

    // ---- the fight

    static List<LivingEntity> foes(Fight f) {
        List<LivingEntity> q = new ArrayList<>();
        for (ServerPlayer p : f.l.players()) {
            if (p.isAlive() && !p.isCreative() && !p.isSpectator() && at(f, p.position()) < f.max * 1.45 && Math.abs(p.getY() - f.h[1]) < f.h[5]) {
                q.add(p);
            }
        }
        if (f.b.told || trial) {
            q.addAll(f.l.getEntitiesOfClass(Mob.class, new AABB(f.h[0] - f.max, f.h[1] - 8, f.h[2] - f.max, f.h[0] + f.max, f.h[1] + 40, f.h[2] + f.max), m -> m.getTags().contains("oror_metro_foe")));
        }
        return q;
    }

    private static double at(Fight f, Vec3 p) {
        return Math.hypot(p.x - f.h[0] - .5, p.z - f.h[2] - .5);
    }

    private static void say(Fight f, String s, SoundEvent e, float pitch) {
        for (LivingEntity p : foes(f)) {
            if (p instanceof ServerPlayer q) {
                q.displayClientMessage(Component.literal(s), true);
                f.warned = f.l.getGameTime() + 50;
            }
        }
        f.l.playSound(null, f.b.blockPosition(), e, SoundSource.HOSTILE, 3F, pitch);
    }

    private static void dust(Fight f, float[] c, float size, double x, double y, double z, int n, double wide) {
        f.l.sendParticles(new DustParticleOptions(new Vector3f(c[0], c[1], c[2]), size), x, y, z, n, wide, .05, wide, 0);
    }

    private static void ring(Fight f, double x, double y, double z, double r, float[] c) {
        int n = Math.max(12, (int) (r * 2.2));
        for (int i = 0; i < n; i++) {
            double a = i * Math.PI * 2 / n + f.age * .01;
            dust(f, c, 1.8F, x + Math.cos(a) * r, y + .15, z + Math.sin(a) * r, 1, 0);
        }
    }

    private static void harm(Fight f, LivingEntity p, float a) {
        p.invulnerableTime = 0;
        p.hurt(f.l.damageSources().indirectMagic(f.b, f.b), a);
    }

    /** Every tick of his while a taboo is broken. */
    static void tick(MetroBoss b) {
        Fight f = FIGHTS.get(b.getUUID());
        if (f == null) {
            return;
        }
        f.age++;
        long now = f.l.getGameTime();
        List<LivingEntity> foes = f.age % 5 == 0 || f.age % 20 == 1 ? foes(f) : List.of();
        if (f.age % 5 == 0) {
            devices(f, foes, now);
        }
        float[] hue = HUE[b.who.city().ordinal()];
        double x0 = f.h[0] + .5, y0 = f.h[1], z0 = f.h[2] + .5;
        LivingEntity t = b.getTarget();
        switch (f.r.id) {
            case "em01" -> {
                if (f.age % 4 == 0) {                                       // his own feet stir the dust; theirs do not
                    f.l.sendParticles(ParticleTypes.WHITE_ASH, b.getX(), b.getY() + .1, b.getZ(), 6, .4, .05, .4, .01);
                    dust(f, new float[] {.95F, .92F, .8F}, 1.2F, b.getX(), b.getY() + .1, b.getZ(), 3, .4);
                }
                if (f.age % 200 == 10) {
                    shades(f);
                }
                mirror(f, t);
                if (!f.quiet() && f.age % 70 == 0 && t != null && WazaEngine.current(b) == null) {
                    double a = b.getRandom().nextDouble() * Math.PI * 2, r = 7 + b.getRandom().nextInt(6);
                    BlockPos to = BlockPos.containing(t.getX() + Math.cos(a) * r, f.h[1], t.getZ() + Math.sin(a) * r);
                    if (at(f, to.getCenter()) < f.max * .85 && clear(f.l, to)) {
                        b.teleportTo(to.getX() + .5, to.getY(), to.getZ() + .5);
                        f.l.playSound(null, to, SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.2F, 1.1F);
                    }
                }
            }
            case "em02" -> {
                int q = f.age % 200;
                if (!f.quiet() && q == 140) {
                    say(f, "§d重力が裏返る……！ §f2秒後、宙へ", SoundEvents.BEACON_DEACTIVATE, .7F);
                } else if (!f.quiet() && q == 180) {
                    for (LivingEntity p : foes(f)) {
                        p.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 26, 5, false, false));
                    }
                    f.l.playSound(null, b.blockPosition(), SoundEvents.ILLUSIONER_CAST_SPELL, SoundSource.HOSTILE, 3F, .5F);
                } else if (q == 10) {
                    foes(f).forEach(p -> p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 30, 0, false, false)));
                }
                if (f.age % 6 == 0) {                                       // the mirror before him
                    Vec3 v = b.getLookAngle().multiply(1, 0, 1).normalize();
                    for (int i = -3; i <= 3; i++) {
                        dust(f, new float[] {.5F, .8F, 1F}, 1.4F, b.getX() + v.x * 1.8 - v.z * i * .5, b.getY() + 1.6, b.getZ() + v.z * 1.8 + v.x * i * .5, 2, .1);
                    }
                }
            }
            case "em03" -> {
                f.reach = Math.max(8, f.max - (f.max - 8) * f.age / 3600.0);
                shrink(f, foes, new float[] {.35F, .1F, .6F}, 4);
            }
            case "eg01" -> wall(f, "§e大剣が壁に刺さった！ §f今だ", 70);
            case "eg02", "pk01" -> {
                if (!f.quiet() && f.age % 60 == 0 && helpers(f).size() < 8) {
                    Mob g = MetroLife.helper(f.l, b, spot(f.l, f.h, b.getRandom().nextDouble() * 6.28, .8), 1);
                    if (g != null) {
                        g.getPersistentData().putInt(jp.oror.reborn.waza.Casters.SUMMONED_BY, b.getId());
                        g.setTarget(t);
                        f.bodies.add(g);
                    }
                }
                if (f.r.id.equals("eg02") && f.age % 20 == 0) {
                    long n = helpers(f).stream().filter(g -> g.distanceToSqr(b) < 64).count();
                    if (n > 0) {
                        b.heal(b.getMaxHealth() * .004F * Math.min(3, n));
                        f.l.sendParticles(ParticleTypes.HEART, b.getX(), b.getY() + b.getBbHeight(), b.getZ(), (int) n, .5, .2, .5, 0);
                    }
                } else if (f.r.id.equals("pk01")) {
                    int q = f.age % 320;
                    if (q == 200) {
                        f.taken = 0;
                        say(f, "§6王が金の林檎を取り出した §f――かじる前に打て（40）", SoundEvents.GENERIC_EAT, .8F);
                    } else if (q == 260 && f.taken < 40) {
                        b.heal(b.getMaxHealth() * .06F);
                        f.l.playSound(null, b.blockPosition(), SoundEvents.PLAYER_BURP, SoundSource.HOSTILE, 2F, .6F);
                    }
                }
            }
            case "eg03" -> {
                if (f.age % 5 == 0) {
                    for (LivingEntity p : foes) {
                        float q = f.charge.getOrDefault(p.getUUID(), 0F);
                        boolean dry = f.devices.stream().anyMatch(d -> p.distanceToSqr(d.at.getCenter()) < 16);
                        q = Math.max(0, q + (dry ? -9 : p.distanceToSqr(b) < 36 ? 1.2F : -.4F));
                        if (q >= 100) {
                            q = 0;
                            harm(f, p, 18);
                            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 3));
                            f.l.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.getX(), p.getY() + 1, p.getZ(), 60, .4, 1, .4, .6);
                            f.l.playSound(null, p.blockPosition(), SoundEvents.TRIDENT_THUNDER.value(), SoundSource.HOSTILE, 2F, 1.4F);
                        }
                        f.charge.put(p.getUUID(), q);
                    }
                }
                if (f.age % 3 == 0) {
                    f.l.sendParticles(ParticleTypes.ELECTRIC_SPARK, b.getX(), b.getY() + 1.6, b.getZ(), 4, .5, 1, .5, .1);
                }
                for (Device d : f.devices) {
                    if (f.age % 10 == 0) {
                        ring(f, d.at.getX() + .5, d.at.getY(), d.at.getZ() + .5, 4, new float[] {.4F, .9F, 1F});
                    }
                }
            }
            case "ek01" -> {
                int n = b.getHealth() < b.getMaxHealth() * .33F ? 2 : b.getHealth() < b.getMaxHealth() * .66F ? 1 : 0;
                if (n > f.worked && f.bodies.stream().noneMatch(Entity::isAlive)) {
                    f.worked = n;
                    MetroBoss q = MetroBoss.TYPES.get(n == 1 ? "end_mage" : "end_general").create(f.l);
                    BlockPos p = spot(f.l, f.h, b.getRandom().nextDouble() * 6.28, .5);
                    q.moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, 0, 0);
                    q.restrictTo(new BlockPos(f.h[0], f.h[1], f.h[2]), (int) f.max);
                    life(q, .3F);
                    q.phantom = true;
                    q.called("の幻");
                    q.setTarget(t);
                    f.l.addFreshEntity(q);
                    f.bodies.add(q);
                    say(f, "§d" + q.who.name() + "の幻が、王のもとに立った", SoundEvents.EVOKER_PREPARE_SUMMON, .6F);
                }
            }
            case "ek03" -> collapse(f, foes, now, hue);
            case "pm01" -> {
                if (f.worked >= f.r.devices) {
                    break;
                }
                if (f.age % 20 == 1) {
                    for (LivingEntity p : foes) {
                        boolean cool = f.devices.stream().anyMatch(d -> p.distanceToSqr(d.at.getCenter()) < 25);
                        int gold = 0;
                        if (p instanceof Player q) {
                            for (ItemStack s : q.getInventory().armor) {
                                gold += s.getItem() instanceof net.minecraft.world.item.ArmorItem a && a.getMaterial().is(net.minecraft.world.item.ArmorMaterials.GOLD) ? 1 : 0;
                            }
                        }
                        if (!cool && f.age > 60) {
                            harm(f, p, 2.4F * (1 - .2F * gold));
                        }
                    }
                }
                if (f.age % 10 == 0) {
                    f.devices.forEach(d -> ring(f, d.at.getX() + .5, d.at.getY(), d.at.getZ() + .5, 5, new float[] {.4F, .85F, 1F}));
                    f.l.sendParticles(ParticleTypes.SMALL_FLAME, x0, y0 + 1, z0, 30, f.max * .5, 1.5, f.max * .5, .01);
                }
            }
            case "pm03" -> {
                if (!f.quiet()) {
                    f.reach += f.h[5] / 2400.0;
                }
                if (f.age % 20 == 0 && f.sheet != null) {
                    f.sheet.setPos(x0, y0 + f.reach, z0);
                }
                if (f.age % 10 == 0) {
                    for (LivingEntity p : foes) {
                        if (p.getY() < y0 + f.reach - .3 && f.age > 100) {
                            harm(f, p, 5);
                            p.igniteForSeconds(2);
                        }
                    }
                    f.l.sendParticles(ParticleTypes.LAVA, x0, y0 + Math.max(.2, f.reach), z0, 12, f.max * .5, .1, f.max * .5, 0);
                }
            }
            case "pg01" -> wall(f, "§e鎚が柱に食い込んだ！ §f今だ", 80);
            case "pg02" -> {
                if (!f.quiet()) {
                    f.reach = Math.max(14, f.reach - (f.max - 14) / 1500.0);
                }
                shrink(f, foes, new float[] {1F, .4F, .05F}, 5);
            }
            case "pg03" -> {
                b.heft = 1 + 2 * (1 - b.getHealth() / b.getMaxHealth());
                b.removeAllEffects();
                if (f.age % 4 == 0) {
                    dust(f, new float[] {1F, .1F, .1F}, b.heft, b.getX(), b.getY() + 2, b.getZ(), (int) (b.heft * 3), .6);
                }
            }
            case "pk02" -> {
                int q = f.age % 240;
                if (q == 200) {
                    say(f, "§6王笏が光る §f――2秒後、すべての強化が消える", SoundEvents.BEACON_POWER_SELECT, .6F);
                } else if (q == 0) {
                    for (LivingEntity p : foes(f)) {
                        p.removeAllEffects();
                        f.l.sendParticles(ParticleTypes.ENCHANT, p.getX(), p.getY() + 1, p.getZ(), 30, .4, .8, .4, .5);
                    }
                }
            }
            case "pk03" -> link(f, now, t);
            case "gk03" -> cards(f, now);
            case "m_end_mage" -> b.heft = 1 - .15F * (int) f.devices.stream().filter(d -> d.ready > now).count();
            case "m_end_general" -> {
                if (f.age < 100 && f.age % 5 == 0 && f.lives == 0) {        // the salute, and its answer
                    for (LivingEntity p : foes) {
                        if (p instanceof ServerPlayer q && q.isShiftKeyDown()) {
                            f.lives = 1;
                            WazaEngine.stun(b, 100);
                            MetroLife.credit(f.l, q);
                            say(f, "§d「――礼には、礼を」 §f将軍は一歩退いて構えた（5秒）", SoundEvents.ARMOR_EQUIP_NETHERITE.value(), .7F);
                            break;
                        }
                    }
                }
                if (f.age % 10 == 0 && t != null) {
                    f.face = b.hasLineOfSight(t) ? 0 : f.face + 1;
                    if (f.face >= 16) {
                        f.face = 0;
                        Vec3 v = t.position().subtract(t.getLookAngle().multiply(1, 0, 1).normalize().scale(3));
                        BlockPos to = BlockPos.containing(v.x, t.getY(), v.z);
                        if (at(f, v) < f.max && clear(f.l, to)) {
                            f.l.sendParticles(ParticleTypes.REVERSE_PORTAL, v.x, v.y + 1, v.z, 40, .3, .8, .3, .05);
                            b.teleportTo(v.x, v.y, v.z);
                            WazaEngine.stun(b, 14);                         // (what a leap costs him)
                            f.l.playSound(null, to, SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, 1.6F, .8F);
                        }
                    }
                }
            }
            case "m_end_king" -> {
                if (b.measure() > f.face) {                                 // each new form is veiled
                    f.face = b.measure();
                    f.lives = 1;
                    f.worked = 0;
                    f.devices.forEach(d -> {
                        d.spent = false;
                        d.ready = 0;
                    });
                    say(f, "§d終焉の障壁 §f――三本の共鳴柱を鳴らせ", SoundEvents.BEACON_POWER_SELECT, .5F);
                }
                if (f.lives == 1 && f.age % 6 == 0) {
                    for (int i = 0; i < 18; i++) {
                        double a = i * Math.PI / 9 + f.age * .05;
                        dust(f, new float[] {.8F, .5F, 1F}, 1.6F, b.getX() + Math.cos(a) * 2.6, b.getY() + 2.3 + Math.sin(a * 2) * 1.6, b.getZ() + Math.sin(a) * 2.6, 1, 0);
                    }
                }
            }
            case "m_hell_mage" -> {
                if (f.age % 10 == 0) {
                    for (LivingEntity p : foes) {
                        float q = f.charge.getOrDefault(p.getUUID(), 0F);
                        boolean cool = f.devices.stream().anyMatch(d -> p.distanceToSqr(d.at.getCenter()) < 25);
                        q = Math.max(0, q + (cool ? -14 : 1.4F));
                        if (q >= 100) {
                            q = 60;
                            harm(f, p, 7);
                            p.igniteForSeconds(3);
                        }
                        f.charge.put(p.getUUID(), q);
                    }
                    f.devices.forEach(d -> ring(f, d.at.getX() + .5, d.at.getY(), d.at.getZ() + .5, 5, new float[] {.4F, .85F, 1F}));
                }
            }
            case "m_hell_general" -> {
                wall(f, "§e鎚が柱に食い込んだ！ §f今だ", 70);
                if (b.measure() > f.lives) {
                    f.lives = b.measure();
                    call(f, 2, t);
                }
            }
            case "m_hell_king" -> {
                int part = b.getHealth() < b.getMaxHealth() * .4F ? 3 : b.getHealth() < b.getMaxHealth() * .65F ? 2 : b.getHealth() < b.getMaxHealth() * .9F ? 1 : 0;
                if (part > f.lives) {
                    f.lives++;
                    call(f, 3, t);
                    say(f, "§6近衛、参上！ §f（あと" + (3 - f.lives) + "度）", SoundEvents.RAID_HORN.value(), .8F);
                }
                b.heft = b.getHealth() < b.getMaxHealth() * .25F ? 1.25F : 1;
                if (f.quiet() && f.age % 20 == 0) {
                    helpers(f).forEach(g -> ((LivingEntity) g).addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 2)));
                }
            }
            case "m_luck_mad" -> {
                if (f.age % 400 >= 240) {                                   // (the wheel of the taboo, once in twenty seconds, and never its deadly face)
                    f.face = f.face == 5 ? 1 : f.face;
                    int was = f.age;
                    f.age = f.age % 400 - 240;
                    wheel(f, foes, now);
                    f.age = was;
                }
            }
            case "mg01" -> wheel(f, foes, now);
            case "mg02" -> dice(f, now);
            default -> {
            }
        }
        if (f.age % 10 == 0 && f.warned < now) {
            String s = gauge(f, now);
            for (LivingEntity p : foes) {
                if (p instanceof ServerPlayer q && f.r.id.equals("m_hell_mage") && f.charge.getOrDefault(p.getUUID(), 0F) > 25) {
                    q.displayClientMessage(Component.literal("§c熱 " + bar(f.charge.get(p.getUUID()) / 100) + " §7冷却弁のそばへ"), true);
                } else if (p instanceof ServerPlayer q && !s.isEmpty()) {
                    q.displayClientMessage(Component.literal(f.r.id.equals("eg03") ? "§5雷 §d" + bar(f.charge.getOrDefault(p.getUUID(), 0F) / 100) + " §7" + f.r.way : s), true);
                }
            }
        }
    }

    private static String bar(double part) {
        int n = (int) Math.round(Math.clamp(part, 0, 1) * 12);
        return "▮".repeat(n) + "§8" + "▯".repeat(12 - n);
    }

    private static String gauge(Fight f, long now) {
        return switch (f.r.id) {
            case "em03" -> "§5足場 §d" + bar((f.reach - 8) / (f.max - 8)) + " §f残り" + Math.max(0, 180 - f.age / 20) + "秒";
            case "pm03" -> "§6溶岩の気 §c" + bar(f.reach / f.h[5]) + " §f床から" + Math.max(0, (int) f.reach) + "ブロック" + (f.quiet() ? " §b排熱中" : "");
            case "pg02" -> "§6残る床 §e" + bar((f.reach - 14) / (f.max - 14)) + (f.quiet() ? " §b堰が閉じている" : "");
            case "pm02" -> "§6よみがえり あと§e" + f.lives + "回";
            case "pm01" -> f.worked >= f.r.devices ? "§b炉は止まった" : "§c灼熱 §f冷却弁 " + f.worked + "/" + f.r.devices;
            case "pk03" -> f.lives > 0 ? "§4命の鎖 §f契約炉 " + f.worked + "/" + f.r.devices + "　近衛 " + helpers(f).size() + "人" : "§a命の鎖は切れた";
            case "gk02" -> "§6天秤 §f取られた金 " + TOLL.getOrDefault(f.b.getUUID(), 0) + "/64";
            case "mg02" -> "§5契約 §f残り" + Math.max(0, 180 - f.age / 20) + "秒　怪人の命 " + (int) (f.b.getHealth() / f.b.getMaxHealth() * 100) + "％（50％を切らせれば勝ち）";
            case "mg03" -> "§d怪人 あと" + (1 + f.bodies.stream().filter(Entity::isAlive).count()) + "人";
            case "m_hell_mage", "m_end_king", "m_end_mage", "m_end_general", "m_hell_general", "m_hell_king", "m_luck_king", "m_luck_mad" -> f.age < 300 || f.age % 600 < 60 ? "§f" + (f.age / 60 % 2 == 0 ? f.r.what : "§e" + f.r.way) : f.lives == 1 && f.r.id.equals("m_end_king") ? "§d障壁 §f共鳴柱 " + f.worked + "/3" : "";
            default -> "§c禁忌《" + f.r.act + "》 §7" + f.r.way + (f.quiet() ? "　§b" + f.r.device + "が効いている" : "");
        };
    }

    static List<Entity> helpers(Fight f) {
        f.bodies.removeIf(e -> !e.isAlive());
        return f.bodies;
    }

    private static void call(Fight f, int n, LivingEntity t) {
        for (int i = 0; i < n; i++) {
            Mob g = MetroLife.helper(f.l, f.b, spot(f.l, f.h, i * 2.1 + f.age, .75), 1);
            if (g != null) {
                g.getPersistentData().putInt(jp.oror.reborn.waza.Casters.SUMMONED_BY, f.b.getId());
                g.setTarget(t);
                f.bodies.add(g);
            }
        }
    }

    // ---- the devices

    private static void devices(Fight f, List<LivingEntity> foes, long now) {
        for (Device d : f.devices) {
            if (d.spent || d.ready > now) {
                continue;
            }
            for (LivingEntity p : foes) {
                if (p instanceof ServerPlayer q && q.isShiftKeyDown() && q.distanceToSqr(d.at.getCenter()) < 7) {
                    int n = ASKED.merge(q.getUUID(), 1, Integer::sum);
                    if (n >= 4) {
                        ASKED.remove(q.getUUID());
                        work(f, d, p);
                    }
                    break;
                } else if (p instanceof ServerPlayer q && !q.isShiftKeyDown()) {
                    ASKED.remove(q.getUUID());
                }
            }
        }
    }

    /** A device does its work. */
    static void work(Fight f, Device d, LivingEntity by) {
        long now = f.l.getGameTime();
        d.ready = now + 500;
        String said;
        switch (f.r.id) {
            case "em01" -> {
                f.quiet = now + 160;
                WazaEngine.stun(f.b, 100);
                said = "§b断界標が鳴った §f――8秒、転移できない";
            }
            case "em02" -> {
                f.quiet = now + 400;
                said = "§b座標核が静まった §f――20秒、重力は返らない";
            }
            case "eg02", "pk01" -> {
                f.quiet = now + 400;
                said = "§b" + f.r.device + "が止まった §f――20秒、援軍は来ない";
            }
            case "eg03" -> {
                f.charge.put(by.getUUID(), 0F);
                said = "§b雷が柱へ抜けた";
            }
            case "ek03" -> {
                by.setDeltaMovement(by.getDeltaMovement().x, 1.5, by.getDeltaMovement().z);
                by.hurtMarked = true;
                by.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 160, 0, false, false));
                d.ready = now + 60;
                said = "§b上昇流が体を持ち上げる";
            }
            case "pm01" -> {
                d.spent = true;
                f.worked++;
                said = f.worked >= f.r.devices ? "§b炉心が止まった §f――熱が引いていく" : "§b冷却弁が開いた §f" + f.worked + "/" + f.r.devices;
            }
            case "pm03" -> {
                f.reach = Math.max(-1, f.reach - 9);
                f.quiet = now + 160;
                said = "§b排熱弁が開いた §f――溶岩が下がる";
            }
            case "pg02" -> {
                f.reach = Math.min(f.max, f.reach + 16);
                f.quiet = now + 200;
                said = "§b堰が閉じた §f――灼熱が退く";
            }
            case "pk03" -> {
                d.spent = true;
                f.worked++;
                if (f.worked >= f.r.devices) {
                    f.lives = 0;
                }
                said = f.lives == 0 ? "§b契約炉が割れた §f――命の鎖が切れた" : "§b契約炉を一つ切った §f" + f.worked + "/" + f.r.devices;
            }
            case "m_end_mage" -> {
                d.ready = now + 800;
                said = "§b座標核が止まった §f――大魔導士の技が弱まる";
            }
            case "m_end_king" -> {
                d.spent = true;
                f.worked++;
                if (f.lives == 1 && f.worked >= 3) {
                    f.lives = 0;
                    WazaEngine.stun(f.b, 80);
                    said = "§d障壁が割れた！ §f王がよろめく";
                } else {
                    said = f.lives == 1 ? "§b共鳴柱 " + f.worked + "/3" : "§7柱が低く鳴った（障壁はまだない）";
                    d.spent = f.lives == 1;
                    f.worked = f.lives == 1 ? f.worked : 0;
                }
            }
            case "m_hell_mage" -> {
                f.charge.clear();
                boolean near = f.b.distanceToSqr(d.at.getCenter()) < 81;
                if (near) {
                    WazaEngine.stun(f.b, 90);
                    f.b.setHealth(Math.max(1, f.b.getHealth() - f.b.getMaxHealth() * .03F));
                    f.l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, f.b.getX(), f.b.getY() + 1, f.b.getZ(), 1, 0, 0, 0, 0);
                }
                said = near ? "§6炉が爆ぜた！ §f大魔導士がよろめく" : "§b冷却弁が開いた §f――体の熱が引く";
            }
            case "m_hell_king" -> {
                f.quiet = now + 300;
                said = "§b軍旗が倒れた §f――15秒、近衛の足が鈍る";
            }
            default -> said = "";
        }
        for (int i = 0; i < 40; i++) {
            f.l.sendParticles(ParticleTypes.END_ROD, d.at.getX() + .5, d.at.getY() + i * .15, d.at.getZ() + .5, 1, .15, 0, .15, .02);
        }
        say(f, said, SoundEvents.BEACON_ACTIVATE, 1.3F);
    }

    // ---- the rules, one by one

    /** The safe floor shrinks toward the middle: its edge is a ring of light, beyond it the floor burns. */
    private static void shrink(Fight f, List<LivingEntity> foes, float[] c, float hurts) {
        if (f.age % 5 == 0) {
            ring(f, f.h[0] + .5, f.h[1], f.h[2] + .5, f.reach, c);
            for (int i = 0; i < 24; i++) {
                double a = f.b.getRandom().nextDouble() * Math.PI * 2, r = f.reach + f.b.getRandom().nextDouble() * Math.max(1, f.max - f.reach);
                dust(f, c, 2.4F, f.h[0] + .5 + Math.cos(a) * r, f.h[1] + .2, f.h[2] + .5 + Math.sin(a) * r, 2, .6);
            }
        }
        if (f.age % 10 == 0) {
            for (LivingEntity p : foes) {
                if (at(f, p.position()) > f.reach + .5 && p.getY() < f.h[1] + 6) {
                    harm(f, p, hurts);
                }
            }
        }
    }

    /** His own rush carries him into a wall or a pillar. */
    private static void wall(Fight f, String said, int ticks) {
        MetroBoss b = f.b;
        WazaEngine.Cast c = WazaEngine.current(b);
        long now = f.l.getGameTime();
        if (f.stuck > now || c == null || c.phase != WazaEngine.Phase.ACTIVE) {
            return;
        }
        Vec3 v = b.getLookAngle().multiply(1, 0, 1).normalize();
        BlockPos p = BlockPos.containing(b.getX() + v.x * (b.getBbWidth() * .5 + .9), b.getY() + 1.6, b.getZ() + v.z * (b.getBbWidth() * .5 + .9));
        if (!f.l.getBlockState(p).getCollisionShape(f.l, p).isEmpty() && now > f.stuck + 60) {
            f.stuck = now + ticks;
            WazaEngine.stun(b, ticks);
            f.l.sendParticles(ParticleTypes.CRIT, p.getX() + .5, p.getY() + .5, p.getZ() + .5, 60, .4, .6, .4, .5);
            say(f, said, SoundEvents.ANVIL_LAND, .6F);
        }
    }

    private static void shades(Fight f) {
        helpers(f);
        while (f.bodies.size() < 8) {
            MetroBoss q = MetroBoss.TYPES.get(f.r.boss).create(f.l);
            q.phantom = true;
            q.shade = true;
            q.setNoAi(true);
            q.moveTo(f.b.getX(), f.b.getY(), f.b.getZ(), 0, 0);
            q.setHealth(1);
            f.l.addFreshEntity(q);
            f.bodies.add(q);
        }
    }

    /** The eight stand about his mark as he does, each an eighth and a bit further round, and do what he does. */
    private static void mirror(Fight f, LivingEntity t) {
        if (t == null) {
            return;
        }
        WazaEngine.Cast c = WazaEngine.current(f.b);
        boolean anew = c != null && c.elapsed() <= 1;
        double dx = f.b.getX() - t.getX(), dz = f.b.getZ() - t.getZ();
        for (int i = 0; i < f.bodies.size(); i++) {
            if (!(f.bodies.get(i) instanceof MetroBoss q) || !q.isAlive()) {
                continue;
            }
            double a = (i + 1) * Math.PI * 2 / 9, x = t.getX() + dx * Math.cos(a) - dz * Math.sin(a), z = t.getZ() + dx * Math.sin(a) + dz * Math.cos(a);
            float yaw = (float) (Mth.atan2(t.getZ() - z, t.getX() - x) * Mth.RAD_TO_DEG) - 90;
            q.moveTo(x, f.b.getY(), z, yaw, 0);
            q.setYHeadRot(yaw);
            q.setYBodyRot(yaw);
            q.setTarget(t);
            if (anew) {
                WazaEngine.start(q, c.w, t, true);
            } else {
                WazaEngine.drive(q, false);
            }
        }
    }

    private static int sector(Fight f, Vec3 p) {
        return Math.floorMod((int) Math.floor((Math.atan2(p.z - f.h[2] - .5, p.x - f.h[0] - .5) / Math.PI + 1) * 4), 8);
    }

    private static void collapse(Fight f, List<LivingEntity> foes, long now, float[] hue) {
        int q = f.age % 200;
        if (q == 20) {                                                  // three of the eight; the middle stays
            java.util.Arrays.fill(f.gone, false);
            for (int i = 0; i < 3; i++) {
                f.gone[f.b.getRandom().nextInt(8)] = true;
            }
            say(f, "§5床がきしむ…… §f紫に光る区画は3秒後に落ちる", SoundEvents.DEEPSLATE_BREAK, .5F);
        }
        if (q >= 20 && q < 180 && f.age % 4 == 0) {
            boolean open = q >= 80;
            for (int k = 0; k < 8; k++) {
                if (!f.gone[k]) {
                    continue;
                }
                for (int i = 0; i < 9; i++) {
                    double a = (k + f.b.getRandom().nextDouble()) * Math.PI / 4 - Math.PI, r = 10 + f.b.getRandom().nextDouble() * (f.max - 10), x = f.h[0] + .5 + Math.cos(a) * r, z = f.h[2] + .5 + Math.sin(a) * r;
                    if (open) {
                        f.l.sendParticles(ParticleTypes.REVERSE_PORTAL, x, f.h[1] + .3, z, 10, 1, .4, 1, .02);
                        dust(f, new float[] {.05F, .0F, .1F}, 4F, x, f.h[1] + .2, z, 3, 1.2);
                    } else {
                        dust(f, hue, 2.2F, x, f.h[1] + .2, z, 3, .9);
                    }
                }
            }
        }
        if (q >= 80 && q < 180 && f.age % 10 == 0) {
            for (LivingEntity p : foes) {
                if (f.gone[sector(f, p.position())] && at(f, p.position()) > 10 && p.getY() < f.h[1] + 2.5) {
                    harm(f, p, 7);
                    p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 15, 1, false, false));
                }
            }
        }
    }

    private static void link(Fight f, long now, LivingEntity t) {
        if (f.lives == 0) {
            return;
        }
        int have = helpers(f).size();
        if (have < 4 && f.age == 1) {
            f.stuck = now - 200;
        }
        if (have < 4 && f.age > 1 && have != f.face) {
            f.stuck = f.face == 4 ? now : f.stuck;                      // the first of them has fallen: five seconds
        }
        if (have == 0 && f.age > 40 && now - f.stuck <= 100) {
            f.lives = 0;
            say(f, "§a四人が倒れ、命の鎖が切れた！", SoundEvents.CHAIN_BREAK, .7F);
            return;
        }
        if (have < 4 && now - f.stuck > 100) {
            for (int i = have; i < 4; i++) {
                Mob g = MetroLife.helper(f.l, f.b, spot(f.l, f.h, i * 1.57 + .8, .35), 1);
                if (g != null) {
                    g.getPersistentData().putInt(jp.oror.reborn.waza.Casters.SUMMONED_BY, f.b.getId());
                    g.setGlowingTag(true);
                    g.setTarget(t);
                    f.bodies.add(g);
                }
            }
            have = f.bodies.size();
        }
        f.face = have;
        if (f.age % 8 == 0) {
            for (Entity g : f.bodies) {
                Vec3 v = g.position().subtract(f.b.position());
                for (int i = 0; i < 14; i++) {
                    dust(f, new float[] {.9F, .1F, .15F}, 1F, f.b.getX() + v.x * i / 14, f.b.getY() + 1.4 + v.y * i / 14, f.b.getZ() + v.z * i / 14, 1, 0);
                }
            }
        }
    }

    private static void cards(Fight f, long now) {
        int q = f.age % 240;
        if (q == 160) {
            f.circles.clear();
            for (int i = 0; i < 3; i++) {
                f.circles.add(spot(f.l, f.h, f.b.getRandom().nextDouble() * .8 + i * 2.1, .2 + .15 * i).getBottomCenter());
            }
            say(f, "§e全域に札が降る！ §f4秒以内に、金の輪の中へ", SoundEvents.BOOK_PAGE_TURN, .5F);
        }
        if (q >= 160 && f.age % 4 == 0) {
            f.circles.forEach(c -> {
                ring(f, c.x, c.y, c.z, 3, new float[] {1F, .85F, .2F});
                f.l.sendParticles(ParticleTypes.END_ROD, c.x, c.y + 1.5, c.z, 2, .1, 1.5, .1, 0);
            });
        }
        if (q == 0 && !f.circles.isEmpty()) {
            for (LivingEntity p : foes(f)) {
                if (f.circles.stream().noneMatch(c -> Math.hypot(p.getX() - c.x, p.getZ() - c.z) < 3.4)) {
                    harm(f, p, Math.max(12, p.getMaxHealth() * .5F));
                }
            }
            f.l.sendParticles(new net.minecraft.core.particles.ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.PAPER)), f.h[0], f.h[1] + 6, f.h[2], 300, f.max * .4, 4, f.max * .4, .1);
            f.l.playSound(null, f.b.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.HOSTILE, 4F, .5F);
        }
    }

    private static final String[] FATE = {"§c怪人の刃", "§6爆ぜる足もと", "§a怪人が痛む", "§b祝福", "§a怪人が大きく痛む", "§4致命の一撃"};

    private static void wheel(Fight f, List<LivingEntity> foes, long now) {
        int q = f.age % 160;
        if (q < 100 && q >= 60 && f.age % 4 == 0) {
            f.l.playSound(null, f.b.blockPosition(), SoundEvents.NOTE_BLOCK_HAT.value(), SoundSource.HOSTILE, 2F, 1.6F);
            for (LivingEntity p : foes(f)) {
                if (p instanceof ServerPlayer s) {
                    s.displayClientMessage(Component.literal("§d運命の輪　" + FATE[f.b.getRandom().nextInt(6)]), true);
                    f.warned = now + 20;
                }
            }
        } else if (q == 100) {
            int r = f.b.getRandom().nextInt(100);
            f.face = r < 25 ? 0 : r < 50 ? 1 : r < 72 ? 2 : r < 85 ? 3 : r < 90 ? 4 : 5;
            say(f, "§d出目　" + FATE[f.face] + (f.face == 5 ? " §f――2秒、赤い輪の外へ！" : f.face == 1 ? " §f――動け！" : ""), SoundEvents.NOTE_BLOCK_BELL.value(), f.face == 5 ? .5F : 1.2F);
            LivingEntity t = f.b.getTarget();
            f.mark = t == null ? f.b.position() : t.position();
        } else if (q > 100 && q < 140 && f.age % 4 == 0 && (f.face == 5 || f.face == 1)) {
            ring(f, f.mark.x, f.mark.y, f.mark.z, f.face == 5 ? 7 : 4, new float[] {1F, .05F, .05F});
        } else if (q == 140) {
            switch (f.face) {
                case 0 -> f.b.heft = 1.5F;
                case 1, 5 -> {
                    double r = f.face == 5 ? 7 : 4;
                    f.l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, f.mark.x, f.mark.y + .5, f.mark.z, f.face == 5 ? 4 : 1, 1, .3, 1, 0);
                    f.l.playSound(null, BlockPos.containing(f.mark), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 3F, .7F);
                    for (LivingEntity p : foes(f)) {
                        if (Math.hypot(p.getX() - f.mark.x, p.getZ() - f.mark.z) < r && Math.abs(p.getY() - f.mark.y) < 5) {
                            harm(f, p, f.face == 5 ? p.getMaxHealth() * .85F : 12);
                        }
                    }
                }
                case 2, 4 -> self(f, f.face == 4 ? .1F : .04F);
                default -> foes(f).forEach(p -> {
                    p.heal(p.getMaxHealth() * .4F);
                    p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 200, 1));
                });
            }
        } else if (q == 20) {
            f.b.heft = 1;
        }
    }

    /** His own luck strikes him: it never kills him. */
    private static void self(Fight f, float part) {
        f.b.setHealth(Math.max(1, f.b.getHealth() - f.b.getMaxHealth() * part));
        f.l.sendParticles(ParticleTypes.DAMAGE_INDICATOR, f.b.getX(), f.b.getY() + 2, f.b.getZ(), 24, .5, .6, .5, .2);
        f.l.playSound(null, f.b.blockPosition(), SoundEvents.PLAYER_HURT, SoundSource.HOSTILE, 2F, .7F);
    }

    private static void dice(Fight f, long now) {
        if (f.age >= 3600) {                                            // the paper is up
            if (f.b.getHealth() < f.b.getMaxHealth() * .5F) {
                say(f, "§a契約満了――あなたの勝ち", SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, 1F);
                f.b.setHealth(1);
                LivingEntity p = foes(f).stream().findFirst().orElse(null);
                f.b.hurt(p instanceof Player q ? f.l.damageSources().playerAttack(q) : f.l.damageSources().genericKill(), 1.0E9F);
            } else {
                say(f, "§7契約満了――怪人は笑って去った", SoundEvents.WITCH_CELEBRATE, .7F);
                f.b.discard();
            }
            return;
        }
        int q = f.age % 200;
        if (q == 120) {
            f.face = 1 + f.b.getRandom().nextInt(6);
            LivingEntity t = f.b.getTarget();
            f.mark = t == null ? f.b.position() : t.position();
            say(f, "§d賽は§l" + f.face + "§r　" + (f.face < 3 ? "§c狙われた足もとから離れろ" : f.face < 5 ? "§7何も起きない" : "§a怪人の番だ"), SoundEvents.BONE_BLOCK_HIT, 1.4F);
        } else if (q > 120 && q < 170 && f.age % 4 == 0 && f.face < 3) {
            ring(f, f.mark.x, f.mark.y, f.mark.z, 5, new float[] {1F, .05F, .05F});
        } else if (q == 170) {
            if (f.face < 3) {
                f.l.sendParticles(ParticleTypes.EXPLOSION_EMITTER, f.mark.x, f.mark.y + .5, f.mark.z, 2, 1, .3, 1, 0);
                f.l.playSound(null, BlockPos.containing(f.mark), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 3F, .8F);
                for (LivingEntity p : foes(f)) {
                    if (Math.hypot(p.getX() - f.mark.x, p.getZ() - f.mark.z) < 5 && Math.abs(p.getY() - f.mark.y) < 5) {
                        harm(f, p, p.getMaxHealth() * .7F);
                    }
                }
            } else if (f.face > 4) {
                self(f, .05F);
            }
        }
    }

    // ---- what is dealt and taken

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void harmed(LivingIncomingDamageEvent e) {
        LivingEntity v = e.getEntity();
        if (v.level().isClientSide || FIGHTS.isEmpty()) {
            return;
        }
        Fight f = FIGHTS.get(v.getUUID());
        if (f != null) {                                                // he is struck
            MetroBoss b = f.b;
            Entity by = e.getSource().getEntity();
            long now = f.l.getGameTime();
            f.taken += f.r.id.equals("m_luck_king") ? 0 : (int) e.getAmount();
            switch (f.r.id) {
                case "eg01", "pg01" -> {
                    if (f.stuck > now) {
                        e.setAmount(e.getAmount() * 2);
                    }
                }
                case "ek02" -> {
                    if (by != null && b.getLookAngle().multiply(1, 0, 1).normalize().dot(by.position().subtract(b.position()).multiply(1, 0, 1).normalize()) < .35) {
                        e.setAmount(e.getAmount() * 1.8F);
                        f.l.sendParticles(ParticleTypes.CRIT, b.getX(), b.getY() + 2, b.getZ(), 12, .5, .8, .5, .3);
                    }
                }
                case "pk03" -> {
                    if (f.lives > 0) {
                        e.setAmount(e.getAmount() * .15F);
                    }
                }
                case "m_end_king" -> {
                    if (f.lives == 1) {
                        e.setAmount(e.getAmount() * .1F);
                    }
                }
                case "m_luck_king" -> {                                 // four blows on end with the same thing, and he knows the fifth
                    if (by instanceof LivingEntity a) {
                        int with = net.minecraft.world.item.Item.getId(a.getMainHandItem().getItem());
                        f.taken = with == f.face ? f.taken + 1 : 0;
                        f.face = with;
                        WazaEngine.Cast c = WazaEngine.current(b);
                        if (f.taken > 4 && (c == null || c.phase != WazaEngine.Phase.RECOVERY) && b.getRandom().nextFloat() < .6F) {
                            e.setCanceled(true);
                            Vec3 d = a.position().subtract(b.position()).multiply(1, 0, 1).normalize();
                            b.setDeltaMovement(-d.z * .8, .1, d.x * .8);
                            if (now > f.stuck && a instanceof ServerPlayer q) {
                                f.stuck = now + 60;
                                f.warned = now + 40;
                                q.displayClientMessage(Component.literal("§6「その手は、もう見た」 §7――武器を替えろ"), true);
                            }
                        }
                    }
                }
                case "gk01" -> {
                    WazaEngine.Cast c = WazaEngine.current(b);
                    boolean open = c != null && c.phase == WazaEngine.Phase.RECOVERY;
                    if (!open && by instanceof LivingEntity a && b.getRandom().nextFloat() < .45F) {
                        e.setCanceled(true);
                        Vec3 d = a.position().subtract(b.position()).multiply(1, 0, 1).normalize();
                        b.setDeltaMovement(-d.z * .9, .15, d.x * .9);
                        f.l.sendParticles(ParticleTypes.CLOUD, b.getX(), b.getY() + 1, b.getZ(), 8, .3, .5, .3, .02);
                        if (a.distanceToSqr(b) < 20 && now > f.stuck) {
                            f.stuck = now + 30;
                            a.hurt(f.l.damageSources().mobAttack(b), 9);
                        }
                    }
                }
                default -> {
                }
            }
            return;
        }
        if (!(e.getSource().getEntity() instanceof MetroBoss b) || !b.foe(v)) {
            return;
        }
        f = FIGHTS.get(b.getUUID());
        if (f == null) {
            return;
        }
        switch (f.r.id) {                                               // he strikes
            case "eg03" -> {
                f.charge.merge(v.getUUID(), 22F, Float::sum);
                unguard(v);
            }
            case "ek02" -> {
                e.setAmount(e.getAmount() + v.getMaxHealth() * .12F);
                for (EquipmentSlot s : EquipmentSlot.values()) {
                    if (s.isArmor() && !v.getItemBySlot(s).isEmpty()) {
                        v.getItemBySlot(s).hurtAndBreak(12, v, s);
                    }
                }
            }
            case "pg01" -> {
                unguard(v);
                Vec3 d = v.position().subtract(b.position()).multiply(1, 0, 1).normalize();
                v.setDeltaMovement(d.x * 2.6, .7, d.z * 2.6);
                v.hurtMarked = true;
            }
            case "gk02" -> {
                if (v instanceof ServerPlayer p && p.getUUID().equals(f.by)) {
                    toll(f, p);
                }
            }
            default -> {
            }
        }
    }

    private static void unguard(LivingEntity v) {
        if (v.isBlocking() && v instanceof Player p) {
            p.disableShield();
            p.stopUsingItem();
        }
    }

    private static final Map<UUID, Integer> TOLL = new HashMap<>();

    /** The scales: four pieces of gold of his who sat down at them, never more than sixty-four in all; what he wins back is twice that. */
    private static void toll(Fight f, ServerPlayer p) {
        int paid = TOLL.getOrDefault(f.b.getUUID(), 0), n = Math.min(4, 64 - paid);
        for (ItemStack s : p.getInventory().items) {
            if (n > 0 && s.is(Items.GOLD_INGOT)) {
                int k = Math.min(n, s.getCount());
                s.shrink(k);
                n -= k;
                paid += k;
                f.b.heal(f.b.getMaxHealth() * .003F * k);
            }
        }
        TOLL.put(f.b.getUUID(), paid);
    }

    @SubscribeEvent
    public static void impact(ProjectileImpactEvent e) {
        if (FIGHTS.isEmpty() || !(e.getRayTraceResult() instanceof EntityHitResult r) || !(r.getEntity() instanceof MetroBoss b)) {
            return;
        }
        Fight f = FIGHTS.get(b.getUUID());
        Projectile p = e.getProjectile();
        if (f == null || !f.r.id.equals("em02") || p.getOwner() == b || b.getRandom().nextFloat() > .7F) {
            return;
        }
        Vec3 v = p.getDeltaMovement();
        if (b.getLookAngle().multiply(1, 0, 1).normalize().dot(v.multiply(1, 0, 1).normalize()) < -.4) {
            e.setCanceled(true);
            p.setOwner(b);
            p.setDeltaMovement(v.scale(-.7).add(b.getRandom().nextGaussian() * .08, .05, b.getRandom().nextGaussian() * .08));
            p.hurtMarked = true;
            f.l.playSound(null, b.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.HOSTILE, 2F, 1.4F);
        }
    }

    @SubscribeEvent
    public static void heals(LivingHealEvent e) {
        if (!FIGHTS.isEmpty() && e.getEntity() instanceof ServerPlayer p) {
            for (Fight f : FIGHTS.values()) {
                if (f.r.id.equals("gk03") && f.l == p.level() && at(f, p.position()) < f.max * 1.2) {
                    e.setCanceled(true);
                }
            }
        }
    }

    /** The phoenix: three times he stands up again. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void dies(LivingDeathEvent e) {
        Fight f = FIGHTS.isEmpty() ? null : FIGHTS.get(e.getEntity().getUUID());
        if (f == null || !f.r.id.equals("pm02") || f.lives <= 0) {
            return;
        }
        e.setCanceled(true);
        f.lives--;
        MetroBoss b = f.b;
        b.setHealth(b.getMaxHealth());
        b.haste += .18;
        b.heft += .2F;
        b.pace();
        b.invulnerableTime = 60;
        WazaEngine.stun(b, 50);
        for (int i = 0; i < 120; i++) {
            double a = i * .35;
            f.l.sendParticles(ParticleTypes.FLAME, b.getX() + Math.cos(a) * 2.4, b.getY() + i * .05, b.getZ() + Math.sin(a) * 2.4, 1, 0, 0, 0, .02);
        }
        say(f, "§6不死鳥の火――よみがえった（あと" + f.lives + "回）", SoundEvents.TOTEM_USE, .7F);
    }

    // ---- the end

    /** Whether he is the last of them: three bodies fall as one. */
    static boolean last(MetroBoss b) {
        for (Fight f : FIGHTS.values()) {
            if (f.r.id.equals("mg03") && (f.b == b || f.bodies.contains(b))) {
                boolean others = f.b != b && f.b.isAlive() || f.bodies.stream().anyMatch(e -> e != b && e.isAlive());
                if (!others) {
                    f.lives = -1;
                }
                return !others;
            }
        }
        return true;
    }

    static Fight of(MetroBoss b) {
        Fight f = FIGHTS.get(b.getUUID());
        if (f == null) {
            for (Fight q : FIGHTS.values()) {
                if (q.r.id.equals("mg03") && q.bodies.contains(b)) {
                    return q;
                }
            }
        }
        return f;
    }

    /** What the taboo's breaker takes from it. */
    static void won(ServerLevel l, MetroBoss b) {
        Fight f = of(b);
        if (f == null || f.r.relic.isEmpty()) {
            return;
        }
        MetroFight.drop(l, b, new ItemStack(MetroRelic.ITEMS.get(f.r.id)));
        int paid = TOLL.getOrDefault(f.b.getUUID(), 0);
        if (paid > 0) {
            MetroFight.drop(l, b, new ItemStack(Items.GOLD_INGOT, paid));
            MetroFight.drop(l, b, new ItemStack(Items.GOLD_INGOT, paid));
        }
        MetroLaw law = MetroLaw.of(l);
        for (LivingEntity p : foes(f)) {
            if (p instanceof ServerPlayer q) {
                law.file(q.getUUID()).putBoolean("Taboo_" + f.r.id, true);
                q.sendSystemMessage(Component.literal("§6禁忌を越えた――遺物《" + f.r.relic + "》"));
            }
        }
        law.setDirty();
        close(f);
    }

    /** He is gone, one way or another: nothing of the taboo stays in the hall. */
    static void end(MetroBoss b) {
        Fight f = FIGHTS.get(b.getUUID());
        if (f != null && (!f.r.id.equals("mg03") || f.bodies.stream().noneMatch(Entity::isAlive) || !b.isDeadOrDying())) {
            close(f);
        }
    }

    private static void close(Fight f) {
        FIGHTS.remove(f.b.getUUID());
        TOLL.remove(f.b.getUUID());
        for (Entity e : f.shown) {
            if (e != null) {
                e.discard();
            }
        }
        for (Entity e : f.bodies) {
            if (e.isAlive()) {
                e.discard();
            }
        }
    }
}
