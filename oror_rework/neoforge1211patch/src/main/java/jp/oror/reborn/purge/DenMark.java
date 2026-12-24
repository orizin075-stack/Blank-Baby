package jp.oror.reborn.purge;

import java.util.List;
import jp.oror.reborn.king.RebelPact;
import jp.oror.reborn.people.PersonEntity;
import jp.oror.reborn.royal.RoyalMob;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * (r113, the user: "プレイヤーが実装した特殊アイテムでマーキングして衛兵なんかの村人に渡すと特殊イベント村人襲撃が起こるように") 討伐の標: held up before a place of the raiders' (in
 * it, or seen from afar) it takes that place's bearing; given to a guard or any of the villagers, it calls the kingdom out against it (Purge).
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class DenMark {
    public static Item MARK;
    private static final String KEY = "OrorDen";

    private DenMark() {
    }

    static final class Mark extends Item {
        Mark(Properties p) {
            super(p);
        }

        @Override
        public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
            player.startUsingItem(hand);
            return InteractionResultHolder.consume(player.getItemInHand(hand));
        }

        @Override
        public int getUseDuration(ItemStack stack, LivingEntity who) {
            return 30;
        }

        @Override
        public UseAnim getUseAnimation(ItemStack stack) {
            return UseAnim.BOW;
        }

        @Override
        public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity who) {
            if (level instanceof ServerLevel l && who instanceof ServerPlayer p) {
                mark(l, p, stack);
            }
            return stack;
        }

        @Override
        public boolean isFoil(ItemStack stack) {
            CustomData d = stack.get(DataComponents.CUSTOM_DATA);
            return d != null && d.contains(KEY) || super.isFoil(stack);
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
            Den d = target(stack);
            if (d == null) {
                lines.add(Component.translatable("item.oror_supreme_bosses.den_mark.desc1").withStyle(ChatFormatting.GRAY));
                lines.add(Component.translatable("item.oror_supreme_bosses.den_mark.desc2").withStyle(ChatFormatting.GRAY));
            } else {
                lines.add(Component.translatable("item.oror_supreme_bosses.den_mark.target", d.name(), d.center().getX(), d.center().getZ()).withStyle(ChatFormatting.RED));
                lines.add(Component.translatable("item.oror_supreme_bosses.den_mark.give").withStyle(ChatFormatting.GOLD));
            }
            lines.add(Component.translatable("item.oror_supreme_bosses.den_mark.desc3").withStyle(ChatFormatting.DARK_RED));
        }
    }

    static Den target(ItemStack s) {
        CustomData d = s.get(DataComponents.CUSTOM_DATA);
        return d == null || !d.contains(KEY) ? null : Den.load(d.copyTag().getCompound(KEY));
    }

    /** Takes the bearing of the raiders' place one stands in, or looks at. */
    static Den mark(ServerLevel l, ServerPlayer p, ItemStack stack) {
        Den d = Den.find(l, p.blockPosition());
        if (d == null) {
            HitResult h = p.pick(144, 1F, false);
            if (h instanceof BlockHitResult b && h.getType() == HitResult.Type.BLOCK && l.isLoaded(b.getBlockPos())) {
                d = Den.find(l, b.getBlockPos());
            }
        }
        if (d == null) {
            p.displayClientMessage(Component.literal("§7ここにも、見えている先にも、襲撃者の拠点はないようだ"), true);
            return null;
        }
        CompoundTag t = new CompoundTag();
        t.put(KEY, d.save());
        stack.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
        p.displayClientMessage(Component.literal("§c【標】" + d.name() + "に印を付けた。§6衛兵か村人に渡せば、討伐軍が動く"), true);
        l.playSound(null, p.blockPosition(), SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT, SoundSource.PLAYERS, 1F, 0.8F);
        l.playSound(null, p.blockPosition(), SoundEvents.SPYGLASS_USE, SoundSource.PLAYERS, 1F, 1F);
        return d;
    }

    /** Whoever of the kingdom's side takes such a thing: guards and the court, villagers, the people of the realm. */
    static boolean takes(Entity e) {
        return e instanceof RoyalMob || e instanceof Villager v && !v.isBaby() || e instanceof PersonEntity;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void given(PlayerInteractEvent.EntityInteract e) {
        ItemStack s = e.getItemStack();
        if (MARK == null || !s.is(MARK) || !takes(e.getTarget()) && !(e.getTarget() instanceof Raider)) {
            return;
        }
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.sidedSuccess(e.getLevel().isClientSide));
        if (e.getLevel() instanceof ServerLevel l && e.getEntity() instanceof ServerPlayer p) {
            hand(l, p, (LivingEntity) e.getTarget(), s);
        }
    }

    /** True if the kingdom marches. */
    static boolean hand(ServerLevel l, ServerPlayer p, LivingEntity to, ItemStack s) {
        String who = to.getName().getString();
        if (to instanceof Raider) {
            p.sendSystemMessage(Component.literal(who + "：……王国の標だと？　どこで手に入れた。そんなものを衛兵に渡してみろ、戦車とヘリが来るぞ").withStyle(ChatFormatting.DARK_GRAY));
            return false;
        }
        Den d = target(s);
        if (d == null) {
            p.sendSystemMessage(Component.literal(who + "：まだ何も記されていませんね。襲撃者の村や砦で掲げて、場所を写してきてください").withStyle(ChatFormatting.GRAY));
            return false;
        }
        if (RebelPact.friend(p)) {
            p.sendSystemMessage(Component.literal(who + "：王の敵の言葉など信じられるか！").withStyle(ChatFormatting.RED));
            return false;
        }
        String no = Purge.refuse(l, d);
        if (no != null) {
            p.sendSystemMessage(Component.literal(who + "：" + no).withStyle(ChatFormatting.YELLOW));
            return false;
        }
        double far = Math.sqrt(p.blockPosition().distSqr(d.center()));
        Purge.order(l, d, to.blockPosition(), p, (int) Math.max(1200, Math.min(3600, far * 2)));
        if (!p.getAbilities().instabuild) {
            s.shrink(1);
        }
        p.sendSystemMessage(Component.literal(who + "：" + d.name() + "……！　よくぞ突き止めてくれました。全軍に伝えます。§c戦車もヘリも出せ、一人も逃がすな！").withStyle(ChatFormatting.GOLD));
        l.playSound(null, to.blockPosition(), SoundEvents.RAID_HORN.value(), SoundSource.NEUTRAL, 32F, 1F);
        l.sendParticles(ParticleTypes.HAPPY_VILLAGER, to.getX(), to.getY(0.8), to.getZ(), 12, .5, .5, .5, 0);
        return true;
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    public static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent event) {
            event.register(Registries.ITEM, helper -> {
                MARK = new Mark(new Item.Properties().stacksTo(1).rarity(Rarity.RARE));
                helper.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "den_mark"), MARK);
            });
        }

        @SubscribeEvent
        public static void tab(BuildCreativeModeTabContentsEvent event) {
            if (MARK != null && (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES
                || event.getTabKey().location().equals(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "supreme_entities")))) {
                event.accept(MARK);
            }
        }
    }
}
