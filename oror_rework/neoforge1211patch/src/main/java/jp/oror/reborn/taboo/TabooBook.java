package jp.oror.reborn.taboo;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/** (r113) 禁忌の書: for whoever will have the gods come (Judgment). Opened for two seconds under the sky, it fills the measure of one's sins at a stroke; half a minute later one of them is there. */
public final class TabooBook {
    public static Item BOOK;

    private TabooBook() {
    }

    static final class Book extends Item {
        Book(Properties p) {
            super(p);
        }

        @Override
        public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
            player.startUsingItem(hand);
            return InteractionResultHolder.consume(player.getItemInHand(hand));
        }

        @Override
        public int getUseDuration(ItemStack stack, LivingEntity who) {
            return 40;
        }

        @Override
        public UseAnim getUseAnimation(ItemStack stack) {
            return UseAnim.BOW;
        }

        @Override
        public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity who) {
            if (level instanceof ServerLevel l && who instanceof ServerPlayer p && open(l, p)) {
                stack.shrink(1);
            }
            return stack;
        }

        @Override
        public boolean isFoil(ItemStack stack) {
            return true;
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
            lines.add(Component.translatable("item.oror_supreme_bosses.taboo_book.desc1").withStyle(ChatFormatting.GRAY));
            lines.add(Component.translatable("item.oror_supreme_bosses.taboo_book.desc2").withStyle(ChatFormatting.DARK_RED));
            lines.add(Component.translatable("item.oror_supreme_bosses.taboo_book.desc3").withStyle(ChatFormatting.GOLD));
        }
    }

    /** True if it was opened: a god is on its way. */
    static boolean open(ServerLevel l, ServerPlayer p) {
        String no = p.isCreative() || p.isSpectator() ? "死なぬ者を、神は裁かない（サバイバルで開いてください）" : l.dimension() != Level.OVERWORLD ? "この空には、神の目が届かない（地上の世界で開いてください）"
            : Judgment.off(l) ? "神々は黙している（神罰は無効です）" : Judgment.now != null ? "いま、ほかの者が裁かれている" : null;
        if (no != null) {
            p.displayClientMessage(Component.literal("§7" + no), true);
            return false;
        }
        l.playSound(null, p.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.5F, 0.5F);
        l.playSound(null, p.blockPosition(), SoundEvents.ENDER_EYE_DEATH, SoundSource.PLAYERS, 1.5F, 0.5F);
        l.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, p.getX(), p.getY(0.7), p.getZ(), 40, 0.4, 0.4, 0.4, 0.06);
        Taboo.add(p, Taboo.Sin.TOME, Taboo.Sin.TOME.weight);
        return Judgment.begin(l, p, null, 600) != null;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    public static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent event) {
            event.register(Registries.ITEM, helper -> {
                BOOK = new Book(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC));
                helper.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "taboo_book"), BOOK);
            });
        }

        @SubscribeEvent
        public static void tab(BuildCreativeModeTabContentsEvent event) {
            if (BOOK != null && (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES
                || event.getTabKey().location().equals(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "supreme_entities")))) {
                event.accept(BOOK);
            }
        }
    }
}
