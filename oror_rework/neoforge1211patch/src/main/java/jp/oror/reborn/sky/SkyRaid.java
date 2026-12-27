package jp.oror.reborn.sky;

import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.realm.Booty;
import jp.oror.reborn.royal.Livery;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.vehicle.Sbw;
import jp.oror.reborn.village.BuildingGuard;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r117, the user: "飛空要塞や戦艦や空母も　防衛で邪悪は移動略奪") The villagers' ships keep their own places; those of the dark countries go about and plunder. A dark country's battleship leaves its dock now and then for a village it
 * knows of; and there are those that belong to no country, a battleship mostly, a carrier with one beside it, seldom the fortress itself. Far from everyone a voyage is a line in a book, no more; where somebody lives they
 * come out of the clouds: they fight down the guns, let men down on ropes at the store, take what lies there and go. Unarmed villagers they leave alone, chests of players and the treasures of castles too. Who brings the
 * ship down has all of it again and something over; what gets away is built into the walls of the dark country it came from.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class SkyRaid extends SavedData {
    static final String MAN = "OrorSkyRaider", ROPE = "OrorSkyRope";
    /** Ticks between two that belong to no one, at least; and how seldom one is looked for after that. */
    private static final int AGAIN = 60000, SELDOM = 260;
    static final Factory<SkyRaid> FACTORY = new Factory<>(SkyRaid::new, SkyRaid::load, null);
    public static boolean enabled = true;
    private long next;
    private final List<Voyage> voyages = new ArrayList<>();
    /** What each of the men below has on his back. */
    private static final Map<UUID, List<ItemStack>> LADEN = new HashMap<>();

    public static SkyRaid get(ServerLevel l) {
        return l.getDataStorage().computeIfAbsent(FACTORY, "oror_sky_raids");
    }

    // ------------------------------------------------------------------------------------- what she has come for
    enum Phase {
        COMES, FIGHTS, LANDS, PLUNDERS, LIFTS, GONE
    }

    /** One ship's errand. Only the first of them lets men down. */
    static final class Errand {
        BlockPos town;
        int half;
        UUID prey, from;
        boolean first;
        Phase phase = Phase.COMES;
        int t, all, points, men;
        BlockPos drop;
        final List<ItemStack> cargo = new ArrayList<>();
        final transient List<Mob> below = new ArrayList<>();
        final transient List<Entity> ropes = new ArrayList<>();
        private transient List<BlockPos> chests;
        /** Its own dock: where it goes home to. */
        long[] berth;
        float berthYaw;
        /** For the checks. */
        int landed, lifted, took;

        void save(CompoundTag t, HolderLookup.Provider p) {
            CompoundTag e = new CompoundTag();
            e.putLong("Town", town.asLong());
            e.putInt("Half", half);
            if (prey != null) {
                e.putUUID("Prey", prey);
            }
            if (from != null) {
                e.putUUID("From", from);
            }
            e.putBoolean("First", first);
            e.putInt("Phase", phase.ordinal());
            e.putInt("T", this.t);
            e.putInt("All", all);
            e.putInt("Points", points);
            if (berth != null) {
                e.putLongArray("Berth", berth);
                e.putFloat("BerthYaw", berthYaw);
            }
            ListTag c = new ListTag();
            cargo.stream().filter(s -> !s.isEmpty()).forEach(s -> c.add(s.save(p)));
            e.put("Cargo", c);
            t.put("Errand", e);
        }

        static Errand load(CompoundTag t, HolderLookup.Provider p) {
            if (!t.contains("Errand")) {
                return null;
            }
            CompoundTag e = t.getCompound("Errand");
            Errand x = new Errand();
            x.town = BlockPos.of(e.getLong("Town"));
            x.half = e.getInt("Half");
            x.prey = e.hasUUID("Prey") ? e.getUUID("Prey") : null;
            x.from = e.hasUUID("From") ? e.getUUID("From") : null;
            x.first = e.getBoolean("First");
            x.phase = Phase.values()[Mth.clamp(e.getInt("Phase"), 0, Phase.values().length - 1)];
            x.t = e.getInt("T");
            x.all = e.getInt("All");
            x.points = e.getInt("Points");
            x.berth = e.contains("Berth") ? e.getLongArray("Berth") : null;
            x.berthYaw = e.getFloat("BerthYaw");
            for (Tag s : e.getList("Cargo", Tag.TAG_COMPOUND)) {
                ItemStack.parse(p, s).ifPresent(x.cargo::add);
            }
            if (x.phase == Phase.LANDS || x.phase == Phase.PLUNDERS) {   // (whoever was below then is not hers any more)
                x.phase = Phase.LIFTS;
                x.t = 0;
            }
            return x;
        }

        void to(ServerLevel l, SkyShip s, Phase p) {
            if (phase != p) {
                phase = p;
                t = 0;
                ShipPlan.LOG.info("SKYRAID {\"style\":\"{}\",\"phase\":\"{}\",\"at\":\"{}\",\"life\":{},\"ward\":{},\"cargo\":{},\"points\":{},\"below\":{}}", s.style(), p, s.blockPosition().toShortString(), (int) s.life(),
                    (int) s.ward.left(), cargo.stream().mapToInt(ItemStack::getCount).sum(), points, below.size());
            }
        }

        /** Once a tick, while nobody else has her helm. */
        void tick(ServerLevel l, SkyShip s) {
            t++;
            all++;
            if (phase != Phase.LIFTS && phase != Phase.GONE && (s.life() < s.most() * .3F || all > 6000)) {
                to(l, s, Phase.LIFTS);                                   // she has had enough
            }
            double far = Math.hypot(s.getX() - town.getX(), s.getZ() - town.getZ());
            switch (phase) {
                case COMES -> {
                    if (far < half + 46) {
                        to(l, s, Phase.FIGHTS);
                    }
                }
                case FIGHTS -> {
                    if (first && t > 420 && (s.mark() == null || t > 1500)) {
                        drop = place(l);
                        if (drop != null) {
                            to(l, s, Phase.LANDS);
                        } else if (t > 1700) {
                            to(l, s, Phase.LIFTS);
                        }
                    } else if (!first && t > 200 && !leads(l, s)) {
                        to(l, s, Phase.LIFTS);
                    }
                }
                case LANDS -> {
                    if (Math.hypot(s.getX() - drop.getX() - .5, s.getZ() - drop.getZ() - .5) < 3 && landed < men && t % 9 == 0) {
                        down(l, s);
                    }
                    if (landed >= men || t > 900) {
                        to(l, s, Phase.PLUNDERS);
                    }
                }
                case PLUNDERS -> {
                    below.removeIf(m -> !m.isAlive() || m.isRemoved());
                    if (t % 10 == 0) {
                        for (Mob m : List.copyOf(below)) {
                            man(l, s, m);
                        }
                    }
                    if (below.isEmpty() || t > 1300) {
                        to(l, s, Phase.LIFTS);
                    }
                }
                case LIFTS -> {
                    below.removeIf(m -> !m.isAlive() || m.isRemoved());
                    if (drop != null && t < 260 && !below.isEmpty()) {
                        for (Mob m : List.copyOf(below)) {
                            if (t % 10 == 0) {
                                m.setTarget(null);
                                back(l, s, m);
                            }
                        }
                    } else {
                        below.forEach(SkyRaid::left);
                        below.clear();
                        to(l, s, Phase.GONE);
                        s.visits(l.getGameTime());
                        away(l, s);
                    }
                }
                default -> {
                }
            }
            if (t % 20 == 0) {
                ropes.removeIf(r -> {
                    if (r.tickCount > 70) {
                        r.discard();
                    }
                    return r.isRemoved();
                });
            }
        }

        /** Whether the one that lets the men down is still at it. */
        private boolean leads(ServerLevel l, SkyShip s) {
            return !l.getEntitiesOfClass(SkyShip.class, new AABB(town).inflate(260, 260, 260), x -> x != s && x.errand != null && x.errand.first && x.errand.town.equals(town) && x.order() != SkyShip.Order.LOST
                && x.errand.phase.ordinal() < Phase.LIFTS.ordinal()).isEmpty();
        }

        /** Open ground by the store (or by the middle of the place), where ropes hang free. */
        private BlockPos place(ServerLevel l) {
            Booty.Town of = Booty.of(l, prey);
            BlockPos by = of != null && of.store() != null ? of.store() : town;
            for (int r = 5; r <= 34; r += 2) {
                int n = Math.max(8, r * 2);
                for (int i = 0; i < n; i++) {
                    double a = Math.PI * 2 * i / n;
                    int x = by.getX() + (int) Math.round(Math.cos(a) * r), z = by.getZ() + (int) Math.round(Math.sin(a) * r);
                    int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                    if (Math.abs(y - by.getY()) <= 4 && y == l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) && l.getFluidState(new BlockPos(x, y - 1, z)).isEmpty()
                        && Math.abs(l.getHeight(Heightmap.Types.MOTION_BLOCKING, x + 1, z) - y) <= 1 && Math.abs(l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z + 1) - y) <= 1) {
                        return new BlockPos(x, y, z);
                    }
                }
            }
            return null;
        }

        /** A man lets himself down. */
        private void down(ServerLevel l, SkyShip s) {
            landed++;
            Mob m = (landed % 3 == 0 ? EntityType.PILLAGER : EntityType.VINDICATOR).create(l);
            if (m == null) {
                return;
            }
            double x = drop.getX() + .5 + l.random.nextGaussian() * 2, z = drop.getZ() + .5 + l.random.nextGaussian() * 2, y = Math.min(s.getY() - 6, drop.getY() + 22);
            m.moveTo(x, y, z, l.random.nextFloat() * 360, 0);
            m.finalizeSpawn(l, l.getCurrentDifficultyAt(drop), MobSpawnType.EVENT, null);
            if (m instanceof Raider r) {
                r.setCanJoinRaid(false);
            }
            m.targetSelector.removeAllGoals(g -> true);                  // (they are after what lies in the store: whom they fight is said here)
            if (m.getNavigation() instanceof GroundPathNavigation g) {
                g.setCanOpenDoors(true);
                g.setCanPassDoors(true);
            }
            m.addTag(MAN);
            m.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 160, 0, false, false));
            Livery.put(m, s.style().equals("dark_ash") || s.style().equals("dark_ice") ? s.style() : "dark");
            if (l.addFreshEntity(m)) {
                below.add(m);
                rope(l, s, x, drop.getY(), z);
                l.playSound(null, x, y, z, SoundEvents.LEASH_KNOT_PLACE, SoundSource.HOSTILE, 2F, .8F);
            }
        }

        /** The rope he comes down by: a chain, the game's own block, drawn long; gone again after a few seconds. */
        private void rope(ServerLevel l, SkyShip s, double x, double y, double z) {
            CompoundTag c = new CompoundTag(), b = new CompoundTag();
            c.putString("id", "minecraft:block_display");
            b.putString("Name", "minecraft:chain");
            c.put("block_state", b);
            float h = (float) Math.max(4, s.getY() - s.plan().deep + 2 - y);
            CompoundTag f = new CompoundTag();
            f.put("translation", floats(-.25F, 0, -.25F));
            f.put("scale", floats(.5F, h, .5F));
            f.put("left_rotation", floats(0, 0, 0, 1));
            f.put("right_rotation", floats(0, 0, 0, 1));
            c.put("transformation", f);
            c.putFloat("view_range", 4F);
            Entity r = EntityType.loadEntityRecursive(c, l, q -> {
                q.moveTo(x, y, z, 0, 0);
                q.addTag(ROPE);
                return q;
            });
            if (r != null && l.addFreshEntity(r)) {
                ropes.add(r);
            }
        }

        private static ListTag floats(float... v) {
            ListTag t = new ListTag();
            for (float x : v) {
                t.add(net.minecraft.nbt.FloatTag.valueOf(x));
            }
            return t;
        }

        /** Half a second of one man's: whoever stands in his way, else the chests; then back to the rope. */
        private void man(ServerLevel l, SkyShip s, Mob m) {
            LivingEntity foe = null;
            double best = 11 * 11;
            for (LivingEntity x : l.getEntitiesOfClass(LivingEntity.class, m.getBoundingBox().inflate(11, 5, 11), SkyRaid::fights)) {
                double d = x.distanceToSqr(m);
                if (d < best && m.getSensing().hasLineOfSight(x)) {
                    best = d;
                    foe = x;
                }
            }
            m.setTarget(foe);
            if (foe != null) {
                return;
            }
            if (LADEN.containsKey(m.getUUID())) {
                back(l, s, m);
                return;
            }
            if (chests == null) {
                chests = prey == null ? List.of() : Booty.chests(l, prey);
            }
            BlockPos at = chests.isEmpty() ? town : chests.get(Math.floorMod(m.getId(), chests.size()));
            if (m.position().distanceToSqr(Vec3.atCenterOf(at)) < 3.2 * 3.2 || t > 700 && m.position().distanceToSqr(Vec3.atCenterOf(at)) < 14 * 14) {
                List<ItemStack> got = chests.isEmpty() ? new ArrayList<>() : Booty.take(l, at, 3);
                points += Booty.stores(l, prey, .05, 120);
                took += got.stream().mapToInt(ItemStack::getCount).sum();
                m.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, got.isEmpty() ? new ItemStack(Items.BARREL) : got.get(0).copyWithCount(1));
                m.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
                LADEN.put(m.getUUID(), got);
                l.playSound(null, m.blockPosition(), SoundEvents.BUNDLE_INSERT, SoundSource.HOSTILE, 2F, .7F);
            } else {
                m.getNavigation().moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, 1.05);
            }
        }

        /** To the rope, and up. */
        private void back(ServerLevel l, SkyShip s, Mob m) {
            if (Math.hypot(m.getX() - drop.getX() - .5, m.getZ() - drop.getZ() - .5) < 7 || t > 1100) {
                List<ItemStack> got = LADEN.remove(m.getUUID());
                if (got != null) {
                    cargo.addAll(got);
                }
                lifted++;
                rope(l, s, m.getX(), m.getY(), m.getZ());
                for (int i = 0; i < 10; i++) {
                    l.sendParticles(ParticleTypes.CLOUD, m.getX(), m.getY() + i * 2, m.getZ(), 1, .1, .2, .1, 0);
                }
                l.playSound(null, m.blockPosition(), SoundEvents.LEASH_KNOT_BREAK, SoundSource.HOSTILE, 2F, 1.3F);
                below.remove(m);
                m.discard();
            } else {
                m.getNavigation().moveTo(drop.getX() + .5, drop.getY(), drop.getZ() + .5, 1.15);
            }
        }

        private void away(ServerLevel l, SkyShip s) {
            if (first && (points > 0 || !cargo.isEmpty())) {
                tell(l, town, 300, "§4【略奪船団】§c略奪品を積んだ船が逃げていく！　まだ撃ち落とせば取り返せる！");
            }
        }

        /** She is down: what she had aboard lies in a chest among what is left of her, and what was theirs goes back to the place. */
        void lost(ServerLevel l, SkyShip s, BlockPos at) {
            below.forEach(SkyRaid::left);
            ropes.forEach(Entity::discard);
            Booty.give(l, prey, points, List.of());
            List<ItemStack> in = new ArrayList<>(cargo);
            var rnd = l.random;
            in.add(new ItemStack(Items.EMERALD, 12 + rnd.nextInt(20)));
            in.add(new ItemStack(Items.GOLD_INGOT, 8 + rnd.nextInt(16)));
            in.add(new ItemStack(Items.IRON_INGOT, 24 + rnd.nextInt(32)));
            if (s.kind() != ShipPlan.Kind.BATTLESHIP) {
                in.add(new ItemStack(Items.DIAMOND, 6 + rnd.nextInt(10)));
                in.add(new ItemStack(Items.NETHERITE_SCRAP, s.kind() == ShipPlan.Kind.FORTRESS ? 4 + rnd.nextInt(4) : 1 + rnd.nextInt(2)));
                in.add(new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, s.kind() == ShipPlan.Kind.FORTRESS ? 2 : 1));
            }
            int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.getX(), at.getZ());
            for (int i = 0, n = 0; n < in.size() && i < 8; i++) {        // so many chests as it takes, in a row
                BlockPos c = new BlockPos(at.getX() + i * 2, y, at.getZ());
                c = c.atY(l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ()));
                if (l.getBlockState(c).canBeReplaced() && l.getFluidState(c).isEmpty() && l.setBlock(c, Blocks.CHEST.defaultBlockState(), 3) && l.getBlockEntity(c) instanceof ChestBlockEntity b) {
                    for (int k = 0; k < b.getContainerSize() && n < in.size(); k++) {
                        b.setItem(k, in.get(n++));
                    }
                } else if (i == 7) {
                    for (; n < in.size(); n++) {
                        net.minecraft.world.level.block.Block.popResource(l, c.above(), in.get(n));
                    }
                }
            }
            tell(l, town, 300, "§6【略奪船団】§e" + s.kind().say + "を撃ち落とした！　奪われた物は、残骸のそばの箱に入っている");
            Booty.tell(l, prey, "略奪船を撃ち落とし、奪われた物資を取り返しました", false);
            if (from != null) {
                get(l).back(from);
            }
            ShipPlan.LOG.info("SKYRAID-DOWN {\"style\":\"{}\",\"at\":\"{}\",\"cargo\":{},\"points\":{},\"landed\":{},\"lifted\":{}}", s.style(), at.toShortString(), cargo.size(), points, landed, lifted);
        }

        /** She got away. */
        void gone(ServerLevel l, SkyShip s) {
            ropes.forEach(Entity::discard);
            int n = cargo.stream().mapToInt(ItemStack::getCount).sum();
            if (first) {
                Booty.tell(l, prey, n + points > 0 ? "§c略奪船に物資を持ち去られました（" + (n + points) + "）" : "略奪船は何も奪えずに去りました", false);
            }
            if (from != null) {
                get(l).homeward(l, s, this);
            }
            ShipPlan.LOG.info("SKYRAID-GONE {\"style\":\"{}\",\"cargo\":{},\"points\":{},\"landed\":{},\"lifted\":{},\"ticks\":{}}", s.style(), n, points, landed, lifted, all);
        }
    }

    /** He stays behind: from now on he is one like any other of his kind. */
    static void left(Mob m) {
        m.removeTag(MAN);
        if (m.isAlive() && m.level() instanceof ServerLevel l) {
            m.targetSelector.addGoal(2, new net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal<>(m, Player.class, true));
            m.targetSelector.addGoal(3, new net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal<>(m, IronGolem.class, true));
        }
    }

    /** Who carries arms for the place: whoever does not is no mark for them. */
    static boolean fights(LivingEntity x) {
        return x.isAlive() && (x instanceof Player p ? !p.isCreative() && !p.isSpectator() && !jp.oror.reborn.king.RebelPact.friend(p) : x instanceof IronGolem || x instanceof RoyalMob && RoyalMob.civilian(x));
    }

    @SubscribeEvent
    public static void died(LivingDeathEvent e) {
        List<ItemStack> had = e.getEntity().level() instanceof ServerLevel ? LADEN.remove(e.getEntity().getUUID()) : null;
        if (had != null) {
            had.forEach(s -> e.getEntity().spawnAtLocation(s));
        }
    }

    /** (from an older day: a rope or a man of a ship that is long gone) */
    @SubscribeEvent
    public static void joins(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() && !e.getLevel().isClientSide()) {
            if (e.getEntity().getTags().contains(ROPE)) {
                e.setCanceled(true);
            } else if (e.getEntity() instanceof Mob m && m.getTags().contains(MAN)) {
                left(m);
            }
        }
    }

    // ------------------------------------------------------------------------------------- they come
    /** So many ships for a place: hers who lets the men down first. */
    static List<String> fleet(ServerLevel l, int stage, String wish) {
        String battle = ShipPlan.ALL.stream().filter(c -> c.startsWith("dark")).toList().get(l.random.nextInt(3)), other = ShipPlan.ALL.stream().filter(c -> c.startsWith("dark")).toList().get(l.random.nextInt(3));
        float x = l.random.nextFloat();
        if (wish.contains("要塞") || wish.isEmpty() && stage >= 5 && x < .12F) {
            return List.of(ShipPlan.DARK_FORT, battle);
        }
        if (wish.contains("空母") || wish.isEmpty() && stage >= 3 && x < (stage >= 5 ? .5F : .3F)) {
            return List.of(ShipPlan.DARK_CARRIER, battle);
        }
        return stage >= 5 && x < .8F && wish.isEmpty() ? List.of(battle, other) : List.of(battle);
    }

    /** Out of the clouds, all of them, toward that place. */
    public static List<SkyShip> begin(ServerLevel l, BlockPos town, int half, UUID prey, String name, List<String> fleet, UUID from, AABB castle) {
        List<SkyShip> out = new ArrayList<>();
        double a = l.random.nextDouble() * Math.PI * 2;
        for (int k = 0; k < fleet.size(); k++) {
            SkyShip s = null;
            for (int i = 0; i < 40 && s == null; i++) {
                double far = 150 - i / 10 * 22 + k * 8, w = a + i * .63 + k * .5;
                int x = town.getX() + (int) (Math.cos(w) * far), z = town.getZ() + (int) (Math.sin(w) * far);
                if (!l.isPositionEntityTicking(new BlockPos(x, 0, z))) {
                    continue;
                }
                ShipPlan p = ShipPlan.of(fleet.get(k));
                if (p == null) {
                    break;
                }
                int y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                float yaw = (float) Math.toDegrees(Math.atan2(-(town.getX() - x), town.getZ() - z));
                s = SkyFleet.launch(l, fleet.get(k), new Vec3(x + .5, y + p.deep + 52 + k * 8, z + .5), yaw, town, from);
            }
            if (s == null) {
                continue;
            }
            Errand e = new Errand();
            e.town = town;
            e.half = half;
            e.prey = prey;
            e.from = k == 0 ? from : null;
            e.first = out.isEmpty();
            e.men = s.kind() == ShipPlan.Kind.FORTRESS ? 10 : s.kind() == ShipPlan.Kind.CARRIER ? 8 : 5;
            s.raids(e);
            out.add(s);
        }
        if (!out.isEmpty()) {
            tell(l, town, 320, "§4【略奪船団】§c" + (from == null ? "闇の" : "闇の国の") + out.get(0).kind().say + (out.size() > 1 ? "と僚艦" : "") + "が、" + name + "を狙って近づいてくる！　砲と船で迎え撃て！");
            l.playSound(null, town, SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 60F, .6F);
            l.playSound(null, town, SoundEvents.BELL_BLOCK, SoundSource.NEUTRAL, 30F, 1F);
            if (castle != null && l.isPositionEntityTicking(BlockPos.containing(castle.getCenter()))) {
                CastleWard.raise(l, castle, false, 6400);
            }
            ShipPlan.LOG.info("SKYRAID-BEGINS {\"town\":\"{}\",\"at\":\"{}\",\"ships\":\"{}\",\"from\":\"{}\"}", name, town.toShortString(), out.stream().map(SkyShip::style).toList(), from);
        }
        return out;
    }

    static void tell(ServerLevel l, BlockPos at, int within, String text) {
        for (ServerPlayer p : l.players()) {
            if (p.blockPosition().distSqr(at) < (double) within * within) {
                p.sendSystemMessage(Component.literal(text));
            }
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel l = e.getServer().overworld();
        long now = l.getGameTime();
        if (now % 100 != 61 || !Sbw.present() || !enabled) {
            return;
        }
        SkyRaid r = get(l);
        if (!r.voyages.isEmpty()) {
            r.sail(l, now);
        }
        if (now % 200 != 161 || l.players().isEmpty() || l.getDayTime() < 96000) {
            return;
        }
        if (r.next == 0) {
            r.next = now + AGAIN / 2;
            r.setDirty();
        }
        if (now < r.next || l.random.nextInt(SELDOM) != 0) {
            return;
        }
        ServerPlayer p = l.players().get(l.random.nextInt(l.players().size()));
        if (!p.isSpectator() && l.dimension() == p.level().dimension() && r.about(l, p.blockPosition(), "") != null) {
            r.next = now + AGAIN;
            r.setDirty();
        }
    }

    /** Against the place where he is: a village's or a kingdom's, or the capital; null: there is none about him. */
    List<SkyShip> about(ServerLevel l, BlockPos p, String wish) {
        Booty.Town near = null;
        for (Booty.Town t : Booty.folk(l, 1)) {
            double d = Math.hypot(t.mid().getX() - p.getX(), t.mid().getZ() - p.getZ());
            if (d < t.half() + 60 && l.isPositionEntityTicking(t.mid()) && (near == null || d < Math.hypot(near.mid().getX() - p.getX(), near.mid().getZ() - p.getZ()))) {
                near = t;
            }
        }
        List<SkyShip> out = List.of();
        if (near != null) {
            out = begin(l, near.mid(), near.half(), near.id(), near.name(), fleet(l, near.stage(), wish), null, near.castle());
        } else if (BuildingGuard.inCapital(p, 32)) {
            CitadelSites.Site site = CitadelSites.nearest(p, 0);
            if (site != null && Math.hypot(site.center().getX() - p.getX(), site.center().getZ() - p.getZ()) < 260) {
                BlockPos at = new BlockPos(p.getX(), l.getHeight(Heightmap.Types.MOTION_BLOCKING, p.getX(), p.getZ()), p.getZ());
                out = begin(l, at, 60, null, "王都", fleet(l, 5, wish), null, null);
            }
        }
        return out.isEmpty() ? null : out;
    }

    // ------------------------------------------------------------------------------------- the dark countries' own
    /** A dark country's ship under way where nobody is. */
    private static final class Voyage {
        CompoundTag ship;
        UUID from, prey;
        double x, z;
        boolean home;
        long since;

        CompoundTag save() {
            CompoundTag t = new CompoundTag();
            t.put("Ship", ship);
            t.putUUID("From", from);
            if (prey != null) {
                t.putUUID("Prey", prey);
            }
            t.putDouble("X", x);
            t.putDouble("Z", z);
            t.putBoolean("Home", home);
            t.putLong("Since", since);
            return t;
        }

        static Voyage load(CompoundTag t) {
            Voyage v = new Voyage();
            v.ship = t.getCompound("Ship");
            v.from = t.getUUID("From");
            v.prey = t.hasUUID("Prey") ? t.getUUID("Prey") : null;
            v.x = t.getDouble("X");
            v.z = t.getDouble("Z");
            v.home = t.getBoolean("Home");
            v.since = t.getLong("Since");
            return v;
        }
    }

    /** Is that country's ship on a voyage? (SkyDock does not look for it then.) */
    public static boolean away(ServerLevel l, UUID realm) {
        return get(l).voyages.stream().anyMatch(v -> v.from.equals(realm));
    }

    private void back(UUID realm) {
        voyages.removeIf(v -> v.from.equals(realm));
        setDirty();
    }

    /** (SkyShip, a dark country's, about to go on her round) Is there a place within reach to be plundered? Then she is gone, over the hills. */
    static boolean sets(ServerLevel l, SkyShip s) {
        SkyRaid r = get(l);
        if (!enabled || s.realm == null || away(l, s.realm) || l.random.nextInt(4) != 0) {
            return false;
        }
        Booty.Town prey = null;
        double best = 3200;
        for (Booty.Town t : Booty.folk(l, 1)) {
            double d = Math.hypot(t.mid().getX() - s.getX(), t.mid().getZ() - s.getZ()) * (.7 + .6 * l.random.nextDouble());
            if (d < best) {
                best = d;
                prey = t;
            }
        }
        if (prey == null) {
            return false;
        }
        s.leavesFor(prey.mid());
        Errand e = new Errand();
        e.town = prey.mid();
        e.half = prey.half();
        e.prey = prey.id();
        e.from = s.realm;
        e.first = true;
        e.men = 5;
        s.packBerth(e);
        s.errand = e;
        Booty.tell(l, s.realm, "飛行戦艦が略奪の航海に出ました", false);
        ShipPlan.LOG.info("SKYRAID-SETS {\"style\":\"{}\",\"prey\":\"{}\",\"far\":{}}", s.style(), prey.name(), (int) Math.hypot(prey.mid().getX() - s.getX(), prey.mid().getZ() - s.getZ()));
        return true;
    }

    /** She has left the land where anything moves: from here on she is a line in the book. */
    void fades(ServerLevel l, SkyShip s, boolean home) {
        Voyage v = new Voyage();
        v.ship = new CompoundTag();
        s.addAdditionalSaveData(v.ship);
        v.from = s.errand.from;
        v.prey = s.errand.prey;
        v.x = s.getX();
        v.z = s.getZ();
        v.home = home;
        v.since = l.getGameTime();
        voyages.removeIf(o -> o.from.equals(v.from));
        voyages.add(v);
        setDirty();
        List.copyOf(s.getPassengers()).forEach(Entity::discard);
        s.discard();
        ShipPlan.LOG.info("SKYRAID-FADES {\"style\":\"{}\",\"home\":{},\"at\":\"{}\"}", s.style(), home, s.blockPosition().toShortString());
    }

    void homeward(ServerLevel l, SkyShip s, Errand e) {
        fades(l, s, true);
    }

    private void sail(ServerLevel l, long now) {
        for (Voyage v : List.copyOf(voyages)) {
            Booty.Town to = Booty.of(l, v.home ? v.from : v.prey);
            if (to == null) {
                if (v.home) {                                            // (there is no home any more)
                    voyages.remove(v);
                } else {
                    v.home = true;
                }
                setDirty();
                continue;
            }
            double dx = to.mid().getX() - v.x, dz = to.mid().getZ() - v.z, far = Math.hypot(dx, dz), step = Math.min(far, 40);
            if (far > 150) {
                v.x += dx / far * step;
                v.z += dz / far * step;
                v.since = now;
                setDirty();
                continue;
            }
            if (!v.home) {                                               // she lies in the clouds till somebody is there to see it; after a day she turns back
                if (l.isPositionEntityTicking(to.mid()) && l.players().stream().anyMatch(p -> p.blockPosition().distSqr(to.mid()) < 220 * 220)) {
                    List<SkyShip> s = begin(l, to.mid(), to.half(), to.id(), to.name(), List.of(v.ship.getString("Style")), v.from, to.castle());
                    if (!s.isEmpty()) {
                        s.get(0).takes(v.ship);
                        voyages.remove(v);
                        setDirty();
                    }
                } else if (now - v.since > 24000) {
                    v.home = true;
                    setDirty();
                }
                continue;
            }
            BlockPos dock = Booty.dock(l, v.from);
            if (dock == null || !l.isPositionEntityTicking(dock) || !l.isPositionEntityTicking(to.mid())) {
                continue;                                                // (nobody is about her home: she is there when somebody comes)
            }
            voyages.remove(v);
            setDirty();
            CompoundTag c = v.ship.getCompound("Errand");
            List<ItemStack> goods = new ArrayList<>();
            for (Tag s : c.getList("Cargo", Tag.TAG_COMPOUND)) {
                ItemStack.parse(l.registryAccess(), s).ifPresent(goods::add);
            }
            int points = c.getInt("Points"), n = points + goods.stream().mapToInt(ItemStack::getCount).sum();
            Booty.give(l, v.from, points, goods);
            SkyShip s = SkyFleet.launch(l, v.ship.getString("Style"), Vec3.atCenterOf(dock).add(0, 60, 0), 0, to.mid(), v.from);
            if (s != null) {
                s.takes(v.ship);
                s.comesHome(c.getLongArray("Berth"), c.getFloat("BerthYaw"), to.half() + 60);
            }
            Booty.tell(l, v.from, n > 0 ? "飛行戦艦が略奪品（" + n + "）を積んで帰ってきました" : "飛行戦艦が帰ってきました", false);
            ShipPlan.LOG.info("SKYRAID-HOME {\"style\":\"{}\",\"goods\":{}}", v.ship.getString("Style"), n);
        }
    }

    // ------------------------------------------------------------------------------------- written down; by hand
    static SkyRaid load(CompoundTag t, HolderLookup.Provider p) {
        SkyRaid r = new SkyRaid();
        r.next = t.getLong("Next");
        for (Tag v : t.getList("Voyages", Tag.TAG_COMPOUND)) {
            r.voyages.add(Voyage.load((CompoundTag) v));
        }
        enabled = !t.getBoolean("Off");
        return r;
    }

    @Override
    public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
        t.putLong("Next", next);
        t.putBoolean("Off", !enabled);
        ListTag v = new ListTag();
        voyages.forEach(x -> v.add(x.save()));
        t.put("Voyages", v);
        return t;
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("plunder").requires(s -> s.hasPermission(2))
            .then(Commands.literal("enabled").then(Commands.argument("on", BoolArgumentType.bool()).executes(c -> {
                enabled = BoolArgumentType.getBool(c, "on");
                get(c.getSource().getServer().overworld()).setDirty();
                c.getSource().sendSuccess(() -> Component.literal("略奪船団が自然に来る：" + (enabled ? "はい" : "いいえ")), true);
                return 1;
            })))
            .then(Commands.literal("start").executes(c -> start(c.getSource(), ""))
                .then(Commands.argument("ship", StringArgumentType.greedyString()).suggests((c, b) -> b.suggest("戦艦").suggest("空母").suggest("要塞").buildFuture())
                    .executes(c -> start(c.getSource(), StringArgumentType.getString(c, "ship")))))));
    }

    private static int start(CommandSourceStack s, String wish) {
        ServerLevel l = s.getServer().overworld();
        List<SkyShip> out = s.getLevel() != l ? null : get(l).about(l, BlockPos.containing(s.getPosition()), wish);
        if (out == null) {
            s.sendFailure(Component.literal("近くに村人の村や王国がありません（その中か、すぐ近くで使ってください）"));
            return 0;
        }
        return out.size();
    }
}
