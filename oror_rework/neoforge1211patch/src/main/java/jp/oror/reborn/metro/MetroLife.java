package jp.oror.reborn.metro;

import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.royal.Livery;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.entity.monster.piglin.AbstractPiglin;
import net.minecraft.world.entity.monster.piglin.PiglinAi;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerData;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.entity.npc.VillagerType;
import net.minecraft.world.entity.schedule.Activity;
import net.minecraft.world.entity.schedule.Schedule;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.EntityMobGriefingEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

/**
 * (r118) Who lives in the great cities. Two and a half thousand blocks of city cannot all be awake: there are people where somebody is to see them, some twenty and a few of the watch about each player, on the streets and on the
 * floors he is on; who is left far behind goes home. None of them is written into the world. They keep the peace with one another, and with a guest who keeps the city's law (MetroLaw): gold about one's body in the nether kingdom,
 * no staring in the End.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroLife {
    public static final String TAG = "oror_metro", GUARD = "oror_metro_guard";
    private static final String STARED = "OrorStared";
    private static final int FOLK = 20, WATCH = 5, ALL = 96;
    /** (the checks) A place to be lived in as if somebody were there. */
    static final Map<Metro, BlockPos> SEEN = new EnumMap<>(Metro.class);
    /** Since when a guest of the nether kingdom has worn no gold. */
    private static final Map<UUID, Long> BARE = new HashMap<>();
    private static final Map<UUID, int[]> STARE = new HashMap<>();

    private MetroLife() {
    }

    @SubscribeEvent
    public static void tick(LevelTickEvent.Post e) {
        if (!(e.getLevel() instanceof ServerLevel l)) {
            return;
        }
        Metro m = Metro.at(l);
        if (m == null || l.players().isEmpty() && !SEEN.containsKey(m) || !(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return;
        }
        long now = l.getGameTime();
        if (now % 4 == 0 && m == Metro.TERMINUS) {
            l.players().forEach(p -> stare(l, p));
        }
        if (now % 20 == 3) {
            MetroLaw.of(l).tick(l);
            watch(l, m);
        }
        if (now % 30 == 11) {
            people(l, m, g.plan());
        }
    }

    // ------------------------------------------------------------------------------------------------- coming and going
    static List<? extends Mob> all(ServerLevel l) {
        return l.getEntities(net.minecraft.world.level.entity.EntityTypeTest.forClass(Mob.class), x -> x.getTags().contains(TAG) && x.isAlive());
    }

    private static void people(ServerLevel l, Metro m, MetroPlan plan) {
        List<Vec3> eyes = new java.util.ArrayList<>(l.players().stream().filter(p -> !p.isSpectator()).map(ServerPlayer::position).toList());
        if (SEEN.containsKey(m)) {
            eyes.add(Vec3.atCenterOf(SEEN.get(m)));
        }
        List<? extends Mob> all = all(l);
        int n = all.size();
        for (Mob b : all) {
            if (eyes.stream().noneMatch(p -> p.distanceToSqr(b.position()) < 104 * 104)) {
                b.discard();
                n--;
            }
        }
        RandomSource r = l.getRandom();
        for (Vec3 p : eyes) {
            int folk = 0, watch = 0;
            for (Mob b : all) {
                if (!b.isRemoved() && b.distanceToSqr(p) < 72 * 72) {
                    if (b.getTags().contains(GUARD)) {
                        watch++;
                    } else {
                        folk++;
                    }
                }
            }
            int want = WATCH + MetroLaw.of(l).alarm() * 2, most = m == Metro.TERMINUS && MetroLaw.of(l).alarm() > 2 ? 0 : FOLK;    // (SG-E08: from the third alarm on they are led away)
            for (int i = 0; i < 3 && n < ALL; i++) {
                boolean guard = watch < want && (folk >= most || r.nextInt(4) == 0);
                if (!guard && folk >= most) {
                    break;
                }
                BlockPos at = spot(l, plan, p, r, m == Metro.TERMINUS ? 2.95 : 1.95);
                if (at == null) {
                    continue;
                }
                Mob b = guard ? guard(l, m, at) : one(l, m, plan, at, r);
                if (b != null) {
                    n++;
                    if (guard) {
                        watch++;
                    } else {
                        folk++;
                    }
                }
            }
        }
    }

    /** Somewhere to stand not under the player's nose: on a street, or on the floor he is on. */
    private static BlockPos spot(ServerLevel l, MetroPlan plan, Vec3 p, RandomSource r, double tall) {
        for (int i = 0; i < 14; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 16 + r.nextDouble() * 40;
            int x = (int) Math.floor(p.x + Math.cos(a) * d), z = (int) Math.floor(p.z + Math.sin(a) * d);
            if (!l.hasChunk(x >> 4, z >> 4) || Math.abs(x) >= plan.half || Math.abs(z) >= plan.half) {
                continue;
            }
            MetroPlan.Tile t = plan.tile(x, z);
            int k = t.k()[plan.index(x, z)], g = t.h()[plan.index(x, z)];
            BlockPos at = null;
            if (Math.abs(p.y - g) < 10 && (k == 1 || k >= 4)) {
                at = new BlockPos(x, g + 1, z);
            } else {
                for (int y = (int) p.y + 4; y > p.y - 7 && at == null; y--) {
                    BlockPos q = new BlockPos(x, y, z);
                    if (l.getBlockState(q).isAir() && l.getBlockState(q.below()).isFaceSturdy(l, q.below(), net.minecraft.core.Direction.UP)) {
                        at = q;
                    }
                }
            }
            if (at != null && l.getFluidState(at).isEmpty() && l.getBlockState(at.below()).isFaceSturdy(l, at.below(), net.minecraft.core.Direction.UP)
                && l.noCollision(new AABB(at.getX() + .2, at.getY() + .01, at.getZ() + .2, at.getX() + .8, at.getY() + tall, at.getZ() + .8))) {
                return at;
            }
        }
        return null;
    }

    private static final VillagerProfession[] WORK = {VillagerProfession.NONE, VillagerProfession.CARTOGRAPHER, VillagerProfession.CLERIC, VillagerProfession.LIBRARIAN, VillagerProfession.ARMORER, VillagerProfession.BUTCHER,
        VillagerProfession.FARMER, VillagerProfession.LEATHERWORKER, VillagerProfession.MASON, VillagerProfession.TOOLSMITH, VillagerProfession.WEAPONSMITH, VillagerProfession.FLETCHER};
    private static final VillagerType[] LAND = {VillagerType.PLAINS, VillagerType.DESERT, VillagerType.JUNGLE, VillagerType.SAVANNA, VillagerType.SNOW, VillagerType.SWAMP, VillagerType.TAIGA};

    static Mob folk(ServerLevel l, Metro m, MetroPlan plan, BlockPos at) {
        return one(l, m, plan, at, l.getRandom());
    }

    private static Mob one(ServerLevel l, Metro m, MetroPlan plan, BlockPos at, RandomSource r) {
        EntityType<? extends Mob> t = switch (m) {
            case PURGATORY -> EntityType.PIGLIN;
            case TERMINUS -> EntityType.ENDERMAN;
            default -> r.nextInt(12) == 0 ? EntityType.WANDERING_TRADER : EntityType.VILLAGER;
        };
        Mob b = put(l, t, at);
        if (b instanceof AbstractPiglin p) {
            p.setImmuneToZombification(true);
            p.setBaby(r.nextInt(7) == 0);
        }
        if (b instanceof Villager v) {
            v.setVillagerData(new VillagerData(LAND[r.nextInt(LAND.length)], WORK[r.nextInt(WORK.length)], 1 + r.nextInt(4)));
            v.setVillagerXp(1);                                         // (his calling is his own: he needs no bench for it)
            settled(v);
            v.getBrain().setSchedule(Schedule.EMPTY);                   // the night never ends here; they are up all the same
            v.getBrain().setDefaultActivity(Activity.IDLE);
            v.getBrain().setActiveActivityIfPossible(Activity.IDLE);
            v.setBaby(r.nextInt(9) == 0);
        }
        return b;
    }

    /**
     * (r121, measured: a fifth of the world's clock in the city of play) A villager looks without rest for a bed, a bench and a bell to call his own, forty-eight blocks about. These have their calling from the city and never sleep: they do all
     * that they did (stroll, look, talk, trade, open doors, take fright), and leave off the looking for what they will not have.
     */
    private static void settled(Villager v) {
        net.minecraft.world.entity.ai.Brain<Villager> b = v.getBrain();
        b.removeAllBehaviors();
        com.google.common.collect.ImmutableList<com.mojang.datafixers.util.Pair<Integer, ? extends net.minecraft.world.entity.ai.behavior.BehaviorControl<? super Villager>>> core = com.google.common.collect.ImmutableList.of(
            com.mojang.datafixers.util.Pair.of(0, new net.minecraft.world.entity.ai.behavior.Swim(.8F)), com.mojang.datafixers.util.Pair.of(0, net.minecraft.world.entity.ai.behavior.InteractWithDoor.create()),
            com.mojang.datafixers.util.Pair.of(0, new net.minecraft.world.entity.ai.behavior.LookAtTargetSink(45, 90)), com.mojang.datafixers.util.Pair.of(0, new net.minecraft.world.entity.ai.behavior.VillagerPanicTrigger()),
            com.mojang.datafixers.util.Pair.of(1, new net.minecraft.world.entity.ai.behavior.MoveToTargetSink()), com.mojang.datafixers.util.Pair.of(3, new net.minecraft.world.entity.ai.behavior.LookAndFollowTradingPlayerSink(.5F)));
        VillagerProfession p = v.getVillagerData().getProfession();
        b.addActivity(Activity.CORE, core);
        b.addActivity(Activity.IDLE, net.minecraft.world.entity.ai.behavior.VillagerGoalPackages.getIdlePackage(p, .5F));
        b.addActivity(Activity.PANIC, net.minecraft.world.entity.ai.behavior.VillagerGoalPackages.getPanicPackage(p, .5F));
        b.setCoreActivities(com.google.common.collect.ImmutableSet.of(Activity.CORE));
    }

    static Mob guard(ServerLevel l, Metro m, BlockPos at) {
        Mob b;
        if (m == Metro.PURGATORY) {
            b = put(l, EntityType.PIGLIN_BRUTE, at);
            if (b instanceof AbstractPiglin p) {
                p.setImmuneToZombification(true);
                p.setItemSlot(EquipmentSlot.CHEST, Items.GOLDEN_CHESTPLATE.getDefaultInstance());
                p.setItemSlot(EquipmentSlot.LEGS, Items.GOLDEN_LEGGINGS.getDefaultInstance());
                p.setItemSlot(EquipmentSlot.FEET, Items.GOLDEN_BOOTS.getDefaultInstance());
                more(p, Attributes.MAX_HEALTH, "guard_health", 40);
                p.setHealth(p.getMaxHealth());
            }
        } else {
            EntityType<?> t = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"));
            @SuppressWarnings("unchecked")
            EntityType<? extends Mob> q = (EntityType<? extends Mob>) t;
            b = put(l, q, at);
            if (b != null) {
                Livery.put(b, m == Metro.TERMINUS ? "folk_end" : "folk_night");
                if (m == Metro.TERMINUS && !MetroFight.kingFell(l)) {       // SG-E02: the king's own armour is on his soldiers while he lives
                    more(b, Attributes.ARMOR, "royal_armour", 20);
                    more(b, Attributes.ATTACK_DAMAGE, "royal_might", 7);
                }
            }
        }
        if (b != null) {
            b.addTag(GUARD);
        }
        return b;
    }

    /** One called to a great one's side (his techniques of command): a man of the watch, heavier by his style; he fights whom his lord fights and goes when his lord goes. */
    public static Mob helper(ServerLevel l, MetroBoss boss, BlockPos at, int style) {
        Mob b = guard(l, boss.who.city(), at);
        if (b != null) {
            b.addTag(HELPER);
            if (style > 1) {
                more(b, Attributes.MAX_HEALTH, "elite_health", 60 * style);
                b.setHealth(b.getMaxHealth());
            }
        }
        return b;
    }

    /** He has shown a courtesy: a little more is thought of him. */
    static void credit(ServerLevel l, ServerPlayer p) {
        MetroWorks.credit(l, p, 1);
    }

    static final String HELPER = "oror_metro_helper";

    /** What a city remembers of itself. */
    static final UUID CITY = new UUID(0L, 118L);

    private static void more(Mob b, net.minecraft.core.Holder<Attribute> a, String id, double by) {
        if (b.getAttribute(a) != null) {
            b.getAttribute(a).addOrReplacePermanentModifier(new AttributeModifier(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", id), by, AttributeModifier.Operation.ADD_VALUE));
        }
    }

    private static Mob put(ServerLevel l, EntityType<? extends Mob> t, BlockPos at) {
        Mob b = t.create(l);
        if (b == null) {
            return null;
        }
        b.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, l.getRandom().nextFloat() * 360, 0);
        b.addTag(TAG);
        b.finalizeSpawn(l, l.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
        b.setPersistenceRequired();
        return l.addFreshEntity(b) ? b : null;
    }

    /** They are not kept with the world. */
    @SubscribeEvent
    public static void join(EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() && !e.getLevel().isClientSide && (e.getEntity().getTags().contains(TAG) || e.getEntity().getTags().contains(MetroTaboo.SHOWN))) {
            e.setCanceled(true);
        }
    }

    /** Nobody carries his own city away. */
    @SubscribeEvent
    public static void grief(EntityMobGriefingEvent e) {
        if (e.getEntity() != null && e.getEntity().getTags().contains(TAG)) {
            e.setCanGrief(false);
        }
    }

    // ------------------------------------------------------------------------------------------------- the law
    public static boolean watchman(LivingEntity x) {
        return x instanceof Mob && x.getTags().contains(GUARD);
    }

    public static boolean citizen(LivingEntity x) {
        return x instanceof MetroBoss || x.getTags().contains(TAG);
    }

    /** Whom one of the watch may strike: a player by the city's law, whoever strikes at them, and those a great one fights; never one of the city. */
    public static boolean foe(Mob b, LivingEntity t) {
        if (t == null || !t.isAlive() || t.getTags().contains(TAG) || t instanceof MetroBoss) {
            return false;
        }
        return t instanceof ServerPlayer p ? b.level() instanceof ServerLevel l && hostile(l, b, p) : t.getTags().contains("oror_metro_foe") || t == b.getLastHurtByMob() || t instanceof Mob m && m.getTarget() == b;
    }

    /** May that one fall upon that player? */
    private static boolean hostile(ServerLevel l, Mob b, ServerPlayer p) {
        if (p.isCreative() || p.isSpectator()) {
            return false;
        }
        MetroLaw law = MetroLaw.of(l);
        if (b.getTags().contains(HELPER)) {
            return true;
        }
        if (law.sought(l, p.getUUID()) || b.getPersistentData().getLong(STARED) > l.getGameTime()) {
            return true;
        }
        Long bare = BARE.get(p.getUUID());
        return Metro.at(l) == Metro.PURGATORY && bare != null && l.getGameTime() - bare > 260;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void target(LivingChangeTargetEvent e) {
        LivingEntity t = e.getNewAboutToBeSetTarget();
        if (t == null || !(e.getEntity() instanceof Mob b) || !b.getTags().contains(TAG) || !(b.level() instanceof ServerLevel l)) {
            return;
        }
        if (t.getTags().contains(TAG) || t instanceof ServerPlayer p && !hostile(l, b, p)) {
            e.setCanceled(true);
        }
    }

    /** Once a second: gold looked for, those who are sought hunted, the calmed let go. */
    private static void watch(ServerLevel l, Metro m) {
        long now = l.getGameTime();
        for (ServerPlayer p : l.players()) {
            if (m == Metro.PURGATORY && !p.isCreative() && !p.isSpectator()) {
                if (PiglinAi.isWearingGold(p)) {
                    if (BARE.remove(p.getUUID()) != null) {
                        p.displayClientMessage(Component.literal("§6黄金の装い、確かに。――客人としてお通りください"), true);
                    }
                } else {
                    long since = now - BARE.computeIfAbsent(p.getUUID(), k -> now);
                    if (since <= 260) {
                        p.displayClientMessage(Component.literal("§e装束を整えよ：金の防具を1つ以上（残り" + Math.max(0, (260 - since) / 20) + "秒）"), true);
                    }
                }
            }
            if (!MetroLaw.of(l).sought(l, p.getUUID())) {
                continue;
            }
            for (Mob b : l.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(36, 14, 36), x -> x.getTags().contains(GUARD) && x.getTarget() == null)) {
                b.setTarget(p);
                if (b instanceof AbstractPiglin q) {
                    q.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.ATTACK_TARGET, p);
                }
            }
        }
        for (Mob b : all(l)) {
            if (b.getTarget() instanceof ServerPlayer p && !hostile(l, b, p)) {
                b.setTarget(null);
                b.getBrain().eraseMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.ATTACK_TARGET);
            }
        }
    }

    /** SG-E01: a look held on one of them: at .4 seconds a warning, at one second he takes it ill; he alone. */
    private static void stare(ServerLevel l, ServerPlayer p) {
        if (p.isCreative() || p.isSpectator() || p.getItemBySlot(EquipmentSlot.HEAD).is(Items.CARVED_PUMPKIN)) {
            return;
        }
        Vec3 eye = p.getEyePosition(), look = p.getViewVector(1F);
        EnderMan at = null;
        double best = 20 * 20;
        for (EnderMan b : l.getEntitiesOfClass(EnderMan.class, p.getBoundingBox().inflate(20), x -> x.getTags().contains(TAG))) {
            Vec3 d = new Vec3(b.getX() - eye.x, b.getEyeY() - eye.y, b.getZ() - eye.z);
            double q = d.lengthSqr();
            if (q < best && look.dot(d.normalize()) > 1 - .03 / Math.sqrt(q) && p.hasLineOfSight(b)) {
                best = q;
                at = b;
            }
        }
        int[] s = STARE.computeIfAbsent(p.getUUID(), k -> new int[2]);
        if (at == null || s[0] != at.getId()) {
            s[1] = at == null ? Math.max(0, s[1] - 2) : 0;
            s[0] = at == null ? s[0] : at.getId();
            return;
        }
        s[1]++;
        if (s[1] == 2) {
            p.displayClientMessage(Component.literal("§d[視線に注意]　目をそらしてください"), true);
            l.playSound(null, at, SoundEvents.WARDEN_HEARTBEAT, SoundSource.NEUTRAL, 1.2F, 1.4F);
            for (int i = 0; i < 16; i++) {
                double a = i * Math.PI / 8;
                l.sendParticles(ParticleTypes.PORTAL, at.getX() + Math.cos(a) * .9, at.getEyeY(), at.getZ() + Math.sin(a) * .9, 2, 0, 0, 0, .02);
            }
        } else if (s[1] == 5) {
            at.getPersistentData().putLong(STARED, l.getGameTime() + 300);
            at.setTarget(p);
            l.playSound(null, at, SoundEvents.ENDERMAN_STARE, SoundSource.HOSTILE, 1.5F, 1F);
        }
    }

    @SubscribeEvent
    public static void hurt(LivingDamageEvent.Post e) {
        if (e.getEntity() instanceof Mob b && b.getTags().contains(TAG) && e.getSource().getEntity() instanceof ServerPlayer p && b.level() instanceof ServerLevel l && Metro.at(l) != null && b.isAlive()) {
            if (b.getPersistentData().getLong(STARED) <= l.getGameTime() && !b.getTags().contains(HELPER)) {     // (to ward off one who is angry is no crime)
                MetroLaw.of(l).crime(l, Metro.at(l), p, false);
            }
        }
    }

    @SubscribeEvent
    public static void died(LivingDeathEvent e) {
        if (e.getEntity() instanceof Mob b && b.getTags().contains(TAG) && e.getSource().getEntity() instanceof ServerPlayer p && b.level() instanceof ServerLevel l && Metro.at(l) != null && !b.getTags().contains(HELPER)) {
            MetroLaw.of(l).crime(l, Metro.at(l), p, true);
        }
    }
}
