package jp.oror.reborn.metro;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * (r121, the user: "賭博都市だけの専用通貨とかも換金して色々買える") The money of the City that Never Sleeps: the crown. Three coins and two plaques to hold in the hand, and an account at the city's cashiers that is the same money; ten crowns are a bar of gold. Nothing in the city is paid in
 * anything else: the games, the shops, the draws and the races take crowns, out of the account first, then out of the purse, and last they change one's gold.
 */
public final class MetroCoin extends Item {
    static final int[] WORTH = {1, 10, 100, 1000, 10000};
    static final Map<Integer, Item> ITEMS = new LinkedHashMap<>();
    private final int worth;

    private MetroCoin(int worth) {
        super(new Properties().rarity(worth >= 10000 ? Rarity.EPIC : worth >= 1000 ? Rarity.RARE : worth >= 100 ? Rarity.UNCOMMON : Rarity.COMMON));
        this.worth = worth;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent e) {
            e.register(net.minecraft.core.registries.Registries.ITEM, h -> {
                for (int w : WORTH) {
                    Item i = new MetroCoin(w);
                    ITEMS.put(w, i);
                    h.register(net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "crown_" + w), i);
                }
            });
        }

        @SubscribeEvent
        public static void tab(BuildCreativeModeTabContentsEvent e) {
            if (e.getTabKey().location().getPath().equals("supreme_relics") && e.getTabKey().location().getNamespace().equals("oror_supreme_bosses")) {
                ITEMS.values().forEach(e::accept);
            }
        }
    }

    static int worth(ItemStack s) {
        return s.getItem() instanceof MetroCoin c ? c.worth * s.getCount() : 0;
    }

    /** One of them for a picture: about what so much money looks like. */
    static ItemStack icon(int n) {
        int w = n >= 10000 ? 10000 : n >= 1000 ? 1000 : n >= 100 ? 100 : n >= 10 ? 10 : 1;
        return new ItemStack(ITEMS.get(w), Math.clamp(n / w, 1, 64));
    }

    static String told(long n) {
        return String.format("%,d", n) + "クラウン";
    }

    /** What he carries in his hands and bags. */
    static int carried(Player p) {
        long n = 0;
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) {
            n += worth(p.getInventory().getItem(i));
        }
        return (int) Math.min(1_000_000_000L, n);
    }

    /** So much out of his bags, the smallest first; what was too much goes into his account. What could be got. */
    static int out(ServerPlayer p, ServerLevel l, int n) {
        Map<Integer, java.util.List<ItemStack>> by = new TreeMap<>();
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) {
            ItemStack s = p.getInventory().getItem(i);
            if (s.getItem() instanceof MetroCoin c) {
                by.computeIfAbsent(c.worth, k -> new java.util.ArrayList<>()).add(s);
            }
        }
        long got = 0;
        for (Map.Entry<Integer, java.util.List<ItemStack>> e : by.entrySet()) {
            for (ItemStack s : e.getValue()) {
                while (got < n && !s.isEmpty()) {
                    int k = (int) Math.min(s.getCount(), (n - got + e.getKey() - 1) / e.getKey());
                    got += (long) k * e.getKey();
                    s.shrink(k);
                }
            }
        }
        if (got > n) {
            MetroChips.add(l, p.getUUID(), (int) (got - n));
        }
        return (int) Math.min(got, n);
    }

    /** So much in pieces, the largest first. */
    static void hand(ServerPlayer p, int n) {
        for (int i = WORTH.length - 1; i >= 0; i--) {
            int k = n / WORTH[i];
            n -= k * WORTH[i];
            while (k > 0) {
                int some = Math.min(64, k);
                MetroWorks.give(p, new ItemStack(ITEMS.get(WORTH[i]), some));
                k -= some;
            }
        }
    }

    /** They spring out of a machine, for the eye alone. */
    static void spill(ServerLevel l, Vec3 at, int won) {
        int n = (int) Math.min(40, 4 + Math.sqrt(won));
        l.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, icon(won).copyWithCount(1)), at.x, at.y, at.z, n, .2, .15, .2, .12);
    }

    /** In the city they go into one's account with a touch. */
    @Override
    public InteractionResultHolder<ItemStack> use(Level l, Player p, InteractionHand hand) {
        ItemStack s = p.getItemInHand(hand);
        if (Metro.at(l) != Metro.JACKPOT) {
            return InteractionResultHolder.pass(s);
        }
        if (p instanceof ServerPlayer q) {
            int n = worth(s);
            s.setCount(0);
            MetroChips.add(q.serverLevel(), q.getUUID(), n);
            q.serverLevel().playSound(null, q.blockPosition(), SoundEvents.CHAIN_PLACE, net.minecraft.sounds.SoundSource.PLAYERS, .8F, 1.6F);
            q.displayClientMessage(Component.literal("§e" + told(n) + " を口座に入れた　§7いま " + told(MetroChips.has(q.serverLevel(), q.getUUID()))), true);
        }
        return InteractionResultHolder.sidedSuccess(s, l.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack s, TooltipContext c, List<Component> l, TooltipFlag f) {
        l.add(Component.literal("§7不夜賭都の通貨。10クラウン＝金の延べ棒1本"));
        l.add(Component.literal("§8都で右クリック：口座に入れる　都の店と賭場では、このまま使える"));
        if (s.getCount() > 1) {
            l.add(Component.literal("§8あわせて " + told(worth(s))));
        }
    }
}
