package jp.oror.reborn.people;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.UUID;
import jp.oror.reborn.SupremeEntity;
import net.minecraft.ChatFormatting;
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
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "ギルドだったらモブの場所を教えて討伐してもらったり") The adventurers' guild. Six notices a day by one's rank
 * (E to S): so many of a kind to be slain; one wanted by name, with the place it was seen at and a compass that points there,
 * who is there when one comes; a dungeon to be looked into; goods to be brought; from A up, a god. One notice at a time; done,
 * it is reported at the desk (Mirei) for emeralds, experience and standing; standing raises the rank, and each rank has its gift.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Guild {
    private static final Logger LOG = LoggerFactory.getLogger("OROR People");
    static final String[] RANK = {"E", "D", "C", "B", "A", "S"};
    static final int[] NEED = {0, 20, 60, 140, 280, 520};
    private static final String WANTED = "OrorWanted";
    public static int taken, done, called;

    private record Prey(String id, String name, int rank) {
    }

    private static final List<Prey> PREY = List.of(new Prey("zombie", "ゾンビ", 0), new Prey("skeleton", "スケルトン", 0), new Prey("spider", "クモ", 0), new Prey("creeper", "クリーパー", 1), new Prey("drowned", "ドラウンド", 1), new Prey("husk", "ハスク", 1),
        new Prey("stray", "ストレイ", 1), new Prey("witch", "ウィッチ", 2), new Prey("enderman", "エンダーマン", 2), new Prey("pillager", "ピリジャー", 2), new Prey("vindicator", "ヴィンディケーター", 3), new Prey("blaze", "ブレイズ", 3), new Prey("wither_skeleton", "ウィザースケルトン", 3), new Prey("evoker", "エヴォーカー", 4), new Prey("ravager", "ラヴェジャー", 4));
    /** id, name, rank, health, blow, scale, weapon. */
    private static final Object[][] WANT = {
        {"zombie", "墓荒らしのゴズ", 0, 60, 6, 1.15, "iron_shovel"}, {"skeleton", "一本矢のキリ", 0, 50, 5, 1.1, "bow"}, {"spider", "八つ目の大姐", 0, 60, 6, 1.6, ""},
        {"husk", "砂喰いバルド", 1, 110, 9, 1.3, "iron_axe"}, {"stray", "凍え弓のセツ", 1, 90, 7, 1.2, "bow"}, {"vindicator", "割り斧のドガ", 1, 100, 9, 1.15, "iron_axe"},
        {"witch", "沼の三姉妹・末", 2, 140, 8, 1.2, ""}, {"wither_skeleton", "黒騎士の抜け殻", 2, 180, 11, 1.25, "stone_sword"}, {"drowned", "潮まねきのゲン", 2, 160, 10, 1.3, "trident"},
        {"ravager", "暴れ牛・鉄額", 3, 320, 14, 1.1, ""}, {"evoker", "影絵師ノワ", 3, 220, 11, 1.15, ""}, {"piglin_brute", "金牙の頭目", 3, 280, 14, 1.25, "golden_axe"},
        {"wither_skeleton", "首なし将軍", 4, 480, 17, 1.5, "netherite_sword"}, {"vindicator", "千人斬りのザクロ", 4, 420, 18, 1.35, "netherite_axe"}, {"iron_golem", "狂った門番", 4, 600, 18, 1.3, ""},
        {"warden", "地鳴りの主", 5, 700, 26, 1.1, ""}, {"wither_skeleton", "死の先触れ", 5, 760, 22, 1.7, "netherite_sword"}};
    private static final Object[][] GOODS = {{Items.IRON_INGOT, 24, 0}, {Items.LEATHER, 12, 0}, {Items.BREAD, 32, 0}, {Items.ARROW, 48, 0}, {Items.STRING, 24, 0}, {Items.GUNPOWDER, 16, 1}, {Items.LAPIS_LAZULI, 32, 1}, {Items.GOLD_INGOT, 16, 1}, {Items.REDSTONE, 48, 1},
        {Items.SLIME_BALL, 12, 2}, {Items.ENDER_PEARL, 8, 2}, {Items.AMETHYST_SHARD, 24, 2}, {Items.BLAZE_ROD, 8, 3}, {Items.DIAMOND, 6, 3}, {Items.GHAST_TEAR, 3, 4}, {Items.ANCIENT_DEBRIS, 2, 4}, {Items.ECHO_SHARD, 3, 5}};

    private Guild() {
    }

    // ------------------------------------------------------------------------------------- the book
    static CompoundTag book(ServerPlayer p) {
        CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
        if (!d.contains("Guild")) {
            d.put("Guild", new CompoundTag());
        }
        return d.getCompound("Guild");
    }

    static int rank(CompoundTag g) {
        int r = 0;
        while (r < 5 && g.getInt("Points") >= NEED[r + 1]) {
            r++;
        }
        return r;
    }

    static void points(ServerPlayer p, int n) {
        CompoundTag g = book(p);
        int was = rank(g);
        g.putInt("Points", g.getInt("Points") + n);
        int is = rank(g);
        if (is > was) {
            p.displayClientMessage(Component.literal("冒険者の位が「" + RANK[is] + "」に上がった！").withStyle(ChatFormatting.GOLD), false);
            p.level().playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
            Services.give(p, switch (is) {
                case 1 -> new ItemStack(Items.IRON_INGOT, 32);
                case 2 -> new ItemStack(Items.DIAMOND, 6);
                case 3 -> new ItemStack(Items.ENDER_PEARL, 16);
                case 4 -> new ItemStack(Items.NETHERITE_INGOT, 2);
                default -> new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 3);
            });
            Services.give(p, new ItemStack(Items.EMERALD, 16 * is));
        }
    }

    private static CompoundTag quest(String kind, String title, String hint, int need, int emeralds, int points, String what) {
        CompoundTag q = new CompoundTag();
        q.putString("Kind", kind);
        q.putString("Title", title);
        q.putString("Hint", hint);
        q.putInt("Need", need);
        q.putInt("Pay", emeralds);
        q.putInt("Points", points);
        q.putString("What", what);
        return q;
    }

    /** Today's six for this one: the same all day. */
    private static List<CompoundTag> notices(ServerPlayer p, int rank) {
        long day = p.server.overworld().getDayTime() / 24000;
        Random r = new Random(p.getUUID().getMostSignificantBits() * 31 + day * 7919 + rank);
        List<CompoundTag> out = new ArrayList<>();
        for (int i = 0; i < 2; i++) {
            List<Prey> can = PREY.stream().filter(k -> k.rank <= rank && k.rank >= rank - 2).toList();
            Prey k = can.get(r.nextInt(can.size()));
            int n = k.rank >= 4 ? 2 + r.nextInt(2) : k.rank >= 2 ? 5 + r.nextInt(4) : 8 + r.nextInt(8);
            out.add(quest("slay", "討伐：" + k.name + " " + n + "体", "どこで倒してもよい", n, 6 + k.rank * 5 + n / 2, 4 + k.rank * 3, k.id));
        }
        for (int i = 0; i < 2; i++) {
            int want = Math.max(0, rank - i);
            List<Integer> can = new ArrayList<>();
            for (int k = 0; k < WANT.length; k++) {
                if ((int) WANT[k][2] == want) {
                    can.add(k);
                }
            }
            int k = can.get(r.nextInt(can.size()));
            CompoundTag q = quest("wanted", "手配：" + WANT[k][1], "目撃された場所まで、羅針盤が案内する。近づくと現れる", 1, 14 + want * 12, 8 + want * 6, String.valueOf(k));
            q.putInt("Turn", r.nextInt(360));
            q.putInt("Far", 140 + r.nextInt(140));
            out.add(q);
        }
        List<Object[]> can = new ArrayList<>();
        for (Object[] g : GOODS) {
            if ((int) g[2] <= rank) {
                can.add(g);
            }
        }
        Object[] g = can.get(r.nextInt(can.size()));
        out.add(quest("bring", "納品：" + new ItemStack((Item) g[0]).getHoverName().getString() + " " + g[1] + "個", "手もとにあれば、その場で渡せる", (int) g[1], 8 + (int) g[2] * 7, 4 + (int) g[2] * 2, BuiltInRegistries.ITEM.getKey((Item) g[0]).toString()));
        out.add(rank >= 4 ? quest("god", "神討滅", "どの神でもよい。神域の試練を越え、これを討て", 1, 160, 80, "") : quest("visit", "調査：未踏の迷宮", "いちばん近い迷宮や砦へ行き、中を見てくる", 1, 16 + rank * 5, 8 + rank * 2, ""));
        return out;
    }

    // ------------------------------------------------------------------------------------- the desk
    static void page(ServerPlayer p, Services.Page q) {
        CompoundTag g = book(p);
        int rank = rank(g);
        String standing = "位 " + RANK[rank] + "　功績 " + g.getInt("Points") + (rank < 5 ? "／" + NEED[rank + 1] : "");
        if (g.contains("Quest")) {
            CompoundTag a = g.getCompound("Quest");
            int have = have(p, a), need = a.getInt("Need");
            boolean ready = have >= need;
            q.line = ready ? "お疲れさまでした！　報告を承ります。" : "「" + a.getString("Title") + "」ですね。いま " + have + "／" + need + " です。";
            q.add((ready ? "報告する　" : "受注中　") + a.getString("Title"), standing + "　報酬：エメラルド" + a.getInt("Pay") + "・功績" + a.getInt("Points"), ready, x -> report(x, q.who));
            if (a.contains("X")) {
                q.add("場所をもう一度聞く", "羅針盤をもう一つもらう", true, x -> {
                    BlockPos to = new BlockPos(a.getInt("X"), 64, a.getInt("Z"));
                    Services.give(x, Services.compass(x.server.overworld(), to, "手配書の羅針盤", a.getString("Title")));
                    Services.say(x, q.who, Services.way(x.blockPosition(), to) + "（X " + to.getX() + "　Z " + to.getZ() + "）です。お気をつけて。");
                });
            }
            q.add("この依頼をやめる", "功績が2減る", true, x -> {
                book(x).remove("Quest");
                book(x).putInt("Points", Math.max(0, book(x).getInt("Points") - 2));
                Services.say(x, q.who, "かしこまりました。無理はなさらないでくださいね。");
            });
            return;
        }
        long day = p.server.overworld().getDayTime() / 24000;
        if (g.getLong("Day") != day) {
            g.putLong("Day", day);
            g.putInt("Taken", 0);
        }
        List<CompoundTag> list = notices(p, rank);
        for (int i = 0; i < list.size(); i++) {
            CompoundTag n = list.get(i);
            boolean free = (g.getInt("Taken") & 1 << i) == 0;
            int k = i;
            q.add(n.getString("Title"), (free ? "" : "（済）") + "報酬：エメラルド" + n.getInt("Pay") + "・功績" + n.getInt("Points") + "　" + n.getString("Hint"), free, x -> take(x, q.who, n, k));
        }
        q.add(standing, "位が上がると、祝いの品と、より難しい依頼", false, x -> { });
    }

    private static void take(ServerPlayer p, PersonEntity who, CompoundTag n, int slot) {
        CompoundTag g = book(p);
        ServerLevel o = p.server.overworld();
        CompoundTag q = n.copy();
        g.putInt("Taken", g.getInt("Taken") | 1 << slot);
        BlockPos from = p.level() == o ? p.blockPosition() : o.getSharedSpawnPos();
        if (q.getString("Kind").equals("wanted")) {
            // out of the town, on dry land
            BlockPos to = null;
            for (int i = 0; i < 12 && to == null; i++) {
                double a = Math.toRadians(q.getInt("Turn") + i * 30), d = q.getInt("Far") + 260 * (jp.oror.reborn.village.BuildingGuard.inCapital(from, 200) ? 1 : 0) + i * 12;
                BlockPos t = from.offset((int) (Math.cos(a) * d), 0, (int) (Math.sin(a) * d));
                int h = o.getChunkSource().getGenerator().getBaseHeight(t.getX(), t.getZ(), net.minecraft.world.level.levelgen.Heightmap.Types.OCEAN_FLOOR_WG, o, o.getChunkSource().randomState());
                if (h > o.getSeaLevel() && !jp.oror.reborn.village.BuildingGuard.inCapital(t, 200)) {
                    to = new BlockPos(t.getX(), h, t.getZ());
                }
            }
            if (to == null) {
                Services.say(p, who, "申し訳ありません、足取りが途絶えてしまったようで……。別の依頼をどうぞ。");
                return;
            }
            q.putInt("X", to.getX());
            q.putInt("Z", to.getZ());
            Services.give(p, Services.compass(o, to, "手配書の羅針盤", q.getString("Title")));
            Services.say(p, who, "最後の目撃は" + Services.way(from, to) + "（X " + to.getX() + "　Z " + to.getZ() + "）です。羅針盤をお持ちください。ご武運を！");
        } else if (q.getString("Kind").equals("visit")) {
            var f = Services.nearest(o, from, false);
            if (f == null) {
                Services.say(p, who, "近くに未踏の迷宮はないようです。別の依頼をどうぞ。");
                return;
            }
            q.putInt("X", f.getFirst().getX());
            q.putInt("Z", f.getFirst().getZ());
            q.putString("Title", "調査：" + Services.structureName(f.getSecond()));
            Services.give(p, Services.compass(o, f.getFirst(), "調査の羅針盤", q.getString("Title")));
            Services.say(p, who, Services.structureName(f.getSecond()) + "です。" + Services.way(from, f.getFirst()) + "（X " + f.getFirst().getX() + "　Z " + f.getFirst().getZ() + "）。中に入って、戻ってきてください。");
        } else {
            Services.say(p, who, "承りました！　「" + q.getString("Title") + "」、よろしくお願いします。");
        }
        g.put("Quest", q);
        taken++;
        LOG.info("GUILD {} takes {}", p.getScoreboardName(), q.getString("Title"));
    }

    private static int have(ServerPlayer p, CompoundTag q) {
        if (q.getString("Kind").equals("bring")) {
            return Math.min(q.getInt("Need"), p.getInventory().countItem(BuiltInRegistries.ITEM.get(ResourceLocation.parse(q.getString("What")))));
        }
        return q.getInt("Have");
    }

    private static void report(ServerPlayer p, PersonEntity who) {
        CompoundTag g = book(p), q = g.getCompound("Quest");
        if (!g.contains("Quest") || have(p, q) < q.getInt("Need")) {
            return;
        }
        if (q.getString("Kind").equals("bring")) {
            Item i = BuiltInRegistries.ITEM.get(ResourceLocation.parse(q.getString("What")));
            p.getInventory().clearOrCountMatchingItems(s -> s.is(i), q.getInt("Need"), p.inventoryMenu.getCraftSlots());
        }
        g.remove("Quest");
        g.putInt("Done", g.getInt("Done") + 1);
        done++;
        Services.give(p, new ItemStack(Items.EMERALD, q.getInt("Pay")));
        p.giveExperiencePoints(20 + q.getInt("Points") * 8);
        points(p, q.getInt("Points"));
        Services.say(p, who, "確かに承りました。報酬のエメラルド" + q.getInt("Pay") + "です。……ご無事で、本当によかった。");
    }

    /** (r113) The one notice of the day the gods came (raid/AllOut): so many beaten back while he stood up to them. */
    public static void emergency(ServerPlayer p, int slain) {
        Services.give(p, new ItemStack(Items.EMERALD, Math.min(64, 40 * slain)));
        if (slain > 1) {
            Services.give(p, new ItemStack(Items.EMERALD_BLOCK, (40 * slain - Math.min(64, 40 * slain) + 8) / 9));
        }
        points(p, 30 * slain);
        done++;
        p.sendSystemMessage(Component.literal("§6【緊急依頼 達成】§fミレイ「" + slain + "柱……！　あなたのお名前は、ギルドの壁に刻まれます」"));
        LOG.info("GUILD-EMERGENCY {} {}", p.getScoreboardName(), slain);
    }

    // ------------------------------------------------------------------------------------- out in the field
    private static void step(ServerPlayer p, CompoundTag q, int n) {
        int have = Math.min(q.getInt("Need"), q.getInt("Have") + n);
        q.putInt("Have", have);
        PeopleData.get(p.serverLevel()).setDirty();
        p.displayClientMessage(Component.literal("依頼「" + q.getString("Title") + "」　" + have + "／" + q.getInt("Need") + (have >= q.getInt("Need") ? "　達成！ ギルドへ報告しよう" : "")).withStyle(have >= q.getInt("Need") ? ChatFormatting.GREEN : ChatFormatting.YELLOW), true);
        if (have >= q.getInt("Need")) {
            p.playNotifySound(SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.7F, 1.2F);
        }
    }

    /** Whose blow it was: a player's own, his arrow's, his beast's. */
    static ServerPlayer killer(LivingDeathEvent e) {
        var by = e.getSource().getEntity();
        if (by instanceof Projectile a) {
            by = a.getOwner();
        }
        if (by instanceof TamableAnimal t && t.getOwner() != null) {
            by = t.getOwner();
        }
        return by instanceof ServerPlayer p ? p : e.getEntity().getKillCredit() instanceof ServerPlayer q ? q : null;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void slain(LivingDeathEvent e) {
        LivingEntity x = e.getEntity();
        if (x.level().isClientSide || x instanceof ServerPlayer) {
            return;
        }
        ServerPlayer p = killer(e);
        String owner = x.getPersistentData().getString(WANTED);
        if (p == null && owner.isEmpty()) {
            return;
        }
        if (!owner.isEmpty() && x.level() instanceof ServerLevel l) {
            ServerPlayer o = p != null && p.getStringUUID().equals(owner) ? p : l.getServer().getPlayerList().getPlayer(UUID.fromString(owner));
            if (o != null && book(o).contains("Quest") && book(o).getCompound("Quest").getString("Kind").equals("wanted")) {
                step(o, book(o).getCompound("Quest"), 1);
            }
            return;
        }
        CompoundTag g = book(p);
        if (!g.contains("Quest")) {
            return;
        }
        CompoundTag q = g.getCompound("Quest");
        if (q.getInt("Have") >= q.getInt("Need")) {
            return;
        }
        if (q.getString("Kind").equals("slay") && BuiltInRegistries.ENTITY_TYPE.getKey(x.getType()).getPath().equals(q.getString("What")) || q.getString("Kind").equals("god") && x instanceof SupremeEntity s && s.owner == null) {
            step(p, q, 1);
        }
    }

    /** Those wanted are there when one comes; the places to be looked into are looked into. */
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (e.getServer().getTickCount() % 20 != 9) {
            return;
        }
        for (ServerPlayer p : e.getServer().getPlayerList().getPlayers()) {
            if (p.level() != e.getServer().overworld() || p.isSpectator()) {
                continue;
            }
            CompoundTag d = PeopleData.get(p.serverLevel()).of(p.getUUID());
            if (!d.contains("Guild") || !d.getCompound("Guild").contains("Quest")) {
                continue;
            }
            CompoundTag q = d.getCompound("Guild").getCompound("Quest");
            if (!q.contains("X") || q.getInt("Have") >= q.getInt("Need")) {
                continue;
            }
            double dx = q.getInt("X") - p.getX(), dz = q.getInt("Z") - p.getZ(), far = Math.sqrt(dx * dx + dz * dz);
            if (q.getString("Kind").equals("visit") && far < 28) {
                step(p, q, 1);
            } else if (q.getString("Kind").equals("wanted") && far < 44) {
                call(p.serverLevel(), p, q);
            }
        }
    }

    static void call(ServerLevel l, ServerPlayer p, CompoundTag q) {
        // is it there already?
        for (Mob m : l.getEntitiesOfClass(Mob.class, new net.minecraft.world.phys.AABB(q.getInt("X"), l.getMinBuildHeight(), q.getInt("Z"), q.getInt("X"), l.getMaxBuildHeight(), q.getInt("Z")).inflate(90, 0, 90), m -> m.isAlive() && m.getPersistentData().getString(WANTED).equals(p.getStringUUID()))) {
            if (!m.hasGlowingTag()) {
                m.setGlowingTag(true);
            }
            return;
        }
        if (q.contains("Called") && q.getLong("Called") > l.getGameTime() - 1200 && q.getLong("Called") <= l.getGameTime()) {
            return;
        }
        BlockPos at = PeopleKeeper.stand(l, l.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, new BlockPos(q.getInt("X"), 0, q.getInt("Z"))));
        if (at == null || !l.isLoaded(at)) {
            return;
        }
        Object[] w = WANT[Math.floorMod(Integer.parseInt(q.getString("What")), WANT.length)];
        Mob m = foe(l, at, w);
        if (m == null) {
            return;
        }
        m.getPersistentData().putString(WANTED, p.getStringUUID());
        m.setGlowingTag(true);
        m.setTarget(p);
        l.addFreshEntity(m);
        for (int i = 0; i < Math.min(4, (int) w[2] + 1); i++) {
            Mob a = (Mob) EntityType.byString("minecraft:" + ((String) w[0]).replace("warden", "zombie").replace("iron_golem", "vindicator").replace("ravager", "pillager")).orElse(EntityType.ZOMBIE).create(l);
            BlockPos s = PeopleKeeper.stand(l, at.offset(l.random.nextInt(9) - 4, 0, l.random.nextInt(9) - 4));
            if (a != null && s != null) {
                a.moveTo(s.getX() + .5, s.getY(), s.getZ() + .5, l.random.nextFloat() * 360, 0);
                a.finalizeSpawn(l, l.getCurrentDifficultyAt(s), MobSpawnType.EVENT, null);
                a.setTarget(p);
                l.addFreshEntity(a);
            }
        }
        q.putLong("Called", l.getGameTime());
        called++;
        l.playSound(null, at, SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 20F, 0.8F);
        l.sendParticles(ParticleTypes.LARGE_SMOKE, at.getX() + .5, at.getY() + 1, at.getZ() + .5, 40, .5, 1, .5, .02);
        p.displayClientMessage(Component.literal("手配書の相手――「" + w[1] + "」だ！").withStyle(ChatFormatting.RED), false);
    }

    /** One of a table's rows made: its health, blow, size and weapon. */
    static Mob foe(ServerLevel l, BlockPos at, Object[] w) {
        if (!(EntityType.byString("minecraft:" + w[0]).map(t -> t.create(l)).orElse(null) instanceof Mob m)) {
            return null;
        }
        m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, l.random.nextFloat() * 360, 0);
        m.finalizeSpawn(l, l.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        set(m, Attributes.MAX_HEALTH, ((Number) w[3]).doubleValue());
        set(m, Attributes.ATTACK_DAMAGE, ((Number) w[4]).doubleValue());
        set(m, Attributes.SCALE, ((Number) w[5]).doubleValue());
        set(m, Attributes.FOLLOW_RANGE, 48);
        m.setHealth(m.getMaxHealth());
        if (!((String) w[6]).isEmpty()) {
            m.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.withDefaultNamespace((String) w[6]))));
            m.setDropChance(EquipmentSlot.MAINHAND, 0F);
        }
        if (m.getItemBySlot(EquipmentSlot.HEAD).isEmpty()) {
            m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));     // (the sun is no hunter)
            m.setDropChance(EquipmentSlot.HEAD, 0F);
        }
        m.setCustomName(Component.literal((String) w[1]).withStyle(ChatFormatting.RED));
        m.setCustomNameVisible(true);
        m.setPersistenceRequired();
        return m;
    }

    static void set(Mob m, net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> a, double v) {
        AttributeInstance i = m.getAttribute(a);
        if (i != null) {
            i.setBaseValue(v);
        }
    }
}
