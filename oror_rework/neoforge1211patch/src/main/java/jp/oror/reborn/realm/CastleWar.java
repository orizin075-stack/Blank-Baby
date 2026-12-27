package jp.oror.reborn.realm;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.arguments.BoolArgumentType;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.realm.Realm.Lot;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalSovereign;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r114, the user: "城戦場とかになったりできる？ あといろんな要素あるはずだけど") The castles the growing places build are fought for. Each has its men on the walls and at the windows, who shoot and keep their places; two guns; a
 * portcullis that falls when the enemy is before it and has to be broken; a hole over the gate out of which comes what the country has: oil, stones, hot sand, poison, fire, icicles. And 攻城戦, the siege: an
 * army comes through the town in three waves, breaks the gate and tries to hold the hall of the throne. Where all that is: growth/&lt;country&gt;/keep.json (tools/mc/castlemarks.py). A castle of an earlier
 * version's plan has none of it.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CastleWar {
    static final Logger LOG = LoggerFactory.getLogger("OROR Castle");
    static final String MAN = "oror_keep_man", ARMY = "oror_siege", OF = "OrorKeepOf", POST = "OrorKeepPost", WAY = "OrorSiegeWay";
    private static final ResourceLocation GRIT = ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "siege_grit");
    static final int GATE = 900;
    /** Attackers on their own (off: only by command). */
    static boolean enabled = true;

    record Marks(int[][] gate, int[][] under, int[][] posts, int[][] guns, int[][] aa, int[][] great, int[][] mortars, int[] throne, int[] size, int[][] way, List<Trap> traps) {
    }

    /** darts, rocks, floor: the place one treads on, and the holes it comes out of. */
    record Trap(String kind, int[] at, int[][] src) {
    }

    /** One of them in its castle. */
    static final class Snare {
        final String kind;
        final BlockPos at;
        final BlockPos[] src;
        long fireAt, ready;

        Snare(String kind, BlockPos at, BlockPos[] src) {
            this.kind = kind;
            this.at = at;
            this.src = src;
        }
    }

    private static final Map<String, Marks> READ = new HashMap<>();
    static final Map<UUID, Castle> LIVE = new HashMap<>();
    /** (for the check) Places that are in no book. */
    static final List<Realm> TRIED = new ArrayList<>();

    private CastleWar() {
    }

    // ------------------------------------------------------------------------------------- where all that is
    private static Marks marks(ServerLevel l, Realm r) {
        String id = Style.of(r).id() + (r.grand ? "/castle" : "/keep");
        if (!READ.containsKey(id)) {
            Marks m = null;
            try (var in = new InputStreamReader(l.getServer().getResourceManager().open(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "structure/growth/" + id + ".json")), StandardCharsets.UTF_8)) {
                JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
                List<Trap> t = new ArrayList<>();
                o.getAsJsonArray("traps").forEach(q -> t.add(new Trap(q.getAsJsonObject().get("kind").getAsString(), ints(q.getAsJsonObject().getAsJsonArray("at")), list(q.getAsJsonObject(), "src"))));
                m = new Marks(list(o, "gate"), list(o, "under"), list(o, "posts"), list(o, "guns"), o.has("aa") ? list(o, "aa") : new int[0][], o.has("great") ? list(o, "great") : new int[0][], o.has("mortars") ? list(o, "mortars") : new int[0][], ints(o.getAsJsonArray("throne")), ints(o.getAsJsonArray("size")), list(o, "way"), t);
            } catch (Exception ex) {
                LOG.error("CASTLE no marks for {}", id, ex);
            }
            READ.put(id, m);
        }
        return READ.get(id);
    }

    private static int[][] list(JsonObject o, String k) {
        JsonArray a = o.getAsJsonArray(k);
        int[][] out = new int[a.size()][];
        for (int i = 0; i < out.length; i++) {
            out[i] = ints(a.get(i).getAsJsonArray());
        }
        return out;
    }

    private static int[] ints(JsonArray a) {
        int[] v = new int[a.size()];
        for (int i = 0; i < v.length; i++) {
            v[i] = a.get(i).getAsInt();
        }
        return v;
    }

    /** One castle, while its land is there. */
    static final class Castle {
        final ServerLevel l;
        final Realm r;
        final Lot lot;
        final BlockPos[] gate, posts, mortars, way;
        /** Its guns: where each stands, whither it looks, which it is. */
        final List<Gun> guns = new ArrayList<>();
        final long[] lobNext;
        long nextGun;
        int lobbed, lobHits;
        final List<Snare> snares = new ArrayList<>();
        final BlockPos throne, mid, front;
        final Direction out;
        final AABB under, all;
        final Map<UUID, Integer> off = new HashMap<>();
        List<Mob> men = List.of();
        List<LivingEntity> foes = List.of();
        boolean war, down, broken;
        double hp = GATE;
        long lastFoe = Long.MIN_VALUE / 2, pourAt, nextPour, nextMan, openTill, told = Long.MIN_VALUE / 2, mendAt;
        Siege siege;
        // for the check
        int closed, brokenN, pours, poured, sent, fell, sprung, caught;

        Castle(ServerLevel l, Realm r, Lot lot, Plan p, Marks m) {
            this.l = l;
            this.r = r;
            this.lot = lot;
            this.gate = at(p, m.gate);
            this.mortars = at(p, m.mortars);
            this.lobNext = new long[mortars.length];
            // (r114, the user: "もうちょい配置と種類考えようか お城はガッチガチに防御固めときたい") each looks out from its own side of the castle, not all of them to the front; two men more at each mortar's side
            BlockPos[] held = at(p, m.posts), crews = new BlockPos[mortars.length];
            for (int i = 0; i < crews.length; i++) {
                double a = Math.toRadians(yaw(lot, m.mortars[i]));
                crews[i] = mortars[i].offset((int) Math.round(Math.sin(a)), 0, (int) -Math.round(Math.cos(a)));     // (behind it)
            }
            this.posts = java.util.stream.Stream.concat(java.util.Arrays.stream(held), java.util.Arrays.stream(crews)).toArray(BlockPos[]::new);
            BlockPos[] tow = at(p, m.guns), sky = at(p, m.aa), big = at(p, m.great);
            for (int i = 0; i < big.length; i++) {
                guns.add(new Gun(big[i], yaw(lot, m.great[i]), Battery.great(r, i)));
            }
            for (int i = 0; i < sky.length; i++) {
                guns.add(new Gun(sky[i], yaw(lot, m.aa[i]), Battery.SKY));
            }
            for (int i = 0; i < tow.length; i++) {
                guns.add(new Gun(tow[i], yaw(lot, m.guns[i]), Battery.LAUNCHER));
            }
            this.way = at(p, m.way);
            m.traps.forEach(t -> snares.add(new Snare(t.kind, at(p, new int[][] {t.at})[0], at(p, t.src))));
            this.throne = at(p, new int[][] {m.throne})[0];
            this.out = Terrace.out(lot);
            int y = Integer.MAX_VALUE;
            double x = 0, z = 0;
            for (BlockPos b : gate) {
                y = Math.min(y, b.getY());
                x += b.getX() + .5;
                z += b.getZ() + .5;
            }
            this.mid = BlockPos.containing(x / gate.length, y, z / gate.length);
            this.front = mid.relative(out, 5);
            AABB u = null;
            for (BlockPos b : at(p, m.under)) {
                u = u == null ? new AABB(b) : u.minmax(new AABB(b));
            }
            this.under = u.setMinY(mid.getY() - 6).setMaxY(mid.getY() + 4);
            this.all = AABB.of(lot.box(0));
        }

        private BlockPos[] at(Plan p, int[][] c) {
            BlockPos[] v = new BlockPos[c.length];
            for (int i = 0; i < v.length; i++) {
                v[i] = p.at(new Plan.Part(c[i][0], c[i][1], c[i][2], null, null), lot.turn, lot.x, lot.y, lot.z);
            }
            return v;
        }

        boolean mine(LivingEntity e) {
            return e.getTags().contains(MAN);
        }
    }

    record Gun(BlockPos at, float yaw, String kind) {
    }

    /** Whither it looks, as the castle is turned; the front where nothing is said. */
    private static float yaw(Lot lot, int[] g) {
        double x = g.length > 4 ? g[3] : 0, z = g.length > 4 ? g[4] : 1;
        for (int i = 0; i < (lot.turn & 3); i++) {
            double t = x;
            x = -z;
            z = t;
        }
        return (float) Math.toDegrees(Math.atan2(-x, z));
    }

    static Castle of(ServerLevel l, Realm r) {
        for (Lot o : r.lots) {
            if (o.done && o.plan.equals("keep")) {
                Castle c = LIVE.get(r.id);
                if (c != null && c.lot == o) {
                    return c;
                }
                Plan p = Plan.of(l, r, "keep");
                Marks m = marks(l, r);
                if (p == null || m == null || !Rampart.fits(p, o) || m.size[0] != p.w || m.size[1] != p.h || m.size[2] != p.d || m.throne.length < 3) {
                    return null;
                }
                c = new Castle(l, r, o, p, m);
                LIVE.put(r.id, c);
                return c;
            }
        }
        return null;
    }

    // ------------------------------------------------------------------------------------- as time goes on
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        ServerLevel l = e.getServer().overworld();
        long now = l == null ? 1 : l.getGameTime();
        if (now % 5 != 0 || !l.tickRateManager().runsNormally()) {
            return;
        }
        List<Realm> all = new ArrayList<>(Realms.get(l).all());
        all.addAll(TRIED);
        for (Realm r : all) {
            Castle c = r.settled && r.has("keep") ? of(l, r) : null;
            if (c == null || !l.isPositionEntityTicking(c.lot.middle())) {
                if (c != null && c.siege != null) {
                    c.siege.end(null, now);
                }
                continue;
            }
            try {
                tick(c, now);
            } catch (RuntimeException ex) {
                LOG.error("CASTLE {}", r.id, ex);
            }
        }
        if (now % 1200 == 600 && enabled) {
            wander(l, now);
        }
    }

    private static void tick(Castle c, long now) {
        if (now % 20 == 0 || c.war && now % 10 == 0) {
            look(c, now);
        }
        if (now % 20 == 0) {
            garrison(c, now);
            gate(c, now);
        }
        hold(c, now);
        pour(c, now);
        traps(c, now);
        Mortars.tick(c, now);
        if (c.siege != null) {
            c.siege.tick(now);
        }
    }

    /** Whom the men of the castle take for an enemy. */
    static boolean foe(Castle c, LivingEntity x) {
        if (!x.isAlive() || c.mine(x)) {
            return false;
        }
        if (x.getTags().contains(ARMY)) {
            return true;
        }
        if (x instanceof Player p) {
            return c.r.dark && !p.isCreative() && !p.isSpectator() && !RebelPact.friend(p);
        }
        return c.r.dark ? RoyalMob.civilian(x) && x instanceof RoyalMob : !(x.getPersistentData().hasUUID(Realms.KEY) && x.getPersistentData().getUUID(Realms.KEY).equals(c.r.id)) && RoyalSovereign.hostile(x);
    }

    private static void look(Castle c, long now) {
        c.foes = c.l.getEntitiesOfClass(LivingEntity.class, c.all.inflate(30, 40, 30).minmax(new AABB(c.front).inflate(24, 12, 24)), x -> foe(c, x));
        if (now % 40 == 0 || c.men.isEmpty()) {
            c.men = c.l.getEntitiesOfClass(Mob.class, c.all.inflate(16), x -> x.isAlive() && c.mine(x) && x.getPersistentData().hasUUID(OF) && x.getPersistentData().getUUID(OF).equals(c.r.id));
        }
        int near = 0;
        for (LivingEntity x : c.foes) {
            near += x.distanceToSqr(Vec3.atCenterOf(c.mid)) < 34 * 34 ? 1 : 0;
        }
        if (near >= 1 && (near >= 3 || c.siege != null || c.foes.stream().anyMatch(x -> x instanceof Mob m && m.getTarget() != null || x instanceof Player))) {
            c.lastFoe = now;
        }
        boolean war = c.siege != null || now - c.lastFoe < 240;
        if (war && !c.war && now - c.told > 3600) {
            c.told = now;
            say(c, 80, c.r.dark ? "§4【城】§c敵襲だ！　門を落とせ！" : "§6【城】§e敵襲！　城門を閉じろ、持ち場につけ！");
            c.l.playSound(null, c.mid, SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 16F, c.r.dark ? 0.7F : 1.1F);
        }
        if (!war && c.war) {
            c.mendAt = now + 1200;
        }
        c.war = war;
        if (!war && c.hp < GATE && now >= c.mendAt) {                    // the smiths mend it
            c.hp = GATE;
            c.broken = false;
        }
    }

    // ------------------------------------------------------------------------------------- its men
    private static void garrison(Castle c, long now) {
        if (!c.r.manned) {
            c.r.manned = true;
            for (int i = 0; i < c.posts.length; i++) {
                man(c, i);
            }
            for (Gun g : c.guns) {
                Realms.gun(c.l, c.r, g.at, g.yaw, g.kind);
            }
            Mortars.bring(c);
            java.util.Map<String, Integer> kinds = new java.util.TreeMap<>();
            c.guns.forEach(g -> kinds.merge(g.kind, 1, Integer::sum));
            LOG.info("CASTLE-MANNED {\"style\":\"{}\",\"men\":{},\"guns\":{},\"mortars\":{},\"of\":\"{}\",\"gate\":{}}", Style.of(c.r).id(), c.posts.length, c.guns.size(), c.mortars.length, kinds, c.gate.length);
            Realms.get(c.l).setDirty();
            return;
        }
        if (!c.war && now >= c.nextGun && now >= c.r.shaken) {            // (r114) a gun that was lost is replaced, one every five minutes of peace, if what it stood on is still there
            c.nextGun = now + 6000;
            for (Gun g : c.guns) {
                if (c.l.isPositionEntityTicking(g.at) && jp.oror.reborn.vehicle.TurretCare.bears(c.l, g.at)
                    && c.l.getEntitiesOfClass(net.minecraft.world.entity.Entity.class, new AABB(g.at).inflate(3.5), x -> x.getTags().contains(jp.oror.reborn.vehicle.RoyalPilots.CREWED) || x.getPersistentData().contains("OrorMotor")).isEmpty()) {
                    Realms.gun(c.l, c.r, g.at, g.yaw, g.kind);
                    break;
                }
            }
            Mortars.bring(c);
        }
        if (c.war || now < c.nextMan || now < c.r.shaken) {
            return;
        }
        c.nextMan = now + 1200;                                         // one in the place of one that fell, a minute each
        Set<Integer> held = new HashSet<>();
        c.men.forEach(m -> held.add(m.getPersistentData().getInt(POST)));
        for (int i = 0; i < c.posts.length; i++) {
            if (!held.contains(i)) {
                man(c, i);
                return;
            }
        }
    }

    private static void man(Castle c, int i) {
        EntityType<?> t = c.r.dark ? EntityType.PILLAGER : BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"));
        if (!(t.create(c.l) instanceof Mob m)) {
            return;
        }
        BlockPos p = c.posts[i];
        m.moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, c.out.toYRot(), 0);
        m.finalizeSpawn(c.l, c.l.getCurrentDifficultyAt(p), MobSpawnType.EVENT, null);
        m.setPersistenceRequired();
        m.addTag(MAN);
        m.getPersistentData().putUUID(OF, c.r.id);
        m.getPersistentData().putInt(POST, i);
        jp.oror.reborn.royal.Livery.put(m, Style.of(c.r).id());
        if (m instanceof Raider x) {
            x.setCanJoinRaid(false);
            ItemStack gun = RealmBridge.gun(c.l, Style.of(c.r).tier(i % 3 == 0 ? 3 : 2));
            if (!gun.isEmpty()) {
                m.addTag("OrorHostileGun");
                m.setItemInHand(InteractionHand.MAIN_HAND, gun);
                m.setDropChance(EquipmentSlot.MAINHAND, 0.02F);
            }
            jp.oror.reborn.MobLevels.set(m, 4);
            grit(m, 4.5);
        }
        if (c.l.addFreshEntity(m)) {
            c.sent++;
        }
    }

    private static void grit(Mob m, double more) {
        var life = m.getAttribute(Attributes.MAX_HEALTH);
        if (life != null && !life.hasModifier(GRIT)) {
            life.addPermanentModifier(new AttributeModifier(GRIT, more, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            m.setHealth(m.getMaxHealth());
        }
    }

    /** Each to his place, and there he stays: a man on a wall who runs at the enemy falls off it. */
    private static void hold(Castle c, long now) {
        for (Mob m : c.men) {
            if (!m.isAlive() || m.isPassenger()) {
                continue;
            }
            int i = Math.floorMod(m.getPersistentData().getInt(POST), c.posts.length);
            BlockPos p = c.posts[i];
            double dx = m.getX() - p.getX() - .5, dz = m.getZ() - p.getZ() - .5, dy = m.getY() - p.getY();
            if (dx * dx + dz * dz > 1.7 * 1.7 || Math.abs(dy) > 1.6) {
                if (c.off.merge(m.getUUID(), 1, Integer::sum) > 8 || Math.abs(dy) > 1.6) {
                    c.off.remove(m.getUUID());
                    m.getNavigation().stop();
                    m.moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, m.getYRot(), m.getXRot());
                } else {
                    m.getNavigation().moveTo(p.getX() + .5, p.getY(), p.getZ() + .5, 0.9);
                }
            } else {
                c.off.remove(m.getUUID());
                m.getNavigation().stop();
            }
            LivingEntity t = m.getTarget();
            if (c.war && (now + i * 5L) % 20 == 0 && (t == null || !t.isAlive() || !m.getSensing().hasLineOfSight(t))) {
                LivingEntity best = null;
                double least = 60 * 60;
                for (LivingEntity x : c.foes) {
                    double d = x.distanceToSqr(m);
                    if (d < least && m.getSensing().hasLineOfSight(x)) {
                        least = d;
                        best = x;
                    }
                }
                if (best != null) {
                    m.setTarget(best);
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------- the portcullis
    private static void gate(Castle c, long now) {
        boolean bars = c.l.getBlockState(c.gate[0]).is(Blocks.IRON_BARS);
        if (!c.war) {
            if (bars || c.down) {
                raise(c, false);
            }
            return;
        }
        if (c.broken) {
            return;
        }
        double near = Double.MAX_VALUE;
        double blows = 0;
        Vec3 g = Vec3.atCenterOf(c.mid);
        for (LivingEntity x : c.foes) {
            double d = x.position().distanceTo(new Near(g).get(x));
            near = Math.min(near, d);
            if (d < 5.2 && Math.abs(x.getY() - c.mid.getY()) < 4) {
                blows += x instanceof net.minecraft.world.entity.monster.Ravager ? 22 : x instanceof RoyalMob ? 8 : x instanceof Player ? 0 : 5;
            }
        }
        List<Player> friends = c.l.getEntitiesOfClass(Player.class, new AABB(c.mid).inflate(3.5), p -> !foe(c, p) && !p.isSpectator());
        if (c.down) {
            if (!bars && c.l.getBlockState(c.gate[c.gate.length / 2]).isAir()) {
                broke(c);                                               // blown up, or taken away with a pick
                return;
            }
            if (!friends.isEmpty() && near > 10) {
                raise(c, true);
                c.openTill = now + 80;
                return;
            }
            if (blows > 0) {
                c.hp -= blows;
                BlockPos at = c.gate[c.l.random.nextInt(c.gate.length)];
                c.l.playSound(null, at, SoundEvents.ZOMBIE_ATTACK_IRON_DOOR, SoundSource.HOSTILE, 1.4F, 0.7F + c.l.random.nextFloat() * .2F);
                c.l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.IRON_BARS.defaultBlockState()), at.getX() + .5, at.getY() + .5, at.getZ() + .5, 14, .4, .4, .4, .1);
                if (c.hp <= 0) {
                    broke(c);
                }
            }
        } else if (near < 24 && now >= c.openTill && c.l.getEntitiesOfClass(LivingEntity.class, box(c), x -> x.isAlive()).isEmpty()) {
            for (BlockPos b : c.gate) {
                if (c.l.getBlockState(b).isAir()) {
                    Land.put(c.l, b, Blocks.IRON_BARS.defaultBlockState());
                }
            }
            for (BlockPos b : c.gate) {                                 // each joined to its neighbours
                BlockState s = c.l.getBlockState(b);
                if (s.is(Blocks.IRON_BARS)) {
                    c.l.setBlock(b, Block.updateFromNeighbourShapes(s, c.l, b), 2);
                }
            }
            c.down = true;
            c.closed++;
            c.l.playSound(null, c.mid, SoundEvents.CHAIN_PLACE, SoundSource.BLOCKS, 3F, 0.5F);
            c.l.playSound(null, c.mid, SoundEvents.ANVIL_LAND, SoundSource.BLOCKS, 1.2F, 0.5F);
        }
    }

    /** The nearest point of a wide gate to him. */
    private record Near(Vec3 g) {
        Vec3 get(LivingEntity x) {
            return new Vec3(Math.max(g.x - 2, Math.min(g.x + 2, x.getX())), x.getY(), Math.max(g.z - 2, Math.min(g.z + 2, x.getZ())));
        }
    }

    private static AABB box(Castle c) {
        AABB b = null;
        for (BlockPos p : c.gate) {
            b = b == null ? new AABB(p) : b.minmax(new AABB(p));
        }
        return b;
    }

    private static void raise(Castle c, boolean friend) {
        for (BlockPos b : c.gate) {
            if (c.l.getBlockState(b).is(Blocks.IRON_BARS)) {
                Land.put(c.l, b, Blocks.AIR.defaultBlockState());
            }
        }
        c.down = false;
        c.l.playSound(null, c.mid, SoundEvents.CHAIN_BREAK, SoundSource.BLOCKS, 2F, friend ? 0.9F : 0.6F);
    }

    private static void broke(Castle c) {
        for (BlockPos b : c.gate) {
            if (c.l.getBlockState(b).is(Blocks.IRON_BARS)) {
                Land.put(c.l, b, Blocks.AIR.defaultBlockState());
                c.l.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.IRON_BARS.defaultBlockState()), b.getX() + .5, b.getY() + .5, b.getZ() + .5, 8, .3, .3, .3, .1);
            }
        }
        c.down = false;
        c.broken = true;
        c.brokenN++;
        c.l.playSound(null, c.mid, SoundEvents.ZOMBIE_BREAK_WOODEN_DOOR, SoundSource.HOSTILE, 3F, 0.5F);
        c.l.playSound(null, c.mid, SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 1.5F, 0.7F);
        say(c, 80, "§4【城】§c城門が破られた！　玉座の間を守れ！");
    }

    // ------------------------------------------------------------------------------------- the hole over the gate
    private static void pour(Castle c, long now) {
        if (!c.war || c.men.isEmpty()) {
            c.pourAt = 0;
            return;
        }
        String id = Style.of(c.r).id();
        Vec3 top = Vec3.atCenterOf(c.mid.above(5)).add(c.out.getStepX() * 3, 0, c.out.getStepZ() * 3);
        if (c.pourAt == 0) {
            if (now >= c.nextPour && c.foes.stream().anyMatch(x -> c.under.contains(x.position()))) {
                c.pourAt = now + 20;                                    // a second to see it coming
                c.l.playSound(null, c.mid, SoundEvents.LAVA_AMBIENT, SoundSource.HOSTILE, 2F, 0.8F);
            }
            return;
        }
        c.l.sendParticles(drip(id), top.x, top.y, top.z, 24, 1.6, .2, 1.6, 0.02);
        if (now < c.pourAt) {
            return;
        }
        c.pourAt = 0;
        c.nextPour = now + 140;
        c.pours++;
        Vec3 m = c.under.getCenter();
        c.l.sendParticles(drip(id), m.x, c.mid.getY() + 1.5, m.z, 90, c.under.getXsize() / 3, 1.4, c.under.getZsize() / 3, 0.05);
        for (LivingEntity x : c.foes) {
            if (!x.isAlive() || !c.under.contains(x.position())) {
                continue;
            }
            float hurt = (float) Math.min(40, 7 + x.getMaxHealth() * 0.06);
            boolean hit = x.hurt(c.l.damageSources().magic(), hurt);
            c.poured += hit ? 1 : 0;
            bite(c, id, x);
        }
        c.l.playSound(null, c.mid, noise(id), SoundSource.HOSTILE, 2.4F, 0.7F);
    }

    /** What the country's own stuff does to one, over the hurt. */
    private static void bite(Castle c, String id, LivingEntity x) {
        switch (id) {
            case "folk", "dark_ash" -> x.igniteForSeconds(id.equals("folk") ? 5 : 8);
            case "folk_wa", "folk_heian" -> {
                x.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 3));
                x.push(c.out.getStepX() * .5, .15, c.out.getStepZ() * .5);
            }
            case "folk_kara" -> x.push(c.out.getStepX() * 1.1, .45, c.out.getStepZ() * 1.1);
            case "folk_sand" -> {
                x.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 80, 0));
                x.igniteForSeconds(2);
            }
            case "folk_terra" -> x.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 160, 2));
            case "folk_jungle" -> x.addEffect(new MobEffectInstance(MobEffects.POISON, 140, 1));
            case "dark" -> x.addEffect(new MobEffectInstance(MobEffects.WITHER, 100, 1));
            default -> {                                            // the North, the ice
                x.setTicksFrozen(Math.max(x.getTicksFrozen(), 260));
                x.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 120, 2));
            }
        }
    }

    private static SoundEvent noise(String id) {
        return switch (id) {
            case "folk", "dark_ash" -> SoundEvents.FIRECHARGE_USE;
            case "folk_kara" -> SoundEvents.FIREWORK_ROCKET_LARGE_BLAST;
            case "folk_sand", "folk_terra" -> SoundEvents.SAND_BREAK;
            case "folk_wa", "folk_heian" -> SoundEvents.STONE_BREAK;
            case "folk_jungle", "dark" -> SoundEvents.SPLASH_POTION_BREAK;
            default -> SoundEvents.GLASS_BREAK;
        };
    }

    private static ParticleOptions drip(String id) {
        return switch (id) {
            case "folk", "dark_ash" -> ParticleTypes.FLAME;
            case "folk_wa", "folk_heian" -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.STONE.defaultBlockState());
            case "folk_kara" -> ParticleTypes.FIREWORK;
            case "folk_sand" -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SAND.defaultBlockState());
            case "folk_terra" -> new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState());
            case "folk_jungle" -> ParticleTypes.ITEM_SLIME;
            case "dark" -> ParticleTypes.WITCH;
            default -> ParticleTypes.SNOWFLAKE;
        };
    }

    // ------------------------------------------------------------------------------------- within: the traps
    /** (the user: "トラップとかもね") On the way to the throne and before what is worth taking. They know their own; who goes crouching sees where they are and does not set them off. Half a second between the click and the blow. */
    private static void traps(Castle c, long now) {
        for (Snare t : c.snares) {
            if (t.fireAt > 0) {
                if (now >= t.fireAt) {
                    t.fireAt = 0;
                    t.ready = now + 200;
                    spring(c, t);
                }
                continue;
            }
            if (now < t.ready) {
                continue;
            }
            for (LivingEntity x : c.foes) {
                double dx = x.getX() - t.at.getX() - .5, dz = x.getZ() - t.at.getZ() - .5;
                if (!x.isAlive() || Math.abs(x.getY() - t.at.getY()) > 1.6) {
                    continue;
                }
                boolean soft = x instanceof Player && x.isCrouching();
                if (dx * dx + dz * dz < 1.6 * 1.6 && !soft) {
                    t.fireAt = now + 10;
                    c.l.playSound(null, t.at, SoundEvents.TRIPWIRE_CLICK_ON, SoundSource.BLOCKS, 1.2F, 0.6F);
                    break;
                }
                if (soft && dx * dx + dz * dz < 36 && x instanceof ServerPlayer p) {
                    c.l.sendParticles(p, ParticleTypes.WAX_ON, false, t.at.getX() + .5, t.at.getY() + .1, t.at.getZ() + .5, 5, .35, .05, .35, 0);
                    for (BlockPos q : t.src) {
                        c.l.sendParticles(p, ParticleTypes.WAX_ON, false, q.getX() + .5, q.getY() + .5, q.getZ() + .5, 2, .2, .2, .2, 0);
                    }
                }
            }
        }
    }

    private static void spring(Castle c, Snare t) {
        String id = Style.of(c.r).id();
        c.sprung++;
        Vec3 to = Vec3.atBottomCenterOf(t.at);
        switch (t.kind) {
            case "darts" -> {
                for (BlockPos q : t.src) {
                    for (int i = 0; i < 4; i++) {
                        net.minecraft.world.entity.projectile.Arrow a = new net.minecraft.world.entity.projectile.Arrow(c.l, q.getX() + .5, q.getY() + .3 - .25 * (i % 2), q.getZ() + .5, new ItemStack(Items.ARROW), null);
                        a.pickup = net.minecraft.world.entity.projectile.AbstractArrow.Pickup.DISALLOWED;
                        a.setBaseDamage(4);
                        a.shoot(to.x - q.getX() - .5, 0.02, to.z - q.getZ() - .5, 1.9F, 5F);
                        switch (id) {
                            case "folk_jungle" -> a.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1));
                            case "dark" -> a.addEffect(new MobEffectInstance(MobEffects.WITHER, 80, 1));
                            case "dark_ash", "folk_kara" -> a.igniteForSeconds(6);
                            case "dark_ice", "folk_snow" -> a.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 2));
                            default -> {
                            }
                        }
                        c.l.addFreshEntity(a);
                    }
                    c.l.playSound(null, q, SoundEvents.DISPENSER_LAUNCH, SoundSource.HOSTILE, 1.4F, 0.8F);
                }
            }
            case "rocks" -> {
                BlockState s = switch (id) {
                    case "folk_snow" -> Blocks.SPRUCE_LOG.defaultBlockState();
                    case "dark_ice" -> Blocks.PACKED_ICE.defaultBlockState();
                    case "dark_ash" -> Blocks.MAGMA_BLOCK.defaultBlockState();
                    default -> Terrace.of(c.r).mix()[0];
                };
                BlockPos q = t.src[0];
                for (BlockPos b : List.of(q, q.north(), q.south(), q.east(), q.west())) {
                    if (c.l.getBlockState(b).isAir()) {
                        net.minecraft.world.entity.item.FallingBlockEntity f = net.minecraft.world.entity.item.FallingBlockEntity.fall(c.l, b, s);
                        f.disableDrop();                                // it breaks where it lands; nothing is left lying in the hall
                        f.setHurtsEntities(4F, 24);
                    }
                }
                c.l.playSound(null, q, SoundEvents.GRINDSTONE_USE, SoundSource.HOSTILE, 1.4F, 0.5F);
            }
            default -> {
                if (c.r.dark) {
                    for (int i = 0; i < 9; i++) {
                        c.l.addFreshEntity(new net.minecraft.world.entity.projectile.EvokerFangs(c.l, to.x + i % 3 - 1, to.y, to.z + i / 3 - 1, i, i % 4, null));
                    }
                }
                c.l.sendParticles(drip(id), to.x, to.y + .6, to.z, 70, .8, .7, .8, 0.06);
                c.l.playSound(null, t.at, noise(id), SoundSource.HOSTILE, 1.6F, 0.8F);
                for (LivingEntity x : c.foes) {
                    if (x.isAlive() && x.position().distanceToSqr(to) < 2.3 * 2.3 && x.hurt(c.l.damageSources().magic(), (float) Math.min(40, 5 + x.getMaxHealth() * 0.05))) {
                        c.caught++;
                        x.push(0, .35, 0);
                        bite(c, id, x);
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------------------------------- 攻城戦
    /** An army before the castle: three waves, the gate, the hall. */
    static final class Siege {
        final Castle c;
        final long began;
        final List<Mob> army = new ArrayList<>();
        final List<BlockPos> way;
        final ServerBossEvent bar;
        final Set<UUID> helped = new HashSet<>();
        int wave, sentAll, slain, taken, hauled, before;
        long nextWave, lastFall;
        String how;
        /** What they fell to, each by its name: for the tests. */
        final java.util.TreeMap<String, Integer> fellTo = new java.util.TreeMap<>();

        Siege(Castle c, long now) {
            this.c = c;
            this.began = now;
            this.way = march(c);
            this.nextWave = now + (way.size() > 40 ? 60 : 120);
            this.bar = new ServerBossEvent(Component.literal("攻城戦"), BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10);
        }

        void tick(long now) {
            if (now % 20 == 0) {
                for (Mob m : List.copyOf(army)) {
                    if (!m.isAlive() || m.isRemoved()) {
                        army.remove(m);
                        slain++;
                        var by = m.getLastDamageSource();
                        fellTo.merge(by == null ? "gone " + m.getRemovalReason() : by.getMsgId() + (by.getEntity() == null ? "" : "/" + EntityType.getKey(by.getEntity().getType()).getPath()), 1, Integer::sum);
                    }
                }
                bar();
                if (wave < 3 && now >= nextWave && (army.size() <= 3 || wave == 0)) {
                    wave(now);
                } else if (wave >= 3 && army.isEmpty()) {
                    end("held", now);
                    return;
                }
                if (slain != before) {
                    before = slain;
                    lastFall = now;
                }
                if (wave >= 3 && army.size() <= 3 && taken == 0 && now - lastFall > 1200) {
                    say(c, 100, "§6【攻城戦】§e残った敵は武器を捨てて逃げ出した！");     // the last two or three do not take a castle
                    end("held", now);
                    return;
                }
                if (now - began > 20 * 60 * 12) {
                    end("withdrawn", now);
                    return;
                }
                hall(now);
                if (how != null) {
                    return;
                }
            }
            if (now % 10 == 0) {
                orders();
            }
        }

        private void wave(long now) {
            wave++;
            nextWave = now + 600;
            int n = c.r.dark ? 3 + 2 * wave : 5 + 3 * wave;             // (the king's guards are worth two of the raiders)
            for (int i = 0; i < n; i++) {
                soldier(i);
            }
            title("§4攻城戦　第" + wave + "波", wave == 3 ? "敵の将が来る" : "城門と玉座を守れ");
            c.l.playSound(null, way.get(0), SoundEvents.RAID_HORN.value(), SoundSource.HOSTILE, 24F, 0.6F + wave * .1F);
            LOG.info("CASTLE-WAVE {\"style\":\"{}\",\"wave\":{},\"men\":{},\"from\":\"{}\",\"way\":{}}", Style.of(c.r).id(), wave, n, way.get(0).toShortString(), way.size());
        }

        private void soldier(int i) {
            boolean chief = wave == 3 && i == 0, beast = !chief && wave >= 2 && i <= wave - 1;
            EntityType<?> t = c.r.dark ? BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kingdom_guard"))
                : chief ? EntityType.VINDICATOR : beast ? EntityType.RAVAGER : i % 5 == 4 ? EntityType.WITCH : i % 2 == 0 ? EntityType.PILLAGER : EntityType.VINDICATOR;
            if (!(t.create(c.l) instanceof Mob m)) {
                return;
            }
            BlockPos at = null;
            for (int k = 0; k < 30 && at == null; k++) {
                BlockPos w = way.get(Math.min(way.size() - 1, c.l.random.nextInt(4)));
                int x = w.getX() + c.l.random.nextInt(9) - 4, z = w.getZ() + c.l.random.nextInt(9) - 4;
                int y = Land.ground(c.l, x, z);
                if (y != Land.WET && y != Land.BUILT && Math.abs(y - w.getY()) < 5 && c.l.getBlockState(new BlockPos(x, y + 1, z)).getCollisionShape(c.l, w).isEmpty() && c.l.getBlockState(new BlockPos(x, y + 2, z)).isAir()) {
                    at = new BlockPos(x, y + 1, z);
                }
            }
            if (at == null) {
                at = way.get(0).above();
            }
            m.moveTo(at.getX() + .5, at.getY(), at.getZ() + .5, 0, 0);
            m.finalizeSpawn(c.l, c.l.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
            m.addTag(ARMY);
            m.setPersistenceRequired();
            m.getPersistentData().putUUID(OF, c.r.id);
            if (m instanceof Raider x) {
                x.setCanJoinRaid(false);
                if (m.getType() == EntityType.PILLAGER) {
                    m.getPersistentData().putString("OrorFortArm", i % 4 == 0 ? "machine" : "rifle");
                }
                jp.oror.reborn.MobLevels.set(m, Math.min(5, 2 + wave));
                grit(m, chief ? 24 : beast ? 2.5 : 5.0);
            }
            if (chief) {
                m.setCustomName(Component.literal(c.r.dark ? "攻城の将" : "破城の将"));
                if (!c.r.dark) {
                    m.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.NETHERITE_AXE));
                    m.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.NETHERITE_HELMET));
                    m.setItemSlot(EquipmentSlot.CHEST, new ItemStack(Items.NETHERITE_CHESTPLATE));
                }
                m.setDropChance(EquipmentSlot.MAINHAND, 0F);
                m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, -1, 0, false, false));
                if (c.r.dark) {
                    grit(m, 1.5);
                }
            }
            if (c.l.addFreshEntity(m)) {
                army.add(m);
                sentAll++;
            }
        }

        /** Along the road to the castle; there against the gate, and through it to the hall. Who has an enemy before him fights him first. */
        private void orders() {
            for (Mob m : army) {
                if (!m.isAlive()) {
                    continue;
                }
                CompoundTag d = m.getPersistentData();
                int i = d.getInt(WAY);
                while (i < way.size() - 1 && flat(m, way.get(i)) < 5) {
                    i++;
                }
                d.putInt(WAY, i);
                LivingEntity t = m.getTarget();
                boolean shoots = m.getMainHandItem().getItem() instanceof net.minecraft.world.item.ProjectileWeaponItem || m.getTags().contains("OrorHostileGun");
                if (t == null || !t.isAlive() || !shoots && Math.abs(t.getY() - m.getY()) > 3.5 && t.distanceTo(m) > 3) {
                    LivingEntity best = null;
                    double least = shoots ? 40 * 40 : 9 * 9;
                    for (Mob x : c.men) {
                        double far = x.distanceToSqr(m);
                        if (x.isAlive() && far < least && (shoots || Math.abs(x.getY() - m.getY()) < 2.5) && m.getSensing().hasLineOfSight(x)) {
                            least = far;
                            best = x;
                        }
                    }
                    if (best != null) {
                        m.setTarget(best);
                    } else if (t != null && (!t.isAlive() || Math.abs(t.getY() - m.getY()) > 3.5)) {
                        m.setTarget(null);
                    }
                    t = best;
                }
                // twenty-five seconds on one spot - beside the stair he fell from, a beast before a door too narrow for it - and the others haul him on
                int still = Math.hypot(m.getX() - d.getDouble("OrorSiegeX"), m.getZ() - d.getDouble("OrorSiegeZ")) < 1.2 ? d.getInt("OrorSiegeStill") + 1 : 0;
                if (still == 0) {
                    d.putDouble("OrorSiegeX", m.getX());
                    d.putDouble("OrorSiegeZ", m.getZ());
                }
                d.putInt("OrorSiegeStill", still);
                // (r114, in the tests: four of them stood six minutes at the head of a stair before some beast of the night that they could not get at) who is no man of the castle's nor a player holds nobody up for long
                boolean worth = t instanceof net.minecraft.world.entity.player.Player || t instanceof Mob x && c.men.contains(x);
                if (t != null && still < (worth ? 100 : 30) && t.distanceTo(m) < (shoots ? 14 : 8) && m.getSensing().hasLineOfSight(t) && (shoots ? m.tickCount % 80 < 40 : true)) {
                    continue;
                }
                if (t != null && !worth && still >= 30) {
                    m.setTarget(null);
                }
                BlockPos to;
                if (i < way.size() - 1) {
                    to = way.get(Math.min(way.size() - 1, i + 5));
                } else if (!c.broken && (c.down || !c.war)) {
                    to = c.mid.relative(c.out, 1 + Math.floorMod(m.getId(), 3));
                } else {                                                // through the gate and up to the hall, by the way that was walked when it was drawn
                    int k = d.getInt(WAY + "In");
                    for (int q = k; q < c.way.length; q++) {
                        if (flat(m, c.way[q]) < 2.6 && Math.abs(m.getY() - c.way[q].getY()) < 2) {
                            k = q + 1;
                        }
                    }
                    d.putInt(WAY + "In", k);
                    to = k >= c.way.length - 1 ? c.throne : c.way[Math.min(c.way.length - 1, k + 1)];
                }
                boolean atGate = i >= way.size() - 1 && !c.broken && c.down;
                // (r114) or he goes to and fro in the moat he fell into and comes no further along the way: eight seconds in the water, thirty anywhere
                int got = i + d.getInt(WAY + "In"), lag = got > d.getInt("OrorSiegeGot") || atGate ? 0 : d.getInt("OrorSiegeLag") + (m.isInWater() ? 4 : 1);
                d.putInt("OrorSiegeGot", Math.max(got, d.getInt("OrorSiegeGot")));
                d.putInt("OrorSiegeLag", lag);
                boolean arrived = i >= way.size() - 1 && d.getInt(WAY + "In") >= c.way.length - 1;
                if ((still >= 50 || lag >= 60 && !arrived) && !atGate) {
                    d.putInt("OrorSiegeStill", 0);
                    d.putInt("OrorSiegeLag", 0);
                    BlockPos on;
                    if (i < way.size() - 1) {
                        int to2 = Math.min(way.size() - 1, i + (still >= 50 ? 4 : 7));
                        d.putInt(WAY, to2);                             // (or he went back to where he had stood)
                        on = way.get(to2).above();
                    } else {
                        int in = Math.min(c.way.length - 1, d.getInt(WAY + "In") + 2);
                        d.putInt(WAY + "In", in);
                        on = c.way[in];
                    }
                    m.teleportTo(on.getX() + .5, on.getY(), on.getZ() + .5);
                    hauled++;
                }
                m.getNavigation().moveTo(to.getX() + .5, to.getY(), to.getZ() + .5, m instanceof RoyalMob ? 1.0 : 1.15);
            }
        }

        /** The hall is taken when three of them have stood in it for fifteen seconds with nobody to gainsay it. */
        private void hall(long now) {
            AABB in = new AABB(c.throne).inflate(8, 3, 8);
            int theirs = 0, ours = 0;
            for (Mob m : army) {
                theirs += m.isAlive() && in.contains(m.position()) ? 1 : 0;
            }
            for (Mob m : c.men) {
                ours += m.isAlive() && in.contains(m.position()) ? 1 : 0;
            }
            for (ServerPlayer p : c.l.players()) {
                ours += p.isAlive() && !p.isSpectator() && in.contains(p.position()) && !foe(c, p) ? 1 : 0;
            }
            taken = theirs >= Math.min(3, Math.max(1, army.size())) && ours == 0 ? taken + 1 : Math.max(0, taken - 2);
            if (taken > 0 && taken % 5 == 1) {
                say(c, 80, "§4【城】§c玉座の間が奪われそうだ！（あと" + Math.max(1, 15 - taken) + "秒）");
            }
            if (taken >= 15) {
                end("fallen", now);
            }
        }

        private void bar() {
            int left = army.size();
            bar.setName(Component.literal("攻城戦　第" + Math.max(1, wave) + "波　敵 " + left + (c.broken ? "　城門：破られた" : "　城門 " + (int) Math.ceil(100 * c.hp / GATE) + "%") + (taken > 0 ? "　玉座 " + taken + "/15" : "")));
            bar.setProgress((float) Math.max(0, Math.min(1, taken > 0 ? taken / 15.0 : wave == 0 ? 1 : left / (c.r.dark ? 3.0 + 2 * wave : 5.0 + 3 * wave))));
            for (ServerPlayer p : c.l.players()) {
                if (p.distanceToSqr(Vec3.atCenterOf(c.mid)) < 110 * 110) {
                    bar.addPlayer(p);
                    if (!p.isSpectator() && p.distanceToSqr(Vec3.atCenterOf(c.mid)) < 64 * 64) {
                        helped.add(p.getUUID());
                    }
                } else {
                    bar.removePlayer(p);
                }
            }
        }

        private void title(String big, String small) {
            for (ServerPlayer p : bar.getPlayers()) {
                p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket(8, 50, 14));
                p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket(Component.literal("§c" + small)));
                p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket(Component.literal(big)));
            }
        }

        /** held, fallen, withdrawn; null: the land went away. */
        void end(String what, long now) {
            how = what == null ? "left" : what;
            c.siege = null;
            bar.removeAllPlayers();
            c.r.nextSiege = now + 24000L * 4;
            boolean won = "held".equals(what);
            if ("fallen".equals(what)) {
                c.fell++;
                c.r.store = 0;
                c.r.shaken = now + 24000;
                say(c, 200, c.r.dark ? "§6【攻城戦】§e" + Realms.name(c.l, c.r) + "の城が落ちた！　蓄えはすべて運び出された" : "§4【攻城戦】§c" + Realms.name(c.l, c.r) + "の城が落ちた……　蓄えは奪われ、城兵は一日戻らない");
                c.l.playSound(null, c.throne, SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 1.5F, 0.6F);
            } else if (what != null) {
                say(c, 200, "§6【攻城戦】§e" + Realms.name(c.l, c.r) + (won ? "の城は守り抜かれた！" : "から敵が引き上げた"));
                c.l.playSound(null, c.mid, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 2F, 1F);
            }
            for (Mob m : army) {
                if (what != null && m.isAlive()) {
                    c.l.sendParticles(ParticleTypes.POOF, m.getX(), m.getY(.5), m.getZ(), 10, .3, .6, .3, .02);
                }
                m.discard();
            }
            if (what != null && !"withdrawn".equals(what)) {
                for (UUID u : helped) {
                    if (c.l.getPlayerByUUID(u) instanceof ServerPlayer p && p.isAlive()) {
                        boolean theirs = c.r.dark == RebelPact.friend(p);   // whose side he is on: the castle's
                        if (won && theirs) {
                            give(p, new ItemStack(Items.EMERALD_BLOCK, 6), new ItemStack(Items.GOLDEN_APPLE, 3), new ItemStack(Items.DIAMOND, 5));
                            p.addEffect(new MobEffectInstance(MobEffects.HERO_OF_THE_VILLAGE, 24000, 1));
                            p.giveExperiencePoints(400);
                        } else if (!won && !theirs) {
                            give(p, new ItemStack(Items.EMERALD_BLOCK, 10), new ItemStack(Items.GOLD_BLOCK, 6), new ItemStack(Items.NETHERITE_SCRAP, 3));
                            p.giveExperiencePoints(400);
                        }
                    }
                }
            }
            LOG.info("CASTLE-SIEGE {\"style\":\"{}\",\"how\":\"{}\",\"seconds\":{},\"waves\":{},\"sent\":{},\"slain\":{},\"gateClosed\":{},\"gateBroken\":{},\"pours\":{},\"poured\":{},\"traps\":{},\"caught\":{},\"hauled\":{},\"menLeft\":{},\"gateLeft\":{},\"fellTo\":\"{}\"}", Style.of(c.r).id(), how,
                (now - began) / 20, wave, sentAll, slain, c.closed, c.brokenN, c.pours, c.poured, c.sprung, c.caught, hauled, c.men.stream().filter(LivingEntity::isAlive).count(), (int) c.hp, fellTo);
            army.clear();
            Realms.get(c.l).setDirty();
        }
    }

    private static double flat(Mob m, BlockPos p) {
        return Math.hypot(m.getX() - p.getX() - .5, m.getZ() - p.getZ() - .5);
    }

    private static void give(ServerPlayer p, ItemStack... of) {
        for (ItemStack s : of) {
            if (!p.getInventory().add(s)) {
                p.drop(s, false);
            }
        }
    }

    /** The way they come: over the open ground between the town's wall and the castle, from the one side or the other, to its bridge; and in over it to the gate. */
    private static List<BlockPos> march(Castle c) {
        List<BlockPos> out = new ArrayList<>();
        // the edge of the castle's ground before the gate
        BlockPos door = c.mid;
        while (door.getX() >= c.lot.x && door.getX() < c.lot.x + c.lot.w && door.getZ() >= c.lot.z && door.getZ() < c.lot.z + c.lot.d) {
            door = door.relative(c.out);
        }
        door = door.relative(c.out, 3);
        Direction side = c.l.random.nextBoolean() ? c.out.getClockWise() : c.out.getCounterClockWise();
        for (int far = 72; far >= 30 && out.isEmpty(); far -= 14) {
            for (int k = 0; k < 2 && out.isEmpty(); k++, side = side.getOpposite()) {
                BlockPos from = door.relative(side, far);
                int g = c.l.isPositionEntityTicking(from) ? Land.ground(c.l, from.getX(), from.getZ()) : Land.WET;
                List<int[]> in = g == Land.WET || g == Land.BUILT ? null : Route.find(c.l, c.r, from.atY(g), door, 2);
                if (in != null) {
                    in.forEach(q -> out.add(new BlockPos(q[0], ground(c, new BlockPos(q[0], 0, q[1])), q[1])));
                }
            }
        }
        if (out.isEmpty()) {                                            // no way along there: straight up to it
            for (int i = 24; i > 0; i -= 3) {
                BlockPos p = door.relative(c.out, i);
                out.add(p.atY(ground(c, p)));
            }
        }
        for (BlockPos p = door; p.distManhattan(c.mid.atY(p.getY())) > 1 && out.size() < 400; p = p.relative(c.out.getOpposite())) {
            out.add(p.atY(c.lot.y));
        }
        return out;
    }

    private static int ground(Castle c, BlockPos p) {
        int g = Land.ground(c.l, p.getX(), p.getZ());
        return g == Land.WET || g == Land.BUILT ? c.l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getX(), p.getZ()) - 1 : g;
    }

    /** Now and then, where a player lives in a place with a castle: about once in ten of his days there. */
    private static void wander(ServerLevel l, long now) {
        for (ServerPlayer p : l.players()) {
            Realm r = p.isSpectator() ? null : Realms.get(l).at(p.blockPosition());
            if (r == null || r.dark || !r.has("keep") || l.getDayTime() < 72000 || now < r.nextSiege || l.random.nextInt(200) != 0) {
                continue;
            }
            Castle c = of(l, r);
            if (c != null && c.siege == null && r.manned && l.isPositionEntityTicking(c.lot.middle())) {
                begin(c, now);
                return;
            }
        }
    }

    static Siege begin(Castle c, long now) {
        c.siege = new Siege(c, now);
        c.told = now;
        // (r116, the user: "飛行戦艦とかも") a kingdom that has its own ship is come against from the air too, every other time
        if (c.r.afloat && c.l.random.nextBoolean() && jp.oror.reborn.sky.SkyFleet.raider(c.l, c.mid, !c.r.dark, 100) != null) {
            say(c, 200, "§4【攻城戦】§c敵の飛行戦艦が空から近づいてくる！");
            jp.oror.reborn.sky.CastleWard.raise(c.l, AABB.of(c.lot.box(0)), c.r.dark, 5000);         // (r117) against what comes from above; whoever comes to the gate walks through it
        }
        say(c, 200, c.r.dark ? "§6【攻城戦】§e国王軍が" + Realms.name(c.l, c.r) + "の城へ攻め寄せる！" : "§4【攻城戦】§c邪悪な軍勢が" + Realms.name(c.l, c.r) + "の城へ攻め寄せる！　三波を退けるか、玉座の間を守り抜け");
        LOG.info("CASTLE-SIEGE-BEGINS {\"style\":\"{}\",\"castle\":\"{}\",\"men\":{},\"way\":{}}", Style.of(c.r).id(), c.mid.toShortString(), c.men.size(), c.siege.way.size());
        return c.siege;
    }

    private static void say(Castle c, int within, String text) {
        for (ServerPlayer p : c.l.players()) {
            if (p.distanceToSqr(Vec3.atCenterOf(c.mid)) < (double) within * within) {
                p.sendSystemMessage(Component.literal(text));
            }
        }
    }

    // ------------------------------------------------------------------------------------- by hand
    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("siege").requires(s -> s.hasPermission(2))
            .then(Commands.literal("start").executes(x -> start(x.getSource())))
            .then(Commands.literal("stop").executes(x -> {
                int n = 0;
                for (Castle c : List.copyOf(LIVE.values())) {
                    if (c.siege != null) {
                        c.siege.end("withdrawn", c.l.getGameTime());
                        n++;
                    }
                }
                int k = n;
                x.getSource().sendSuccess(() -> Component.literal(k == 0 ? "攻城戦は起きていません" : "攻城戦を終わらせました"), true);
                return n;
            }))
            .then(Commands.literal("enabled").then(Commands.argument("on", BoolArgumentType.bool()).executes(x -> {
                enabled = BoolArgumentType.getBool(x, "on");
                x.getSource().sendSuccess(() -> Component.literal("攻城戦が自然に起こる：" + (enabled ? "はい" : "いいえ")), true);
                return 1;
            })))));
    }

    private static int start(CommandSourceStack s) {
        ServerLevel l = s.getServer().overworld();
        BlockPos at = BlockPos.containing(s.getPosition());
        Castle best = null;
        double least = 200 * 200;
        for (Realm r : Realms.get(l).all()) {
            Castle c = r.has("keep") ? of(l, r) : null;
            if (c != null && c.mid.distSqr(at) < least && l.isPositionEntityTicking(c.lot.middle())) {
                least = c.mid.distSqr(at);
                best = c;
            }
        }
        if (best == null || best.siege != null) {
            s.sendFailure(Component.literal(best == null ? "200ブロック以内に、r114以降のお城がありません" : "この城では、もう攻城戦が起きています"));
            return 0;
        }
        begin(best, l.getGameTime());
        return 1;
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        LIVE.clear();
        TRIED.clear();
        READ.clear();
        enabled = true;
    }
}
