package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import org.joml.Vector3f;

/**
 * (r119, SG-P04 P12 P13 P14 P32 P34) What the nether kingdom's army lives on. Four kinds of goods lie in its stores and nothing of it is without end: bearers carry them along the streets to the boxes at the posts, a wounded guard is
 * mended out of the box and not out of the air, and who shuts a road, robs a bearer or spoils the scales weakens them without a blow. Banners hold a company together while they stand; a wind of heat goes through the quarter of the
 * forges by its hour; and who is sought in earnest hears the stones come.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
final class MetroLines {
    static final String[] GOODS = {"鍛冶", "錬金", "食料", "医療"}, ROADS = {"燼河の港", "黄金街道", "地下貯蔵庫"};
    /** By which road which goods come. */
    private static final int[] BY = {1, 2, 0, 2};
    private static final String FLAG = "oror_metro_flag_", BEARER = "oror_metro_bearer";
    /** Where the banners stand (the nearest free street). */
    static final int[][] FLAGS = {{-440, -160}, {0, 930}, {-60, -470}, {300, 420}};
    private static final int HEAT = 2400, WARN = 120, HOT = 120, SHUT = 12000;

    private static final Map<Integer, List<Entity>> STAND = new HashMap<>();
    private static final Map<Integer, BlockPos> FLAG_AT = new HashMap<>();
    private static final Map<Integer, Integer> HITS = new HashMap<>();
    private static final Map<Integer, Long> DOWN = new HashMap<>();
    private static final Map<UUID, BlockPos> BEARERS = new HashMap<>();
    private static final Map<UUID, Stone> STONES = new HashMap<>();
    /** (the checks) */
    private static final Map<UUID, double[]> WENT = new HashMap<>();
    static int mended, brought, thrown, burnt;
    static ServerPlayer tester;

    private record Stone(Vec3 at, long when, List<Entity> shown) {
    }

    private MetroLines() {
    }

    // ---- the stores

    private static CompoundTag book(ServerLevel l) {
        return MetroLaw.of(l).file(MetroLife.CITY);
    }

    static int stock(ServerLevel l, int k) {
        CompoundTag b = book(l);
        return b.contains("Stock" + k) ? b.getInt("Stock" + k) : 80;
    }

    static void stock(ServerLevel l, int k, int by) {
        book(l).putInt("Stock" + k, Math.clamp(stock(l, k) + by, 0, 100));
        MetroLaw.of(l).setDirty();
    }

    static boolean shut(ServerLevel l, int road) {
        return book(l).getLong("Shut" + road) > l.getGameTime();
    }

    private static boolean spoilt(ServerLevel l) {
        return book(l).getLong("Spoilt") > l.getGameTime();
    }

    private static String bar(int n) {
        return (n > 60 ? "§a" : n > 25 ? "§e" : "§c") + "▮".repeat((n + 9) / 10) + "§8" + "▯".repeat(10 - (n + 9) / 10) + " §f" + n;
    }

    /** The board at the head of the army, the scales of the alchemists and the boxes at the posts (Kind.LINES; of: board, scale, box). */
    static void open(ServerPlayer p, ServerLevel l, MetroWorks.Work w) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        net.minecraft.world.item.Item[] icon = {Items.GOLDEN_SWORD, Items.POTION, Items.COOKED_PORKCHOP, Items.GLISTERING_MELON_SLICE};
        for (int i = 0; i < 4; i++) {
            MetroWorks.chose(q, 1 + i * 2, new ItemStack(icon[i]), "§6" + GOODS[i], bar(stock(l, i)) + "\n" + ROADS[BY[i]] + "から届く" + (shut(l, BY[i]) ? "\n§c道が塞がれていて、届いていない" : ""), t -> {
            });
        }
        switch (w.of()) {
            case "board" -> {
                net.minecraft.world.item.Item[] give = {Items.IRON_INGOT, Items.BLAZE_POWDER, Items.COOKED_BEEF, Items.GLOW_BERRIES};
                int[] many = {8, 4, 8, 16};
                for (int i = 0; i < 4; i++) {
                    int k = i;
                    MetroWorks.chose(q, 10 + i * 2, new ItemStack(give[i], many[i]), "§e" + GOODS[i] + "に寄進する", new ItemStack(give[i]).getHoverName().getString() + " " + many[i] + "個\n在庫 +10、信用 +2", t -> {
                        if (!t.isCreative() && t.getInventory().countItem(give[k]) < many[k]) {
                            t.displayClientMessage(Component.literal("§7手持ちが足りません"), true);
                            return;
                        }
                        if (!t.isCreative()) {
                            t.getInventory().clearOrCountMatchingItems(s -> s.is(give[k]), many[k], t.inventoryMenu.getCraftSlots());
                        }
                        stock(l, k, 10);
                        MetroWorks.credit(l, t, 2);
                        open(t, l, w);
                    });
                }
                for (int i = 0; i < 3; i++) {
                    int k = i;
                    MetroWorks.chose(q, 20 + i * 2, new ItemStack(shut(l, i) ? Items.BARRIER : Items.CHAIN), "§c" + ROADS[i] + "の配送札を抜く", shut(l, i) ? "いまは止まっている" : "10分のあいだ、この道の物資が届かなくなる\n§c見つかれば罪になる（警戒が1段上がる）", t -> {
                        if (!shut(l, k)) {
                            shut(t, l, k);
                            t.closeContainer();
                        }
                    });
                }
            }
            case "scale" -> MetroWorks.chose(q, 13, new ItemStack(Items.BREWING_STAND), "§c計量器を狂わせる", spoilt(l) ? "いまは狂ったまま" : "10分のあいだ、兵に届く薬の効きが半分になる\n§c見つかれば罪になる（警戒が1段上がる）", t -> {
                if (!spoilt(l)) {
                    book(l).putLong("Spoilt", l.getGameTime() + SHUT);
                    guilty(t, l, "計量器が狂った――兵の薬は、しばらく半分しか効かない");
                    t.closeContainer();
                }
            });
            default -> {
                MetroWorks.chose(q, 11, new ItemStack(Items.GOLDEN_CARROT, 4), "§a配給を受ける", "信用20から（1日1回）\n金の人参4本と、治癒の薬1本\n食料と錬金の在庫が2ずつ減る", t -> {
                    CompoundTag f = MetroLaw.of(l).file(t.getUUID());
                    int day = (int) (l.getGameTime() / 24000) + 1;
                    if (MetroWorks.credit(l, t.getUUID()) < 20 || f.getInt("Ration") == day || stock(l, 1) < 2 || stock(l, 2) < 2) {
                        t.displayClientMessage(Component.literal(f.getInt("Ration") == day ? "§7今日のぶんは、もう受け取りました" : MetroWorks.credit(l, t.getUUID()) < 20 ? "§7信用が足りません" : "§7箱は空に近い"), true);
                        return;
                    }
                    f.putInt("Ration", day);
                    stock(l, 1, -2);
                    stock(l, 2, -2);
                    MetroWorks.give(t, new ItemStack(Items.GOLDEN_CARROT, 4));
                    MetroWorks.give(t, PotionContents.createItemStack(Items.POTION, Potions.HEALING));
                    open(t, l, w);
                });
                MetroWorks.chose(q, 15, new ItemStack(Items.SPLASH_POTION), "§c箱から薬を抜き取る", "治癒の投擲薬3本\n錬金の在庫が12減る\n§c見つかれば罪になる（警戒が1段上がる）", t -> {
                    if (stock(l, 1) < 12) {
                        t.displayClientMessage(Component.literal("§7もう、ほとんど残っていない"), true);
                        return;
                    }
                    stock(l, 1, -12);
                    for (int i = 0; i < 3; i++) {
                        MetroWorks.give(t, PotionContents.createItemStack(Items.SPLASH_POTION, Potions.HEALING));
                    }
                    guilty(t, l, "箱から薬を抜き取った");
                    t.closeContainer();
                });
            }
        }
        MetroMenu.open(p, w.name(), 3, q);
    }

    static void shut(ServerPlayer t, ServerLevel l, int road) {
        book(l).putLong("Shut" + road, l.getGameTime() + SHUT);
        guilty(t, l, ROADS[road] + "の配送が止まった――10分");
    }

    /** Only if one of the watch is near enough to see it. */
    private static void guilty(ServerPlayer t, ServerLevel l, String what) {
        MetroLaw.of(l).setDirty();
        boolean seen = MetroLife.all(l).stream().anyMatch(b -> b.getTags().contains(MetroLife.GUARD) && b.distanceToSqr(t) < 20 * 20 && b.hasLineOfSight(t));
        if (seen && !t.isCreative()) {
            MetroLaw.of(l).crime(l, Metro.PURGATORY, t, false);
        }
        t.sendSystemMessage(Component.literal("§6" + what + (seen ? "　§c衛兵に見られた！" : "　§7だれにも見られていない")));
    }

    // ---- by the clock

    static void tick(ServerLevel l, MetroPlan plan) {
        long now = l.getGameTime();
        List<ServerPlayer> here = tester != null ? List.of(tester) : l.players();
        if (now % 600 == 11) {                                          // (half a minute: what the roads bring of themselves)
            boolean war = MetroLaw.of(l).alarm() > 0;
            for (int i = 0; i < 4; i++) {
                if (!shut(l, BY[i]) && (!war || now % 1200 == 11)) {
                    stock(l, i, 1);
                }
            }
        }
        if (now % 40 == 13) {
            mend(l);
        }
        if (now % 20 == 15) {
            bearers(l, plan, here);
            banners(l, plan, here);
        }
        if (now % 10 == 3) {
            heat(l, plan, here, now % HEAT);
        }
        stones(l, here, now);
    }

    /** Whoever of the watch is badly off and has an enemy is mended out of the stores. */
    static void mend(ServerLevel l) {
        for (Mob b : MetroLife.all(l)) {
            if (!b.getTags().contains(MetroLife.GUARD) || b.getHealth() > b.getMaxHealth() * .6F || b.hasEffect(MobEffects.REGENERATION)) {
                continue;
            }
            int k = stock(l, 1) > 0 ? 1 : stock(l, 3) > 0 ? 3 : -1;
            if (k < 0) {
                if (b.getTarget() instanceof ServerPlayer p && l.getGameTime() % 200 < 40) {
                    p.displayClientMessage(Component.literal("§7《敵兵の補給切れ》――薬箱は空だ"), true);
                }
                return;
            }
            stock(l, k, -1);
            mended++;
            b.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, spoilt(l) ? 0 : 1, false, true));
            l.sendParticles(ParticleTypes.WAX_ON, b.getX(), b.getY() + 1.4, b.getZ(), 10, .4, .5, .4, .05);
            l.playSound(null, b.blockPosition(), SoundEvents.GENERIC_DRINK, SoundSource.HOSTILE, .8F, .9F);
        }
    }

    /** One with a box on his back goes to each post where somebody is near to see it. */
    private static void bearers(ServerLevel l, MetroPlan plan, List<ServerPlayer> here) {
        BEARERS.entrySet().removeIf(e -> {
            if (!(l.getEntity(e.getKey()) instanceof Mob b) || !b.isAlive()) {
                return true;
            }
            BlockPos to = e.getValue();
            if (b.blockPosition().closerThan(to, 3.5)) {
                int k = l.getRandom().nextInt(4);
                if (!shut(l, BY[k])) {
                    stock(l, k, 6);
                }
                brought++;
                l.playSound(null, to, SoundEvents.BARREL_OPEN, SoundSource.NEUTRAL, 1F, .9F);
                b.getPassengers().forEach(Entity::discard);
                b.removeTag(BEARER);
                return true;
            }
            // (r119, in the trials: of ten bearers three strolled off or stood at a corner for good) It is his own errand as his head knows it, and not only his legs; who comes no nearer for fifteen seconds lays it down, and another sets out
            b.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.WALK_TARGET, new net.minecraft.world.entity.ai.memory.WalkTarget(to, .9F, 2));
            if (b.getNavigation().isDone()) {
                b.getNavigation().moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, .9);
            }
            double d = b.position().distanceTo(Vec3.atBottomCenterOf(to));
            double[] went = WENT.computeIfAbsent(b.getUUID(), k -> new double[] {d, l.getGameTime()});
            if (d < went[0] - .7) {
                went[0] = d;
                went[1] = l.getGameTime();
            }
            if (l.getGameTime() - went[1] < 300 && b.tickCount <= 2400) {
                return false;
            }
            org.slf4j.LoggerFactory.getLogger("OROR Metro").info("METRO-BEARER {\"stuck\":\"{}\",\"to\":\"{}\",\"left\":{}}", b.blockPosition().toShortString(), to.toShortString(), (int) d);
            b.getPassengers().forEach(Entity::discard);
            b.removeTag(BEARER);
            b.setCustomName(null);
            return true;
        });
        WENT.keySet().retainAll(BEARERS.keySet());
        if (BEARERS.size() >= 3 || l.getGameTime() % 400 != 15) {
            return;
        }
        for (MetroWorks.Work w : MetroWorks.ALL.get(Metro.PURGATORY)) {
            BlockPos at = w.kind() == MetroWorks.Kind.LINES && w.of().equals("box") ? MetroWorks.at(plan, w) : null;
            if (at == null || BEARERS.containsValue(at) || here.stream().noneMatch(p -> p.blockPosition().closerThan(at, 70))) {
                continue;
            }
            bearer(l, plan, at);
            return;
        }
    }

    static Mob bearer(ServerLevel l, MetroPlan plan, BlockPos to) {
        for (int i = 0; i < 24; i++) {
            double a = l.getRandom().nextDouble() * Math.PI * 2, d = 26 + i % 3 * 6;
            int x = to.getX() + (int) (Math.cos(a) * d), z = to.getZ() + (int) (Math.sin(a) * d);
            MetroPlan.Tile t = plan.tile(x, z);
            BlockPos q = new BlockPos(x, t.h()[plan.index(x, z)] + 1, z);
            int kind = t.k()[plan.index(x, z)];
            if (kind != 1 && kind < 4 || !l.isLoaded(q) || !l.getBlockState(q).isAir() || !l.getBlockState(q.above()).isAir() || Math.abs(q.getY() - to.getY()) > 5) {
                continue;
            }
            Mob b = MetroLife.folk(l, Metro.PURGATORY, plan, q);
            if (b == null) {
                return null;
            }
            var way = b.getNavigation().createPath(to, 2);
            if (i < 20 && (way == null || !way.canReach())) {           // (a house or a wall between: he would never come)
                b.discard();
                continue;
            }
            b.addTag(BEARER);
            b.setBaby(false);
            b.setCustomName(Component.literal("§6担送兵"));
            Entity box = MetroTaboo.show(l, MetroTaboo.block("barrel", -.35F, -.55F, -.75F, .7F, .7F, .5F, 1), q.getX() + .5, q.getY() + 1, q.getZ() + .5);
            box.startRiding(b, true);
            BEARERS.put(b.getUUID(), to);
            return b;
        }
        return null;
    }

    @SubscribeEvent
    public static void robbed(LivingDeathEvent e) {
        if (e.getEntity() instanceof Mob b && b.getTags().contains(BEARER) && b.level() instanceof ServerLevel l) {
            BEARERS.remove(b.getUUID());
            b.getPassengers().forEach(Entity::discard);
            stock(l, 1, -6);
            b.spawnAtLocation(PotionContents.createItemStack(Items.SPLASH_POTION, Potions.STRONG_HEALING));
            b.spawnAtLocation(new ItemStack(Items.GOLDEN_CARROT, 4 + l.getRandom().nextInt(5)));
            b.spawnAtLocation(new ItemStack(Items.BLAZE_POWDER, 2));
        }
    }

    // ---- banners

    private static BlockPos flag(MetroPlan plan, int i) {
        return FLAG_AT.computeIfAbsent(i, k -> MetroWorks.at(plan, new MetroWorks.Work(Metro.PURGATORY, MetroWorks.Kind.LINES, "旗" + k, FLAGS[k][0], FLAGS[k][1], "flag")));
    }

    private static void banners(ServerLevel l, MetroPlan plan, List<ServerPlayer> here) {
        for (int i = 0; i < FLAGS.length; i++) {
            BlockPos p = flag(plan, i);
            List<Entity> have = STAND.computeIfAbsent(i, k -> new ArrayList<>());
            have.removeIf(Entity::isRemoved);
            boolean near = p != null && l.isLoaded(p) && here.stream().anyMatch(q -> q.blockPosition().closerThan(p, 72)), up = DOWN.getOrDefault(i, 0L) <= l.getGameTime();
            if (!near || !up || have.size() < 3) {
                have.forEach(Entity::discard);
                have.clear();
            }
            if (!near || !up) {
                continue;
            }
            double x = p.getX() + .5, y = p.getY(), z = p.getZ() + .5;
            if (have.isEmpty()) {
                have.add(MetroTaboo.show(l, MetroTaboo.block("gold_block", -.1F, 0, -.1F, .2F, 4.2F, .2F, 1), x, y, z));
                have.add(MetroTaboo.show(l, MetroTaboo.block("red_wool", .1F, 2.2F, -.05F, 1.5F, 1.9F, .1F, 1), x, y, z));
                have.add(MetroTaboo.show(l, MetroTaboo.block("gold_block", .55F, 2.85F, -.08F, .6F, .6F, .16F, 1), x, y, z));
                Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1.2f,height:4f,response:1b}", x, y, z);
                hand.addTag(FLAG + i);
                have.add(hand);
                HITS.remove(i);
            }
            int men = 0;
            for (Mob b : MetroLife.all(l)) {                            // (looked for from the banner, once a second)
                if (b.getTags().contains(MetroLife.GUARD) && b.distanceToSqr(x, y, z) < 16 * 16 && b.getTarget() != null) {
                    men++;
                    b.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 50, 0, true, false));
                    b.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 50, 0, true, false));
                    l.sendParticles(ParticleTypes.WAX_ON, b.getX(), b.getEyeY() + .8, b.getZ(), 1, 0, 0, 0, 0);
                }
            }
            if (men > 0) {
                for (int k = 0; k < 40; k++) {
                    l.sendParticles(new DustParticleOptions(new Vector3f(1F, .8F, .2F), 1.3F), x + Math.cos(k * .157) * 16, y + .2, z + Math.sin(k * .157) * 16, 1, 0, 0, 0, 0);
                }
            }
        }
    }

    @SubscribeEvent
    public static void struck(AttackEntityEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getTarget().getType() != EntityType.INTERACTION) {
            return;
        }
        for (String t : e.getTarget().getTags()) {
            if (t.startsWith(FLAG)) {
                strike(p, p.serverLevel(), Integer.parseInt(t.substring(FLAG.length())), e.getTarget().position());
                e.setCanceled(true);
                return;
            }
        }
    }

    static void strike(ServerPlayer p, ServerLevel l, int i, Vec3 at) {
        int n = HITS.merge(i, 1, Integer::sum);
        l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RED_WOOL.defaultBlockState()), at.x, at.y + 2.6, at.z, 20, .5, .6, .5, 0);
        l.playSound(null, BlockPos.containing(at), SoundEvents.WOOL_BREAK, SoundSource.BLOCKS, 1.4F, .7F + n * .08F);
        if (n < 5) {
            p.displayClientMessage(Component.literal("§6旗が裂けていく " + "▮".repeat(n) + "▯".repeat(5 - n)), true);
            return;
        }
        HITS.remove(i);
        CompoundTag b = book(l);
        int day = (int) (l.getGameTime() / 24000) + 1, again = b.getInt("FlagDay") == day ? b.getInt("FlagAgain") : 0;
        b.putInt("FlagDay", day);
        b.putInt("FlagAgain", again + 1);
        DOWN.put(i, l.getGameTime() + (again < 6 ? 6000 : 24000));      // (the sappers set it up again so many times a day)
        STAND.getOrDefault(i, List.of()).forEach(Entity::discard);
        int men = 0;
        for (Mob m : MetroLife.all(l)) {
            if (m.getTags().contains(MetroLife.GUARD) && m.position().distanceToSqr(at) < 16 * 16) {
                men++;
                m.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 200, 0));
                m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 200, 0));
            }
        }
        l.playSound(null, BlockPos.containing(at), SoundEvents.PIGLIN_BRUTE_ANGRY, SoundSource.HOSTILE, 2F, .7F);
        guilty(p, l, "指揮旗が折れた" + (men > 0 ? "――まわりの兵" + men + "人が浮き足立つ" : ""));
    }

    // ---- the wind of heat

    /** No roof within a dozen blocks over that place. */
    static boolean open(ServerLevel l, BlockPos p) {
        for (int k = 2; k < 14; k++) {
            if (!l.getBlockState(p.above(k)).getCollisionShape(l, p.above(k)).isEmpty()) {
                return false;
            }
        }
        return true;
    }

    static void heat(ServerLevel l, MetroPlan plan, List<ServerPlayer> here, long t) {
        if (t >= WARN + HOT) {
            return;
        }
        for (ServerPlayer p : here) {
            if (p.isSpectator() || !plan.quarter(p.getBlockX(), p.getBlockZ()).equals("大鍛造区")) {
                continue;
            }
            boolean open = open(l, p.blockPosition());
            if (t < WARN) {
                if (t < 10) {
                    l.playSound(null, p.blockPosition(), SoundEvents.FIRE_AMBIENT, SoundSource.AMBIENT, 2F, .5F);
                    p.displayClientMessage(Component.literal("§6〔熱風の鐘〕§f まもなく熱波が通る――屋根の下か横道へ"), true);
                }
                l.sendParticles(ParticleTypes.CRIMSON_SPORE, p.getX(), p.getY() + 1, p.getZ(), 20, 8, 2, 8, 0);
                continue;
            }
            l.sendParticles(ParticleTypes.FLAME, p.getX() - 6, p.getY() + 1.2, p.getZ(), 14, 5, 1.2, 5, .05);
            l.sendParticles(new DustParticleOptions(new Vector3f(1F, .3F, .1F), 2F), p.getX(), p.getY() + 1.2, p.getZ(), 16, 6, 1.4, 6, 0);
            if (t % 20 < 10 && open && !p.hasEffect(MobEffects.FIRE_RESISTANCE) && !p.isCreative() && p.getHealth() > 4) {     // (it scorches, it does not kill)
                p.hurt(l.damageSources().hotFloor(), 1);
                burnt++;
            }
        }
    }

    // ---- the stones

    private static void stones(ServerLevel l, List<ServerPlayer> here, long now) {
        if (now % 10 == 7 && !STONES.isEmpty() || now % 120 == 7) {
            STONES.entrySet().removeIf(e -> {
                Stone s = e.getValue();
                long left = s.when - now;
                if (left > 0) {
                    double r = 3.2;
                    for (int k = 0; k < 28; k++) {
                        l.sendParticles(new DustParticleOptions(new Vector3f(.15F, .05F, .05F), 1.8F), s.at.x + Math.cos(k * .2244) * r, s.at.y + .15, s.at.z + Math.sin(k * .2244) * r, 1, 0, 0, 0, 0);
                    }
                    if (left <= 20 && s.shown.size() == 1) {
                        s.shown.get(0).teleportTo(s.at.x, s.at.y + .2, s.at.z);
                        s.shown.add(s.shown.get(0));
                    }
                    return false;
                }
                s.shown.forEach(Entity::discard);
                l.sendParticles(ParticleTypes.EXPLOSION, s.at.x, s.at.y + .6, s.at.z, 5, 1.4, .4, 1.4, 0);
                l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.BLACKSTONE.defaultBlockState()), s.at.x, s.at.y + .4, s.at.z, 60, 1.8, .6, 1.8, .1);
                l.playSound(null, BlockPos.containing(s.at), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 1.6F, .6F);
                for (ServerPlayer p : tester != null ? List.of(tester) : l.players()) {
                    if (p.position().distanceToSqr(s.at) < 3.2 * 3.2) {
                        p.hurt(l.damageSources().explosion(null, null), 9);
                    }
                }
                return true;
            });
        }
        if (now % 120 != 7 || MetroLaw.of(l).alarm() < 3) {
            return;
        }
        for (ServerPlayer p : here) {
            BlockPos q = p.blockPosition();
            if (p.isCreative() || p.isSpectator() || STONES.containsKey(p.getUUID()) || !MetroLaw.of(l).sought(l, p.getUUID()) || l.getHeight(Heightmap.Types.MOTION_BLOCKING, q.getX(), q.getZ()) > q.getY() + 1 || stock(l, 0) < 1) {
                continue;
            }
            stock(l, 0, -2);                                            // (every stone is out of the same store as their swords)
            thrown++;
            Vec3 at = p.position();
            Entity s = MetroTaboo.show(l, MetroTaboo.block("blackstone", -.8F, 0, -.8F, 1.6F, 1.6F, 1.6F, 2), at.x, at.y + 42, at.z);
            STONES.put(p.getUUID(), new Stone(at, now + 50, new ArrayList<>(List.of(s))));
            l.playSound(null, q, SoundEvents.TRIDENT_RIPTIDE_3.value(), SoundSource.HOSTILE, 1.4F, .5F);
            p.displayClientMessage(Component.literal("§c〔投石〕§f 足もとの影から離れろ"), true);
        }
    }

    static int out() {
        return STONES.size() + BEARERS.size() * 100;
    }
}
