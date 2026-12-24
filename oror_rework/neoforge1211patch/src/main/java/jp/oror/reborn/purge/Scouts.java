package jp.oror.reborn.purge;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.citadel.CitadelSites;
import jp.oror.reborn.king.RebelPact;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.memory.WalkTarget;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * (r113, the user: "襲撃者の村や都市に偵察兵がやってきて観察したり") The kingdom's scout: a villager with a spyglass who comes to within sight of a raiders' place, looks at
 * it from three sides, and goes home to tell. If he gets away the kingdom's army follows (Purge); if the raiders, or a player who stands with them, catch him first,
 * it does not.
 */
final class Scouts {
    static final String TAG = "oror_scout";

    static final class Look {
        ServerLevel level;
        Den den;
        Villager who;
        BlockPos from;
        final List<BlockPos> posts = new ArrayList<>();
        int post, watched;
        long since, moving;
        boolean seen;
    }

    static final List<Look> OUT = new ArrayList<>();
    /** For the check. */
    static String last = "";

    private Scouts() {
    }

    /** Sent out to a place; false if there is nowhere to stand. */
    static boolean send(ServerLevel l, Den den) {
        Look k = new Look();
        k.level = l;
        k.den = den;
        k.since = l.getGameTime();
        CitadelSites.Site s = CitadelSites.capital();
        k.from = s == null ? den.center().offset(400, 0, 0) : s.center();
        double home = Math.atan2(k.from.getZ() - den.center().getZ(), k.from.getX() - den.center().getX());
        for (int i = 0; i < 3; i++) {
            BlockPos p = Purge.spot(l, den, home + (i - 1) * 0.9, 20, 34, 2);
            if (p != null) {
                k.posts.add(p);
            }
        }
        BlockPos in = Purge.spot(l, den, home - 0.9, 34, 50, 2);
        if (k.posts.isEmpty() || in == null) {
            return false;
        }
        Villager v = EntityType.VILLAGER.create(l);
        if (v == null) {
            return false;
        }
        v.moveTo(in.getX() + .5, in.getY(), in.getZ() + .5, 0F, 0F);
        v.finalizeSpawn(l, l.getCurrentDifficultyAt(in), MobSpawnType.EVENT, null);
        v.setVillagerData(v.getVillagerData().setProfession(VillagerProfession.CARTOGRAPHER).setLevel(2));
        v.setCustomName(Component.literal("王国の偵察兵"));
        v.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.SPYGLASS));
        v.setDropChance(EquipmentSlot.MAINHAND, 1F);
        v.setPersistenceRequired();
        v.addTag(TAG);
        l.addFreshEntity(v);
        k.who = v;
        OUT.add(k);
        Purge.LOG.info("SCOUT-OUT {\"den\":\"{}\",\"at\":\"{}\",\"posts\":{}}", den.name(), in.toShortString(), k.posts.size());
        for (ServerPlayer p : l.players()) {
            if (den.within(p.blockPosition(), 60) && RebelPact.friend(p)) {
                p.sendSystemMessage(Component.literal("【気配】" + den.name() + "の外で、望遠鏡がきらりと光った……王国の偵察兵だ。生かして帰せば、軍が来る").withStyle(ChatFormatting.RED));
                l.playSound(null, p.blockPosition(), SoundEvents.SPYGLASS_USE, SoundSource.HOSTILE, 1F, 0.6F);
            }
        }
        return true;
    }

    static void tick(ServerLevel l, long now) {
        for (int i = OUT.size() - 1; i >= 0; i--) {
            Look k = OUT.get(i);
            if (k.level != l) {
                continue;
            }
            Villager v = k.who;
            if (!v.isAlive()) {
                OUT.remove(i);
                last = "caught";
                Purge.LOG.info("SCOUT-CAUGHT {\"den\":\"{}\",\"by\":\"{}\"}", k.den.name(), v.getLastDamageSource() == null ? "?" : v.getLastDamageSource().getMsgId());
                if (v.getLastDamageSource() != null && v.getLastDamageSource().getEntity() instanceof ServerPlayer p && RebelPact.friend(p)) {
                    RebelPact.addFavour(p, 3);
                }
                Purge.tell(l, k.den.center(), 160, "§8【偵察】王国の偵察兵は、戻らなかった。" + k.den.name() + "のことは、まだ王国に知られていない");
                continue;
            }
            if (v.isRemoved() || now - k.since > 6000) {
                OUT.remove(i);
                last = "lost";
                Purge.LOG.info("SCOUT-LOST {\"den\":\"{}\",\"removed\":\"{}\",\"post\":{},\"after\":{}}", k.den.name(), v.getRemovalReason(), k.post, now - k.since);
                if (!v.isRemoved()) {
                    v.discard();
                }
                continue;
            }
            boolean leave = k.post >= k.posts.size();
            if (leave) {
                double a = Math.atan2(v.getZ() - k.den.center().getZ(), v.getX() - k.den.center().getX());
                BlockPos out = new BlockPos((int) (v.getX() + Math.cos(a) * 14), 0, (int) (v.getZ() + Math.sin(a) * 14));
                go(l, v, new BlockPos(out.getX(), l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, out.getX(), out.getZ()), out.getZ()), 0.95F);
                if (k.moving == 0) {
                    k.moving = now;
                }
                if (!k.den.within(v.blockPosition(), 62) || now - k.moving > 700) {
                    OUT.remove(i);
                    last = "home";
                    v.discard();
                    Purge.LOG.info("SCOUT-HOME {\"den\":\"{}\"}", k.den.name());
                    if (Purge.refuse(l, k.den) == null) {
                        Purge.order(l, k.den, k.from, null, 1800);
                    }
                }
                continue;
            }
            BlockPos at = k.posts.get(k.post);
            if (v.distanceToSqr(at.getX() + .5, v.getY(), at.getZ() + .5) > 6) {
                go(l, v, at, 0.8F);
                if (k.moving == 0) {
                    k.moving = now;
                } else if (now - k.moving > 900) {                     // no way round: from here, then
                    k.moving = 0;
                    k.posts.set(k.post, v.blockPosition());
                }
                continue;
            }
            k.moving = 0;
            v.getNavigation().stop();
            v.getBrain().eraseMemory(MemoryModuleType.WALK_TARGET);
            v.getLookControl().setLookAt(k.den.center().getX(), k.den.center().getY() + 6, k.den.center().getZ());
            k.watched += 10;
            if (k.watched % 60 == 0) {                                  // the glass catches the light
                l.sendParticles(ParticleTypes.WAX_OFF, v.getX(), v.getEyeY(), v.getZ(), 3, .1, .1, .1, 0.4);
            }
            if (k.watched >= 300) {
                k.watched = 0;
                k.post++;
            }
            if (now % 20 == 0) {
                for (Raider r : l.getEntitiesOfClass(Raider.class, v.getBoundingBox().inflate(20), x -> x.isAlive() && !x.isNoAi() && x.getTarget() == null)) {
                    if (l.random.nextInt(6) == 0 && r.hasLineOfSight(v)) {
                        r.setTarget(v);
                        if (!k.seen) {
                            k.seen = true;
                            Purge.tell(l, k.den.center(), 120, "§c【発見】偵察兵が見つかった！");
                        }
                    }
                }
            }
        }
    }

    private static void go(ServerLevel l, Villager v, BlockPos to, float speed) {
        v.getBrain().setMemory(MemoryModuleType.WALK_TARGET, new WalkTarget(to, speed, 1));
    }

    static void clear() {
        OUT.clear();
    }
}
