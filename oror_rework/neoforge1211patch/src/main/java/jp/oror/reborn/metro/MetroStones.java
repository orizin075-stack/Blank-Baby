package jp.oror.reborn.metro;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * (r121) Rough stones. Nobody can see into one; three little windows may be ground into it, and each shows a colour that is right six times in ten. After every window the yard offers a price for the stone as it lies, reckoned from what has been seen; or one
 * cuts it. And about the city lie a few rough stones a day, and by the water the flowers that open only at night.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroStones {
    private static final String[] GRADE = {"§8ただの石", "§f白い筋", "§a緑の玉", "§b青い玉", "§d紫の宝玉", "§6虹の宝玉"};
    private static final Item[] FACE = {Items.GRAY_DYE, Items.WHITE_DYE, Items.EMERALD, Items.DIAMOND, Items.AMETHYST_SHARD, Items.NETHER_STAR};
    private static final int[] PARTS = {550, 220, 140, 60, 25, 5};
    private static final double[] WORTH = {0, .5, 1.5, 3, 8, 50};
    private static final int[] PRICE = {50, 250, 1000};

    private static final class Stone {
        int price, grade, seen, offer;
        boolean found;
        final int[] shows = new int[3];
    }

    private static final Map<UUID, Stone> HELD = new HashMap<>();

    private MetroStones() {
    }

    // ---- what is in a stone

    private static int grade(RandomSource r) {
        int n = r.nextInt(1000), g = 0;
        while (n >= PARTS[g]) {
            n -= PARTS[g++];
        }
        return g;
    }

    /** How likely a stone of that grade shows that colour. */
    private static double shows(int grade, int colour) {
        int d = Math.abs(grade - colour);
        double edge = grade == 0 || grade == 5 ? .4 : .2;
        return d == 0 ? .6 : d == 1 ? edge : 0;
    }

    private static int look(RandomSource r, int grade) {
        double q = r.nextDouble();
        return q < .6 ? grade : grade == 0 ? 1 : grade == 5 ? 4 : q < .8 ? grade - 1 : grade + 1;
    }

    /** What the stone is worth on the average, by what the windows have shown. */
    private static double mean(Stone s) {
        double all = 0, sum = 0;
        for (int g = 0; g < 6; g++) {
            double w = PARTS[g];
            for (int i = 0; i < s.seen; i++) {
                w *= shows(g, s.shows[i]);
            }
            all += w;
            sum += w * WORTH[g];
        }
        return sum / all;
    }

    private static void offer(Stone s) {
        s.offer = (int) Math.floor(s.price * mean(s) * .96);
    }

    static void open(ServerPlayer p, ServerLevel l) {
        Stone s = HELD.get(p.getUUID());
        if (s != null) {
            bench(p, l, s);
            return;
        }
        int found = MetroDealer.bag(l, p.getUUID(), "Rough");
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            int price = PRICE[i];
            boolean may = price <= MetroChips.most(p, l);
            MetroWorks.chose(q, 10 + i * 2, new ItemStack(new Item[] {Items.TUFF, Items.DEEPSLATE, Items.CRYING_OBSIDIAN}[i]), (may ? "§e" : "§8") + new String[] {"川原の原石", "山の原石", "奥山の原石"}[i] + "　" + price + "枚",
                "虹 50倍・紫 8倍・青 3倍・緑 1.5倍・白 0.5倍・石 0\n見込み 0.5・2.5・6・14・22・55％　戻る割合 95％" + (may ? "" : "\n§c" + price + "枚は、銀の客から"), t -> {
                    if (may && !HELD.containsKey(t.getUUID()) && MetroChips.stake(t, l, price)) {
                        take(t, l, price, false);
                        open(t, l);
                    }
                });
        }
        MetroWorks.chose(q, 16, new ItemStack(Items.TUFF, Math.clamp(found, 1, 64)), found > 0 ? "§a拾った原石を割る（" + found + "個）" : "§7拾った原石はない", "街のあちこちに落ちている。1個30枚の原石として割る", t -> {
            if (!HELD.containsKey(t.getUUID()) && MetroDealer.bag(l, t.getUUID(), "Rough") > 0) {
                MetroDealer.bag(l, t.getUUID(), "Rough", -1);
                take(t, l, 30, true);
                open(t, l);
            }
        });
        q.add(MetroChips.purse(22, p, l));
        MetroMenu.redo(p, "石割り広場", 3, q);
    }

    /** (the pictures) One with two windows in it. */
    static void take(ServerPlayer p, ServerLevel l, int price, boolean found, boolean open) {
        if (!HELD.containsKey(p.getUUID())) {
            take(p, l, price, found);
        }
        HELD.get(p.getUUID()).seen = 2;
        offer(HELD.get(p.getUUID()));
        open(p, l);
    }

    private static void take(ServerPlayer p, ServerLevel l, int price, boolean found) {
        Stone s = new Stone();
        s.price = price;
        s.found = found;
        s.grade = grade(l.getRandom());
        for (int i = 0; i < 3; i++) {
            s.shows[i] = look(l.getRandom(), s.grade);
        }
        offer(s);
        HELD.put(p.getUUID(), s);
    }

    private static void bench(ServerPlayer p, ServerLevel l, Stone s) {
        List<MetroMenu.Choice> q = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            boolean seen = i < s.seen, next = i == s.seen;
            MetroWorks.chose(q, 2 + i * 2, new ItemStack(seen ? FACE[s.shows[i]] : Items.TUFF), seen ? "窓" + (i + 1) + "：" + GRADE[s.shows[i]] : next ? "§e窓を開けてみる" : "§7まだ開けていない", seen ? "中身とは、10回に6回だけ一致する" : "", t -> {
                if (next && HELD.get(t.getUUID()) == s) {
                    s.seen++;
                    offer(s);
                    MetroHouse.sound(t, SoundEvents.GRINDSTONE_USE, 1.5F);
                    bench(t, l, s);
                }
            });
        }
        MetroWorks.chose(q, 20, MetroCoin.icon(s.offer), "§eこのまま売る　" + s.offer + "枚", "窓の色から見積もった値段", t -> end(t, l, s, false));
        MetroWorks.chose(q, 24, new ItemStack(Items.IRON_PICKAXE), "§6割る！", "中身がそのまま払い戻しになる（" + s.price + "枚の石）", t -> end(t, l, s, true));
        MetroMenu.redo(p, "石割り広場", 3, q);
    }

    private static void end(ServerPlayer p, ServerLevel l, Stone s, boolean cut) {
        if (!HELD.remove(p.getUUID(), s)) {
            return;
        }
        int won = cut ? (int) Math.round(s.price * WORTH[s.grade]) : s.offer;
        MetroChips.won(l, p.getUUID(), won);
        if (!s.found) {
            MetroAudit.note(l, p.getUUID(), "STONE", s.price, won, cut ? GRADE[s.grade].substring(2) : "割らずに売った");
        }
        p.closeContainer();
        if (cut) {
            Vec3 c = p.position().add(p.getLookAngle().multiply(1.6, 0, 1.6)).add(0, 1.1, 0);
            MetroHouse.sparks(l, new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, net.minecraft.world.level.block.Blocks.TUFF.defaultBlockState()), c, 40, .3, .1);
            MetroHouse.sound(l, c, SoundEvents.DEEPSLATE_BREAK, 1F, .8F);
            MetroHouse.title(p, GRADE[s.grade], won > 0 ? "§e" + won + "枚" : "§8……", 36);
            if (s.grade > 2) {
                MetroHouse.sparks(l, ParticleTypes.END_ROD, c, 12 * s.grade, .3, .12);
                MetroHouse.sound(p, s.grade > 3 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, 1.2F);
                MetroPlay.points(p, l, s.grade);
            }
            if (s.grade > 3) {
                MetroHouse.all(l, "§6《石割り広場》§e" + p.getGameProfile().getName() + "§f の石から " + GRADE[s.grade] + "§f が出た！（" + won + "枚）");
            }
        } else {
            MetroHouse.bar(p, "§e" + won + "枚で売った。§7中身は、" + GRADE[s.grade] + "§7だった");
        }
    }

    // ---- what lies about the city

    private record Find(BlockPos at, boolean flower) {
    }

    static final String TAG = "oror_metro_find_";
    private static final int ROUGH = 18, FLOWER = 14;
    private static final List<Find> LIE = new ArrayList<>();
    private static final Map<Integer, List<Entity>> SHOWN = new HashMap<>();
    private static int lieOf = -1;
    private static long gone;

    /** This time's, by the plan alone: stones on the pavements, flowers on the lawns to the west and by the lake. */
    private static void scatter(ServerLevel l, MetroPlan plan) {
        int s = MetroHouse.shift(l);
        if (s == lieOf) {
            return;
        }
        lieOf = s;
        gone = 0;
        SHOWN.values().forEach(a -> a.forEach(Entity::discard));
        SHOWN.clear();
        LIE.clear();
        RandomSource r = RandomSource.create(s * 7919L + 121);
        for (int i = 0; i < ROUGH + FLOWER; i++) {
            boolean f = i >= ROUGH;
            for (int k = 0; k < 400; k++) {
                int x = f ? i % 2 == 0 ? -676 + r.nextInt(236) : 720 + r.nextInt(390) : -380 + r.nextInt(740), z = f ? i % 2 == 0 ? 320 + r.nextInt(228) : -128 + r.nextInt(14) : -860 + r.nextInt(1900);
                BlockPos at = MetroWorks.ground(plan, x, z, f && i % 2 == 0);
                if (at != null) {
                    LIE.add(new Find(at, f));
                    break;
                }
            }
        }
    }

    static void tick(ServerLevel l, MetroPlan plan) {
        if (l.getGameTime() % 20 != 13) {
            return;
        }
        scatter(l, plan);
        for (int i = 0; i < LIE.size(); i++) {
            Find f = LIE.get(i);
            List<Entity> have = SHOWN.computeIfAbsent(i, k -> new ArrayList<>());
            have.removeIf(Entity::isRemoved);
            boolean near = (gone >> i & 1) == 0 && l.players().stream().anyMatch(q -> q.blockPosition().distSqr(f.at) < (have.isEmpty() ? 56 * 56 : 76 * 76));
            if (!near || have.size() < 2) {
                have.forEach(Entity::discard);
                have.clear();
            }
            if (near && have.isEmpty() && l.isLoaded(f.at)) {
                double x = f.at.getX() + .5, y = f.at.getY(), z = f.at.getZ() + .5;
                have.add(MetroTaboo.show(l, f.flower ? MetroTaboo.block("torchflower", -.5F, 0, -.5F, 1, 1, 1, .8F) : MetroTaboo.block("tuff", -.32F, 0, -.32F, .64F, .5F, .64F, .8F), x, y, z));
                Entity hand = MetroTaboo.show(l, "{id:\"minecraft:interaction\",width:1f,height:1f,response:1b}", x, y, z);
                hand.addTag(TAG + i);
                have.add(hand);
            }
            if (!have.isEmpty() && l.getGameTime() % 60 == 13) {
                l.sendParticles(f.flower ? ParticleTypes.GLOW : ParticleTypes.WAX_OFF, f.at.getX() + .5, f.at.getY() + .6, f.at.getZ() + .5, 3, .3, .3, .3, 0);
            }
        }
    }

    @SubscribeEvent
    public static void touch(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getTarget().getType() != EntityType.INTERACTION || e.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) {
            return;
        }
        for (String t : e.getTarget().getTags()) {
            if (t.startsWith(TAG)) {
                pick(p, p.serverLevel(), Integer.parseInt(t.substring(TAG.length())));
                e.setCanceled(true);
                return;
            }
        }
    }

    static void pick(ServerPlayer p, ServerLevel l, int i) {
        if (i >= LIE.size() || (gone >> i & 1) != 0) {
            return;
        }
        gone |= 1L << i;
        Find f = LIE.get(i);
        List<Entity> have = SHOWN.remove(i);
        if (have != null) {
            have.forEach(Entity::discard);
        }
        MetroDealer.bag(l, p.getUUID(), f.flower ? "Flower" : "Rough", 1);
        MetroCard.did(l, p.getUUID(), "find", 1);
        MetroHouse.sound(l, Vec3.atCenterOf(f.at), f.flower ? SoundEvents.CAVE_VINES_PICK_BERRIES : SoundEvents.TUFF_BREAK, 1F, 1F);
        MetroHouse.bar(p, f.flower ? "§6夜光花§fを摘んだ（" + MetroDealer.bag(l, p.getUUID(), "Flower") + "輪）" : "§e原石§fを拾った（" + MetroDealer.bag(l, p.getUUID(), "Rough") + "個）§7　石割り広場で割れる");
    }

    static void over() {
        HELD.clear();
        SHOWN.clear();
        LIE.clear();
        lieOf = -1;
        gone = 0;
    }

    // ---- the checks
    static List<String> play(ServerPlayer p, ServerLevel l, MetroPlan plan) {
        List<String> bad = new ArrayList<>();
        RandomSource r = RandomSource.create(121);
        double cut = 0, sold = 0;
        int n = 300000;
        for (int i = 0; i < n; i++) {
            Stone s = new Stone();
            s.price = 1000;
            s.grade = grade(r);
            for (int k = 0; k < 3; k++) {
                s.shows[k] = look(r, s.grade);
            }
            s.seen = i % 4;
            offer(s);
            cut += WORTH[s.grade] / n;
            sold += s.offer / 1000.0 / n;
        }
        if (Math.abs(cut - .95) > .03 || Math.abs(sold - .912) > .03) {
            bad.add(String.format(Locale.ROOT, "the stones give back %.3f cut, %.3f sold", cut, sold));
        }
        UUID id = p.getUUID();
        HELD.clear();
        int had = MetroChips.has(l, id);
        open(p, l);
        MetroMenu.last.get(0).does().accept(p);
        Stone s = HELD.get(id);
        if (s == null || MetroChips.has(l, id) != had - 50 && had >= 50) {
            bad.add("no stone for 50: " + had + " -> " + MetroChips.has(l, id));
            return bad;
        }
        had = MetroChips.has(l, id);
        MetroMenu.last.get(0).does().accept(p);
        MetroMenu.last.get(1).does().accept(p);
        int seen = s.seen;
        MetroMenu.last.get(4).does().accept(p);
        if (seen != 2 || HELD.containsKey(id) || MetroChips.has(l, id) != had + (int) Math.round(50 * WORTH[s.grade])) {
            bad.add("the stone: windows " + seen + ", chips " + had + " -> " + MetroChips.has(l, id) + " for grade " + s.grade);
        }
        lieOf = -1;
        scatter(l, plan);
        int was = MetroDealer.bag(l, id, "Rough");
        pick(p, l, 0);
        pick(p, l, 0);
        if (LIE.size() < ROUGH + FLOWER - 2 || LIE.stream().filter(Find::flower).count() < FLOWER - 2 || MetroDealer.bag(l, id, "Rough") != was + 1) {
            bad.add("about the city lie " + LIE.size() + ", flowers " + LIE.stream().filter(Find::flower).count() + ", picked " + (MetroDealer.bag(l, id, "Rough") - was));
        }
        return bad;
    }
}
