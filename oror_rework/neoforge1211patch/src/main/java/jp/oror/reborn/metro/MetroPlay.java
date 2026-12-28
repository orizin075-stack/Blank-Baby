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
 * (r118, SG-C02/C03/C32) The games of the City that Never Sleeps, and the climb of its tower. A machine with a lamp on its head takes one gold ingot and turns three signs; a table with a wheel takes a stake on red, black or the
 * green nought; a table without one is played for higher or lower. All are fair to within three in a hundred, and the odds are told (sneak and look). In the tower what one wins is counted: who has won enough on a storey is
 * certified for it, and may go up to the next. On the gold ring about the lift one jumps to go up a storey and sneaks to go down.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class MetroPlay {
    private static final String[] SIGN = {"桜", "鐘", "星", "宝", "七"};
    private static final int[] CHANCE = {34, 26, 20, 13, 7}, PAYS = {3, 8, 20, 70, 500};
    private static final Map<UUID, Long> BUSY = new HashMap<>();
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
        int game = game(e, at, s);
        if (game == 0) {
            return;
        }
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (e.getEntity() instanceof ServerPlayer p) {
            play(p, p.serverLevel(), at, s, game);
        }
    }

    /** 1 a machine, 2 a wheel, 3 cards; 0 nothing one plays at. */
    private static int game(PlayerInteractEvent.RightClickBlock e, BlockPos at, BlockState s) {
        if (s.is(Blocks.OBSERVER) || s.is(Blocks.DISPENSER)) {
            BlockState over = e.getLevel().getBlockState(at.above());
            return over.is(Blocks.REDSTONE_LAMP) || over.is(Blocks.SEA_LANTERN) || over.is(Blocks.OCHRE_FROGLIGHT) || over.is(Blocks.PEARLESCENT_FROGLIGHT) || over.is(Blocks.VERDANT_FROGLIGHT) || over.is(Blocks.SHROOMLIGHT) ? 1 : 0;
        }
        if (s.is(Blocks.RED_CARPET) || s.is(Blocks.BLACK_CARPET) || s.is(Blocks.GREEN_CARPET)) {
            if (!e.getLevel().getBlockState(at.below()).is(net.minecraft.tags.BlockTags.PLANKS)) {
                return 0;
            }
            for (BlockPos q : BlockPos.betweenClosed(at.offset(-4, 0, -4), at.offset(4, 0, 4))) {
                if (e.getLevel().getBlockState(q).is(Blocks.HEAVY_WEIGHTED_PRESSURE_PLATE)) {
                    return 2;
                }
            }
            return 3;
        }
        return 0;
    }

    private static void say(ServerPlayer p, String s) {
        p.displayClientMessage(Component.literal(s), true);
    }

    private static void play(ServerPlayer p, ServerLevel l, BlockPos at, BlockState s, int game) {
        boolean ask = p.isShiftKeyDown() && game != 3;
        if (ask) {
            p.sendSystemMessage(Component.literal(game == 1
                ? "§e回胴機§f　1回につき金の延べ棒1本。同じ印が3つで 桜3本・鐘8本・星20本・宝70本・七500本。桜が2つで1本。戻りは平均で賭けの97%"
                : "§e回転盤§f　赤か黒の布に賭けると当たりで2倍、緑（0番）は36倍。盤は0〜36の37枠。戻りは平均で賭けの97%"));
            return;
        }
        long now = l.getGameTime();
        if (BUSY.getOrDefault(p.getUUID(), 0L) > now) {
            return;
        }
        int stake = game == 1 ? 1 : Math.max(1, Math.min(16, p.getMainHandItem().is(Items.GOLD_INGOT) ? p.getMainHandItem().getCount() : 1));
        if (!p.isCreative() && !pay(p, stake)) {
            say(p, "§7金の延べ棒が" + stake + "本いります" + (game == 1 ? "" : "（手に持った本数を賭けます。最大16本）") + "　§8しゃがんで触ると配当の説明");
            return;
        }
        BUSY.put(p.getUUID(), now + 24);
        RandomSource r = l.getRandom();
        int won;
        String told;
        boolean sure = MetroRelic.lucky(p);                             // (the crooked dice: turned until it is a hit)
        for (int k = 0;; k++) {
        if (game == 1) {
            int[] q = {turn(r), turn(r), turn(r)};
            won = machine(q);
            told = "【 " + SIGN[q[0]] + " ｜ " + SIGN[q[1]] + " ｜ " + SIGN[q[2]] + " 】";
        } else if (game == 2) {
            int n = r.nextInt(37), on = s.is(Blocks.RED_CARPET) ? 1 : s.is(Blocks.BLACK_CARPET) ? 2 : 0;
            int is = n == 0 ? 0 : red(n) ? 1 : 2;
            won = is == on ? stake * (on == 0 ? 36 : 2) : 0;
            told = "回転盤……" + n + "番・" + (is == 0 ? "§a緑" : is == 1 ? "§c赤" : "§8黒") + "§f　（賭け：" + (on == 0 ? "緑" : on == 1 ? "赤" : "黒") + stake + "本）";
        } else {
            int a = 1 + r.nextInt(13), b = 1 + r.nextInt(13);
            boolean low = p.isShiftKeyDown();                           // (standing: the next is higher; sneaking: it is lower). An even one gives the stake back
            boolean hit = low ? b < a : b > a;
            float c = (low ? a - 1 : 13 - a) / 13F;
            won = a == b ? stake : hit ? Math.max(stake + 1, (int) Math.floor(stake * Math.min(9F, .97F * (1 - 1 / 13F) / Math.max(.077F, c)))) : 0;
            told = "札 " + card(a) + " → " + card(b) + "　（" + (low ? "低い" : "高い") + "に" + stake + "本）";
        }
        if (!sure || won > stake || k > 600) {
            break;
        }
        }
        l.playSound(null, at, SoundEvents.UI_STONECUTTER_TAKE_RESULT, SoundSource.BLOCKS, .8F, 1.5F);
        if (won > 0) {
            give(p, won);
            l.playSound(null, at, won >= stake * 8 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, .8F, 1.3F);
            l.sendParticles(ParticleTypes.WAX_ON, at.getX() + .5, at.getY() + 1.2, at.getZ() + .5, Math.min(60, 8 + won), .4, .4, .4, .1);
            say(p, "§f" + told + "　§6" + won + "本の払い戻し");
        } else {
            say(p, "§f" + told + "　§7はずれ");
        }
        CompoundTag f = MetroLaw.of(l).file(p.getUUID());
        f.putInt("Staked", f.getInt("Staked") + stake);
        f.putInt("Won", f.getInt("Won") + won);
        MetroLaw.of(l).setDirty();
        if (won > stake) {
            points(p, l, Math.min(6, 1 + won / Math.max(1, stake) / 2));
        }
    }

    static int turn(RandomSource r) {
        int n = r.nextInt(100), i = 0;
        while (n >= CHANCE[i]) {
            n -= CHANCE[i++];
        }
        return i;
    }

    static int machine(int[] q) {
        if (q[0] == q[1] && q[1] == q[2]) {
            return PAYS[q[0]];
        }
        return (q[0] == 0 ? 1 : 0) + (q[1] == 0 ? 1 : 0) + (q[2] == 0 ? 1 : 0) == 2 ? 1 : 0;
    }

    private static boolean red(int n) {
        return n <= 10 || n >= 19 && n <= 28 ? n % 2 == 1 : n % 2 == 0;
    }

    private static String card(int n) {
        return n == 1 ? "A" : n == 11 ? "J" : n == 12 ? "Q" : n == 13 ? "K" : Integer.toString(n);
    }

    private static boolean pay(ServerPlayer p, int n) {
        if (p.getInventory().countItem(Items.GOLD_INGOT) < n) {
            return false;
        }
        p.getInventory().clearOrCountMatchingItems(x -> x.is(Items.GOLD_INGOT), n, p.inventoryMenu.getCraftSlots());
        return true;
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

    private static void points(ServerPlayer p, ServerLevel l, int n) {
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
