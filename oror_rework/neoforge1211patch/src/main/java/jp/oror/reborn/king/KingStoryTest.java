package jp.oror.reborn.king;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import jp.oror.reborn.royal.RoyalMob;
import jp.oror.reborn.royal.RoyalRegistry;
import jp.oror.reborn.royal.RoyalRole;
import jp.oror.reborn.royal.RoyalThreats;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * (054) /oror story test: the villager king at peace and at war, his forms, the rebels and their lord, the crown, and
 * the summoning chamber, each as a player meets them (stand-in players). KING-STORY {...} with a pass for each part.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class KingStoryTest {
    private static final Logger LOG = LoggerFactory.getLogger("OROR Story");
    public static volatile boolean resultLogged;

    static final class Tester extends FakePlayer {
        Tester(ServerLevel level, int n) {
            super(level, new GameProfile(UUID.fromString("0f0e0d0c-0b0a-4908-8706-0504030203" + String.format("%02x", n)), "[OROR Story " + n + "]"));
            unshield();
        }

        /** A fake player never ticks, so its sixty ticks of spawn protection never run out and every blow on it is
         * refused before any handler sees it; take them away. */
        boolean unshield() {
            this.invulnerableTime = 0;
            try {
                java.lang.reflect.Field f = net.minecraft.server.level.ServerPlayer.class.getDeclaredField("spawnInvulnerableTime");
                f.setAccessible(true);
                f.setInt(this, 0);
                return true;
            } catch (ReflectiveOperationException | RuntimeException ex) {
                LOG.warn("KING-STORY-UNSHIELD {}", ex.toString());
                return false;
            }
        }

        void ready() {
            this.attackStrengthTicker = 200;
        }

        @Override
        public boolean isInvulnerableTo(net.minecraft.world.damagesource.DamageSource source) {
            return false;
        }
    }

    private static final class Run {
        ServerLevel level;
        BlockPos at;
        RoyalMob king;
        Tester friend, rebel, keeper;
        final Map<String, Object> r = new LinkedHashMap<>();
        final List<Entity> made = new ArrayList<>();
        final List<int[]> chunks = new ArrayList<>();
        long started;
        int stage;
        int trial = -1;
        boolean movesDone;
        String lastId;
        Mob lastDummy;
        /** (055) his field as it was before it was broken for the souls' and majesty's trials; the trials' dummies */
        CompoundTag field3;
        Mob soulA, soulB, striker;
        /** (056) Azazel's arts tried one by one, then the certificate of rebellion */
        int az = -1;
        long azNext;
        Mob lordAz;
        final StringBuilder notes = new StringBuilder();
        long nextTrial = -1, after = -1;
        final Map<String, Integer> hitsBefore = new LinkedHashMap<>();
    }

    private static Run run;

    private KingStoryTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("story").then(Commands.literal("test")
            .requires(s -> s.hasPermission(2)).executes(c -> start(c.getSource())))));
    }

    private static int start(CommandSourceStack src) {
        if (run != null) {
            return 0;
        }
        Run r = new Run();
        r.level = src.getServer().overworld();
        BlockPos o = BlockPos.containing(src.getPosition()).offset(-4000, 0, 4000);
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                int cx = (o.getX() >> 4) + dx, cz = (o.getZ() >> 4) + dz;
                r.level.setChunkForced(cx, cz, true);
                r.chunks.add(new int[]{cx, cz});
            }
        }
        int y = Math.max(r.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, o.getX(), o.getZ()), r.level.getSeaLevel() + 1) + 6;
        r.at = new BlockPos(o.getX(), y, o.getZ());
        for (int dx = -30; dx <= 30; dx++) {
            for (int dz = -30; dz <= 30; dz++) {
                r.level.setBlock(r.at.offset(dx, -1, dz), Blocks.STONE.defaultBlockState(), 2);
                for (int h = 0; h < 8; h++) {
                    r.level.setBlock(r.at.offset(dx, h, dz), Blocks.AIR.defaultBlockState(), 2);
                }
            }
        }
        r.king = RoyalRegistry.TYPES.get(RoyalRole.KING).create(r.level);
        r.king.moveTo(r.at.getX() + 0.5, r.at.getY(), r.at.getZ() + 0.5, 0F, 0F);
        r.king.setPersistenceRequired();
        r.level.addFreshEntity(r.king);
        r.made.add(r.king);
        r.friend = new Tester(r.level, 1);
        r.rebel = new Tester(r.level, 2);
        r.keeper = new Tester(r.level, 3);
        for (Tester t : List.of(r.friend, r.rebel, r.keeper)) {
            t.moveTo(r.at.getX() + 3.5, r.at.getY(), r.at.getZ() + 0.5, 90F, 0F);
        }
        r.started = r.level.getGameTime();
        run = r;
        LOG.info("KING-STORY-START {}", r.at);
        return 1;
    }

    private static Mob spawn(Run r, EntityType<? extends Mob> type, double dx, double dz) {
        Mob m = type.create(r.level);
        m.moveTo(r.at.getX() + 0.5 + dx, r.at.getY(), r.at.getZ() + 0.5 + dz, 0F, 0F);
        m.finalizeSpawn(r.level, r.level.getCurrentDifficultyAt(m.blockPosition()), MobSpawnType.COMMAND, null);
        m.setPersistenceRequired();
        r.level.addFreshEntity(m);
        r.made.add(m);
        return m;
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        long age = r.level.getGameTime() - r.started;
        try {
            step(r, age);
        } catch (RuntimeException ex) {
            r.r.put("error", ex.toString());
            LOG.error("KING-STORY-ERROR", ex);
            finish(r);
        }
    }

    private static void step(Run r, long age) {
        ServerLevel sl = r.level;
        Map<String, Object> out = r.r;
        if (age == 40) {
            // peace: no target, the trades, the blessing, the grace as favour grows
            out.put("peaceTarget", r.king.getTarget() == null);
            out.put("peaceHostile", RoyalThreats.hostilePlayer(r.friend));
            MerchantOffers offers = KingCourt.offers(r.friend, sl);
            out.put("kingOffers", offers.size());
            KingCourt.bless(r.friend, sl);
            out.put("blessed", r.friend.hasEffect(MobEffects.HERO_OF_THE_VILLAGE) && r.friend.hasEffect(MobEffects.REGENERATION));
            for (int i = 0; i < 60; i++) {
                KingCourt.traded(r.friend, offers.get(0));
            }
            out.put("grace", KingCourt.kept(r.friend).getInt(KingCourt.GRACE));
            out.put("graceHealth", r.friend.getAttribute(Attributes.MAX_HEALTH).getModifier(KingCourt.GRACE_HEALTH) != null);
            int gifts = 0;
            for (ItemStack s : r.friend.getInventory().items) {
                gifts += s.isEmpty() ? 0 : 1;
            }
            out.put("graceGifts", gifts);
        }
        if (age == 60) {
            // war: the rebel strikes the king; the king's enemy for good, the kingdom's enemy, the boss bar's
            r.rebel.ready();
            r.rebel.attack(r.king);
            out.put("enemy", KingCourt.enemy(r.rebel));
            out.put("enemyHostile", RoyalThreats.hostilePlayer(r.rebel));
            out.put("friendStillPeace", !RoyalThreats.hostilePlayer(r.friend));
            // the rebels: a vindicator takes no friend for a target
            Mob v = spawn(r, EntityType.VINDICATOR, -6, 0);
            v.setTarget(r.rebel);
            out.put("vindicatorSpares", v.getTarget() != r.rebel);
            Mob p = spawn(r, EntityType.PIGLIN, -6, 3);
            p.setTarget(r.rebel);
            out.put("piglinSpares", p.getTarget() != r.rebel);
            // their favour: two of the kingdom's expeditioners
            for (int i = 0; i < 2; i++) {
                Villager ex = (Villager) spawn(r, EntityType.VILLAGER, 8, i * 2);
                ex.getPersistentData().putBoolean("OrorWanderer", true);
                // (r66) struck till it falls: a villager may slip or turn a single blow (MobDodge, MobGuard), and one of
                // the two lived through it in a run (favour 3, the rebels' trade shut)
                for (int k = 0; k < 8 && ex.isAlive(); k++) {
                    ex.invulnerableTime = 0;
                    ex.hurt(r.rebel.damageSources().playerAttack(r.rebel), 10000F);
                }
            }
            out.put("rebelFavour", RebelPact.favour(r.rebel));
            out.put("rebelOffers", RebelPact.offers(r.rebel, sl, "illager").size());
            // (r63) the real way in: an empty hand, a right click on a pillager that no longer hunts one
            Mob pil = spawn(r, EntityType.PILLAGER, -4, -3);
            pil.setTarget(r.rebel);
            out.put("pillagerSpares", pil.getTarget() != r.rebel);
            ItemStack keep = r.rebel.getMainHandItem().copy();
            r.rebel.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            int opened = RebelPact.OPENED.get();
            out.put("rebelTradeClick", String.valueOf(r.rebel.interactOn(pil, net.minecraft.world.InteractionHand.MAIN_HAND)));
            out.put("rebelTradeOpened", RebelPact.OPENED.get() > opened);
            out.put("rebelTradeMenu", r.rebel.containerMenu instanceof net.minecraft.world.inventory.MerchantMenu);
            r.rebel.closeContainer();
            r.rebel.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, keep);
            int came = RebelPact.summon(r.rebel, sl, "illager");
            out.put("allies", came);
            List<Mob> allies = sl.getEntitiesOfClass(Mob.class, new AABB(r.at).inflate(20), m -> m.getPersistentData().getBoolean(RebelPact.ALLY));
            r.made.addAll(allies);
            boolean spare = true;
            for (Mob a : allies) {
                a.setTarget(r.rebel);
                spare &= a.getTarget() != r.rebel;
            }
            out.put("alliesSpare", spare);
        }
        if (age == 80) {
            // the field gives way to Azazel's likeness; the king dies for real and comes back as the hero, in his film
            int came = RebelPact.summon(r.rebel, sl, "azazel");
            List<Mob> lord = sl.getEntitiesOfClass(Mob.class, new AABB(r.at).inflate(20), m -> m.getPersistentData().getBoolean(RebelLord.LORD));
            r.made.addAll(lord);
            out.put("likeness", came);
            out.put("breachedBefore", r.king.atBreached());
            kingState(r, "k0");
            PROBE = new StringBuilder();
            if (!lord.isEmpty()) {
                jp.oror.reborn.ci.Trace.dump();
                out.put("lordKingBlocking", r.king.isBlocking());
                out.put("lordHit", r.king.hurt(r.king.damageSources().mobAttack(lord.get(0)), 10F));
            }
            out.put("probeLord", PROBE.toString().trim());
            out.put("probeListeners", listenersBetween());
            out.put("breachedByLord", r.king.atBreached());
            kingState(r, "k1");
            int before = r.king.lifePhase();
            r.king.sovereign().healTo(4F);
            r.king.invulnerableTime = 0;
            PROBE = new StringBuilder();
            out.put("deathHit", r.king.hurt(r.king.damageSources().mobAttack(lord.isEmpty() ? r.king : lord.get(0)), 500F));
            out.put("probeDeath", PROBE.toString().trim());
            kingState(r, "k2");
            out.put("revive", before + "->" + r.king.lifePhase());
            if (r.king.lifePhase() == before) {
                // the likeness's blow did not land (probeLord/probeDeath say where it was undone): the rebel's own
                // killing blow through the broken field, as a player gives it
                PROBE = new StringBuilder();
                // Iron's Spells' dodges (evasion, the abyssal shroud) undo a blow on a caster outright, the King too:
                // they are taken off for this blow, which is to try his return from death itself
                StringBuilder dodges = new StringBuilder();
                for (net.minecraft.world.effect.MobEffectInstance ef : List.copyOf(r.king.getActiveEffects())) {
                    var key = net.minecraft.core.registries.BuiltInRegistries.MOB_EFFECT.getKey(ef.getEffect().value());
                    if (key != null && (key.getPath().contains("evasion") || key.getPath().contains("abyssal_shroud"))) {
                        dodges.append(key.getPath()).append(' ');
                        r.king.removeEffect(ef.getEffect());
                    }
                }
                out.put("dodgesTaken", dodges.toString().trim());
                r.rebel.ready();
                r.king.sovereign().healTo(4F);
                r.king.sovereign().incoming(1.0E30F);
                r.king.invulnerableTime = 0;
                out.put("playerDeathHit", r.king.hurt(r.rebel.damageSources().playerAttack(r.rebel), 500F));
                out.put("probePlayer", PROBE.toString().trim());
                kingState(r, "k3");
                out.put("reviveByPlayer", before + "->" + r.king.lifePhase());
            }
            PROBE = null;
            out.put("reviveAlive", r.king.isAlive());
            out.put("film1", KingCinema.playing(r.king));
            out.put("name1", KingForms.name(r.king, 1, 0).getString());
            for (Mob m : lord) {
                m.discard();
            }
        }
        if (age == 90) {
            float h = r.king.getHealth();
            Mob z = spawn(r, EntityType.ZOMBIE, 3, 3);
            r.king.hurt(r.king.damageSources().mobAttack(z), 50F);
            out.put("filmUntouchable", r.king.getHealth() >= h);
            z.discard();
        }
        if (age == 190) {
            out.put("film1Done", !KingCinema.playing(r.king) && KingCinema.cinemas(r.king) >= 1 && !r.king.isNoAi());
            out.put("scale1", Math.round(r.king.getScale() * 100) / 100.0);
            out.put("armour1", r.king.getAttribute(Attributes.ARMOR).getModifier(KingForms.FORM_MOD) != null);
            out.put("heroSword", r.king.getMainHandItem().is(Items.NETHERITE_SWORD));
        }
        if (age == 200) {
            stage(r, 2);
        }
        if (age == 330) {
            out.put("film2Done", KingCinema.cinemas(r.king) >= 2 && !r.king.isNoAi());
            out.put("scale2", Math.round(r.king.getScale() * 100) / 100.0);
            for (int i = 0; i < 3; i++) {
                sturdy(spawn(r, EntityType.ZOMBIE, 3 + i, -3));
            }
            // (055) his field broken, as the rebel lord breaks it: then a third of the blows on him go through him
            // (MISS); with his field whole it takes them before ever they reach him
            r.king.sovereign().incoming(1.0E30F);
            out.put("breached2", r.king.atBreached());
        }
        if (age > 330 && age < 530) {
            // the broken king fights: his broken hits, his phantoms, his error arm; the zombies strike at him too
            List<Zombie> zs = sl.getEntitiesOfClass(Zombie.class, new AABB(r.at).inflate(30), Zombie::isAlive);
            if (!zs.isEmpty() && (r.king.getTarget() == null || !r.king.getTarget().isAlive())) {
                r.king.setTarget(zs.get(0));
            }
            if (age % 10 == 0 && !zs.isEmpty()) {
                r.king.doHurtTarget(zs.get(0));
                Zombie z = zs.get(zs.size() - 1);
                r.king.invulnerableTime = 0;
                r.king.hurt(r.king.damageSources().mobAttack(z), 4F);
            }
            if (zs.size() < 3 && age % 20 == 0) {
                sturdy(spawn(r, EntityType.ZOMBIE, 3, -3));
            }
        }
        if (age == 530) {
            CompoundTag c = r.king.getPersistentData().getCompound(KingDeeds.COUNT);
            CompoundTag h = r.king.getPersistentData().getCompound(KingDeeds.HITS);
            out.put("missOut", c.getInt("miss_out"));
            out.put("missIn", c.getInt("miss_in"));
            out.put("lagHits", h.getInt("lag_hit"));
            out.put("phantoms", h.getInt("phantom"));
            out.put("errorArm", h.getInt("error_arm"));
            stage(r, 3);
        }
        if (age == 700) {
            out.put("film3Done", KingCinema.cinemas(r.king) >= 3 && !r.king.isNoAi());
            out.put("scale3", Math.round(r.king.getScale() * 100) / 100.0);
            out.put("bossName3", KingForms.bossName(3).getString());
            out.put("name3", KingForms.name(r.king, 3, 0).getString());
            out.put("phase", r.king.lifePhase());
            out.put("called", r.king.getPersistentData().getInt("OrorKingCalled"));
            out.put("mainhand", net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(r.king.getMainHandItem().getItem()).toString());
            // while his souls, his majesty and then the deeds are tried he does nothing of his own, and the players
            // stand well away
            r.king.getPersistentData().putBoolean(KingForms.QUIET, true);
            for (Tester t : List.of(r.friend, r.rebel, r.keeper)) {
                t.moveTo(r.at.getX() + 0.5, r.at.getY() + 40, r.at.getZ() - 60.5, 0F, 0F);
            }
            // (055) his field broken for a while (one blow in eight then turned aside by his majesty); two foes given
            // the soul fire: one strikes him three times and is free, the other burns its fifteen seconds through
            r.field3 = r.king.sovereign().save();
            r.king.sovereign().incoming(1.0E30F);
            out.put("breached3", r.king.atBreached());
            r.soulA = sturdy(spawn(r, EntityType.ZOMBIE, 6, -4));
            r.soulB = sturdy(spawn(r, EntityType.ZOMBIE, 6, 4));
            r.striker = sturdy(spawn(r, EntityType.ZOMBIE, -6, 0));
            KingSouls.mark(r.king, r.soulA);
            KingSouls.mark(r.king, r.soulB);
        }
        if (age > 700 && age <= 790 && age % 2 == 0 && r.striker != null) {
            r.king.invulnerableTime = 0;
            r.king.hurt(r.king.damageSources().mobAttack(r.striker), 2F);
        }
        if ((age == 770 || age == 785 || age == 800) && r.soulB != null) {
            r.king.invulnerableTime = 0;
            r.king.hurt(r.king.damageSources().mobAttack(r.soulB), 1F);
        }
        if (age == 810 && r.soulA != null) {
            out.put("majesty", r.king.getPersistentData().getCompound(KingDeeds.COUNT).getInt("majesty"));
            out.put("chainBroken", !KingSouls.marked(r.soulB));
            out.put("soulBurning", KingSouls.marked(r.soulA));
            r.king.sovereign().load(r.field3);
            out.put("fieldWhole", !r.king.atBreached());
            // (055) starved (the feast, the plague, the veil): no healing at all for a while
            KingSouls.starve(r.striker, sl, 100);
            r.striker.setHealth(r.striker.getMaxHealth() - 6F);
            float before = r.striker.getHealth();
            r.striker.heal(5F);
            out.put("starveHeld", r.striker.getHealth() <= before + 0.01F && KingSouls.starving(r.striker));
        }
        if (age == 1020 && r.soulA != null) {
            out.put("soulTaken", r.king.getPersistentData().getCompound(KingDeeds.COUNT).getInt("soul_taken"));
            out.put("soulFreed", !KingSouls.marked(r.soulA));
            for (Mob m : List.of(r.soulA, r.soulB, r.striker)) {
                m.discard();
            }
            r.trial = 0;
            r.nextTrial = age;
        }
        int deeds = KingDeeds.DEEDS.size(), total = deeds + KingArsenal.MOVES.size();
        if (!r.movesDone && r.trial >= deeds && r.trial < total && age >= r.nextTrial) {
            // then every one of his weapons' seventy motions, the same way
            KingArsenal.Move m = KingArsenal.MOVES.get(r.trial - deeds);
            note(r, sl);
            clearStrays(r, sl);
            double dist = Math.max(2.5, Math.min(14.0, (m.min() + Math.min(m.max(), 16)) / 2.0));
            r.king.teleportTo(r.at.getX() + 0.5, r.at.getY(), r.at.getZ() + 0.5);
            // a blow behind him (the spear's butt) is tried on a dummy behind him
            double side = (m.fx() & KingArsenal.BACK) != 0 ? -1 : 1;
            Mob a = sturdy(spawn(r, EntityType.ZOMBIE, side * dist, 0));
            sturdy(spawn(r, EntityType.ZOMBIE, side * dist, 1.5));
            if (side < 0) {
                // facing the other way: the blow is aimed at a foe before him, the dummy behind is struck
                Mob front = sturdy(spawn(r, EntityType.ZOMBIE, dist, 0));
                r.king.setTarget(front);
                KingArsenal.perform(r.king, sl, m, front);
            } else {
                r.king.setTarget(a);
                KingArsenal.perform(r.king, sl, m, a);
            }
            r.lastId = m.id();
            r.lastDummy = a;
            if ((r.trial - deeds) % 10 == 0) {
                LOG.info("KING-TRIAL {\"move\":\"{}\",\"n\":{}}", m.id(), r.trial - deeds);
            }
            r.nextTrial = age + m.windup() + 22 + switch (m.shape()) {
                case LEAP, THROW -> 30;
                case LOB -> m.count() * 8 + 20;
                case SHOT, MULTI -> m.count() * 6 + 5;
                case ERUPT, WAVE, RING -> 25;
                case DASH, PULL, BACKSTEP, CROSS -> 12;
                default -> 0;
            };
            r.trial++;
            if (r.trial == total) {
                r.trial = deeds;
                r.nextTrial = age + 200;
                r.movesDone = true;
            }
        }
        if (r.trial >= 0 && r.trial <= deeds && age >= r.nextTrial && (r.trial < deeds || r.movesDone)) {
            // every deed, done on sturdy zombies set at its range
            if (r.trial == deeds) {
                CompoundTag h = r.king.getPersistentData().getCompound(KingDeeds.HITS);
                CompoundTag c = r.king.getPersistentData().getCompound(KingDeeds.COUNT);
                StringBuilder missed = new StringBuilder();
                int landed = 0;
                for (KingDeeds.Deed d : KingDeeds.DEEDS) {
                    int n = h.getInt(d.id());
                    out.put("deed_" + d.id(), n);
                    if (n > 0) {
                        landed++;
                    } else {
                        missed.append(d.id()).append(' ');
                    }
                }
                out.put("deedsLanded", landed);
                out.put("deedsMissed", missed.toString().trim());
                int moves = 0;
                StringBuilder mm = new StringBuilder();
                for (KingArsenal.Move m : KingArsenal.MOVES) {
                    if (h.getInt(m.id()) > 0) {
                        moves++;
                    } else {
                        mm.append(m.id()).append(' ');
                    }
                }
                out.put("movesLanded", moves + "/" + KingArsenal.MOVES.size());
                out.put("movesLandedN", moves);
                out.put("movesMissed", mm.toString().trim());
                note(r, sl);
                out.put("trialNotes", r.notes.toString().trim());
                out.put("echoes", c.getInt("echo"));
                out.put("moveMisses", c.getInt("move_miss"));
                out.put("stances", "clubs " + c.getInt("stance_clubs") + " scythe " + c.getInt("stance_scythe") + " twin " + c.getInt("stance_twin")
                    + " spear " + c.getInt("stance_spear") + " bow " + c.getInt("stance_bow"));
                out.put("deleted", r.king.getPersistentData().getInt("OrorKingDeleted"));
                out.put("bolts", r.king.getPersistentData().getInt("OrorKingBolts"));
                out.put("swarms", r.king.getPersistentData().getInt("OrorKingSwarms"));
                out.put("veilFlies", c.getInt("veil_flies"));
                r.trial = -1;
                r.after = age + 10;
                r.king.getPersistentData().remove(KingForms.QUIET);
                for (Tester t : List.of(r.friend, r.rebel, r.keeper)) {
                    t.moveTo(r.at.getX() + 3.5, r.at.getY(), r.at.getZ() + 0.5, 90F, 0F);
                }
            } else {
                note(r, sl);
                KingDeeds.Deed d = KingDeeds.DEEDS.get(r.trial);
                r.lastId = d.id();
                clearStrays(r, sl);
                double dist = Math.max(3.0, Math.min(14.0, (d.min() + Math.min(d.max(), 16)) / 2.0));
                r.king.teleportTo(r.at.getX() + 0.5, r.at.getY(), r.at.getZ() + 0.5);
                Mob a = sturdy(spawn(r, EntityType.ZOMBIE, dist, 0));
                r.lastDummy = a;
                sturdy(spawn(r, EntityType.ZOMBIE, dist, 1.5));
                r.king.setTarget(a);
                if (d.stance() != 0) {
                    KingDeeds.switchStance(r.king, sl, d.stance());
                }
                KingDeeds.perform(r.king, sl, d.id(), a);
                r.nextTrial = age + d.windup() + switch (d.id()) {
                    case "rollback", "brand", "feast" -> 75;
                    case "gaze", "void", "rain", "doomsday" -> 50;
                    case "ghosts", "judgment", "driver", "execution", "javelin" -> 45;
                    default -> 30;
                };
                r.trial++;
            }
        }
        if (r.after > 0 && age == r.after) {
            // the rebel lord, his crown; kept, presented
            Mob lord = RebelLord.court(sl, r.at.offset(-15, 0, 12), true);
            out.put("lord", lord != null && lord.getPersistentData().getBoolean(RebelLord.LORD));
            if (lord != null) {
                r.made.addAll(sl.getEntitiesOfClass(Mob.class, new AABB(lord.blockPosition()).inflate(8), m -> m != lord));
                lord.hurt(r.keeper.damageSources().playerAttack(r.keeper), 100000F);
            }
        }
        if (r.after > 0 && age == r.after + 10) {
            List<ItemEntity> crowns = sl.getEntitiesOfClass(ItemEntity.class, new AABB(r.at).inflate(40), i -> RebelLord.isCrown(i.getItem()));
            out.put("crownDropped", crowns.size());
            r.keeper.getInventory().add(RebelLord.crown());
            RebelLord.setHeld(r.keeper, 5980);
            RebelLord.keep(r.keeper);
            out.put("keeperEnemy", KingCourt.enemy(r.keeper));
            r.friend.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, RebelLord.crown());
            int favour = KingCourt.kept(r.friend).getInt(KingCourt.FAVOUR);
            boolean presented = RebelLord.present(r.friend, r.king, sl);
            out.put("presented", presented);
            out.put("festival", RebelLord.festivals());
            out.put("favourRise", KingCourt.kept(r.friend).getInt(KingCourt.FAVOUR) - favour);
            for (ItemEntity c : crowns) {
                c.discard();
            }
        }
        if (r.after > 0 && age >= r.after + 20 && age < r.after + 30 && !Boolean.TRUE.equals(out.get("godSlayer"))) {
            // Baal Zebul's last death at the rebel's hand: the rebel and those who fought him become god-slayers
            clearStrays(r, sl);
            if (r.king.isAlive()) {
                r.rebel.ready();
                r.king.sovereign().healTo(1F);
                r.king.sovereign().incoming(1.0E30F);
                r.king.hurt(r.rebel.damageSources().playerAttack(r.rebel), 1000F);
            }
            out.put("kingDead", !r.king.isAlive());
            out.put("godSlayer", GodSlayer.has(r.rebel));
        }
        if (r.after > 0 && age == r.after + 30) {
            out.put("godSlayerHealth", r.rebel.getAttribute(Attributes.MAX_HEALTH).getValue());
            GodSlayer.give(r.rebel, sl);
            // its field takes a small blow whole; a great blow breaks it and the ceiling holds what goes through
            r.rebel.setHealth(r.rebel.getMaxHealth());
            out.put("testerUnshielded", r.rebel.unshield());
            // (055) what was left of the field after the fight (his flies and his creatures outlive him a while and
            // wear it down); then his creatures cleared, the tester's effects off, the field whole, for a clean trial
            out.put("fieldAfterFight", Math.round(GodSlayer.fieldOf(r.rebel)));
            int cleared = 0;
            for (Entity c : sl.getEntities((Entity) null, new AABB(r.at).inflate(60), KingSouls::his)) {
                c.discard();
                cleared++;
            }
            out.put("creaturesCleared", cleared);
            r.rebel.removeAllEffects();
            r.rebel.invulnerableTime = 0;
            GodSlayer.fieldWhole(r.rebel);
            Mob z = spawn(r, EntityType.ZOMBIE, 2, 2);
            float h0 = r.rebel.getHealth();
            r.rebel.hurt(r.rebel.damageSources().mobAttack(z), 20F);
            out.put("fieldTook", r.rebel.getHealth() >= h0 && GodSlayer.fieldOf(r.rebel) < GodSlayer.CAPACITY);
            out.put("fieldAfterBlow", Math.round(GodSlayer.fieldOf(r.rebel)));
            r.rebel.invulnerableTime = 0;
            float h1 = r.rebel.getHealth();
            r.rebel.hurt(r.rebel.damageSources().mobAttack(z), 400F);
            out.put("ceilingHeld", h1 - r.rebel.getHealth() <= r.rebel.getMaxHealth() * 0.25F + 0.01F && r.rebel.isAlive());
            z.discard();
            // a god struck by a god-slayer: a new king is weakened and his field breaks
            RoyalMob god = RoyalRegistry.TYPES.get(RoyalRole.KING).create(sl);
            god.moveTo(r.at.getX() + 6.5, r.at.getY(), r.at.getZ() + 6.5, 0F, 0F);
            sl.addFreshEntity(god);
            r.made.add(god);
            r.rebel.ready();
            god.hurt(r.rebel.damageSources().playerAttack(r.rebel), 10F);
            out.put("godWeakenedEffect", god.hasEffect(MobEffects.WEAKNESS));
            // the King throws off harmful effects; the curse on his armour and strength holds
            out.put("godWeakened", god.hasEffect(MobEffects.WEAKNESS)
                || god.getAttribute(Attributes.ARMOR).getModifier(GodSlayer.CURSE) != null);
            out.put("godBreached", god.atBreached());
            god.discard();
        }
        if (r.after > 0 && age == r.after + 40) {
            // the broken phantasm: a sword shatters into a blow many times over; a pickaxe tears out a sphere
            r.keeper.getInventory().clearContent();
            // the sword's own blow first (a fake player never ticks, so its weapon's modifiers are put on by hand)
            float base = swordBlow(r);
            BrokenPhantasm.cast(r.keeper, sl);
            out.put("phantasmActive", BrokenPhantasm.active(r.keeper));
            float blow = swordBlow(r);
            out.put("phantasmBase", Math.round(base * 10) / 10.0);
            out.put("phantasmBlow", Math.round(blow));
            out.put("phantasmRatio", base > 0 ? Math.round(blow / base * 10) / 10.0 : -1.0);
            out.put("phantasmSwordGone", r.keeper.getMainHandItem().isEmpty());
            BlockPos c = r.at.offset(8, 3, -8);
            // (r65) clear of any village and the capital: their blocks are spared the burst (BrokenPhantasm.dug), and the
            // story's own villagers stand by here (every run since 11/11 dug "半径2・0ブロック", passPhantasm false)
            for (int k = 0; k < 8 && (jp.oror.reborn.village.BuildingGuard.inVillage(sl, c) || jp.oror.reborn.village.BuildingGuard.inCapital(c, 64)); k++) {
                c = c.offset(-80, 0, 0);
            }
            out.put("phantasmAt", c.toShortString());
            for (BlockPos q : BlockPos.betweenClosed(c.offset(-3, -3, -3), c.offset(3, 3, 3))) {
                sl.setBlock(q, Blocks.STONE.defaultBlockState(), 2);
            }
            r.keeper.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(Items.DIAMOND_PICKAXE));
            r.keeper.gameMode.destroyBlock(c);
            int air = 0;
            for (BlockPos q : BlockPos.betweenClosed(c.offset(-3, -3, -3), c.offset(3, 3, 3))) {
                air += sl.getBlockState(q).isAir() ? 1 : 0;
            }
            out.put("phantasmDug", air);
            out.put("phantasmPickGone", r.keeper.getMainHandItem().isEmpty());
            out.put("tiers", BrokenPhantasm.tier(new ItemStack(Items.IRON_SWORD)) + "/" + BrokenPhantasm.tier(new ItemStack(Items.TRIDENT)) + "/"
                + BrokenPhantasm.tier(new ItemStack(Items.ENCHANTED_GOLDEN_APPLE)) + "/"
                + net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "kokuhaku_weapon"))
                .map(i -> BrokenPhantasm.tier(new ItemStack(i))).orElse(-1));
            CompoundTag kept = KingCourt.kept(r.rebel);
            kept.putInt(RebelPact.FAVOUR, 70);
            KingCourt.keep(r.rebel, kept);
            out.put("phantasmOffered", RebelPact.offers(r.rebel, sl, "illager").stream().anyMatch(o -> BrokenPhantasm.isScroll(o.getResult())));
        }
        if (r.after > 0 && age == r.after + 50) {
            // the summoning chamber, dug under the nearest forest; one comes into the world on its circle
            BlockPos circle = SummoningChamber.build(sl, r.at);
            out.put("chamber", circle.toShortString());
            BlockPos o = circle.below();
            out.put("circleStone", sl.getBlockState(o).is(Blocks.CHISELED_DEEPSLATE));
            int containers = 0, filled = 0, workshops = 0, ladders = 0, iss = 0;
            boolean journal = false;
            java.util.Set<String> kinds = new java.util.TreeSet<>();
            for (BlockPos p : BlockPos.betweenClosed(o.offset(-10, 0, -10), o.offset(10, 7, 10))) {
                BlockEntity be = sl.getBlockEntity(p);
                if (be instanceof Container c) {
                    containers++;
                    filled += c.isEmpty() ? 0 : 1;
                }
                if (be instanceof LecternBlockEntity le && le.hasBook()) {
                    journal = true;
                }
                var st = sl.getBlockState(p);
                if (st.is(Blocks.CRAFTING_TABLE) || st.is(Blocks.FURNACE) || st.is(Blocks.ANVIL) || st.is(Blocks.ENCHANTING_TABLE) || st.is(Blocks.BREWING_STAND)
                    || st.is(Blocks.SMITHING_TABLE)) {
                    workshops++;
                    kinds.add(net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath());
                }
                if (net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(st.getBlock()).getNamespace().equals("irons_spellbooks")) {
                    iss++;
                }
            }
            for (int y = o.getY(); y < o.getY() + 40; y++) {
                if (sl.getBlockState(new BlockPos(o.getX(), y, o.getZ() + SummoningChamber.HALF + 1)).is(Blocks.LADDER)) {
                    ladders++;
                }
            }
            int lying = sl.getEntitiesOfClass(ItemEntity.class, new AABB(o).inflate(12, 4, 12)).size();
            out.put("containers", containers);
            out.put("filled", filled);
            out.put("workshops", workshops);
            out.put("workshopKinds", String.join(" ", kinds));
            out.put("issBlocks", iss);
            out.put("journal", journal);
            out.put("ladders", ladders);
            out.put("lying", lying);
            Tester comer = new Tester(sl, 4);
            SummoningChamber.arrive(comer, sl, circle);
            out.put("arrived", comer.blockPosition().distManhattan(circle) <= 1);
            out.put("respawn", circle.equals(comer.getRespawnPosition()));
            for (ItemEntity it : sl.getEntitiesOfClass(ItemEntity.class, new AABB(o).inflate(12, 4, 12))) {
                it.discard();
            }
            r.az = 0;
            r.azNext = age + 20;
        }
        if (r.az >= 0 && age >= r.azNext) {
            azazelTrial(r, sl, age);
        }
    }

    /** (056) Azazel's ten arts, each on a sturdy dummy at its distance; then the certificate of rebellion. */
    private static void azazelTrial(Run r, ServerLevel sl, long age) {
        Map<String, Object> out = r.r;
        List<AzazelArts.Art> arts = AzazelArts.ARTS;
        BlockPos base = r.at.offset(0, 0, 24);
        if (r.az == 0) {
            net.minecraft.world.entity.monster.Evoker ev = EntityType.EVOKER.create(sl);
            ev.moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5, -90F, 0F);
            RebelLord.makeLord(ev, false);
            ev.setNoAi(true);
            sl.addFreshEntity(ev);
            r.made.add(ev);
            r.lordAz = ev;
            out.put("azazelScale", Math.round(ev.getScale() * 100) / 100.0);
            r.az = 1;
            r.azNext = age + 10;
            return;
        }
        Mob az = r.lordAz;
        // (057) the trial's ground cleared of every other mob (not only the last dummies): rebels and beasts that wandered in
        // were striking the dummies and standing in the arts' way (two runs of four missed six arts so)
        for (Mob z : sl.getEntitiesOfClass(Mob.class, new AABB(base).inflate(20), m -> m.isAlive() && m != az)) {
            z.discard();
        }
        if (r.az <= arts.size()) {
            AzazelArts.Art a = arts.get(r.az - 1);
            double d = switch (a.id()) {
                case "rend" -> 2.5;
                case "fangs", "gust" -> 4.0;
                case "disarm" -> 5.0;
                case "dive" -> 3.0;
                default -> 7.0;
            };
            az.teleportTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5);
            az.setYRot(-90F);
            az.setYHeadRot(-90F);
            Mob dummy = sturdy(spawn(r, EntityType.ZOMBIE, d, 24));
            dummy.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_SWORD));
            dummy.getPersistentData().putBoolean("OrorAzDummy", true);
            az.setTarget(dummy);
            // (057) what each art reached: its foes, every blow on the dummy (! refused), the dummy after it
            if (AZPROBE == null) {
                AZPROBE = new StringBuilder();
            }
            AZPROBE.append('[').append(a.id()).append(" d=").append(Math.round(dummy.distanceTo(az) * 10) / 10.0).append(" foes=")
                .append(AzazelArts.foes(az, sl, 12).size()).append("] ");
            AzazelArts.perform(az, sl, a, dummy);
            KingDeeds.later(sl, a.windup() + a.length(), () -> AZPROBE.append("<alive=").append(dummy.isAlive()).append(" hp=")
                .append(Math.round(dummy.getHealth())).append(" at=").append(dummy.blockPosition().toShortString()).append("> "));
            if (a.id().equals("scapegoat")) {
                KingDeeds.later(sl, a.windup() + 5, () -> az.hurt(az.damageSources().mobAttack(dummy), 20F));
            }
            if (a.id().equals("disarm")) {
                KingDeeds.later(sl, a.windup() + 12, () -> out.put("azazelDisarmed", dummy.getMainHandItem().isEmpty()));
            }
            r.az++;
            r.azNext = age + a.windup() + a.length() + 20;
            return;
        }
        if (r.az == arts.size() + 1) {
            CompoundTag h = az.getPersistentData().getCompound(AzazelArts.HITS);
            int landed = 0;
            StringBuilder missed = new StringBuilder();
            for (String id : new String[]{"rend", "forge", "fangs", "gust", "scapegoat_bore", "dudael", "disarm", "dive", "chains", "rally"}) {
                if (h.getInt(id) > 0) {
                    landed++;
                } else {
                    missed.append(id).append(' ');
                }
            }
            out.put("azazelHits", h.toString());
            out.put("azazelProbe", AZPROBE == null ? "-" : AZPROBE.toString().replace("\"", "'"));
            out.put("azazelArts", landed);
            out.put("azazelMissed", missed.toString().trim());
            az.discard();
            r.az++;
            r.azNext = age + 10;
            return;
        }
        // the certificate of rebellion: three villagers made to seal, the recipe, the rebels' trust, the trader's map
        Tester c = new Tester(sl, 5);
        c.moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 4.5, 0F, 0F);
        c.setShiftKeyDown(true);
        int seals = 0;
        boolean onceOnly = true;
        for (int i = 0; i < 3; i++) {
            net.minecraft.world.entity.npc.Villager v = EntityType.VILLAGER.create(sl);
            v.moveTo(base.getX() + 2.5 + i, base.getY(), base.getZ() + 6.5, 0F, 0F);
            sl.addFreshEntity(v);
            r.made.add(v);
            c.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(Items.PAPER, 2));
            RebelCertificate.takeSeal(c, v, sl);
            if (i == 0) {
                int before = c.getInventory().countItem(RebelCertificate.SEAL);
                RebelCertificate.takeSeal(c, v, sl);
                onceOnly = c.getInventory().countItem(RebelCertificate.SEAL) == before;
            }
        }
        seals = c.getInventory().countItem(RebelCertificate.SEAL);
        out.put("certSeals", seals);
        out.put("certSealOnce", onceOnly);
        List<ItemStack> grid = List.of(new ItemStack(RebelCertificate.SEAL), new ItemStack(RebelCertificate.SEAL), new ItemStack(RebelCertificate.SEAL),
            new ItemStack(Items.PAPER), new ItemStack(Items.INK_SAC), new ItemStack(Items.EMERALD));
        var input = net.minecraft.world.item.crafting.CraftingInput.of(3, 2, grid);
        ItemStack made = sl.getRecipeManager().getRecipeFor(net.minecraft.world.item.crafting.RecipeType.CRAFTING, input, sl)
            .map(rh -> rh.value().assemble(input, sl.registryAccess())).orElse(ItemStack.EMPTY);
        out.put("certCrafted", RebelCertificate.isCertificate(made));
        c.getInventory().clearContent();
        out.put("certFriendBefore", RebelPact.friend(c));
        c.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, made.isEmpty() ? new ItemStack(RebelCertificate.CERTIFICATE) : made);
        out.put("certFriend", RebelPact.friend(c));
        net.minecraft.world.entity.npc.WanderingTrader w = EntityType.WANDERING_TRADER.create(sl);
        w.moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 6.5, 180F, 0F);
        sl.addFreshEntity(w);
        r.made.add(w);
        long t0 = System.nanoTime();
        RebelCertificate.showTrader(c, w, sl);
        out.put("certMapMillis", (System.nanoTime() - t0) / 1_000_000);
        boolean map = false;
        for (ItemStack s : c.getInventory().items) {
            if (s.is(Items.FILLED_MAP) && s.getHoverName().getString().contains(RebelCertificate.MAP_NAME)) {
                map = true;
            }
        }
        out.put("certMap", map);
        // (r63) the certificate shown to a pillager: trusted at once, and then a trade with an empty hand
        Mob pil = (Mob) EntityType.PILLAGER.create(sl);
        pil.moveTo(base.getX() + 2.5, base.getY(), base.getZ() + 3.5, 0F, 0F);
        sl.addFreshEntity(pil);
        r.made.add(pil);
        c.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(RebelCertificate.CERTIFICATE));
        c.interactOn(pil, net.minecraft.world.InteractionHand.MAIN_HAND);
        out.put("certTrusted", RebelPact.favour(c) >= 5);
        c.getInventory().add(new ItemStack(RebelCertificate.CERTIFICATE));
        c.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        int openedC = RebelPact.OPENED.get();
        c.interactOn(pil, net.minecraft.world.InteractionHand.MAIN_HAND);
        out.put("certTradeOpened", RebelPact.OPENED.get() > openedC);
        BlockPos city = RebelCertificate.rebelsCity(sl, w.blockPosition());
        out.put("certCity", city == null ? "none" : city.toShortString());
        c.discard();
        r.az = -1;
        finish(r);
    }

    /** After a trial: if what was tried hit nothing, where the King had got to and where its dummy stood. */
    private static void note(Run r, ServerLevel sl) {
        if (r.lastId == null) {
            return;
        }
        CompoundTag h = r.king.getPersistentData().getCompound(KingDeeds.HITS);
        if (h.getInt(r.lastId) == 0) {
            double moved = r.king.position().distanceTo(net.minecraft.world.phys.Vec3.atBottomCenterOf(r.at));
            double zd = r.lastDummy != null ? r.lastDummy.distanceTo(r.king) : -1;
            net.minecraft.world.entity.LivingEntity kt = r.king.getTarget();
            r.notes.append(String.format(java.util.Locale.ROOT, "%s(k%.1f,z%.1f,%s,t=%s,v=%s,down=%s,y%.0f) ", r.lastId, moved, zd,
                r.lastDummy == null ? "-" : r.lastDummy.isAlive() ? "a" : "d",
                kt == null ? "-" : net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(kt.getType()).getPath() + "@" + String.format(java.util.Locale.ROOT, "%.0f", kt.distanceTo(r.king)),
                r.king.getVehicle() == null ? "-" : net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(r.king.getVehicle().getType()).getPath(),
                jp.oror.reborn.combat.MobDown.isDown(r.king), r.king.getY() - r.at.getY()));
        }
        r.lastId = null;
    }

    /** One blow of an iron sword by the keeper on a fresh dummy; the health it took. */
    private static float swordBlow(Run r) {
        ItemStack sword = new ItemStack(Items.IRON_SWORD);
        r.keeper.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, sword);
        List<net.minecraft.resources.ResourceLocation> put = new ArrayList<>();
        sword.forEachModifier(net.minecraft.world.entity.EquipmentSlot.MAINHAND, (a, m) -> {
            var in = r.keeper.getAttribute(a);
            if (in != null && in.getModifier(m.id()) == null) {
                in.addTransientModifier(m);
                put.add(m.id());
            }
        });
        Mob z = sturdy(spawn(r, EntityType.ZOMBIE, 1.5, -1.5));
        float zh = z.getHealth();
        r.keeper.ready();
        r.keeper.setOnGround(true);                      // no critical blow in either: the two are compared
        r.keeper.fallDistance = 0;
        r.keeper.attack(z);
        float took = zh - z.getHealth();
        z.discard();
        for (var a : List.of(Attributes.ATTACK_DAMAGE, Attributes.ATTACK_SPEED)) {
            var in = r.keeper.getAttribute(a);
            if (in != null) {
                for (var id : put) {
                    in.removeModifier(id);
                }
            }
        }
        return took;
    }

    /** The King's state for the record: his health, field, phase, and the counts his sovereign keeps. */
    private static void kingState(Run r, String tag) {
        RoyalMob k = r.king;
        CompoundTag d = k.getPersistentData();
        StringBuilder b = new StringBuilder();
        b.append("hp=").append(Math.round(k.getHealth() * 10) / 10.0).append('/').append(Math.round(k.getMaxHealth()))
            .append(" field=").append(Math.round(k.sovereign().field())).append(" breached=").append(k.sovereign().breached())
            .append(" phase=").append(k.lifePhase()).append(" inv=").append(k.isInvulnerable()).append(" noai=").append(k.isNoAi())
            .append(" itime=").append(k.invulnerableTime).append(" alive=").append(k.isAlive());
        for (net.minecraft.world.effect.MobEffectInstance ef : k.getActiveEffects()) {
            var key = net.minecraft.core.registries.BuiltInRegistries.MOB_EFFECT.getKey(ef.getEffect().value());
            b.append(" fx:").append(key == null ? "?" : key.getPath()).append('/').append(ef.getAmplifier());
        }
        for (String c : new String[]{"RoyalFieldBreaks", "RoyalFieldAbsorptions", "RoyalParries", "RoyalBlocks", "RoyalResurrections",
            "RoyalDirectDeathBlocks", "RoyalInstantKillBlocks", "RoyalFatalNegations"}) {
            if (d.getInt(c) > 0) {
                b.append(' ').append(c.substring(5)).append('=').append(d.getInt(c));
            }
        }
        r.r.put(tag, b.toString());
    }

    private static void stage(Run r, int phase) {
        CompoundTag t = new CompoundTag();
        t.putInt("Phase", phase);
        r.king.sovereign().load(t);
        KingForms.reborn(r.king, phase);
        r.r.put("name" + phase, KingForms.name(r.king, phase, 0).getString());
    }

    /** The test's dummies are not let die (the King's own blows, his storms and his offense would kill them before the
     * deed on trial lands): their death is refused and their health made whole. */
    @SubscribeEvent
    public static void dummy(net.neoforged.neoforge.event.entity.living.LivingDeathEvent e) {
        if (e.getEntity().getPersistentData().getBoolean(DUMMY) && run != null) {
            e.setCanceled(true);
            e.getEntity().setHealth(e.getEntity().getMaxHealth());
        }
    }

    static final String DUMMY = "OrorStoryDummy";

    /** Where a blow on the King is undone: the cancel state seen at each priority (for the record). */
    static StringBuilder PROBE;

    private static void probe(LivingIncomingDamageEvent e, String at) {
        if (PROBE != null && KingCourt.isKing(e.getEntity())) {
            PROBE.append(at).append(e.isCanceled() ? 'x' : 'o').append(Math.round(e.getAmount())).append(' ');
        }
    }

    /** The incoming-damage listeners that run between the HIGH probe and the NORMAL probe, in order (the bus's own
     * list, read by reflection; the one that undoes a blow on the King is among them). */
    static String listenersBetween() {
        try {
            Class<?> helper = Class.forName("net.neoforged.bus.EventListenerHelper");
            Object list = helper.getMethod("getListenerList", Class.class).invoke(null, LivingIncomingDamageEvent.class);
            Object bus = net.neoforged.neoforge.common.NeoForge.EVENT_BUS;
            java.lang.reflect.Field f = bus.getClass().getDeclaredField("busID");
            f.setAccessible(true);
            int id = f.getInt(bus);
            Object[] ls = (Object[]) list.getClass().getMethod("getListeners", int.class).invoke(list, id);
            StringBuilder b = new StringBuilder();
            boolean on = false;
            for (Object l : ls) {
                String n = String.valueOf(l);
                if (n.contains("probe2")) {
                    on = true;
                } else if (n.contains("probe3")) {
                    break;
                } else if (on) {
                    b.append(n.length() > 160 ? n.substring(0, 160) : n).append(" | ");
                }
            }
            return b.length() == 0 ? "none of " + ls.length : b.toString();
        } catch (Throwable t) {
            return "err " + t;
        }
    }

    /** (057) the blows on Azazel's trial dummies, refused or not (KING-STORY azazelProbe) */
    static StringBuilder AZPROBE;

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void azProbe(LivingIncomingDamageEvent e) {
        if (AZPROBE != null && AZPROBE.length() < 4000 && e.getEntity().getPersistentData().getBoolean("OrorAzDummy")) {
            AZPROBE.append(e.getSource().getMsgId()).append(e.isCanceled() ? "!" : ":").append(Math.round(e.getAmount())).append(' ');
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST, receiveCanceled = true)
    public static void probe1(LivingIncomingDamageEvent e) {
        probe(e, "HIGHEST:");
    }

    @SubscribeEvent(priority = EventPriority.HIGH, receiveCanceled = true)
    public static void probe2(LivingIncomingDamageEvent e) {
        probe(e, "HIGH:");
    }

    @SubscribeEvent(priority = EventPriority.NORMAL, receiveCanceled = true)
    public static void probe3(LivingIncomingDamageEvent e) {
        probe(e, "NORMAL:");
    }

    @SubscribeEvent(priority = EventPriority.LOW, receiveCanceled = true)
    public static void probe4(LivingIncomingDamageEvent e) {
        probe(e, "LOW:");
    }

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void probe5(LivingIncomingDamageEvent e) {
        probe(e, "LOWEST:");
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void probePre(net.neoforged.neoforge.event.entity.living.LivingDamageEvent.Pre e) {
        if (PROBE != null && KingCourt.isKing(e.getEntity())) {
            PROBE.append("PRE:").append(Math.round(e.getNewDamage())).append(' ');
        }
    }

    /** While his deeds are tried, the King takes no target of his own (his blows would knock the dummies about). */
    @SubscribeEvent
    public static void quietTarget(net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent e) {
        if (run != null && e.getNewAboutToBeSetTarget() != null && KingCourt.isKing(e.getEntity())
            && e.getEntity().getPersistentData().getBoolean(KingForms.QUIET)) {
            e.setCanceled(true);
        }
    }

    /** A zombie that lives through many blows and does not burn. */
    /**
     * The trial's zombies gone, and (r94 debug) the world's own hostiles within 96 blocks: zombies of the night holding
     * JEG guns walked in to fourteen blocks, shot the king and drew him 20-50 blocks off after them, so that his deeds
     * and moves fell far from the dummy (34 of 42 deeds, 48 of 70 moves) and his death blow found him elsewhere.
     */
    private static void clearStrays(Run r, ServerLevel sl) {
        for (Zombie z : sl.getEntitiesOfClass(Zombie.class, new AABB(r.at).inflate(40), Zombie::isAlive)) {
            z.discard();
        }
        for (net.minecraft.world.entity.monster.Monster m : sl.getEntitiesOfClass(net.minecraft.world.entity.monster.Monster.class,
            new AABB(r.at).inflate(96, 48, 96), x -> x.isAlive() && !r.made.contains(x) && !x.getPersistentData().getBoolean(DUMMY))) {
            m.discard();
        }
        // (r113) nor any other beast set on him (a dragon is no Monster): the r113 run's king was 13 to 39 blocks off at 29 trials
        for (Mob m : sl.getEntitiesOfClass(Mob.class, new AABB(r.at).inflate(96, 64, 96), x -> x.isAlive() && x != r.king && !r.made.contains(x)
            && !x.getPersistentData().getBoolean(DUMMY) && (x.getTarget() == r.king || x.getTarget() != null && r.made.contains(x.getTarget())))) {
            LOG.info("KING-STRAY {\"id\":\"{}\",\"off\":{}}", net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()), Math.round(m.distanceTo(r.king)));
            m.discard();
        }
        if (r.king.getTarget() != null && !r.made.contains(r.king.getTarget())) {
            r.king.setTarget(null);
        }
    }

    private static Mob sturdy(Mob m) {
        m.getPersistentData().putBoolean(DUMMY, true);
        // standing still: what a deed does to it is what the deed does, not where the dummy walked or was knocked
        m.setNoAi(true);
        var a = m.getAttribute(Attributes.MAX_HEALTH);
        if (a != null) {
            a.setBaseValue(1000);
        }
        m.setHealth(m.getMaxHealth());
        m.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));
        return m;
    }

    private static void finish(Run r) {
        run = null;
        Map<String, Object> o = r.r;
        boolean peace = Boolean.TRUE.equals(o.get("peaceTarget")) && Boolean.FALSE.equals(o.get("peaceHostile")) && num(o, "kingOffers") >= 10
            && Boolean.TRUE.equals(o.get("blessed")) && num(o, "grace") == 3 && Boolean.TRUE.equals(o.get("graceHealth"));
        boolean war = Boolean.TRUE.equals(o.get("enemy")) && Boolean.TRUE.equals(o.get("enemyHostile")) && Boolean.TRUE.equals(o.get("friendStillPeace"));
        boolean rebels = Boolean.TRUE.equals(o.get("vindicatorSpares")) && num(o, "rebelFavour") >= 5 && num(o, "allies") == 3
            && Boolean.TRUE.equals(o.get("alliesSpare")) && Boolean.TRUE.equals(o.get("pillagerSpares"))
            && Boolean.TRUE.equals(o.get("rebelTradeOpened"));
        boolean forms = Boolean.TRUE.equals(o.get("breachedByLord")) && ("0->1".equals(o.get("revive")) || "0->1".equals(o.get("reviveByPlayer"))) && Boolean.TRUE.equals(o.get("film1"))
            && Boolean.TRUE.equals(o.get("filmUntouchable")) && Boolean.TRUE.equals(o.get("film1Done")) && Boolean.TRUE.equals(o.get("film2Done"))
            && Boolean.TRUE.equals(o.get("film3Done")) && num(o, "phase") == 3 && Boolean.TRUE.equals(o.get("armour1")) && Boolean.TRUE.equals(o.get("heroSword"))
            && o.get("scale1") instanceof Double s1 && o.get("scale2") instanceof Double s2 && o.get("scale3") instanceof Double s3 && s1 > 1.0 && s2 > s1 && s3 > s2;
        boolean deeds = num(o, "deedsLanded") >= KingDeeds.DEEDS.size() - 1;
        boolean moves = num(o, "movesLandedN") >= KingArsenal.MOVES.size() - 3;
        boolean broken = num(o, "missOut") + num(o, "lagHits") + num(o, "missIn") + num(o, "phantoms") + num(o, "errorArm") > 0
            && num(o, "missIn") > 0;
        boolean azazel = num(o, "azazelArts") >= 10 && Boolean.TRUE.equals(o.get("azazelDisarmed"));
        boolean certificate = num(o, "certSeals") == 3 && Boolean.TRUE.equals(o.get("certSealOnce")) && Boolean.TRUE.equals(o.get("certCrafted"))
            && Boolean.FALSE.equals(o.get("certFriendBefore")) && Boolean.TRUE.equals(o.get("certFriend")) && Boolean.TRUE.equals(o.get("certMap"))
            && Boolean.TRUE.equals(o.get("certTrusted")) && Boolean.TRUE.equals(o.get("certTradeOpened"));
        boolean souls = Boolean.TRUE.equals(o.get("chainBroken")) && Boolean.TRUE.equals(o.get("soulBurning")) && num(o, "soulTaken") >= 1
            && Boolean.TRUE.equals(o.get("soulFreed")) && num(o, "majesty") >= 1 && num(o, "veilFlies") >= 12
            && Boolean.TRUE.equals(o.get("starveHeld"));
        boolean slayer = Boolean.TRUE.equals(o.get("godSlayer")) && Boolean.TRUE.equals(o.get("fieldTook")) && Boolean.TRUE.equals(o.get("ceilingHeld"))
            && Boolean.TRUE.equals(o.get("godWeakened"));
        boolean phantasm = Boolean.TRUE.equals(o.get("phantasmActive")) && o.get("phantasmRatio") instanceof Double pr && pr >= 9.5
            && Boolean.TRUE.equals(o.get("phantasmSwordGone"))
            && num(o, "phantasmDug") >= 10 && Boolean.TRUE.equals(o.get("phantasmPickGone"));
        boolean crown = num(o, "crownDropped") >= 1 && Boolean.TRUE.equals(o.get("keeperEnemy")) && Boolean.TRUE.equals(o.get("presented"))
            && num(o, "festival") >= 1;
        boolean chamber = Boolean.TRUE.equals(o.get("circleStone")) && num(o, "filled") >= 8 && num(o, "workshops") >= 5 && num(o, "ladders") >= 8
            && num(o, "lying") >= 5 && Boolean.TRUE.equals(o.get("journal")) && Boolean.TRUE.equals(o.get("arrived"));
        o.put("passPeace", peace);
        o.put("passWar", war);
        o.put("passRebels", rebels);
        o.put("passForms", forms);
        o.put("passCrown", crown);
        o.put("passChamber", chamber);
        o.put("passDeeds", deeds);
        o.put("passMoves", moves);
        o.put("passBroken", broken);
        o.put("passGodSlayer", slayer);
        o.put("passPhantasm", phantasm);
        o.put("passSouls", souls);
        o.put("passAzazel", azazel);
        o.put("passCertificate", certificate);
        o.put("pass", peace && war && rebels && forms && crown && chamber && deeds && moves && broken && slayer && phantasm && souls && azazel
            && certificate);
        StringBuilder b = new StringBuilder("{");
        o.forEach((k, v) -> b.append(b.length() > 1 ? "," : "").append('"').append(k).append("\":")
            .append(v instanceof String s ? "\"" + s.replace("\"", "'") + "\"" : String.valueOf(v)));
        LOG.info("KING-STORY {}}", b);
        for (Entity e : r.made) {
            if (e.isAlive()) {
                e.discard();
            }
        }
        for (Entity e : r.level.getEntities((Entity) null, new AABB(r.at).inflate(40, 20, 40), x -> !(x instanceof Player))) {
            e.discard();
        }
        for (int[] c : r.chunks) {
            r.level.setChunkForced(c[0], c[1], false);
        }
        resultLogged = true;
    }

    private static int num(Map<String, Object> o, String k) {
        return o.get(k) instanceof Number n ? n.intValue() : -1;
    }
}
