package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.realm.Realm.Lot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;

/**
 * (r117, the user: "クリエイトの施設見学して大体のアイテムを採掘生産できるように") The works of a grown country (tools/mc/factory.py). Whoever lays a pattern in the chest at its desk has the thing made: they reckon what it is made of
 * down to ore, wood, harvest and hunt (Makings), bring that in (what the quarry has dug lies ready, Quarry), and carry it from bench to bench - crushed, washed, smelted, mixed, pressed, sawn, put together, filled - each step where
 * it belongs, by hands that turn the cranks; then it lies in the other chest with a note of how it came about, the pattern beside it. The dearer, the longer, and the fewer at once. When nobody asks for anything they make
 * what a town uses. A thing nobody can make from what the land gives comes back with a word to say so.
 */
final class Factory {
    static final String PLAN = "factory";
    private static final int EVERY = 5;
    /** So much of the labour one pair of hands does in five ticks; no order larger than this at once. */
    private static final double STROKE = 0.7, BATCH = 1500;

    enum Bench {
        CRUSH, WASH, SMELT, MIX, PRESS, SAW, FRAME, DEPLOY, FILL, STORE
    }

    static Bench bench(String how) {
        return switch (how) {
            case "破砕", "石臼" -> Bench.CRUSH;
            case "水洗い", "魂の風" -> Bench.WASH;
            case "精錬", "燻製", "焼く" -> Bench.SMELT;
            case "ミキサー", "圧縮" -> Bench.MIX;
            case "プレス" -> Bench.PRESS;
            case "丸鋸", "石切り" -> Bench.SAW;
            case "取り付け", "研磨" -> Bench.DEPLOY;
            case "充填", "抜き取り" -> Bench.FILL;
            case "運び込み" -> Bench.STORE;
            default -> Bench.FRAME;
        };
    }

    /** Where one stands at it, what lies there to be seen, and its cranks. */
    static final class Place {
        BlockPos at, tray;
        final List<BlockPos> cranks = new ArrayList<>();
    }

    /** One thing that is being made. */
    static final class Order {
        ItemStack pattern;
        Makings.Plan plan;
        List<Makings.Step> steps;
        double all, done;
        boolean own;
        long since;

        int at() {
            return Mth.clamp((int) (done / all * steps.size()), 0, steps.size() - 1);
        }
    }

    private static final class Post {
        Crew.Hand hand;
        int step = -1;
        Entity shown;
        long from;
    }

    final Map<Bench, Place> places = new EnumMap<>(Bench.class);
    final List<Post> posts = new ArrayList<>();
    Lot lot;
    BlockPos orders, goods;
    Order order;
    private int seen = -1, own;
    private long mustered, looked, nextOwn;
    /** For the checks. */
    static int made, refused;

    static boolean wants(Realm r, long now) {
        return r.stage() >= 4 && r.has("workshop") && !Land.keepGround(r) && !r.has(PLAN) && now >= r.nextWorks && r.worksTries < 8 && Workshop.present();
    }

    static Lot place(ServerLevel l, Realm r, Plan p, int miss) {
        return Land.find(l, r, PLAN, p, r.half + 14 + Math.min(p.w, p.d) / 2, r.half + 56 + 12 * Mth.clamp(miss - 3, 0, 4), 5 + 3 * Math.min(miss, 4));
    }

    boolean has(Mob m) {
        for (Post p : posts) {
            if (p.hand != null && p.hand.mob == m) {
                return true;
            }
        }
        return false;
    }

    void climb() {
        for (Post p : posts) {
            if (p.hand != null) {
                Crew.climb(p.hand);
            }
        }
    }

    void disband() {
        for (Post p : posts) {
            free(p);
        }
        posts.clear();
    }

    private static void free(Post p) {
        if (p.shown != null) {
            p.shown.discard();
            p.shown = null;
        }
        if (p.hand != null) {
            Crew.bare(p.hand.mob);
            p.hand = null;
        }
        p.step = -1;
    }

    // ------------------------------------------------------------------------------------- where everything stands
    void survey(ServerLevel l, Realm r) {
        places.clear();
        lot = null;
        orders = goods = null;
        for (Lot o : r.lots) {
            if (o.done && o.plan.equals(PLAN)) {
                lot = o;
            }
        }
        Plan p = lot == null ? null : Plan.of(l, r, PLAN);
        if (p == null || !Rampart.fits(p, lot)) {
            lot = null;
            return;
        }
        Map<String, List<BlockPos>> by = new LinkedHashMap<>();
        BlockPos desk = null;
        List<Plan.Part> chests = new ArrayList<>();
        Plan.Part lectern = null;
        for (Plan.Part q : p.parts) {
            BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
            String id = Workshop.id(q.state());
            by.computeIfAbsent(id, k -> new ArrayList<>()).add(at);
            if (q.state().is(Blocks.LECTERN)) {
                desk = at;
                lectern = q;
            } else if (q.state().getBlock() instanceof ChestBlock) {
                chests.add(q);
            }
        }
        List<BlockPos> cranks = by.getOrDefault("create:hand_crank", List.of()), trays = by.getOrDefault("create:depot", List.of());
        place(Bench.CRUSH, by.get("create:crushing_wheel"), trays, cranks, 1.6);
        place(Bench.WASH, by.get("create:encased_fan"), trays, cranks, 1.2);
        place(Bench.SMELT, by.get("minecraft:blast_furnace"), List.of(), List.of(), 0);
        place(Bench.MIX, by.get("create:basin"), List.of(), cranks, 2.4);
        place(Bench.PRESS, by.get("create:mechanical_press"), trays, cranks, 1.2);
        place(Bench.SAW, by.get("create:mechanical_saw"), trays, cranks, 1.2);
        place(Bench.FRAME, by.get("create:mechanical_crafter"), trays, List.of(), 0);
        place(Bench.DEPLOY, by.get("create:deployer"), trays, List.of(), 0);
        place(Bench.FILL, by.get("create:spout"), trays, List.of(), 0);
        if (desk != null && chests.size() >= 2) {
            Plan.Part d = lectern;
            chests.sort(Comparator.comparingInt(c -> Math.abs(c.x() - d.x()) + Math.abs(c.z() - d.z()) + 4 * Math.abs(c.y() - d.y())));
            Plan.Part a = chests.get(0), b = chests.get(1);
            boolean left = a.x() < b.x();
            orders = p.at(left ? a : b, lot.turn, lot.x, lot.y, lot.z);
            goods = p.at(left ? b : a, lot.turn, lot.x, lot.y, lot.z);
            name(l, orders, "国の注文箱（ほしい物の見本を入れてください）");
            name(l, goods, "受け取り箱");
            for (int i = 2; i < chests.size(); i++) {                   // the store at the back
                Place s = places.computeIfAbsent(Bench.STORE, k -> new Place());
                s.at = s.tray = p.at(chests.get(i), lot.turn, lot.x, lot.y, lot.z);
            }
        }
    }

    private void place(Bench b, List<BlockPos> what, List<BlockPos> trays, List<BlockPos> cranks, double near) {
        if (what == null || what.isEmpty()) {
            return;
        }
        Place p = new Place();
        BlockPos m = what.get(what.size() / 2);
        p.tray = trays.stream().min(Comparator.comparingDouble(t -> what.stream().mapToDouble(w -> w.distSqr(t)).min().orElse(99))).orElse(m.above());
        p.at = trays.isEmpty() ? m : p.tray;
        for (BlockPos c : cranks) {
            if (what.stream().anyMatch(w -> w.distSqr(c) <= near * near + .01)) {
                p.cranks.add(c);
            }
        }
        places.put(b, p);
    }

    private static void name(ServerLevel l, BlockPos at, String text) {
        if (l.isLoaded(at) && l.getBlockEntity(at) instanceof RandomizableContainerBlockEntity c && !c.hasCustomName()) {
            c.setLootTable(null);
            CompoundTag t = c.saveWithoutMetadata(l.registryAccess());
            t.putString("CustomName", Component.Serializer.toJson(Component.literal(text), l.registryAccess()));
            c.loadWithComponents(t, l.registryAccess());
            c.setChanged();
        }
    }

    // ------------------------------------------------------------------------------------- the day's work, every fifth tick
    void tick(ServerLevel l, Realm r, long now) {
        int n = (int) r.lots.stream().filter(o -> o.done && o.plan.equals(PLAN)).count();
        if (n != seen) {
            disband();
            survey(l, r);
            seen = n;
        }
        if (lot == null || orders == null || !l.isPositionEntityTicking(orders)) {
            disband();
            return;
        }
        if (now - looked >= 100) {
            looked = now;
            Makings m = Makings.of(l);
            if (m != null) {
                if (order == null || order.own) {
                    desk(l, r, m, now);
                }
                if (order == null && now >= nextOwn) {
                    nextOwn = now + 2400;
                    own(l, r, m, now);
                }
            }
        }
        boolean hours = r.dark || l.isDay();
        if (now - mustered >= 40 || !hours) {
            mustered = now;
            muster(l, r, hours);
        }
        if (order == null) {
            return;
        }
        int cur = order.at(), k = 0;
        for (Post p : posts) {
            if (p.hand != null) {
                int step = Math.min(order.steps.size() - 1, cur + k++);
                hand(l, r, p, step, now);
            }
        }
        if (order.done >= order.all) {
            finish(l, r, now);
        }
    }

    private void muster(ServerLevel l, Realm r, boolean hours) {
        int most = !hours || order == null ? 0 : Mth.clamp(r.head / 4, 1, 4), have = 0;
        while (posts.size() < 4) {
            posts.add(new Post());
        }
        for (Post p : posts) {
            if (p.hand != null && (have >= most || !Crew.fit(p.hand.mob, r) || !r.about(p.hand.mob.getX(), p.hand.mob.getZ(), 110))) {
                free(p);
            }
            have += p.hand != null ? 1 : 0;
        }
        if (have >= most) {
            return;
        }
        List<Mob> people = Realms.get(l).people(l, r);
        people.removeIf(m -> !Crew.fit(m, r) || busy(r, m));
        for (Post p : posts) {
            if (have >= most || people.isEmpty()) {
                return;
            }
            if (p.hand == null) {
                Mob m = people.stream().min(Comparator.comparingDouble(q -> q.distanceToSqr(orders.getX(), orders.getY(), orders.getZ()))).orElseThrow();
                people.remove(m);
                p.hand = new Crew.Hand(m);
                p.hand.indoors = lot.box(1);
                have++;
            }
        }
    }

    /** At other work already. */
    static boolean busy(Realm r, Mob m) {
        return r.shop.has(m) || r.works.has(m) || r.pit.has(m) || r.crew != null && r.crew.hands.stream().anyMatch(h -> h.mob == m);
    }

    /** At the bench of his step: there, he does his share of it. */
    private void hand(ServerLevel l, Realm r, Post p, int step, long now) {
        Makings.Step s = order.steps.get(step);
        Place at = places.getOrDefault(bench(s.how()), places.get(Bench.FRAME));
        if (at == null) {
            order.done += STROKE;
            return;
        }
        if (p.step != step) {
            if (p.shown != null) {
                p.shown.discard();
                p.shown = null;
            }
            p.step = step;
            p.from = now;
        }
        BlockPos foot = foot(l, at.at);
        if (!Crew.there(p.hand.mob, foot, 2.1) || Math.abs(p.hand.mob.getY() - foot.getY()) > 2) {
            Crew.walk(p.hand, foot);
            if (p.hand.lost > 500) {                                    // he does not find the way: another
                free(p);
            }
            return;
        }
        p.hand.lost = 0;
        p.hand.mob.getNavigation().stop();
        p.hand.mob.getLookControl().setLookAt(at.tray.getX() + .5, at.tray.getY() + .6, at.tray.getZ() + .5);
        for (int i = 0; i < at.cranks.size(); i++) {
            Workshop.crank(l, at.cranks.get(i), i % 2 == 1);
        }
        if (now % 10 < EVERY) {
            p.hand.mob.swing(net.minecraft.world.InteractionHand.MAIN_HAND, true);
        }
        if (p.shown == null) {
            p.shown = show(l, at.tray, new ItemStack(s.out()));
        }
        if (now % 20 < EVERY) {
            noise(l, bench(s.how()), at.tray, s.out());
        }
        order.done += STROKE;
    }

    /** The thing itself upon the tray, to be seen and not to be taken. */
    private static Entity show(ServerLevel l, BlockPos on, ItemStack what) {
        CompoundTag c = new CompoundTag();
        c.putString("id", "minecraft:item_display");
        c.put("item", what.save(l.registryAccess()));
        c.putString("item_display", "ground");
        c.putString("billboard", "vertical");
        return EntityType.loadEntityRecursive(c, l, q -> {
            q.moveTo(on.getX() + .5, on.getY() + 1.0, on.getZ() + .5, 0, 0);
            q.addTag(SHOWN);
            return l.addFreshEntity(q) ? q : null;
        });
    }

    static final String SHOWN = "OrorShown";

    private static void noise(ServerLevel l, Bench b, BlockPos at, Item what) {
        double x = at.getX() + .5, y = at.getY() + 1.1, z = at.getZ() + .5;
        SoundEvent s = switch (b) {
            case CRUSH -> SoundEvents.GRINDSTONE_USE;
            case WASH -> SoundEvents.GENERIC_SPLASH;
            case SMELT -> SoundEvents.BLASTFURNACE_FIRE_CRACKLE;
            case MIX -> SoundEvents.BREWING_STAND_BREW;
            case PRESS -> SoundEvents.PISTON_EXTEND;
            case SAW -> SoundEvents.UI_STONECUTTER_TAKE_RESULT;
            case DEPLOY -> SoundEvents.SMITHING_TABLE_USE;
            case FILL -> SoundEvents.BOTTLE_FILL;
            case STORE -> SoundEvents.BARREL_OPEN;
            default -> SoundEvents.CRAFTER_CRAFT;
        };
        l.playSound(null, x, y, z, s, SoundSource.BLOCKS, 0.35F, 0.9F + l.random.nextFloat() * .2F);
        switch (b) {
            case CRUSH, SAW -> {
                Block of = Block.byItem(what);
                l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, (of == Blocks.AIR ? Blocks.COBBLESTONE : of).defaultBlockState()), x, y, z, 8, .3, .1, .3, 0);
            }
            case WASH -> l.sendParticles(ParticleTypes.SPLASH, x, y, z, 10, .3, .1, .3, 0);
            case SMELT -> l.sendParticles(ParticleTypes.FLAME, x, y - .4, z, 5, .3, .2, .3, .01);
            case MIX -> l.sendParticles(ParticleTypes.CLOUD, x, y, z, 3, .2, .1, .2, 0);
            default -> l.sendParticles(ParticleTypes.CRIT, x, y, z, 4, .2, .1, .2, .05);
        }
    }

    private BlockPos foot(ServerLevel l, BlockPos at) {
        BlockPos on = new BlockPos(at.getX(), lot.y + 1, at.getZ()), best = null;
        double least = 99;
        for (BlockPos q : BlockPos.betweenClosed(on.offset(-2, 0, -2), on.offset(2, 0, 2))) {
            double d = q.distSqr(on);
            if (d > 0 && d < least && Keeper.free(l, q)) {
                least = d;
                best = q.immutable();
            }
        }
        return best == null ? on.relative(net.minecraft.core.Direction.SOUTH, 2) : best;
    }

    // ------------------------------------------------------------------------------------- the desk
    /** Whether somebody has laid a pattern there. */
    private void desk(ServerLevel l, Realm r, Makings m, long now) {
        if (!(l.getBlockEntity(orders) instanceof RandomizableContainerBlockEntity c)) {
            return;
        }
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack s = c.getItem(i);
            if (s.isEmpty()) {
                continue;
            }
            if (s.getCount() > 1) {                                     // (one is enough to be known by: the rest goes back at once)
                put(l, goods, s.split(s.getCount() - 1));
                c.setChanged();
            }
            Order o = order(m, r, s.getItem(), false, now);
            if (o == null) {                                            // nobody here knows how
                refused++;
                ItemStack back = c.removeItemNoUpdate(i);
                c.setChanged();
                put(l, goods, back);
                put(l, goods, note("この品は、この国では作れません", List.of("材料が土地から採れないか、作り方が知られていません。", "神々の武器や、宝箱・ボスからしか出ない物がそうです。")));
                Realms.tell(l, r, "工廠：「" + back.getHoverName().getString() + "」の作り方は、この国では分かりません（見本は受け取り箱へ戻しました）", false);
                Realms.LOG.info("FACTORY-REFUSED {\"what\":\"{}\"}", back.getItem());
                return;
            }
            o.pattern = s.copyWithCount(1);
            order = o;
            for (Post p : posts) {
                p.step = -1;
            }
            Realms.tell(l, r, "工廠：「" + s.getHoverName().getString() + "」×" + o.plan.many() + " の注文を受けました（工程 " + (o.steps.size() - 1) + "、およそ" + Math.max(1, (int) Math.ceil(o.all / STROKE * EVERY / 20 / 60
                / Mth.clamp(r.head / 4, 1, 4))) + "分）", false);
            return;
        }
    }

    /** So many of it as the labour of one order allows. */
    static int batch(Makings m, Item what) {
        return Mth.clamp((int) (BATCH / Math.max(.05, m.labour(what))), 1, Math.min(64, what.getDefaultMaxStackSize()));
    }

    Order order(Makings m, Realm r, Item what, boolean own, long now) {
        if (!m.can(what)) {
            return null;
        }
        Makings.Plan p = m.plan(what, batch(m, what));
        if (p == null) {
            return null;
        }
        Order o = new Order();
        o.plan = p;
        o.own = own;
        o.since = now;
        o.steps = new ArrayList<>();
        Item first = p.raw().keySet().stream().findFirst().orElse(what);
        o.steps.add(new Makings.Step("運び込み", first, p.raw().values().stream().mapToInt(Integer::intValue).sum()));
        o.steps.addAll(p.steps());
        o.all = Math.max(12, p.labour());
        for (var e : p.raw().entrySet()) {                              // what the quarry has brought up need not be fetched
            int have = Math.min(e.getValue(), r.pile.getOrDefault(e.getKey(), 0));
            if (have > 0) {
                r.pile.merge(e.getKey(), -have, Integer::sum);
                o.all = Math.max(12, o.all - have * m.labour(e.getKey()) * .8);
            }
        }
        r.pile.values().removeIf(v -> v <= 0);
        return o;
    }

    private void finish(ServerLevel l, Realm r, long now) {
        Order o = order;
        order = null;
        made++;
        nextOwn = Math.max(nextOwn, now + 1200);
        ItemStack out = new ItemStack(o.plan.what(), o.plan.many());
        Realms.LOG.info("FACTORY-MADE {\"what\":\"{}\",\"many\":{},\"steps\":{},\"raw\":\"{}\",\"labour\":{},\"seconds\":{},\"own\":{}}", o.plan.what(), o.plan.many(), o.steps.size(), o.plan.raw(), (int) o.all, (now - o.since) / 20, o.own);
        for (Post p : posts) {
            if (p.shown != null) {
                p.shown.discard();
                p.shown = null;
            }
            p.step = -1;
        }
        if (o.own) {
            Place s = places.get(Bench.STORE);
            r.store += s != null && put(l, s.at, out) ? 0 : o.all * .3;
            return;
        }
        if (l.getBlockEntity(orders) instanceof RandomizableContainerBlockEntity c) {
            boolean there = false;
            for (int i = 0; i < c.getContainerSize() && !there; i++) {
                if (ItemStack.isSameItem(c.getItem(i), o.pattern)) {
                    put(l, goods, c.removeItem(i, 1));
                    c.setChanged();
                    there = true;
                }
            }
            if (!there) {                                               // he has taken his pattern back: it is not wanted any more
                r.store += o.all * .3;
                Realms.tell(l, r, "工廠：見本がなくなっていたので、注文を取りやめました", false);
                return;
            }
        }
        put(l, goods, out);
        put(l, goods, note(out.getHoverName().getString() + " ×" + o.plan.many() + " の作り方", tale(o)));
        Realms.tell(l, r, "工廠：「" + out.getHoverName().getString() + "」×" + o.plan.many() + " ができました。受け取り箱にあります", false);
        l.playSound(null, goods, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 1.5F, 1.2F);
    }

    /** What it was made of, and by which crafts, one after the other. */
    private static List<String> tale(Order o) {
        List<String> t = new ArrayList<>();
        StringBuilder raw = new StringBuilder("材料：");
        int n = 0;
        for (var e : o.plan.raw().entrySet()) {
            if (n++ == 6) {
                raw.append("ほか");
                break;
            }
            raw.append(n > 1 ? "、" : "").append(new ItemStack(e.getKey()).getHoverName().getString()).append("×").append(e.getValue());
        }
        t.add(raw.toString());
        List<Makings.Step> s = o.plan.steps();
        for (int i = Math.max(0, s.size() - 10); i < s.size(); i++) {
            t.add(s.get(i).how() + " → " + new ItemStack(s.get(i).out()).getHoverName().getString() + "×" + s.get(i).many());
        }
        return t;
    }

    private static ItemStack note(String title, List<String> lines) {
        ItemStack p = new ItemStack(Items.PAPER);
        p.set(DataComponents.CUSTOM_NAME, Component.literal("§e" + title));
        List<Component> lore = new ArrayList<>();
        lines.forEach(x -> lore.add(Component.literal("§7" + x)));
        p.set(DataComponents.LORE, new ItemLore(lore));
        return p;
    }

    /** Into that chest; what finds no room lies before it. */
    private static boolean put(ServerLevel l, BlockPos at, ItemStack s) {
        if (s.isEmpty()) {
            return true;
        }
        if (l.getBlockEntity(at) instanceof RandomizableContainerBlockEntity c) {
            ItemStack left = HopperBlockEntity.addItem(null, c, s, null);
            c.setChanged();
            if (left.isEmpty()) {
                return true;
            }
            s = left;
        }
        Block.popResource(l, at.above(), s);
        return false;
    }

    // ------------------------------------------------------------------------------------- for the town itself
    private static final String[] OWN = {"minecraft:glass", "minecraft:bricks", "minecraft:lantern", "minecraft:paper", "minecraft:arrow", "minecraft:iron_pickaxe", "create:brass_ingot", "minecraft:rail", "minecraft:book", "minecraft:chain",
        "minecraft:bread", "create:electron_tube", "minecraft:iron_axe", "minecraft:white_concrete_powder", "create:precision_mechanism", "minecraft:copper_block", "minecraft:target", "create:iron_sheet", "minecraft:spyglass"};

    private void own(ServerLevel l, Realm r, Makings m, long now) {
        Place s = places.get(Bench.STORE);
        if (s == null || r.store < 100 || !(l.getBlockEntity(s.at) instanceof RandomizableContainerBlockEntity c) || !(r.dark || l.isDay())) {
            return;
        }
        for (int i = 0; i < OWN.length; i++) {
            Item what = net.minecraft.core.registries.BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.parse(OWN[Math.floorMod(own++, OWN.length)]));
            if (what != Items.AIR && m.can(what) && Workshop.holds(c, what) < 32 && Keeper.room(c, new ItemStack(what))) {
                order = order(m, r, what, true, now);
                return;
            }
        }
    }

    @net.neoforged.fml.common.EventBusSubscriber(modid = "oror_supreme_bosses")
    public static final class Gone {
        private Gone() {
        }

        /** What was shown on a tray when the world was last written down is not there any more. */
        @net.neoforged.bus.api.SubscribeEvent
        public static void joins(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent e) {
            if (e.loadedFromDisk() && !e.getLevel().isClientSide() && e.getEntity().getTags().contains(SHOWN)) {
                e.setCanceled(true);
            }
        }

        /** /oror makings <item>: how it is made here, all the way down. For everyone. */
        @net.neoforged.bus.api.SubscribeEvent
        public static void commands(net.neoforged.neoforge.event.RegisterCommandsEvent e) {
            e.getDispatcher().register(net.minecraft.commands.Commands.literal("oror").then(net.minecraft.commands.Commands.literal("makings")
                .then(net.minecraft.commands.Commands.argument("item", net.minecraft.commands.arguments.item.ItemArgument.item(e.getBuildContext())).executes(c -> {
                    Item what = net.minecraft.commands.arguments.item.ItemArgument.getItem(c, "item").getItem();
                    Makings m = Makings.of(c.getSource().getServer().overworld());
                    if (m == null) {
                        c.getSource().sendFailure(Component.literal("作り方を調べているところです。少し待って、もう一度"));
                        return 0;
                    }
                    String name = new ItemStack(what).getHoverName().getString();
                    Makings.Plan p = m.can(what) ? m.plan(what, batch(m, what)) : null;
                    if (p == null) {
                        c.getSource().sendFailure(Component.literal("「" + name + "」は、国の工廠では作れません"));
                        return 0;
                    }
                    Order o = new Order();
                    o.plan = p;
                    c.getSource().sendSuccess(() -> Component.literal("§e" + name + " ×" + p.many() + "§7（手間 " + (int) p.labour() + "）\n§7" + String.join("\n§7", tale(o))), false);
                    return 1;
                }))));
        }
    }
}
