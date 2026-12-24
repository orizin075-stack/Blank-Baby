package jp.oror.reborn.realm;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.RealmBridge;
import jp.oror.reborn.ci.TestGround;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

/**
 * (r113) CI check "growth" (/oror growthtest, GROWTH-RESULT), the user's questions: "4人村人がいたらうまく王国まで発展するのか" (four villagers set down in a meadow without a
 * bed: do they come to a kingdom, with as many people as it takes in earnest?), "村が飽和したら開拓隊が" (is it for want of room that a party goes out?) and "地下に置いたらどうなるのか"
 * (four in a cellar: nothing may be built, nor their cellar dug up; brought up, they begin).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class GrowthTest {
    public static volatile boolean resultLogged;
    private static final int LONG = 14000;
    private static Run run;

    private static final class Run {
        ServerLevel level;
        int phase;
        long since, began;
        BlockPos at, cellar;
        Realm realm;
        final List<Villager> four = new ArrayList<>();
        final List<ChunkPos> forced = new ArrayList<>();
        final List<String> failed = new ArrayList<>(), steps = new ArrayList<>();
        int stage = -1, most, fulls;
        boolean wasFull;
        String grown = "", under = "";
    }

    private GrowthTest() {
    }

    @SubscribeEvent
    public static void commands(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("oror").then(Commands.literal("growthtest").requires(s -> s.hasPermission(2)).executes(c -> {
            resultLogged = false;
            run = new Run();
            run.level = c.getSource().getServer().overworld();
            return 1;
        })));
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        Run r = run;
        if (r == null) {
            return;
        }
        try {
            step(r, r.level.getGameTime());
        } catch (RuntimeException ex) {
            Realms.LOG.error("GROWTH test", ex);
            r.failed.add(ex.toString().replace('"', '\''));
            finish(r);
        }
    }

    private static void force(Run r, BlockPos at) {
        for (int x = -7; x <= 7; x++) {
            for (int z = -7; z <= 7; z++) {
                ChunkPos p = new ChunkPos((at.getX() >> 4) + x, (at.getZ() >> 4) + z);
                if (r.level.setChunkForced(p.x, p.z, true)) {
                    r.forced.add(p);
                }
            }
        }
    }

    private static void four(Run r, BlockPos at) {
        r.four.clear();
        for (int i = 0; i < 4; i++) {
            Villager v = EntityType.VILLAGER.create(r.level);
            v.moveTo(at.getX() + .5 + i % 2 * 2, at.getY(), at.getZ() + .5 + i / 2 * 2, 0, 0);
            v.finalizeSpawn(r.level, r.level.getCurrentDifficultyAt(at), MobSpawnType.SPAWN_EGG, null);
            r.level.addFreshEntity(v);
            r.four.add(v);
        }
    }

    private static Realm found(Run r, BlockPos at) {
        for (Realm x : Realms.get(r.level).all()) {
            if (!x.dark && x.center.distSqr(new BlockPos(at.getX(), x.center.getY(), at.getZ())) < 130 * 130) {
                return x;
            }
        }
        return null;
    }

    private static BlockPos top(ServerLevel l, BlockPos p) {
        return new BlockPos(p.getX(), l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p.getX(), p.getZ()), p.getZ());
    }

    private static void step(Run r, long now) {
        ServerLevel l = r.level;
        switch (r.phase) {
            case 0, 10 -> {
                r.at = TestGround.dry(l, -9600, r.phase == 0 ? 5200 : 8600, 56, 170);
                force(r, r.at);
                r.since = now;
                r.phase++;
            }
            case 1, 11 -> {
                if (now - r.since < 100 || !l.isPositionEntityTicking(r.at) || !l.hasChunksAt(r.at.offset(-90, 0, -90), r.at.offset(90, 0, 90))) {
                    return;
                }
                l.setDayTime(l.getDayTime() / 24000 * 24000 + 1000);
                BlockPos top = top(l, r.at);
                if (r.phase == 1) {
                    four(r, top);
                    Realms.hurry = Realms.honest = true;
                    Realms.LOG.info("GROWTH-FOUR {\"at\":\"{}\"}", top.toShortString());
                } else {
                    r.cellar = top.below(30);
                    for (BlockPos p : BlockPos.betweenClosed(r.cellar.offset(-6, -1, -6), r.cellar.offset(6, 4, 6))) {
                        boolean wall = Math.abs(p.getX() - r.cellar.getX()) == 6 || Math.abs(p.getZ() - r.cellar.getZ()) == 6 || p.getY() == r.cellar.getY() - 1 || p.getY() == r.cellar.getY() + 4;
                        l.setBlock(p, (wall ? Blocks.STONE_BRICKS : Blocks.AIR).defaultBlockState(), 2);
                    }
                    l.setBlock(r.cellar.offset(-4, 0, 0), Blocks.GLOWSTONE.defaultBlockState(), 2);
                    for (int i = 0; i < 4; i++) {
                        BlockPos b = r.cellar.offset(4, 0, i * 2 - 3);
                        l.setBlock(b, Blocks.RED_BED.defaultBlockState().setValue(BedBlock.FACING, Direction.EAST).setValue(BedBlock.PART, BedPart.FOOT), 2);
                        l.setBlock(b.east(), Blocks.RED_BED.defaultBlockState().setValue(BedBlock.FACING, Direction.EAST).setValue(BedBlock.PART, BedPart.HEAD), 2);
                    }
                    four(r, r.cellar);
                    RealmBridge.register(l, r.cellar);
                    Realms.hurry = Realms.honest = false;
                    Realms.LOG.info("GROWTH-CELLAR {\"at\":\"{}\",\"under\":{}}", r.cellar.toShortString(), 30);
                }
                r.began = r.since = now;
                r.phase++;
            }
            case 2 -> {                                                 // from four to a kingdom
                if (r.realm == null) {
                    r.realm = found(r, r.at);
                    if (r.realm != null) {
                        r.steps.add("始まる@" + (now - r.began));
                    } else if (now - r.began > 2400) {
                        r.failed.add("four: nothing began");
                        r.phase = 10;
                    }
                    return;
                }
                Realm m = r.realm;
                r.most = Math.max(r.most, m.head);
                if (m.full > 0 && !r.wasFull) {
                    r.fulls++;
                }
                r.wasFull = m.full > 0;
                if (m.settled && m.stage() != r.stage) {
                    r.stage = m.stage();
                    r.steps.add(m.title() + "@" + (now - r.began) + " 住人" + m.head);
                }
                boolean gone = !Realms.get(l).all().contains(m);
                if ((now - r.began) % 1000 == 0) {
                    Realms.LOG.info("GROWTH-STEP {\"t\":{},\"title\":\"{}\",\"people\":{},\"next\":{},\"work\":\"{}\",\"full\":{},\"daughters\":{}}", now - r.began, m.title(), m.head, m.next,
                        m.work == null ? "" : m.work.plan, m.full, m.daughters);
                }
                if (m.kingdom || gone || now - r.began > LONG) {
                    boolean pass = m.kingdom && !gone && m.head >= 12 && m.daughters >= 1;
                    r.grown = String.format(java.util.Locale.ROOT, "{\"pass\":%b,\"ticks\":%d,\"title\":\"%s\",\"people\":%d,\"mostPeople\":%d,\"buildings\":%d,\"next\":%d,\"daughters\":%d,\"timesFull\":%d,\"gone\":%b,\"steps\":\"%s\"}",
                        pass, now - r.began, m.title(), m.head, r.most, m.lots.size(), m.next, m.daughters, r.fulls, gone, String.join(", ", r.steps));
                    Realms.LOG.info("GROWTH-FROM-FOUR {}", r.grown);
                    if (!pass) {
                        r.failed.add("four");
                    }
                    Realms.hurry = Realms.honest = false;
                    r.phase = 10;
                }
            }
            case 12 -> {                                                // in the cellar: left in peace
                if (now - r.since < 1300) {
                    return;
                }
                boolean quiet = found(r, r.at) == null, told = Realms.TOLD.containsKey(r.cellar.asLong());
                boolean whole = l.getBlockState(r.cellar.offset(0, 4, 0)).is(Blocks.STONE_BRICKS) && l.getBlockState(r.cellar.offset(6, 1, 0)).is(Blocks.STONE_BRICKS);
                int alive = (int) r.four.stream().filter(Villager::isAlive).count();
                r.under = "\"nothingBuilt\":" + quiet + ",\"told\":" + told + ",\"cellarWhole\":" + whole + ",\"alive\":" + alive;
                if (!quiet || !told || !whole || alive < 4) {
                    r.failed.add("cellar");
                }
                BlockPos top = top(l, r.at);
                for (Villager v : r.four) {
                    v.teleportTo(top.getX() + .5, top.getY(), top.getZ() + .5);
                }
                r.realm = null;
                r.since = now;
                r.phase = 13;
            }
            case 13 -> {                                                // brought up to the open
                if (r.realm == null) {
                    r.realm = found(r, r.at);
                }
                boolean up = r.realm != null && Math.abs(top(l, r.realm.center).getY() - r.realm.center.getY()) <= Realms.DEEP;
                if (up || now - r.since > 2000) {
                    r.under = "{" + r.under + ",\"beginsAbove\":" + up + ",\"center\":\"" + (r.realm == null ? "-" : r.realm.center.toShortString()) + "\",\"after\":" + (now - r.since) + "}";
                    Realms.LOG.info("GROWTH-UNDERGROUND {}", r.under);
                    if (!up) {
                        r.failed.add("above");
                    }
                    finish(r);
                }
            }
            default -> finish(r);
        }
    }

    private static void finish(Run r) {
        run = null;
        Realms.hurry = Realms.honest = false;
        for (ChunkPos p : r.forced) {
            r.level.setChunkForced(p.x, p.z, false);
        }
        Realms.LOG.info("GROWTH-RESULT {\"fromFour\":{},\"underground\":{},\"failed\":\"{}\",\"pass\":{}}", r.grown.isEmpty() ? "{}" : r.grown, r.under.startsWith("{") ? r.under : "{}", String.join("; ", r.failed), r.failed.isEmpty());
        resultLogged = true;
    }
}
