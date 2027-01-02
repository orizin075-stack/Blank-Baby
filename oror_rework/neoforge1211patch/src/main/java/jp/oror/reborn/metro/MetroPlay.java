package jp.oror.reborn.metro;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetSubtitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.network.protocol.game.ClientboundSetTitlesAnimationPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * (r118, SG-C02/C03/C32) Where one plays in the City that Never Sleeps, and the climb of its tower. An eye with a lamp on its head is a machine of three reels, a mouth one of five cards (MetroMachines); a cloth is a gaming table
 * (MetroTables). In the tower what one wins is counted: who has won enough on a storey is certified for it, and may go up to the next. On the gold ring about the lift one jumps to go up a storey and sneaks to go down.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroPlay {
    private static final String[] SIGN = {"桜", "鐘", "星", "宝", "七"};
    private static final int[] CHANCE = {34, 26, 20, 13, 7}, PAYS = {3, 8, 15, 70, 500};
    /** Three stars give fifteen and five turns on the house: together worth what twenty were. */
    static final int FREE = 5;
    private static final Set<UUID> LOW = new HashSet<>();

    private MetroPlay() {
    }

    // ------------------------------------------------------------------------------------------------- the games
    @SubscribeEvent
    public static void click(PlayerInteractEvent.RightClickBlock e) {
        if (Metro.at(e.getLevel()) != Metro.JACKPOT || e.getHand() != InteractionHand.MAIN_HAND) {
            return;
        }
        BlockPos at = e.getPos();
        BlockState s = e.getLevel().getBlockState(at);
        int work = MetroToil.bench(e.getLevel(), at, s) ? 1 : MetroToil.mains(e.getLevel(), at, s) ? 2 : MetroToil.beam(e.getLevel(), at, s) ? 3 : 0;
        if (work > 0) {                                                 // (r121: the levers and the button that are the city's own)
            if (e.getEntity() instanceof ServerPlayer p) {
                if (work == 1) {
                    MetroToil.pull(p, p.serverLevel(), at);
                } else if (work == 2) {
                    MetroMire.cut(p, p.serverLevel());
                } else {
                    MetroMire.pins(p, p.serverLevel());
                }
            }
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.SUCCESS);
            return;
        }
        if (s.is(Blocks.IRON_DOOR) && e.getEntity() instanceof ServerPlayer p && MetroToil.door(p, p.serverLevel(), MetroHouse.plan(p.serverLevel()), at)) {
            e.setCanceled(true);
            e.setCancellationResult(InteractionResult.SUCCESS);
            return;
        }
        int game = game(e, at, s);
        if (game == 0) {
            return;
        }
        if (e.getEntity() instanceof ServerPlayer p) {
            if (game == 3) {
                if (!MetroTables.click(p, p.serverLevel(), at)) {
                    return;                                             // (a rug or a sideboard: nothing of the house's)
                }
            } else if (s.is(Blocks.OBSERVER)) {
                MetroMachines.spin(p, p.serverLevel(), at, s);
            } else {
                MetroMachines.cards(p, p.serverLevel(), at);
            }
        }
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
    }

    /** 1 a machine, 3 a table; 0 nothing one plays at. */
    private static int game(PlayerInteractEvent.RightClickBlock e, BlockPos at, BlockState s) {
        return game(e.getLevel(), at, s);
    }

    private static BlockPos shown;

    /** (the pictures) A turn of the machine he was put before. */
    static void turns(ServerPlayer p, ServerLevel l) {
        if (shown != null) {
            MetroMachines.spin(p, l, shown, l.getBlockState(shown));
        }
    }

    /** (the pictures) Before the nearest free machine with an eye. */
    static void near(ServerPlayer p, ServerLevel l) {
        BlockPos c = new BlockPos(150, 99, 720), best = null;
        net.minecraft.core.Direction to = net.minecraft.core.Direction.SOUTH;
        l.getChunk(c);
        for (BlockPos q : BlockPos.betweenClosed(c.offset(-40, -2, -40), c.offset(40, 2, 40))) {
            BlockState s = l.getBlockState(q);
            if (s.is(Blocks.OBSERVER) && machine(l, q) && s.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.FACING).getAxis().isHorizontal() && (best == null || q.distSqr(c) < best.distSqr(c))) {
                best = q.immutable();
                to = s.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.FACING);
            }
        }
        if (best != null) {
            BlockPos at = best;
            p.teleportTo(l, at.getX() + .5 + to.getStepX() * 2.1, at.getY() - .9, at.getZ() + .5 + to.getStepZ() * 2.1, to.getOpposite().toYRot(), 8F);
            shown = at;
        }
    }

    /** Whoever stands before a machine and looks at it is told what it is and what it takes. */
    static void looks(ServerLevel l) {
        for (ServerPlayer p : l.players()) {
            if (p.isSpectator() || p.containerMenu != p.inventoryMenu || !(p.pick(3.6, 1F, false) instanceof net.minecraft.world.phys.BlockHitResult h) || h.getType() != net.minecraft.world.phys.HitResult.Type.BLOCK) {
                continue;
            }
            BlockState s = l.getBlockState(h.getBlockPos());
            if (game(l, h.getBlockPos(), s) == 1 && !MetroMachines.spins(p.getUUID())) {
                say(p, MetroMachines.sign(p, l, h.getBlockPos(), s.is(Blocks.OBSERVER)));
            }
        }
    }

    static boolean machine(net.minecraft.world.level.Level l, BlockPos at) {
        return game(l, at, l.getBlockState(at)) == 1;
    }

    private static int game(net.minecraft.world.level.Level l, BlockPos at, BlockState s) {
        if (s.is(Blocks.OBSERVER) || s.is(Blocks.DISPENSER)) {
            BlockState over = l.getBlockState(at.above());
            return over.is(Blocks.REDSTONE_LAMP) || over.is(Blocks.SEA_LANTERN) || over.is(Blocks.OCHRE_FROGLIGHT) || over.is(Blocks.PEARLESCENT_FROGLIGHT) || over.is(Blocks.VERDANT_FROGLIGHT) || over.is(Blocks.SHROOMLIGHT) ? 1 : 0;
        }
        BlockPos on = s.is(Blocks.HEAVY_WEIGHTED_PRESSURE_PLATE) || s.is(Blocks.RED_CARPET) || s.is(Blocks.BLACK_CARPET) || s.is(Blocks.GREEN_CARPET) ? at.below() : null;
        if (on != null && l.getBlockState(on).is(net.minecraft.tags.BlockTags.PLANKS)) {
            return 3;
        }
        return 0;
    }

    private static void say(ServerPlayer p, String s) {
        p.displayClientMessage(Component.literal(s), true);
    }

    static int turn(RandomSource r) {
        int n = r.nextInt(100), i = 0;
        while (n >= CHANCE[i]) {
            n -= CHANCE[i++];
        }
        return i;
    }

    static String signs(int[] q) {
        return SIGN[q[0]] + "・" + SIGN[q[1]] + "・" + SIGN[q[2]];
    }

    static int machine(int[] q) {
        if (q[0] == q[1] && q[1] == q[2]) {
            return PAYS[q[0]];
        }
        return (q[0] == 0 ? 1 : 0) + (q[1] == 0 ? 1 : 0) + (q[2] == 0 ? 1 : 0) == 2 ? 1 : 0;
    }

    static String card(int n) {
        return n == 1 ? "A" : n == 11 ? "J" : n == 12 ? "Q" : n == 13 ? "K" : Integer.toString(n);
    }

    private static void give(ServerPlayer p, int n) {
        while (n > 0) {
            ItemStack s = n >= 9 ? new ItemStack(Items.GOLD_BLOCK, Math.min(64, n / 9)) : new ItemStack(Items.GOLD_INGOT, n);
            n -= n >= 9 ? s.getCount() * 9 : n;
            if (!p.getInventory().add(s)) {
                p.drop(s, false);
            }
        }
    }

    // ------------------------------------------------------------------------------------------------- the climb
    /** Which storey of the tower that is, 1 to 50; 0 the hall at its foot; -1 not in it. */
    static int storey(MetroPlan plan, double x, double y, double z) {
        int[] f = plan.mark("floors"), t = plan.mark("tower");
        if (f == null || t == null || Math.hypot(x - t[0] - .5, z - t[2] - .5) > 112 || y < t[1] || y > f[f.length - 3] + 30) {
            return -1;
        }
        for (int i = f.length / 3 - 1; i >= 0; i--) {
            if (y >= f[i * 3] + .5) {
                return Math.hypot(x - t[0] - .5, z - t[2] - .5) <= f[i * 3 + 2] + 1 || i == 49 ? i + 1 : -1;
            }
        }
        return 0;
    }

    private static int need(int storey) {
        return 3 + storey / 4;
    }

    static void points(ServerPlayer p, ServerLevel l, int n) {
        MetroPlan plan = l.getChunkSource().getGenerator() instanceof MetroGenerator g ? g.plan() : null;
        int s = plan == null ? -1 : storey(plan, p.getX(), p.getY(), p.getZ());
        MetroLaw law = MetroLaw.of(l);
        CompoundTag f = law.file(p.getUUID());
        if (s < 1 || s != f.getInt("Storey") + 1) {
            return;
        }
        int got = f.getInt("Points") + n;
        f.putInt("Points", got);
        if (got < need(s)) {
            p.sendSystemMessage(Component.literal("§e" + s + "階の認定まで、あと勝ち点" + (need(s) - got)));
            law.setDirty();
            return;
        }
        f.putInt("Points", 0);
        f.putInt("Storey", s);
        law.setDirty();
        p.connection.send(new ClientboundSetTitlesAnimationPacket(8, 50, 16));
        p.connection.send(new ClientboundSetSubtitleTextPacket(Component.literal(s == 50 ? "§e天運大楼、踏破" : "§7" + (s + 1) + "階への扉が開いた")));
        p.connection.send(new ClientboundSetTitleTextPacket(Component.literal("§6" + s + "階　認定")));
        l.playSound(null, p.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 1F, 1F);
        give(p, 2 + s);
        if (s % 5 == 0) {
            ItemStack prize = s % 10 == 0 ? new ItemStack(Items.NETHERITE_INGOT, s / 10) : new ItemStack(Items.DIAMOND, 4 + s / 5);
            if (!p.getInventory().add(prize)) {
                p.drop(prize, false);
            }
        }
    }

    /** On the ring about the lift: a jump goes up. */
    @SubscribeEvent
    public static void jump(LivingEvent.LivingJumpEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && Metro.at(p.level()) == Metro.JACKPOT) {
            lift(p, 1);
        }
    }

    @SubscribeEvent
    public static void sneak(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || Metro.at(p.level()) != Metro.JACKPOT) {
            return;
        }
        if (!p.isShiftKeyDown()) {
            LOW.remove(p.getUUID());
        } else if (LOW.add(p.getUUID()) && p.onGround()) {
            MetroDealer.bend(p, p.serverLevel());
            MetroWell.sneak(p, p.serverLevel());
            MetroMire.knock(p, p.serverLevel());
            lift(p, -1);
        }
    }

    private static void lift(ServerPlayer p, int way) {
        ServerLevel l = p.serverLevel();
        if (!(l.getChunkSource().getGenerator() instanceof MetroGenerator g)) {
            return;
        }
        MetroPlan plan = g.plan();
        int s = storey(plan, p.getX(), p.getY() + .6, p.getZ());
        int[] f = plan.mark("floors"), t = plan.mark("tower");
        double r = s < 0 ? 99 : Math.hypot(p.getX() - t[0] - .5, p.getZ() - t[2] - .5);
        if (s < 0 || r < 12.6 || r > 15.4 || s + way < 0 || s + way > 50 || Math.abs(p.getY() - (s == 0 ? t[1] : f[s * 3 - 3]) - 1) > .7) {
            return;
        }
        int have = MetroLaw.of(l).file(p.getUUID()).getInt("Storey");
        if (way > 0 && s + 1 > have + 1 && !p.isCreative()) {
            say(p, "§e" + s + "階の認定がまだです。§fこの階の遊技で勝ち点を" + need(s) + "集めてください");
            return;
        }
        int to = s + way, y = to == 0 ? t[1] + 1 : f[to * 3 - 3] + 1;
        p.teleportTo(l, p.getX(), y, p.getZ(), Set.of(), p.getYRot(), p.getXRot());
        l.playSound(null, p.blockPosition(), SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.BLOCKS, .8F, .8F + to * .02F);
        say(p, to == 0 ? "§f玄関広間" : "§6" + to + "階" + (to <= have ? "§7（認定済み）" : ""));
    }
}
