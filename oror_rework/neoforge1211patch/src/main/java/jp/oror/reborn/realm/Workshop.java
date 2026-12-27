package jp.oror.reborn.realm;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.vehicle.Sbw;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * (r116, the user: "CreateModとかも村人が使ったりできるようにしたいけど重いよね") The machines' house (tools/mc/workshop.py), and those who work in it. Up to three of the place's people, each at one of the pack's
 * Create machines: he fetches what it takes from the place's own chests, puts it in with his own hands, stands at the crank and turns it as long as there is something in it, and carries what came of
 * it to a chest. The cranks turn only under a hand and stop when it lets go; nobody there, nothing runs but the wheel in its race. What is pressed and mixed there goes into the place's tanks and
 * helicopters (Arsenal): the next is ready in half the time and for half the store. Of the flour bread is baked.
 */
final class Workshop {
    enum Job {
        MILL("石臼"), PRESS("プレス機"), MIX("ミキサー"), SAW("丸鋸"), ROAST("送風かまど");

        final String say;

        Job(String say) {
            this.say = say;
        }
    }

    /**
     * (r116, the user: "どういうもの作って動かすかも調整お願い") One thing that is made there: of what, and how much of it the place wants to have. What is shortest of its measure is made first; of what there is enough of
     * nothing is made, and the machine stands. What lies in the workshop's own chests was put there to be worked, and is, whatever the store holds.
     */
    private record Make(Job job, List<Item> of, Item out, String say) {
    }

    private static final List<Make> MAKES = new ArrayList<>();

    private static List<Make> makes() {
        if (MAKES.isEmpty()) {
            MAKES.add(new Make(Job.MILL, List.of(Items.WHEAT), Items.BREAD, "パンが足りないので、粉をひきます"));
            MAKES.add(new Make(Job.MILL, List.of(Items.GRAVEL), Items.FLINT, "矢じりの火打石を作ります"));
            MAKES.add(new Make(Job.MILL, List.of(Items.SUGAR_CANE), Items.SUGAR, "砂糖をひきます"));
            for (Item[] f : new Item[][] {{Items.POPPY, Items.RED_DYE}, {Items.CORNFLOWER, Items.BLUE_DYE}, {Items.DANDELION, Items.YELLOW_DYE}, {Items.AZURE_BLUET, Items.LIGHT_GRAY_DYE}, {Items.LILY_OF_THE_VALLEY, Items.WHITE_DYE}}) {
                MAKES.add(new Make(Job.MILL, List.of(f[0]), f[1], "布を染める染料をひきます"));
            }
            MAKES.add(new Make(Job.PRESS, List.of(Items.IRON_INGOT), item("iron_sheet"), "戦車やヘリに使う鉄板を打ちます"));
            MAKES.add(new Make(Job.PRESS, List.of(Items.COPPER_INGOT), item("copper_sheet"), "船に張る銅板を打ちます"));
            MAKES.add(new Make(Job.PRESS, List.of(Items.GOLD_INGOT), item("golden_sheet"), "商いに出す金の板を打ちます"));
            MAKES.add(new Make(Job.MIX, List.of(Items.ANDESITE, Items.IRON_NUGGET), item("andesite_alloy"), "機械の部品にする合金を混ぜます"));
            // (the user: "ついでにクリエイトの装置各種調べて") the saw gives six planks of a log where a hand gives four; the fan through the fire bakes and roasts eight at a time
            for (Item[] f : new Item[][] {{Items.OAK_LOG, Items.OAK_PLANKS}, {Items.SPRUCE_LOG, Items.SPRUCE_PLANKS}, {Items.BIRCH_LOG, Items.BIRCH_PLANKS}, {Items.JUNGLE_LOG, Items.JUNGLE_PLANKS}, {Items.ACACIA_LOG, Items.ACACIA_PLANKS},
                {Items.DARK_OAK_LOG, Items.DARK_OAK_PLANKS}, {Items.MANGROVE_LOG, Items.MANGROVE_PLANKS}, {Items.CHERRY_LOG, Items.CHERRY_PLANKS}}) {
                MAKES.add(new Make(Job.SAW, List.of(f[0]), f[1], "丸太をひいて、建物と船の板を作ります"));
            }
            MAKES.add(new Make(Job.ROAST, List.of(item("wheat_flour")), Items.BREAD, "粉をこねて、送風かまどでパンを焼きます"));
            for (Item[] f : new Item[][] {{Items.BEEF, Items.COOKED_BEEF}, {Items.PORKCHOP, Items.COOKED_PORKCHOP}, {Items.MUTTON, Items.COOKED_MUTTON}, {Items.CHICKEN, Items.COOKED_CHICKEN}, {Items.COD, Items.COOKED_COD}, {Items.SALMON, Items.COOKED_SALMON},
                {Items.POTATO, Items.BAKED_POTATO}}) {
                MAKES.add(new Make(Job.ROAST, List.of(f[0]), f[1], "送風かまどで、みんなの食事を焼きます"));
            }
        }
        return MAKES;
    }

    /** So many of it the place wants in its chests. */
    private static int measure(ServerLevel l, Realm r, Make m) {
        int guns = Sbw.present() && r.has("forge") ? Needs.tanks(r) + Needs.helis(r) - Arsenal.machines(l, r).size() + (SkyDock.grown(r) && !r.afloat ? 1 : 0) : 0;       // machines of war still to be made
        if (m.out == Items.BREAD) {
            return Math.max(16, Math.min(96, 4 * r.head));
        }
        if (m.job == Job.MIX) {
            return guns > 0 ? 16 : 8;
        }
        if (m.job == Job.SAW) {
            return r.work != null ? 96 : 48;                             // (while something is being built they want more)
        }
        if (m.job == Job.ROAST) {
            return Math.max(16, 2 * r.head);
        }
        if (m.out == item("iron_sheet")) {
            return guns > 0 ? 32 : 16;
        }
        return m.out == item("copper_sheet") ? r.kingdom ? 32 : 8 : 16;
    }

    /** What is to be made at that machine now; null: nothing. */
    private static Make choose(ServerLevel l, Realm r, Post p) {
        List<RandomizableContainerBlockEntity> all = Keeper.chests(l, r);
        Make best = null;
        double least = 1;
        for (Make m : makes()) {
            if (m.job != p.job) {
                continue;
            }
            boolean here = true, own = true;
            for (Item i : m.of) {
                own &= all.stream().filter(c -> p.lot.box(0).isInside(c.getBlockPos())).mapToInt(c -> holds(c, i)).sum() > 0;
                here &= all.stream().mapToInt(c -> holds(c, i)).sum() > 0;
            }
            // (none in the chests: wheat, iron and stone can come out of what the place has in store)
            boolean owed = !here && r.store >= 200 && (m.of.get(0) == Items.WHEAT || m.of.get(0) == Items.IRON_INGOT || m.of.get(0) == Items.ANDESITE);
            double full = own ? -1 : here || owed ? all.stream().mapToInt(c -> holds(c, m.out)).sum() / (double) measure(l, r, m) : 1;
            if (full < least) {
                least = full;
                best = m;
            }
        }
        return best;
    }

    private enum Do {
        FETCH, LOAD, RUN, TAKE, BAKE, STORE
    }

    private static final String CREATE = "create:";
    private static final int EVERY = 5, EACH = 8;
    /** For the check: what each of them has made, turns of a crank. */
    static final Map<Job, Integer> MADE = new EnumMap<>(Job.class);
    static int baked, turns;
    private static Method turn;
    private static boolean sought;

    /** One place in one of the houses. */
    private static final class Post {
        final Job job;
        final Lot lot;
        /** The machines he serves (the two depots; else one), and his crank. */
        final List<BlockPos> at = new ArrayList<>(), trays = new ArrayList<>();
        BlockPos crank;
        Crew.Hand hand;
        Do now = Do.FETCH;
        int i, shifts;
        long since, rest;
        final List<ItemStack> bag = new ArrayList<>();
        Make make;
        int missed;
        BlockPos chest;
        boolean owed;
        /** (r117) Chests he found no way to, and until when he does not try them again: the mill of one town went to the same one for ever. */
        final Map<BlockPos, Long> shut = new java.util.HashMap<>();

        Post(Job job, Lot lot) {
            this.job = job;
            this.lot = lot;
        }
    }

    private final List<Post> posts = new ArrayList<>();
    /** For the check: what was made here, wherever it went (planks go into their buildings, if no chest takes them). */
    final Map<Job, Integer> did = new EnumMap<>(Job.class);
    private int seen = -1;
    private long mustered, mended, spoken;
    private String said = "";

    /** The pack has the machines. */
    static boolean present() {
        return ModList.get().isLoaded("create");
    }

    static Item item(String path) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("create", path));
    }

    boolean has(Mob m) {
        for (Post p : posts) {
            if (p.hand != null && p.hand.mob == m) {
                return true;
            }
        }
        return false;
    }

    /** Every tick: who found no path climbs. */
    void climb() {
        for (Post p : posts) {
            if (p.hand != null) {
                Crew.climb(p.hand);
            }
        }
    }

    /** Every fifth tick, while the place's middle is there. */
    /** For the checks: what all this takes of the server's time. */
    static long spent;

    void tick(ServerLevel l, Realm r, long now) {
        long t = System.nanoTime();
        work(l, r, now);
        spent += System.nanoTime() - t;
    }

    private void work(ServerLevel l, Realm r, long now) {
        int n = (int) r.lots.stream().filter(o -> o.done && o.plan.equals("workshop")).count();
        if (n != seen) {
            survey(l, r);
            seen = n;
        }
        if (posts.isEmpty()) {
            return;
        }
        boolean hours = r.dark || l.isDay();
        if (now - mustered >= 40 || !hours) {
            mustered = now;
            muster(l, r, hours, now);
        }
        if (now - mended >= 200 && posts.stream().anyMatch(p -> p.hand != null)) {
            mended = now;
            for (Lot lot : r.lots) {
                if (lot.done && lot.plan.equals("workshop") && l.isLoaded(lot.middle())) {
                    mend(l, r, lot);
                }
            }
        }
        for (Post p : posts) {
            if (p.hand != null && now >= p.rest && l.isPositionEntityTicking(p.at.get(0))) {
                work(l, r, p, now);
            }
        }
    }

    /** What is gone of the machines (a creeper, a player's hand) they set again, one piece at a time; the wheel only where its room is clear. How many pieces were missing. */
    static int mend(ServerLevel l, Realm r, Lot lot) {
        Plan p = Plan.of(l, r, "workshop");
        int gone = 0;
        if (p == null || !Rampart.fits(p, lot)) {
            return 0;
        }
        for (Plan.Part q : p.parts) {
            String want = id(q.state());
            if (!want.startsWith(CREATE)) {
                continue;
            }
            BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
            BlockState is = l.getBlockState(at);
            if (id(is).equals(want) || gone++ > 0 || !is.canBeReplaced()) {
                continue;
            }
            BlockState s = Plan.turned(q.state(), lot.turn);
            if (want.endsWith("large_water_wheel")) {
                StringBuilder in = new StringBuilder();
                for (BlockPos o : BlockPos.betweenClosed(at.offset(-1, -1, -1), at.offset(1, 1, 1))) {
                    BlockState t = l.getBlockState(o);
                    boolean plane = (lot.turn & 1) == 0 ? o.getX() == at.getX() : o.getZ() == at.getZ();
                    if (plane && !o.equals(at) && !t.canBeReplaced()) {
                        in.append(o.subtract(at).toShortString()).append(' ').append(id(t)).append("; ");
                        l.destroyBlock(o, false);
                    }
                }
                Realms.LOG.info("REALM-WORKSHOP-WHEEL {\"place\":\"{}\",\"style\":\"{}\",\"at\":\"{}\",\"inItsRoom\":\"{}\"}", Realms.name(l, r), r.style, at.toShortString(), in.toString().trim());
            }
            l.setBlock(at, s, 3);
            BlockEntity be = q.be() == null ? null : l.getBlockEntity(at);
            if (be != null) {
                be.loadWithComponents(q.be(), l.registryAccess());
                be.setChanged();
            }
        }
        return gone;
    }

    void disband() {
        for (Post p : posts) {
            free(p);
        }
        posts.clear();
        seen = -1;
    }

    // ------------------------------------------------------------------------------------- who and where
    private void survey(ServerLevel l, Realm r) {
        disband();
        if (!present()) {
            return;
        }
        for (Lot lot : r.lots) {
            Plan p = lot.done && lot.plan.equals("workshop") ? Plan.of(l, r, "workshop") : null;
            if (p == null || !Rampart.fits(p, lot)) {
                continue;
            }
            order(l, p, lot);
            Post mill = new Post(Job.MILL, lot), press = new Post(Job.PRESS, lot), mix = new Post(Job.MIX, lot), saw = new Post(Job.SAW, lot), roast = new Post(Job.ROAST, lot);
            List<BlockPos> cranks = new ArrayList<>(), trays = new ArrayList<>(), presses = new ArrayList<>();
            BlockPos[] fire = new BlockPos[1], fan = new BlockPos[1];
            for (Plan.Part q : p.parts) {
                BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
                switch (id(q.state())) {
                    case CREATE + "millstone" -> mill.at.add(at);
                    case CREATE + "depot" -> trays.add(at);
                    case CREATE + "mechanical_press" -> presses.add(at);
                    case CREATE + "mechanical_saw" -> saw.at.add(at);
                    case "minecraft:campfire" -> fire[0] = at;
                    case CREATE + "encased_fan" -> fan[0] = at;
                    case CREATE + "basin" -> mix.at.add(at);
                    case CREATE + "hand_crank" -> cranks.add(at);
                    default -> {
                    }
                }
            }
            for (BlockPos t : trays) {                                  // whose tray it is: under a press, beside the saw, before the fire
                if (presses.contains(t.above(2))) {
                    press.at.add(t);
                } else if (!saw.at.isEmpty() && t.distManhattan(saw.at.get(0)) == 1) {
                    saw.trays.add(t);
                } else if (fire[0] != null && t.distManhattan(fire[0]) == 1) {
                    roast.at.add(t);
                }
            }
            for (Post m : List.of(press, mill, roast, saw, mix)) {
                if (m.at.isEmpty()) {
                    continue;
                }
                if (m.job != Job.PRESS) {
                    // (seen: the crank nearest the tray before the fire was the mixer's; whoever roasted turned that, and the wrong way round: no meat, and no alloy either)
                    BlockPos of = m.job == Job.ROAST && fan[0] != null ? fan[0] : m.at.get(0);
                    m.crank = cranks.stream().min(Comparator.comparingDouble(c -> c.distSqr(of))).orElse(null);
                    if (m.crank == null) {
                        continue;
                    }
                }
                posts.add(m);
            }
        }
    }

    /** The chest nearest the mill is for whoever wants something made: it says so on its lid. */
    private static void order(ServerLevel l, Plan p, Lot lot) {
        BlockPos mill = null, best = null;
        for (Plan.Part q : p.parts) {
            if (id(q.state()).equals(CREATE + "millstone")) {
                mill = p.at(q, lot.turn, lot.x, lot.y, lot.z);
            }
        }
        for (Plan.Part q : p.parts) {
            BlockPos at = p.at(q, lot.turn, lot.x, lot.y, lot.z);
            if (mill != null && q.state().getBlock() instanceof net.minecraft.world.level.block.ChestBlock && (best == null || at.distSqr(mill) < best.distSqr(mill))) {
                best = at;
            }
        }
        if (best != null && l.isLoaded(best) && l.getBlockEntity(best) instanceof RandomizableContainerBlockEntity c && !c.hasCustomName()) {
            net.minecraft.nbt.CompoundTag t = c.saveWithoutMetadata(l.registryAccess());
            t.putString("CustomName", net.minecraft.network.chat.Component.Serializer.toJson(net.minecraft.network.chat.Component.literal("工房の注文箱（入れた材料を加工します）"), l.registryAccess()));
            c.loadWithComponents(t, l.registryAccess());
            c.setChanged();
        }
    }

    static String id(BlockState s) {
        return BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString();
    }

    private void muster(ServerLevel l, Realm r, boolean hours, long now) {
        int most = hours ? Math.min(posts.size(), Math.max(1, r.head / 4)) : 0, have = 0;
        for (Post p : posts) {
            if (p.hand != null && (!hours || !Crew.fit(p.hand.mob, r) || !r.about(p.hand.mob.getX(), p.hand.mob.getZ(), 70))) {
                free(p);
            }
            have += p.hand != null ? 1 : 0;
        }
        if (have >= most) {
            return;
        }
        List<Mob> people = Realms.get(l).people(l, r);
        people.removeIf(m -> !Crew.fit(m, r) || has(m) || r.works.has(m) || r.pit.has(m) || r.crew != null && r.crew.hands.stream().anyMatch(h -> h.mob == m));
        for (Post p : posts) {
            if (have >= most || people.isEmpty()) {
                return;
            }
            if (p.hand != null || now < p.rest) {
                continue;
            }
            if (p.now == Do.FETCH && p.make == null && choose(l, r, p) == null) {      // nothing wanted of that machine: nobody is called away for it
                p.rest = now + 1200;
                continue;
            }
            BlockPos c = p.at.get(0);
            Mob m = people.stream().min(Comparator.comparingDouble(q -> q.distanceToSqr(c.getX(), c.getY(), c.getZ()))).orElseThrow();
            people.remove(m);
            p.hand = new Crew.Hand(m);
            p.hand.indoors = p.lot.box(1);
            p.shifts = 0;
            have++;
        }
    }

    private static void free(Post p) {
        if (p.hand != null) {
            Crew.bare(p.hand.mob);
            p.hand = null;
        }
    }

    // ------------------------------------------------------------------------------------- one round of it
    private void work(ServerLevel l, Realm r, Post p, long now) {
        if (p.hand.wait > 0) {
            p.hand.wait -= EVERY;
            return;
        }
        switch (p.now) {
            case FETCH -> fetch(l, r, p, now);
            case LOAD -> {
                if (p.job == Job.SAW) {                                 // one log after the other, from his crank
                    p.now = Do.RUN;
                    p.since = now;
                    return;
                }
                if (p.job == Job.ROAST) {
                    p.bag.replaceAll(st -> st.is(item("wheat_flour")) ? new ItemStack(item("dough"), st.getCount()) : st);
                }
                BlockPos at = p.at.get(p.i);
                if (!stand(l, r, p, at, now)) {
                    return;
                }
                IItemHandler in = inv(l, at);
                if (in == null) {
                    broken(l, r, p, now, "gone");
                    return;
                }
                int part = p.at.size();                                 // a share on each of the depots
                List<ItemStack> kept = new ArrayList<>();
                for (ItemStack st : p.bag) {
                    ItemStack give = st.split(p.i == part - 1 ? st.getCount() : Math.min(st.getCount(), EACH / part));
                    kept.add(ItemHandlerHelper.insertItem(in, give, false));
                    kept.add(st);
                }
                p.bag.clear();
                p.bag.addAll(kept);
                p.bag.removeIf(ItemStack::isEmpty);
                act(l, p, at, 10);
                if (++p.i >= part) {
                    p.i = 0;
                    p.now = Do.RUN;
                    p.since = now;
                    Crew.bare(p.hand.mob);
                }
            }
            case RUN -> {
                BlockPos at = p.crank != null ? p.crank : p.at.get(0);
                if (!stand(l, r, p, at, now)) {
                    return;
                }
                if (p.job == Job.SAW) {
                    saw(l, r, p, now);
                    return;
                }
                boolean left = p.at.stream().anyMatch(q -> raw(l, q, p.make));
                if (!left || now - p.since > 2400) {
                    if (left) {
                        Realms.LOG.info("REALM-WORKSHOP-SLOW {\"place\":\"{}\",\"job\":\"{}\",\"at\":\"{}\"}", Realms.name(l, r), p.job, at.toShortString());
                    }
                    p.now = Do.TAKE;
                    p.i = 0;
                    return;
                }
                still(p.hand.mob, at);
                if (p.crank != null) {
                    if (!crank(l, p.crank, p.job == Job.ROAST)) {
                        broken(l, r, p, now, "crank");
                        return;
                    }
                    if ((now - p.since) % 10 < EVERY) {
                        p.hand.mob.swing(InteractionHand.MAIN_HAND, true);
                    }
                }
            }
            case TAKE -> {
                BlockPos at = p.at.get(p.i);
                if (!stand(l, r, p, at, now)) {
                    return;
                }
                IItemHandler in = inv(l, at);
                for (int s = 0; in != null && s < in.getSlots(); s++) {
                    ItemStack got = in.extractItem(s, 64, false);
                    if (!got.isEmpty()) {
                        if (!p.make.of.contains(got.getItem())) {
                            MADE.merge(p.job, got.getCount(), Integer::sum);
                            this.did.merge(p.job, got.getCount(), Integer::sum);
                        }
                        p.bag.add(got);
                        Crew.tool(p.hand.mob, got.copyWithCount(1));
                    }
                }
                act(l, p, at, 10);
                if (++p.i >= p.at.size()) {
                    p.i = 0;
                    Realms.LOG.info("REALM-WORKSHOP {\"place\":\"{}\",\"job\":\"{}\",\"made\":\"{}\",\"seconds\":{}}", Realms.name(l, r), p.job, p.bag, (now - p.since) / 20);
                    p.now = p.job == Job.MILL && p.make.out == Items.BREAD && oven(l, r, p) != null && p.missed < 2 ? Do.BAKE : Do.STORE;
                    p.chest = null;
                }
            }
            case BAKE -> bake(l, r, p, now);
            case STORE -> store(l, r, p, now);
        }
    }

    /** He turns the saw's crank; what lies on its trays he takes up, a peeled log he lays on again, and the next one when it is empty. */
    private void saw(ServerLevel l, Realm r, Post p, long now) {
        still(p.hand.mob, p.at.get(0));
        if (!crank(l, p.crank, p.job == Job.ROAST)) {
            broken(l, r, p, now, "crank");
            return;
        }
        if ((now - p.since) % 10 < EVERY) {
            p.hand.mob.swing(InteractionHand.MAIN_HAND, true);
        }
        IItemHandler in = inv(l, p.at.get(0));
        if (in == null) {
            broken(l, r, p, now, "gone");
            return;
        }
        boolean busy = false;
        for (int s = 0; s < in.getSlots(); s++) {
            busy |= !in.getStackInSlot(s).isEmpty();
        }
        for (BlockPos t : p.trays) {
            IItemHandler tray = inv(l, t);
            for (int s = 0; tray != null && s < tray.getSlots(); s++) {
                ItemStack got = tray.extractItem(s, 64, false);
                if (!got.isEmpty()) {
                    if (!got.is(net.minecraft.tags.ItemTags.LOGS)) {
                        MADE.merge(p.job, got.getCount(), Integer::sum);
                        this.did.merge(p.job, got.getCount(), Integer::sum);
                        r.store += got.getCount() / 3.0;                // (planks are what they build with: what the saw saves of the wood goes into their buildings)
                    }
                    add(p.bag, got);
                }
            }
        }
        if (busy && now - p.since < 4800) {
            return;
        }
        for (ItemStack st : p.bag) {
            if (st.is(net.minecraft.tags.ItemTags.LOGS)) {
                ItemStack one = st.split(1);
                ItemStack left = ItemHandlerHelper.insertItem(in, one, false);
                if (!left.isEmpty()) {
                    st.grow(1);
                    break;
                }
                p.bag.removeIf(ItemStack::isEmpty);
                return;
            }
        }
        Realms.LOG.info("REALM-WORKSHOP {\"place\":\"{}\",\"job\":\"{}\",\"made\":\"{}\",\"seconds\":{}}", Realms.name(l, r), p.job, p.bag, (now - p.since) / 20);
        p.bag.removeIf(ItemStack::isEmpty);
        p.now = Do.STORE;
        p.chest = null;
    }

    private static void add(List<ItemStack> bag, ItemStack st) {
        for (ItemStack o : bag) {
            if (ItemStack.isSameItemSameComponents(o, st) && o.getCount() + st.getCount() <= o.getMaxStackSize()) {
                o.grow(st.getCount());
                return;
            }
        }
        bag.add(st);
    }

    /** Something that is not worked yet lies in it. */
    private static boolean raw(ServerLevel l, BlockPos at, Make m) {
        IItemHandler in = inv(l, at);
        int kinds = 0;
        for (Item want : m.of) {
            for (int s = 0; in != null && s < in.getSlots(); s++) {
                if (in.getStackInSlot(s).is(want) || want == item("wheat_flour") && in.getStackInSlot(s).is(item("dough"))) {
                    kinds++;
                    break;
                }
            }
        }
        return kinds == m.of.size();                                // (a mixture with one part missing comes to nothing more)
    }

    private void fetch(ServerLevel l, Realm r, Post p, long now) {
        if (p.make == null) {
            // (a slow server has its hands free first)
            p.make = l.getServer().getAverageTickTimeNanos() > 45_000_000L ? null : choose(l, r, p);
            if (p.make == null) {                                       // enough of everything: the machine stands, and he goes back to what he did
                rest(p, now, 1200);
                return;
            }
            if (!p.make.say.equals(said) && now - spoken > 6000) {
                said = p.make.say;
                spoken = now;
                Realms.tell(l, r, "機械工房：" + said, false);
            }
        }
        Item want = null;
        for (Item i : p.make.of) {
            if (p.bag.stream().noneMatch(s -> s.is(i))) {
                want = i;
                break;
            }
        }
        if (want == null) {
            p.now = Do.LOAD;
            p.i = 0;
            p.chest = null;
            return;
        }
        if (p.chest == null) {
            Item w = want;
            p.chest = near(l, r, p, c -> holds(c, w) > 0);
            p.owed = p.chest == null;
            if (p.owed) {                                               // none in the place's chests: out of what it has in store for building, if that is enough
                p.chest = r.store >= 200 && (w == Items.WHEAT || (p.job == Job.PRESS || p.job == Job.MIX) && w != Items.COPPER_INGOT && w != Items.GOLD_INGOT) ? near(l, r, p, c -> p.lot.box(0).isInside(c.getBlockPos())) : null;
                if (p.chest == null) {
                    p.make = null;
                    rest(p, now, 2400);
                    return;
                }
            }
        }
        BlockPos foot = Keeper.front(l, p.chest);
        if (!walk(l, r, p, foot, 2.2, now)) {
            return;
        }
        ItemStack got = ItemStack.EMPTY;
        if (p.owed) {
            got = new ItemStack(want, EACH);
            r.store -= want == Items.IRON_INGOT ? 40 : 8;
        } else if (l.getBlockEntity(p.chest) instanceof RandomizableContainerBlockEntity c) {
            for (int s = 0; s < c.getContainerSize() && got.getCount() < EACH; s++) {
                if (c.getItem(s).is(want) && (got.isEmpty() || ItemStack.isSameItemSameComponents(got, c.getItem(s)))) {
                    ItemStack some = c.removeItem(s, EACH - got.getCount());
                    if (got.isEmpty()) {
                        got = some;
                    } else {
                        got.grow(some.getCount());
                    }
                }
            }
            c.setChanged();
        }
        act(l, p, p.chest, 15);
        Keeper.lid(l, p.chest, true);
        Keeper.lid(l, p.chest, false);
        p.chest = null;
        if (!got.isEmpty()) {
            p.bag.add(got);
            Crew.tool(p.hand.mob, got.copyWithCount(1));
        }
    }

    /** Of the flour he kneads dough, and takes out what is baked. */
    private void bake(ServerLevel l, Realm r, Post p, long now) {
        BlockPos at = oven(l, r, p);
        if (at == null || !(l.getBlockEntity(at) instanceof AbstractFurnaceBlockEntity o)) {
            p.now = Do.STORE;
            return;
        }
        if (!walk(l, r, p, Keeper.front(l, at), 2.2, now)) {
            return;
        }
        Item flour = item("wheat_flour"), dough = item("dough");
        if (!o.getItem(2).isEmpty()) {
            baked += o.getItem(2).getCount();
            p.bag.add(o.removeItem(2, 64));
        }
        for (ItemStack st : p.bag) {
            if (st.is(flour) && (o.getItem(0).isEmpty() || o.getItem(0).is(dough) && o.getItem(0).getCount() < 48)) {
                int n = Math.min(st.getCount(), 64 - o.getItem(0).getCount());
                o.setItem(0, new ItemStack(dough, o.getItem(0).getCount() + n));
                st.shrink(n);
            }
        }
        if (o.getItem(1).isEmpty() && r.store >= 16) {
            o.setItem(1, new ItemStack(Items.CHARCOAL, 4));
            r.store -= 8;
        }
        o.setChanged();
        p.bag.removeIf(ItemStack::isEmpty);
        act(l, p, at, 20);
        p.now = Do.STORE;
    }

    private void store(ServerLevel l, Realm r, Post p, long now) {
        p.bag.removeIf(ItemStack::isEmpty);
        if (p.bag.isEmpty()) {
            Crew.bare(p.hand.mob);
            p.now = Do.FETCH;
            p.make = null;
            if (++p.shifts >= 4) {                                      // another's turn, after a while
                free(p);
                p.rest = now + 400;
            } else {
                rest(p, now, 100);
            }
            return;
        }
        if (p.chest == null) {
            ItemStack st = p.bag.get(0);
            p.chest = near(l, r, p, c -> Keeper.room(c, st));
            if (p.chest == null) {
                r.store += st.getCount();
                p.bag.remove(0);
                return;
            }
        }
        if (!walk(l, r, p, Keeper.front(l, p.chest), 2.2, now)) {
            return;
        }
        if (l.getBlockEntity(p.chest) instanceof RandomizableContainerBlockEntity c) {
            for (int k = 0; k < p.bag.size(); k++) {
                p.bag.set(k, HopperBlockEntity.addItem(null, c, p.bag.get(k), null));
            }
            c.setChanged();
        }
        act(l, p, p.chest, 15);
        Keeper.lid(l, p.chest, true);
        Keeper.lid(l, p.chest, false);
        p.chest = null;
    }

    // ------------------------------------------------------------------------------------- hands and feet
    private static void rest(Post p, long now, int t) {
        p.rest = now + t;
        if (t > 400) {
            free(p);
        }
    }

    private static void broken(ServerLevel l, Realm r, Post p, long now, String why) {
        Realms.LOG.info("REALM-WORKSHOP-OUT {\"place\":\"{}\",\"job\":\"{}\",\"why\":\"{}\"}", Realms.name(l, r), p.job, why);
        p.now = Do.STORE;
        p.chest = null;
        p.shifts = 3;
        p.rest = now + 40;
    }

    private static void act(ServerLevel l, Post p, BlockPos at, int wait) {
        p.hand.mob.getLookControl().setLookAt(at.getX() + .5, at.getY() + .5, at.getZ() + .5);
        p.hand.mob.swing(InteractionHand.MAIN_HAND, true);
        p.hand.wait = wait;
    }

    /** At the machine: on the floor beside it, on the open side first. */
    private boolean stand(ServerLevel l, Realm r, Post p, BlockPos at, long now) {
        BlockPos foot = null;
        Direction out = new Direction[] {Direction.SOUTH, Direction.WEST, Direction.NORTH, Direction.EAST}[p.lot.turn & 3];
        BlockPos on = new BlockPos(at.getX(), p.lot.y + 1, at.getZ());
        for (Direction d : new Direction[] {out, out.getClockWise(), out.getCounterClockWise(), out.getOpposite()}) {
            if (Keeper.free(l, on.relative(d))) {
                foot = on.relative(d);
                break;
            }
        }
        if (foot == null) {
            broken(l, r, p, now, "no room");
            return false;
        }
        return walk(l, r, p, foot, 1.45, now);
    }

    private static boolean walk(ServerLevel l, Realm r, Post p, BlockPos foot, double within, long now) {
        if (Crew.there(p.hand.mob, foot, within) && Math.abs(p.hand.mob.getY() - foot.getY()) < 1.6) {
            p.hand.lost = 0;
            return true;
        }
        Crew.walk(p.hand, foot);
        if (p.hand.lost > 400) {
            Realms.LOG.info("REALM-WORKSHOP-LOST {\"place\":\"{}\",\"job\":\"{}\",\"doing\":\"{}\",\"to\":\"{}\",\"from\":\"{}\"}", Realms.name(l, r), p.job, p.now, foot.toShortString(),
                p.hand.mob.blockPosition().toShortString());
            p.hand.lost = 0;
            if (Crew.pull(l, p.hand, foot)) {                           // (r117: a workshop on stilts, and he below it with no way up: a rope is let down to him, as to those who build)
                return false;
            }
            if (p.chest != null) {
                p.shut.put(p.chest, now + 12000);
            }
            p.chest = null;
            if (p.now == Do.STORE || p.now == Do.FETCH) {               // (the next one, at once)
                return false;
            }
            if (p.now == Do.BAKE) {                                     // no way to the oven: the flour goes to the store as it is
                p.missed++;
                p.now = Do.STORE;
                return false;
            }
            free(p);
            p.rest = now + 600;
        }
        return false;
    }

    /** He stays where he stands and looks at what he does. */
    private static void still(Mob m, BlockPos at) {
        m.getNavigation().stop();
        if (m instanceof Villager v) {
            v.getBrain().eraseMemory(MemoryModuleType.WALK_TARGET);
        }
        m.getLookControl().setLookAt(at.getX() + .5, at.getY() + .5, at.getZ() + .5);
    }

    /** The crank goes on for ten ticks after a hand has been at it: called every fifth, it does not stop. */
    static boolean crank(ServerLevel l, BlockPos at, boolean back) {
        BlockEntity b = l.getBlockEntity(at);
        if (b == null || !id(b.getBlockState()).equals(CREATE + "hand_crank")) {
            return false;
        }
        try {
            if (!sought) {
                sought = true;
                turn = b.getClass().getMethod("turn", boolean.class);
            }
            if (turn == null) {
                return false;
            }
            turn.invoke(b, back);                                       // (the fan's the other way: turned as the rest it draws the air to itself, and nothing on the tray before the fire was ever roasted)
            turns++;
            return true;
        } catch (ReflectiveOperationException | RuntimeException ex) {
            Realms.LOG.error("REALM-WORKSHOP crank", ex);
            turn = null;
            return false;
        }
    }

    // ------------------------------------------------------------------------------------- chests
    static IItemHandler inv(ServerLevel l, BlockPos at) {
        return l.isLoaded(at) ? l.getCapability(Capabilities.ItemHandler.BLOCK, at, null) : null;
    }

    private static BlockPos near(ServerLevel l, Realm r, Post p, java.util.function.Predicate<RandomizableContainerBlockEntity> of) {
        BlockPos at = p.at.get(0);
        p.shut.values().removeIf(t -> t < l.getGameTime());
        return Keeper.chests(l, r).stream().filter(c -> !p.shut.containsKey(c.getBlockPos())).filter(of).map(BlockEntity::getBlockPos)
            .min(Comparator.comparingDouble(c -> c.distSqr(at) + (p.lot.box(0).isInside(c) ? 0 : 400) + 6.0 * Math.abs(c.getY() - at.getY()))).orElse(null);
    }

    private static BlockPos oven(ServerLevel l, Realm r, Post p) {
        Plan q = Plan.of(l, r, "workshop");
        if (q == null) {
            return null;
        }
        for (Plan.Part a : q.parts) {
            if (a.state().is(net.minecraft.world.level.block.Blocks.SMOKER)) {
                BlockPos at = q.at(a, p.lot.turn, p.lot.x, p.lot.y, p.lot.z);
                if (l.isLoaded(at) && l.getBlockEntity(at) instanceof AbstractFurnaceBlockEntity && at.getY() - p.lot.y < 4) {
                    return at;
                }
            }
        }
        return null;
    }

    static int holds(RandomizableContainerBlockEntity c, Item i) {
        int n = 0;
        for (int s = 0; s < c.getContainerSize(); s++) {
            n += c.getItem(s).is(i) ? c.getItem(s).getCount() : 0;
        }
        return n;
    }

    /** What a machine of war takes of the workshop's parts: eight plates and four pieces of alloy, out of the chests if it is to take them; false (and nothing taken) if they are not there. */
    static boolean parts(ServerLevel l, Realm r, boolean take) {
        if (!present() || !r.has("workshop")) {
            return false;
        }
        List<RandomizableContainerBlockEntity> all = Keeper.chests(l, r);
        Map<Item, Integer> need = Map.of(item("iron_sheet"), 8, item("andesite_alloy"), 4);
        for (var e : need.entrySet()) {
            if (all.stream().mapToInt(c -> holds(c, e.getKey())).sum() < e.getValue()) {
                return false;
            }
        }
        for (var e : need.entrySet()) {
            int left = take ? e.getValue() : 0;
            for (RandomizableContainerBlockEntity c : all) {
                for (int s = 0; s < c.getContainerSize() && left > 0; s++) {
                    if (c.getItem(s).is(e.getKey())) {
                        left -= c.removeItem(s, left).getCount();
                        c.setChanged();
                    }
                }
            }
        }
        return true;
    }
}
