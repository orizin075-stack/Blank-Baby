package jp.oror.reborn.movie;

import com.mojang.brigadier.arguments.StringArgumentType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import jp.oror.reborn.RebornConfig;
import jp.oror.reborn.SupremeEntity;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRole;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingHealEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (r113, the user: "出来れば呪術の領域展開みたいなのも欲しいかな神とかの一部の強者には") A domain opened: a barrier closes round the one who
 * opens it, twenty-two blocks every way; inside, the world is that one's own (DomainClient draws it; no block is touched), and
 * its law strikes everyone there without fail. Opened by the gods, the villager king and Azazel, first when they are
 * hard pressed (under six tenths of their life), then every minute and a half or more.
 * <p>
 * Three ways out, and one through: the four wedges that hold the barrier can be struck down (three blows each); the one within
 * can be hurt enough (three hundredths of its life); another who has a domain can open it against this one, and the stronger
 * stays; and one who stands still and crouches is in a small domain of their own for five seconds, where the law does
 * not reach. When it falls before its time its owner is burnt out for ten seconds: no domain, slowed, hurt a quarter more.
 * One may walk in from outside; no one walks out.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class Domains {
    static final Logger LOG = LoggerFactory.getLogger("OROR Domain");
    public static final float RADIUS = 22;
    static final int CLOSING = 46, LIFE = 520, REST = 1900, BURNT = 200, CLASH = 100, WEDGE = 3;
    private static final String WEDGE_TAG = "OrorDomainWedge", NEXT = "OrorDomainNext", OPENED = "OrorDomainOpened", BURN = "OrorDomainBurnt";

    /** One domain, open or closing. */
    public static final class Domain {
        final int id;
        final ServerLevel level;
        final LivingEntity owner;
        public final Cast.Role role;
        final Vec3 at;
        final float turn;
        int age, state;
        float hurt;
        final Interaction[] wedges = new Interaction[4];
        final int[] left = {WEDGE, WEDGE, WEDGE, WEDGE};
        Domain against;
        int clash;
        final Map<UUID, Vec3> then = new HashMap<>();
        public int struck, shielded;

        Domain(int id, ServerLevel level, LivingEntity owner, Cast.Role role) {
            this.id = id;
            this.level = level;
            this.owner = owner;
            this.role = role;
            this.at = owner.position();
            this.turn = owner.getRandom().nextFloat() * 90F;
        }

        public int state() {
            return state;
        }

        public boolean over() {
            return state >= 3;
        }

        Vec3 wedge(int i) {
            double a = Math.toRadians(turn + i * 90);
            return at.add(Math.cos(a) * (RADIUS - 5), 0, Math.sin(a) * (RADIUS - 5));
        }
    }

    private static final List<Domain> OPEN = new ArrayList<>();
    /** Those who crouch in their own small domain: how long yet, and when they may again. */
    private static final Map<UUID, int[]> SMALL = new HashMap<>();
    private static int ids;
    public static int opened, broken, ended, clashes;

    private Domains() {
    }

    @SubscribeEvent
    public static void stopped(ServerStoppedEvent e) {
        OPEN.clear();
        SMALL.clear();
    }

    // ------------------------------------------------------------------------------------- who and when
    static Cast.Role role(LivingEntity e) {
        if (e instanceof SupremeEntity g) {
            return g.owner != null ? null : Cast.of(g.spec.id);
        }
        if (e instanceof RoyalMob m && m.role() == RoyalRole.KING) {
            return Cast.of("villager_king");
        }
        return Movies.who(e).equals("azazel") ? Cast.of("azazel") : null;
    }

    public static Domain of(LivingEntity e) {
        for (Domain d : OPEN) {
            if (d.owner == e && !d.over()) {
                return d;
            }
        }
        return null;
    }

    public static Domain around(ServerLevel l, Vec3 p) {
        for (Domain d : OPEN) {
            if (d.level == l && !d.over() && d.at.distanceToSqr(p) < RADIUS * RADIUS) {
                return d;
            }
        }
        return null;
    }

    /** (called by perf/EntityTickHub) */
    public static void casters(EntityTickEvent.Post e) {
        if (!(e.getEntity() instanceof Mob m) || m.tickCount % 20 != 11 || !(m.level() instanceof ServerLevel l) || !RebornConfig.DIVINE_DOMAINS.get()) {
            return;
        }
        Cast.Role r = m instanceof SupremeEntity || m instanceof RoyalMob ? role(m) : null;
        if (r == null || m.isNoAi() || !m.isAlive() || of(m) != null || m.getTags().contains(jp.oror.reborn.waza.WazaEngine.PLAY)) {
            return;
        }
        LivingEntity foe = m.getTarget();
        var d = m.getPersistentData();
        long now = l.getGameTime(), next = d.getLong(NEXT);
        if (foe == null || !foe.isAlive() || foe.distanceToSqr(m) > 18 * 18 || now < next && next - now < 72000 || d.getLong(BURN) > now) {
            return;
        }
        Domain here = around(l, m.position());
        boolean pressed = m.getHealth() < m.getMaxHealth() * 0.6F || m instanceof SupremeEntity g && g.phase() > 1;
        // caught in another's: its own against it, pressed or not
        if (here != null && here.owner != m && here.state == 1 && here.against == null || here == null && pressed && worth(l, m)) {
            open(l, m, r);
        }
    }

    /** Not for one villager: a player is there, or one as great as itself. */
    private static boolean worth(ServerLevel l, Mob m) {
        for (LivingEntity x : l.getEntitiesOfClass(LivingEntity.class, m.getBoundingBox().inflate(RADIUS - 2, 10, RADIUS - 2), LivingEntity::isAlive)) {
            if (x instanceof Player p && !p.isCreative() && !p.isSpectator() || x != m && role(x) != null && enemy(m, x)) {
                return true;
            }
        }
        return false;
    }

    private static boolean enemy(LivingEntity owner, LivingEntity x) {
        if (x == owner || !x.isAlive() || x instanceof ArmorStand || x instanceof Player p && (p.isCreative() || p.isSpectator())) {
            return false;
        }
        if (owner instanceof SupremeEntity g) {
            return !(x instanceof SupremeEntity o && owner.getUUID().equals(o.owner)) && (g.validEnemy(x) || x == g.getTarget());
        }
        if (owner instanceof RoyalMob k) {
            return !x.isAlliedTo(k) && (k.canAttack(x) && (x instanceof Player || x == k.getTarget() || x instanceof Mob q && q.getTarget() == k || jp.oror.reborn.royal.RoyalSovereign.hostile(x)));
        }
        return x instanceof Player || owner instanceof Mob m && m.getTarget() == x;
    }

    public static Domain open(ServerLevel l, LivingEntity owner, Cast.Role r) {
        Domain d = new Domain(++ids, l, owner, r);
        long now = l.getGameTime();
        owner.getPersistentData().putLong(NEXT, now + REST + owner.getRandom().nextInt(600));
        boolean first = !owner.getPersistentData().getBoolean(OPENED);
        owner.getPersistentData().putBoolean(OPENED, true);
        for (Domain o : OPEN) {
            if (o.level == l && !o.over() && o.owner != owner && o.at.distanceToSqr(d.at) < RADIUS * RADIUS * 2.2) {
                d.against = o;
                o.against = d;
                clashes++;
                break;
            }
        }
        OPEN.add(d);
        opened++;
        l.playSound(null, BlockPos.containing(d.at), SoundEvents.RESPAWN_ANCHOR_DEPLETE.value(), SoundSource.HOSTILE, 4F, 0.5F);
        for (ServerPlayer p : l.players()) {
            if (p.position().distanceToSqr(d.at) < 72 * 72) {
                p.displayClientMessage(Component.literal(owner.getDisplayName().getString() + "「領域展開――" + r.domain() + "」").withStyle(ChatFormatting.DARK_PURPLE), false);
            }
        }
        if (first && d.against == null) {
            Movies.film(l, "domain", r.id(), owner, owner.position(), owner.getYRot(), 68, true);
        }
        LOG.info("DOMAIN {\"who\":\"{}\",\"name\":\"{}\",\"law\":\"{}\",\"against\":\"{}\"}", r.id(), r.domain(), r.law(), d.against == null ? "" : d.against.role.id());
        send(d);
        return d;
    }

    // ------------------------------------------------------------------------------------- as it stands
    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        SMALL.values().removeIf(v -> {
            if (v[0] > 0) {
                v[0]--;
            }
            return --v[1] < 0;
        });
        if (OPEN.isEmpty()) {
            return;
        }
        for (Domain d : List.copyOf(OPEN)) {
            try {
                step(d);
            } catch (RuntimeException ex) {
                LOG.error("DOMAIN {}", d.role.id(), ex);
                close(d, 3);
            }
        }
        for (Iterator<Domain> it = OPEN.iterator(); it.hasNext();) {
            if (it.next().over()) {
                it.remove();
            }
        }
    }

    private static void step(Domain d) {
        d.age++;
        if (!d.owner.isAlive() || d.owner.isRemoved() || d.owner.level() != d.level) {
            close(d, 3);
            return;
        }
        if (d.state == 0) {
            if (d.age >= CLOSING) {
                d.state = 1;
                raise(d);
                if (d.against != null && !d.against.over()) {
                    d.state = 2;
                    d.against.state = 2;
                    d.clash = d.against.clash = 0;
                }
                d.level.playSound(null, BlockPos.containing(d.at), SoundEvents.WARDEN_SONIC_BOOM, SoundSource.HOSTILE, 4F, 0.5F);
                send(d);
            }
            return;
        }
        if (d.age > CLOSING + LIFE) {
            close(d, 3);
            return;
        }
        hold(d);
        if (d.state == 2) {
            clash(d);
        } else {
            law(d);
        }
        if (d.age % 10 == 0) {
            wedges(d);
            send(d);
        }
    }

    private static List<LivingEntity> inside(Domain d) {
        return d.level.getEntitiesOfClass(LivingEntity.class, new AABB(d.at, d.at).inflate(RADIUS, RADIUS, RADIUS), x -> x.isAlive() && x.distanceToSqr(d.at) < RADIUS * RADIUS);
    }

    /** No one walks out: at the wall one is borne back. */
    private static void hold(Domain d) {
        if (d.age % 2 != 0) {
            return;
        }
        double edge = RADIUS - 1.6;
        for (LivingEntity x : d.level.getEntitiesOfClass(LivingEntity.class, new AABB(d.at, d.at).inflate(RADIUS + 2.5), LivingEntity::isAlive)) {
            Vec3 v = x.position().subtract(d.at);
            double n = v.length();
            if (n < edge || n > RADIUS + 2.4 || x instanceof Player p && (p.isCreative() || p.isSpectator())) {
                continue;
            }
            boolean was = d.then.containsKey(x.getUUID());
            if (!was && x != d.owner) {
                // from outside: let in
                x.push(-v.x / n * 0.35, 0, -v.z / n * 0.35);
                x.hurtMarked = true;
                continue;
            }
            Vec3 in = v.scale(-1 / n);
            x.setDeltaMovement(x.getDeltaMovement().scale(0.2).add(in.x * 0.45, Math.max(0, in.y) * 0.2, in.z * 0.45));
            x.hurtMarked = true;
            if (n > RADIUS + 0.4) {
                Vec3 to = d.at.add(v.scale((edge - 1) / n));
                x.teleportTo(to.x, x.getY(), to.z);
            }
            if (x instanceof ServerPlayer p && d.age % 20 == 0) {
                p.displayClientMessage(Component.literal("結界の外へは出られない").withStyle(ChatFormatting.DARK_PURPLE), true);
            }
        }
        if (d.age % 10 == 0) {
            Set<UUID> here = new HashSet<>();
            for (LivingEntity x : inside(d)) {
                here.add(x.getUUID());
                d.then.putIfAbsent(x.getUUID(), x.position());
            }
            d.then.keySet().retainAll(here);
        }
    }

    // ------------------------------------------------------------------------------------- the small domain
    /** Crouched and still for a moment: the law passes over one, five seconds; then not again for eight. */
    static boolean small(LivingEntity x) {
        int[] v = SMALL.get(x.getUUID());
        return v != null && v[0] > 0;
    }

    @SubscribeEvent
    public static void crouch(net.neoforged.neoforge.event.tick.PlayerTickEvent.Post e) {
        if (OPEN.isEmpty() || !(e.getEntity() instanceof ServerPlayer p) || p.tickCount % 4 != 0) {
            return;
        }
        Domain d = around(p.serverLevel(), p.position());
        if (d == null || d.state == 0) {
            return;
        }
        int[] v = SMALL.get(p.getUUID());
        boolean still = p.isShiftKeyDown() && p.onGround() && p.getDeltaMovement().horizontalDistanceSqr() < 0.003;
        if (v == null && still) {
            SMALL.put(p.getUUID(), new int[] {100, 260});
            p.level().playSound(null, p.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1.2F, 0.8F);
            p.displayClientMessage(Component.literal("簡易領域――動かずにいるあいだ、必中は届かない").withStyle(ChatFormatting.AQUA), true);
        } else if (v != null && v[0] > 0 && !still) {
            v[0] = 0;
            v[1] = Math.min(v[1], 160);
        }
    }

    // ------------------------------------------------------------------------------------- the wedges
    private static void raise(Domain d) {
        for (int i = 0; i < 4; i++) {
            Vec3 w = d.wedge(i);
            int y = d.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(w.x), Mth.floor(w.z));
            if (Math.abs(y - d.at.y) > 7) {
                y = Mth.floor(d.at.y);
            }
            Interaction x = EntityType.INTERACTION.create(d.level);
            if (x == null) {
                continue;
            }
            var t = new net.minecraft.nbt.CompoundTag();
            t.putFloat("width", 1.6F);
            t.putFloat("height", 3.4F);
            t.putBoolean("response", true);
            x.load(t);
            x.moveTo(w.x, y, w.z, 0, 0);
            x.getPersistentData().putInt(WEDGE_TAG, d.id * 4 + i);
            x.addTag(WEDGE_TAG);
            d.level.addFreshEntity(x);
            d.wedges[i] = x;
        }
    }

    /** (a world saved with a domain open leaves its wedges behind) */
    @SubscribeEvent
    public static void stray(net.neoforged.neoforge.event.entity.EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() && e.getEntity() instanceof Interaction && e.getEntity().getTags().contains(WEDGE_TAG)) {
            e.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void strike(AttackEntityEvent e) {
        if (e.getTarget() instanceof Interaction x && x.getTags().contains(WEDGE_TAG) && e.getEntity().level() instanceof ServerLevel) {
            e.setCanceled(true);
            hit(x, 1);
        }
    }

    /** What flies or bursts by a wedge strikes it too. */
    private static void wedges(Domain d) {
        for (int i = 0; i < 4; i++) {
            Interaction x = d.wedges[i];
            if (x == null || d.left[i] <= 0) {
                continue;
            }
            for (Entity q : d.level.getEntities(x, x.getBoundingBox().inflate(0.6), q -> q instanceof net.minecraft.world.entity.projectile.Projectile)) {
                if (((net.minecraft.world.entity.projectile.Projectile) q).getOwner() instanceof Player) {
                    q.discard();
                    hit(x, 1);
                    break;
                }
            }
        }
    }

    private static void hit(Interaction x, int by) {
        int k = x.getPersistentData().getInt(WEDGE_TAG);
        for (Domain d : OPEN) {
            if (d.id != k / 4 || d.over() || d.left[k % 4] <= 0) {
                continue;
            }
            int i = k % 4;
            d.left[i] -= by;
            d.level.playSound(null, x.blockPosition(), d.left[i] <= 0 ? SoundEvents.GLASS_BREAK : SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.HOSTILE, 2F, d.left[i] <= 0 ? 0.5F : 0.8F);
            d.level.sendParticles(ParticleTypes.REVERSE_PORTAL, x.getX(), x.getY() + 1.6, x.getZ(), 40, 0.5, 1, 0.5, 0.2);
            if (d.left[i] <= 0) {
                x.discard();
                int up = 0;
                for (int n : d.left) {
                    up += n > 0 ? 1 : 0;
                }
                tell(d, up > 0 ? "結界の楔をひとつ砕いた（残り" + up + "）" : "結界が崩れる――！", ChatFormatting.AQUA);
                if (up == 0) {
                    shatter(d);
                    return;
                }
            }
            send(d);
            return;
        }
        x.discard();
    }

    /** Hurt enough within its own domain: it cannot hold it. */
    @SubscribeEvent
    public static void wounded(LivingDamageEvent.Post e) {
        if (OPEN.isEmpty()) {
            return;
        }
        Domain d = of(e.getEntity());
        if (d != null && d.state > 0) {
            d.hurt += e.getNewDamage();
            if (d.hurt > e.getEntity().getMaxHealth() * 0.03F) {
                tell(d, "深手を負い、結界が保てない――！", ChatFormatting.AQUA);
                shatter(d);
            }
        }
    }

    /** (the check's) as if the one within had been hurt enough. */
    static void wound(Domain d) {
        d.hurt = d.owner.getMaxHealth();
        shatter(d);
    }

    // ------------------------------------------------------------------------------------- one against another
    private static void clash(Domain d) {
        Domain o = d.against;
        if (o == null || o.over() || o.state == 0) {
            if (o == null || o.over()) {
                d.against = null;
                d.state = 1;
                send(d);
            }
            return;
        }
        if (d.id > o.id) {
            return;                                                    // the older one reckons for both
        }
        d.clash++;
        o.clash = d.clash;
        if (d.clash % 10 == 1) {
            Vec3 m = d.at.add(o.at).scale(0.5);
            d.level.sendParticles(ParticleTypes.ELECTRIC_SPARK, m.x, m.y + 3, m.z, 60, 6, 4, 6, 0.4);
            d.level.playSound(null, BlockPos.containing(m), SoundEvents.BEACON_POWER_SELECT, SoundSource.HOSTILE, 3F, 0.5F + d.clash / 120F);
        }
        if (d.clash >= CLASH) {
            Domain low = might(d) >= might(o) ? o : d, high = low == d ? o : d;
            tell(high, high.owner.getDisplayName().getString() + "の「" + high.role.domain() + "」が押し勝った", ChatFormatting.LIGHT_PURPLE);
            shatter(low);
            high.against = null;
            high.state = 1;
            send(high);
        }
    }

    private static double might(Domain d) {
        return Math.pow(d.owner.getMaxHealth(), 0.12) * (0.55 + 0.45 * d.owner.getHealth() / d.owner.getMaxHealth()) * (0.85 + d.level.random.nextDouble() * 0.3);
    }

    // ------------------------------------------------------------------------------------- its end
    private static void shatter(Domain d) {
        broken++;
        LivingEntity o = d.owner;
        long now = d.level.getGameTime();
        o.getPersistentData().putLong(BURN, now + BURNT);
        o.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, BURNT, 1));
        o.addEffect(new MobEffectInstance(MobEffects.GLOWING, BURNT, 0));
        if (o instanceof SupremeEntity g) {
            g.cooldown = Math.max(g.cooldown, 100);
        }
        tell(d, "術式が焼き切れた――いまが好機", ChatFormatting.GOLD);
        d.level.playSound(null, BlockPos.containing(d.at), SoundEvents.GLASS_BREAK, SoundSource.HOSTILE, 5F, 0.4F);
        d.level.playSound(null, BlockPos.containing(d.at), SoundEvents.WARDEN_DEATH, SoundSource.HOSTILE, 2F, 1.4F);
        close(d, 4);
    }

    private static void close(Domain d, int state) {
        if (d.over()) {
            return;
        }
        d.state = state;
        ended++;
        for (Interaction w : d.wedges) {
            if (w != null) {
                w.discard();
            }
        }
        if (d.against != null && d.against.against == d) {
            d.against.against = null;
            if (d.against.state == 2) {
                d.against.state = 1;
            }
        }
        send(d);
        LOG.info("DOMAIN-END {\"who\":\"{}\",\"broken\":{},\"ticks\":{},\"struck\":{},\"passedOver\":{}}", d.role.id(), state == 4, d.age, d.struck, d.shielded);
    }

    /** The burnt out take a quarter more. */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void burnt(LivingIncomingDamageEvent e) {
        if (e.getEntity() instanceof Mob m && m.getPersistentData().contains(BURN) && !m.level().isClientSide) {
            long until = m.getPersistentData().getLong(BURN), now = m.level().getGameTime();
            if (until > now && until - now <= BURNT) {
                e.setAmount(e.getAmount() * 1.25F);
            } else {
                m.getPersistentData().remove(BURN);
            }
        }
    }

    /** Under the law of silence, of curses: no healing. */
    @SubscribeEvent
    public static void heal(LivingHealEvent e) {
        if (OPEN.isEmpty() || !(e.getEntity().level() instanceof ServerLevel l)) {
            return;
        }
        Domain d = around(l, e.getEntity().position());
        if (d != null && d.state == 1 && d.owner != e.getEntity() && (d.role.law().equals("curse") || d.role.law().equals("mute")) && enemy(d.owner, e.getEntity()) && !small(e.getEntity())) {
            e.setAmount(e.getAmount() * 0.15F);
        }
    }

    /** Under the judge's law a blow comes back in part on the one who strikes. */
    @SubscribeEvent
    public static void judge(LivingDamageEvent.Post e) {
        if (OPEN.isEmpty() || !(e.getSource().getEntity() instanceof LivingEntity by) || by == e.getEntity()) {
            return;
        }
        Domain d = of(e.getEntity());
        if (d != null && d.state == 1 && d.role.law().equals("judge") && !small(by) && by.distanceToSqr(d.at) < RADIUS * RADIUS) {
            strike(d, by, 0.025F);
        }
    }

    private static void tell(Domain d, String text, ChatFormatting c) {
        for (ServerPlayer p : d.level.players()) {
            if (p.position().distanceToSqr(d.at) < 40 * 40) {
                p.displayClientMessage(Component.literal(text).withStyle(c), false);
            }
        }
    }

    // ------------------------------------------------------------------------------------- the law
    /** The sure blow: a share of one's own life, whatever one wears; never the last of a player's at once. */
    private static void strike(Domain d, LivingEntity x, float share) {
        DamageSource by = d.level.damageSources().indirectMagic(d.owner, d.owner);
        x.invulnerableTime = 0;
        float a = Math.max(2F, x.getMaxHealth() * share);
        if (role(x) != null) {
            a = Math.min(a, 600);                                      // the great do not kill each other by it
        }
        x.hurt(by, a);
        d.struck++;
    }

    private static void give(LivingEntity x, net.minecraft.core.Holder<MobEffect> f, int ticks, int level) {
        x.addEffect(new MobEffectInstance(f, ticks, level, true, false));
    }

    private static void law(Domain d) {
        int t = d.age - CLOSING;
        String law = d.role.law();
        int beat = switch (law) {
            case "slash", "shells" -> 14;
            case "chaos", "chance" -> 50;
            case "meteor" -> 30;
            case "mind" -> 70;
            case "time" -> 80;
            case "erase" -> 20;
            default -> 24;
        };
        if (t % beat != 0) {
            return;
        }
        var rnd = d.level.random;
        for (LivingEntity x : inside(d)) {
            if (!enemy(d.owner, x)) {
                continue;
            }
            if (small(x)) {
                d.shielded++;
                continue;
            }
            switch (law) {
                case "slash" -> strike(d, x, 0.022F);
                case "shells" -> {
                    d.level.sendParticles(ParticleTypes.EXPLOSION, x.getX(), x.getY() + 0.8, x.getZ(), 1, 0.4, 0.4, 0.4, 0);
                    strike(d, x, 0.020F);
                }
                case "burn" -> {
                    x.igniteForSeconds(3);
                    strike(d, x, 0.026F);
                }
                case "freeze" -> {
                    x.setTicksFrozen(Math.min(400, x.getTicksFrozen() + 90));
                    give(x, MobEffects.MOVEMENT_SLOWDOWN, 50, Math.min(4, t / 90));
                    strike(d, x, 0.020F);
                }
                case "drown" -> {
                    x.setAirSupply(Math.max(-10, x.getAirSupply() - 70));
                    give(x, MobEffects.MOVEMENT_SLOWDOWN, 40, 0);
                    strike(d, x, x.getAirSupply() <= 0 ? 0.04F : 0.014F);
                }
                case "gravity" -> {
                    x.setDeltaMovement(x.getDeltaMovement().x * 0.3, Math.min(-0.9, x.getDeltaMovement().y), x.getDeltaMovement().z * 0.3);
                    x.hurtMarked = true;
                    give(x, MobEffects.MOVEMENT_SLOWDOWN, 40, 2);
                    strike(d, x, x.onGround() ? 0.020F : 0.045F);
                }
                case "curse" -> {
                    give(x, MobEffects.WITHER, 60, 1);
                    give(x, MobEffects.WEAKNESS, 60, 0);
                    strike(d, x, 0.016F);
                }
                case "mute" -> {
                    give(x, MobEffects.WEAKNESS, 60, 1);
                    give(x, MobEffects.DIG_SLOWDOWN, 60, 1);
                    strike(d, x, 0.018F);
                }
                case "drain" -> {
                    strike(d, x, 0.022F);
                    d.owner.heal(Math.min(d.owner.getMaxHealth() * 0.0015F, x.getMaxHealth() * 0.05F));
                }
                case "bind" -> {
                    give(x, MobEffects.MOVEMENT_SLOWDOWN, 30, t % 96 < 30 ? 6 : 1);
                    strike(d, x, 0.018F);
                }
                case "charm" -> {
                    // drawn to the one within
                    Vec3 v = d.owner.position().subtract(x.position());
                    double n = Math.max(1, v.length());
                    x.push(v.x / n * 0.8, 0.12, v.z / n * 0.8);
                    x.hurtMarked = true;
                    give(x, MobEffects.CONFUSION, 80, 0);
                    strike(d, x, 0.016F);
                }
                case "mind" -> {
                    // everything at once: one cannot act for a while
                    give(x, MobEffects.MOVEMENT_SLOWDOWN, 34, 9);
                    give(x, MobEffects.DARKNESS, 60, 0);
                    give(x, MobEffects.WEAKNESS, 34, 9);
                    strike(d, x, 0.045F);
                }
                case "meteor" -> {
                    d.level.sendParticles(ParticleTypes.END_ROD, x.getX(), x.getY() + 6, x.getZ(), 30, 0.2, 3, 0.2, 0.02);
                    d.level.playSound(null, x.blockPosition(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.HOSTILE, 1.4F, 0.6F);
                    strike(d, x, 0.034F);
                }
                case "judge" -> strike(d, x, x.getLastHurtMob() == d.owner && x.tickCount - x.getLastHurtMobTimestamp() < 60 ? 0.034F : 0.012F);
                case "chance" -> {
                    int k = rnd.nextInt(6);
                    if (k == 0) {
                        x.heal(x.getMaxHealth() * 0.1F);
                    } else if (k < 5) {
                        strike(d, x, 0.012F * (k + 1));
                    } else {
                        strike(d, x, 0.10F);
                    }
                    if (x instanceof ServerPlayer p) {
                        p.displayClientMessage(Component.literal(new String[] {"札：慈悲", "札：愚者", "札：吊られた男", "札：塔", "札：死神", "札：審判"}[k]).withStyle(k == 0 ? ChatFormatting.GREEN : ChatFormatting.RED), true);
                    }
                }
                case "chaos" -> {
                    double a = rnd.nextDouble() * Math.PI * 2, q = rnd.nextDouble() * (RADIUS - 6);
                    double nx = d.at.x + Math.cos(a) * q, nz = d.at.z + Math.sin(a) * q;
                    int ny = d.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(nx), Mth.floor(nz));
                    if (Math.abs(ny - d.at.y) < 5 && d.level.noCollision(x, x.getBoundingBox().move(nx - x.getX(), ny - x.getY(), nz - x.getZ()))) {
                        d.level.sendParticles(ParticleTypes.REVERSE_PORTAL, x.getX(), x.getY() + 1, x.getZ(), 30, 0.3, 0.6, 0.3, 0.1);
                        x.teleportTo(nx, ny, nz);
                    }
                    var f = List.of(MobEffects.LEVITATION, MobEffects.CONFUSION, MobEffects.BLINDNESS, MobEffects.MOVEMENT_SPEED, MobEffects.POISON);
                    give(x, f.get(rnd.nextInt(f.size())), 40, 0);
                    strike(d, x, 0.034F);
                }
                case "time" -> {
                    // set back to where one stood four seconds ago
                    Vec3 was = d.then.get(x.getUUID());
                    if (was != null && was.distanceToSqr(d.at) < (RADIUS - 2) * (RADIUS - 2) && d.level.noCollision(x, x.getBoundingBox().move(was.subtract(x.position())))) {
                        x.teleportTo(was.x, was.y, was.z);
                    }
                    d.then.put(x.getUUID(), x.position());
                    give(x, MobEffects.DIG_SLOWDOWN, 80, 1);
                    strike(d, x, 0.045F);
                }
                case "erase" -> {
                    // nothing, nothing, and then at the end nearly all: the wedges, or the small domain
                    int left = (LIFE - t) / 20;
                    if (x instanceof ServerPlayer p && left > 0) {
                        p.displayClientMessage(Component.literal("消去まで " + left).withStyle(left < 8 ? ChatFormatting.RED : ChatFormatting.WHITE), true);
                    }
                    if (t >= LIFE - 20) {
                        strike(d, x, role(x) != null ? 0.03F : 0.8F);
                    } else if (t % 60 == 0) {
                        strike(d, x, 0.012F);
                    }
                }
                default -> strike(d, x, 0.02F);
            }
        }
    }

    // ------------------------------------------------------------------------------------- told
    private static void send(Domain d) {
        List<Integer> shield = new ArrayList<>();
        for (ServerPlayer p : d.level.players()) {
            if (small(p) && p.distanceToSqr(d.at) < RADIUS * RADIUS) {
                shield.add(p.getId());
            }
        }
        MovieNet.Domain n = new MovieNet.Domain(d.id, d.role.id(), d.owner.getId(), d.at.x, d.at.y, d.at.z, RADIUS, d.state, d.age, CLOSING + LIFE, d.turn, d.left.clone(),
            shield.stream().mapToInt(Integer::intValue).toArray());
        for (ServerPlayer p : d.level.players()) {
            if (!(p instanceof FakePlayer) && p.position().distanceToSqr(d.at) < 160 * 160) {
                PacketDistributor.sendToPlayer(p, n);
            }
        }
    }

    // ------------------------------------------------------------------------------------- by command
    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("domain").requires(s -> s.hasPermission(2))
            .then(Commands.literal("open").executes(c -> command(c.getSource())))
            .then(Commands.literal("film").then(Commands.argument("kind", StringArgumentType.word())
                .suggests((c, b) -> SharedSuggestionProvider.suggest(List.of("intro", "fall", "domain", "gate", "card", "awake", "sky"), b))
                .executes(c -> film(c.getSource(), StringArgumentType.getString(c, "kind")))))));
    }

    private static LivingEntity nearest(CommandSourceStack src) {
        LivingEntity best = null;
        double least = 48 * 48;
        for (LivingEntity x : src.getLevel().getEntitiesOfClass(LivingEntity.class, new AABB(src.getPosition(), src.getPosition()).inflate(48), x -> role(x) != null)) {
            double q = x.distanceToSqr(src.getPosition());
            if (q < least) {
                least = q;
                best = x;
            }
        }
        return best;
    }

    private static int command(CommandSourceStack src) {
        LivingEntity x = nearest(src);
        if (x == null) {
            src.sendFailure(Component.literal("近くに領域を持つ者がいません"));
            return 0;
        }
        open(src.getLevel(), x, role(x));
        return 1;
    }

    private static int film(CommandSourceStack src, String kind) {
        LivingEntity x = nearest(src);
        if (x == null) {                                                // (the eight of the great cities have films, and no domains)
            x = src.getLevel().getEntitiesOfClass(jp.oror.reborn.metro.MetroBoss.class, new AABB(src.getPosition(), src.getPosition()).inflate(48)).stream().findFirst().orElse(null);
        }
        if (x == null) {
            src.sendFailure(Component.literal("近くに映す相手がいません"));
            return 0;
        }
        Movies.film(src.getLevel(), kind, Movies.who(x), x, x.position(), x.getYRot(), switch (kind) {
            case "intro" -> Reels.ticks("intro", Movies.who(x), Movies.INTRO);
            case "domain" -> 68;
            case "fall" -> Movies.FALL;
            case "gate" -> 90;
            default -> 60;
        }, false);
        return 1;
    }
}
