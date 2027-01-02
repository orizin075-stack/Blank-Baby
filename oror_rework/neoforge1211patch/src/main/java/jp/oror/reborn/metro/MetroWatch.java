package jp.oror.reborn.metro;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import org.joml.Vector3f;

/**
 * (r118) How the cities' soldiers fight. The End's (SG-E15 E18 E19) leap about their mark and shoot: where one will stand is lit half a second before, his line is drawn before he pulls the trigger, and it does not follow whoever
 * steps out of it; no more than two aim at one player at a time. The nether kingdom's (SG-P03) change places: who is badly hurt falls back behind a whole man, and comes again when he is mended. And what the people of the streets say.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroWatch {
    private static final class Aim {
        BlockPos to;
        Vec3 dir;
        int age;
        int shots;
    }

    private static final Map<UUID, Aim> AIMS = new HashMap<>();
    private static final Map<UUID, Long> NEXT = new HashMap<>();
    /** (the checks) */
    static int leaps, shots, hits, relieved;

    private MetroWatch() {
    }

    @SubscribeEvent
    public static void tick(LevelTickEvent.Post e) {
        if (!(e.getLevel() instanceof ServerLevel l) || l.players().isEmpty() && !MetroTaboo.trial) {
            return;
        }
        Metro m = Metro.at(l);
        if (m == null || m == Metro.JACKPOT) {
            return;
        }
        for (Mob b : MetroLife.all(l)) {
            if (!b.getTags().contains(MetroLife.GUARD) || !b.isAlive()) {
                continue;
            }
            if (m == Metro.TERMINUS) {
                leap(l, b);
            } else if ((b.tickCount + b.getId()) % 10 == 0) {
                relieve(l, b);
            }
        }
        if (l.getGameTime() % 200 == 0) {
            NEXT.values().removeIf(t -> t < l.getGameTime() - 400);
            AIMS.keySet().removeIf(id -> l.getEntity(id) == null && l.getServer().getAllLevels().iterator().next().getEntity(id) == null);
        }
    }

    static void leap(ServerLevel l, Mob b) {
        LivingEntity t = b.getTarget();
        Aim a = AIMS.get(b.getUUID());
        if (t == null || !t.isAlive() || t.level() != l || b.distanceToSqr(t) > 44 * 44) {
            AIMS.remove(b.getUUID());
            return;
        }
        long now = l.getGameTime();
        if (a == null) {
            if (NEXT.getOrDefault(b.getUUID(), 0L) > now || l.random.nextInt(8) != 0 || AIMS.entrySet().stream().filter(q -> l.getEntity(q.getKey()) instanceof Mob o && o.getTarget() == t).count() >= 2) {
                return;
            }
            BlockPos to = stand(l, t, l.random);
            if (to == null) {
                NEXT.put(b.getUUID(), now + 20);
                return;
            }
            a = new Aim();
            a.to = to;
            AIMS.put(b.getUUID(), a);
            l.playSound(null, to, SoundEvents.PORTAL_TRIGGER, SoundSource.HOSTILE, .35F, 2F);
        }
        a.age++;
        if (a.age <= 11) {                                              // the light where he will stand
            double r = .9 - a.age * .05;
            for (int i = 0; i < 6; i++) {
                double q = i * Math.PI / 3 + a.age * .4;
                dust(l, a.to.getX() + .5 + Math.cos(q) * r, a.to.getY() + .1 + a.age * .16, a.to.getZ() + .5 + Math.sin(q) * r, 1.1F);
            }
            return;
        }
        if (a.age == 12) {
            l.sendParticles(ParticleTypes.PORTAL, b.getX(), b.getY() + 1, b.getZ(), 24, .3, .8, .3, .4);
            b.teleportTo(a.to.getX() + .5, a.to.getY(), a.to.getZ() + .5);
            b.getNavigation().stop();
            l.playSound(null, a.to, SoundEvents.ENDERMAN_TELEPORT, SoundSource.HOSTILE, .9F, 1.2F);
            leaps++;
        }
        Vec3 eye = b.getEyePosition();
        b.getNavigation().stop();
        b.getLookControl().setLookAt(t, 60, 60);
        int beat = (a.age - 22) % 26;
        if (a.age < 22) {
            return;
        }
        if (beat == 0) {
            l.playSound(null, b.blockPosition(), SoundEvents.CROSSBOW_LOADING_MIDDLE.value(), SoundSource.HOSTILE, 1.4F, 1.7F);
        }
        if (beat < 12) {                                                // the line follows him; for the last ten ticks it does not
            a.dir = t.getBoundingBox().getCenter().subtract(eye).normalize();
        }
        double far = l.clip(new ClipContext(eye, eye.add(a.dir.scale(48)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, b)).getLocation().distanceTo(eye);
        if (beat < 22 && beat % 2 == 0) {
            for (double d = 1; d < far; d += 1.1) {
                Vec3 q = eye.add(a.dir.scale(d));
                dust(l, q.x, q.y - .1, q.z, beat < 12 ? .45F : .8F);
            }
            if (beat == 12 && t instanceof ServerPlayer p) {
                p.displayClientMessage(Component.literal("§d［照準固定］ §f線から外れろ"), true);
            }
        } else if (beat == 22) {
            shots++;
            a.shots++;
            for (double d = .8; d < far; d += .8) {
                Vec3 q = eye.add(a.dir.scale(d));
                l.sendParticles(ParticleTypes.END_ROD, q.x, q.y - .1, q.z, 1, 0, 0, 0, 0);
            }
            l.playSound(null, b.blockPosition(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.HOSTILE, 1.6F, 1.5F);
            Vec3 to = eye.add(a.dir.scale(far + .4));
            if (t.getBoundingBox().inflate(.25).clip(eye, to).isPresent()) {
                hits++;
                t.hurt(l.damageSources().mobAttack(b), MetroFight.kingFell(l) ? 6 : 9);
            }
            if (a.shots >= 2) {
                AIMS.remove(b.getUUID());
                NEXT.put(b.getUUID(), now + 60 + l.random.nextInt(60));  // (his gap: he stands and loads)
            }
        }
    }

    private static void dust(ServerLevel l, double x, double y, double z, float size) {
        l.sendParticles(new DustParticleOptions(new Vector3f(.78F, .35F, 1F), size), x, y, z, 1, 0, 0, 0, 0);
    }

    /** Free floor nine to fifteen from him with a clear line to him; null: none found this time. */
    private static BlockPos stand(ServerLevel l, LivingEntity t, RandomSource r) {
        for (int i = 0; i < 12; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = 9 + r.nextDouble() * 6;
            int x = (int) Math.floor(t.getX() + Math.cos(a) * d), z = (int) Math.floor(t.getZ() + Math.sin(a) * d);
            if (!l.hasChunk(x >> 4, z >> 4)) {
                continue;
            }
            for (int y = t.getBlockY() + 5; y >= t.getBlockY() - 5; y--) {
                BlockPos p = new BlockPos(x, y, z);
                if (l.getBlockState(p.below()).isFaceSturdy(l, p.below(), Direction.UP) && l.getBlockState(p).getCollisionShape(l, p).isEmpty() && l.getBlockState(p.above()).getCollisionShape(l, p.above()).isEmpty() && l.getFluidState(p).isEmpty()) {
                    Vec3 eye = new Vec3(x + .5, y + 1.7, z + .5);
                    if (l.clip(new ClipContext(eye, t.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, t)).getType() == HitResult.Type.MISS) {
                        return p;
                    }
                }
            }
        }
        return null;
    }

    private static final String BACK = "OrorMetroBack";

    /** Under a third of his life he goes back behind a whole man, is mended there, and comes again at seven tenths. */
    static void relieve(ServerLevel l, Mob b) {
        long now = l.getGameTime();
        float part = b.getHealth() / b.getMaxHealth();
        long back = b.getPersistentData().getLong(BACK);
        if (back > 0) {
            if (part > .7F || now > back) {
                b.getPersistentData().putLong(BACK, 0);
                b.getPersistentData().putLong(BACK + "Next", now + 1200);
                return;
            }
            LivingEntity t = b.getTarget() != null ? b.getTarget() : l.getNearestPlayer(b, 24);
            b.setTarget(null);
            b.getBrain().eraseMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.ATTACK_TARGET);
            if (t != null) {
                Vec3 v = b.position().subtract(t.position()).multiply(1, 0, 1).normalize().scale(10);
                b.getNavigation().moveTo(b.getX() + v.x, b.getY(), b.getZ() + v.z, 1.3);
            }
            b.heal(b.getMaxHealth() * .035F);
            l.sendParticles(ParticleTypes.HEART, b.getX(), b.getY() + 2, b.getZ(), 1, .2, .1, .2, 0);
            return;
        }
        if (part > .35F || b.getTarget() == null || b.getPersistentData().getLong(BACK + "Next") > now) {
            return;
        }
        List<Mob> whole = l.getEntitiesOfClass(Mob.class, b.getBoundingBox().inflate(14), o -> o != b && o.getTags().contains(MetroLife.GUARD) && o.isAlive() && o.getHealth() > o.getMaxHealth() * .6F && o.getPersistentData().getLong(BACK) == 0);
        if (whole.isEmpty()) {
            return;
        }
        Mob o = whole.get(0);
        o.setTarget(b.getTarget());
        o.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 80, 1));
        o.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 1));
        b.getPersistentData().putLong(BACK, now + 300);
        l.playSound(null, b.blockPosition(), SoundEvents.SHIELD_BLOCK, SoundSource.HOSTILE, 1.5F, .7F);
        relieved++;
    }

    // ---- what is said in the streets

    private static final String[][] SAYS = {{
        "金を一つでも身につけていれば、あんたは客だ。", "広場の祭壇に金を贈るといい。店の値が下がる。", "鐘が一つなら祝い、続けて鳴れば戦だ。", "大魔導士さまの炉には、近づいて弁を開けるなよ。……開ければ爆ぜるがな。", "将軍の突進は、柱のそばで待て。",
        "王の近衛は三度まで。四度目はない。", "菌農区の給食炉は、うまいぞ。", "港の夜市筏には、上では買えない物が並ぶ。", "第八門の話？　聞かなかったことにしておけ。", "ホグリンに餌をやるなら、柵の外からだ。", "鍛造区の熱で、うちの風呂は沸いている。", "禁忌に触れた者の名は、都じゅうに触れ回される。"
    }, {
        "……目を、見ないで。", "床の光をたどれば、迷わない。", "転移には癖がある。着いた一瞬は、だれでも動けない。", "座標核は三つ。止めれば、大魔導士の術は弱まる。", "将軍には、まず礼を。礼を返す方だ。", "王の障壁は、柱を鳴らせば割れる。", "庇のある道なら、目を合わせずに歩ける。",
        "紫の線が見えたら、横へ一歩。", "この空の外にも、もっと強い方々がいる。", "夜市は、同じ場所には立たない。", "水は苦手でね。学府の水槽には近づかない。", "落ちても、風が拾ってくれる。"
    }, {
        "赤か黒か――どちらでもいいさ、夜は長い！", "塔の輪の上で跳べば、一つ上の階へ行ける。", "負けが込んだら「無銭の間」へ行きな。", "天運機関は、引き返せるうちに引き返すのがコツさ。", "賭博王は強いよ。でも、同じ手は二度と食わない。", "地下の怪人には関わるな。……賽が笑うんだ。", "船は紅玉丸だね。いや、今日は違うかもしれない。",
        "見込みは最初に教えてくれる。この街の良いところさ。", "ホテルで一眠りすれば、つきも戻る。", "掲示板の依頼は、毎日入れ替わるよ。", "四番勝負に勝った人？　帽子を取った王を見たって話さ。", "この街には夜明けが来ない。だから誰も帰らない。"
    }};

    @SubscribeEvent
    public static void talk(PlayerInteractEvent.EntityInteract e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getHand() != InteractionHand.MAIN_HAND || !(e.getTarget() instanceof Mob b) || !b.getTags().contains(MetroLife.TAG) || !p.getMainHandItem().isEmpty()) {
            return;
        }
        ServerLevel l = p.serverLevel();
        Metro m = Metro.at(l);
        if (m == null || b.getTarget() == p) {
            return;
        }
        String[] q = SAYS[m.ordinal()];
        boolean guard = b.getTags().contains(MetroLife.GUARD);
        p.displayClientMessage(Component.literal((guard ? "§e衛兵§f「" : "§a住民§f「") + (MetroLaw.of(l).sought(l, p.getUUID()) ? "……来るな。人を呼ぶぞ。" : q[Math.floorMod(b.getUUID().hashCode() + (int) (l.getGameTime() / 1200), q.length)]) + "」"), true);
        b.getLookControl().setLookAt(p, 30, 30);
        l.playSound(null, b.blockPosition(), m == Metro.PURGATORY ? SoundEvents.PIGLIN_ADMIRING_ITEM : m == Metro.TERMINUS ? SoundEvents.ENDERMAN_AMBIENT : SoundEvents.VILLAGER_AMBIENT, SoundSource.NEUTRAL, .8F, 1F);
        if (!guard && !b.isBaby() && !MetroLaw.of(l).sought(l, p.getUUID())) {
            MetroTrade.folk(p, l, b);
        }
        e.setCanceled(true);
        e.setCancellationResult(net.minecraft.world.InteractionResult.SUCCESS);
    }
}
