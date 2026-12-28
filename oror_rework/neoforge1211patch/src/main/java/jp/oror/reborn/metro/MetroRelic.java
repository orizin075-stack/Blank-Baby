package jp.oror.reborn.metro;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.IronGolem;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Equipable;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

/** (r118, chapter 9) What the twenty-four taboos leave to who has got through them: blades for the hand, things for the other hand, for the head and the breast, and tools; each does one thing no other does. */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public class MetroRelic extends Item {
    enum Kind { BLADE, OFF, HEAD, CHEST, TOOL }

    record Thing(String id, Kind kind, double blow, double pace, String says) {
    }

    static final Map<String, Thing> THINGS = new LinkedHashMap<>();
    public static final Map<String, Item> ITEMS = new LinkedHashMap<>();

    static {
        thing("em01", Kind.TOOL, 0, 0, "右クリック：前へ12ブロック跳び、通り道を斬る（1秒ごと）");
        thing("em02", Kind.TOOL, 0, 0, "しゃがんで右クリック：場所を覚える　右クリック：世界をこえて帰る（10秒ごと）");
        thing("em03", Kind.OFF, 0, 0, "左手に持つ：近接の一撃の30％ぶんが、守りをすり抜けてさらに入る");
        thing("eg01", Kind.BLADE, 42, .75, "右クリック：周囲を薙ぎ払う衝撃（3秒ごと）");
        thing("eg02", Kind.OFF, 0, 0, "左手に持つ：受けた傷の半分を、次の一撃に乗せる");
        thing("eg03", Kind.OFF, 0, 0, "左手に持つ：足が25％、振りが30％速くなる");
        thing("ek01", Kind.HEAD, 0, 0, "頭に：防具＋20、攻撃＋7。終焉の兵は、あなたに剣を向けない");
        thing("ek02", Kind.OFF, 0, 0, "左手に持つ：防具＋12、防具強度＋8、よろめかない");
        thing("ek03", Kind.BLADE, 26, 1.8, "右クリック：見ている先へ転移して斬る（2秒ごと）　振ると剣圧が飛ぶ");
        thing("pm01", Kind.OFF, 0, 0, "左手に持つ：炎と溶岩の傷が、そのまま命になる");
        thing("pm02", Kind.TOOL, 0, 0, "持っているだけ：倒れるとき、半分の命で立ち上がる（10分ごと）");
        thing("pm03", Kind.BLADE, 30, .9, "打った所から炎が噴き上がり、まわりの敵も焼く");
        thing("pg01", Kind.BLADE, 64, .45, "いちばん重い一撃。盾を砕き、敵を吹き飛ばす");
        thing("pg02", Kind.OFF, 0, 0, "左手に持つ：金の林檎を食べると、効き目が倍になる");
        thing("pg03", Kind.OFF, 0, 0, "左手に持つ：命が減るほど強くなる（最大3倍）");
        thing("pk01", Kind.TOOL, 0, 0, "右クリック：金の延べ棒を8本。尽きることはない（5秒ごと）");
        thing("pk02", Kind.OFF, 0, 0, "左手に持つ：まわり16ブロックの仲間に、力と守りと速さを与える");
        thing("pk03", Kind.CHEST, 0, 0, "胴に：受ける傷が八割減り、三割を打ち返す");
        thing("gk01", Kind.TOOL, 0, 0, "持っているだけ：村人や商人の品が、いつも最安値（1個ぶん）");
        thing("gk02", Kind.TOOL, 0, 0, "右クリック：一日に一度、不夜賭都の上がりを受け取る（金の延べ棒64本）");
        thing("gk03", Kind.HEAD, 0, 0, "頭に：見ている相手の命と、出そうとしている技が分かる");
        thing("mg01", Kind.TOOL, 0, 0, "右クリック：強い力を一つ、運まかせで授かる（1分ごと）");
        thing("mg02", Kind.TOOL, 0, 0, "右クリック：一日に三度、次の賭けの出目を当たりに変える");
        thing("mg03", Kind.HEAD, 0, 0, "頭に：近接の一撃に2％、相手を一息に倒す（大物には命の3％）");
    }

    private static void thing(String id, Kind k, double blow, double pace, String says) {
        THINGS.put(id, new Thing(id, k, blow, pace, says));
    }

    final Thing thing;

    MetroRelic(Thing t, Properties p) {
        super(p);
        this.thing = t;
    }

    /** What goes on the head or the breast. */
    static final class Worn extends MetroRelic implements Equipable {
        Worn(Thing t, Properties p) {
            super(t, p);
        }

        @Override
        public EquipmentSlot getEquipmentSlot() {
            return this.thing.kind == Kind.HEAD ? EquipmentSlot.HEAD : EquipmentSlot.CHEST;
        }

        @Override
        public InteractionResultHolder<ItemStack> use(Level l, Player p, InteractionHand h) {
            return this.swapWithEquipmentSlot(this, l, p, h);
        }
    }

    private static ResourceLocation rl(String s) {
        return ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", s);
    }

    private static Item make(Thing t) {
        ItemAttributeModifiers.Builder a = ItemAttributeModifiers.builder();
        EquipmentSlotGroup g = switch (t.kind) {
            case HEAD -> EquipmentSlotGroup.HEAD;
            case CHEST -> EquipmentSlotGroup.CHEST;
            case OFF -> EquipmentSlotGroup.OFFHAND;
            default -> EquipmentSlotGroup.MAINHAND;
        };
        if (t.kind == Kind.BLADE) {
            a.add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID, t.blow - 1, AttributeModifier.Operation.ADD_VALUE), g);
            a.add(Attributes.ATTACK_SPEED, new AttributeModifier(Item.BASE_ATTACK_SPEED_ID, t.pace - 4, AttributeModifier.Operation.ADD_VALUE), g);
        }
        switch (t.id) {
            case "eg03" -> {
                more(a, Attributes.MOVEMENT_SPEED, t, .25, true, g);
                more(a, Attributes.ATTACK_SPEED, t, .3, true, g);
            }
            case "ek01" -> {
                more(a, Attributes.ARMOR, t, 20, false, g);
                more(a, Attributes.ATTACK_DAMAGE, t, 7, false, g);
            }
            case "ek02" -> {
                more(a, Attributes.ARMOR, t, 12, false, g);
                more(a, Attributes.ARMOR_TOUGHNESS, t, 8, false, g);
                more(a, Attributes.KNOCKBACK_RESISTANCE, t, 1, false, g);
            }
            case "pk03" -> more(a, Attributes.ARMOR, t, 10, false, g);
            case "gk03" -> more(a, Attributes.ARMOR, t, 3, false, g);
            case "mg03" -> more(a, Attributes.LUCK, t, 3, false, g);
            default -> {
            }
        }
        Properties p = new Properties().stacksTo(1).fireResistant().rarity(Rarity.EPIC).attributes(a.build());
        return t.kind == Kind.HEAD || t.kind == Kind.CHEST ? new Worn(t, p) : new MetroRelic(t, p);
    }

    private static void more(ItemAttributeModifiers.Builder a, Holder<Attribute> w, Thing t, double by, boolean part, EquipmentSlotGroup g) {
        a.add(w, new AttributeModifier(rl("taboo_" + t.id), by, part ? AttributeModifier.Operation.ADD_MULTIPLIED_BASE : AttributeModifier.Operation.ADD_VALUE), g);
    }

    @EventBusSubscriber(modid = "oror_supreme_bosses", bus = EventBusSubscriber.Bus.MOD)
    static final class Registry {
        private Registry() {
        }

        @SubscribeEvent
        public static void register(RegisterEvent e) {
            e.register(Registries.ITEM, h -> THINGS.values().forEach(t -> {
                Item i = make(t);
                ITEMS.put(t.id, i);
                h.register(rl("taboo_" + t.id), i);
            }));
        }

        @SubscribeEvent
        public static void tab(BuildCreativeModeTabContentsEvent e) {
            if (e.getTabKey().location().equals(rl("supreme_relics"))) {
                ITEMS.values().forEach(e::accept);
            }
        }
    }

    @Override
    public void appendHoverText(ItemStack s, TooltipContext c, List<Component> l, TooltipFlag f) {
        l.add(Component.literal("§7" + this.thing.says));
        MetroTaboo.Rule r = MetroTaboo.ALL.get(this.thing.id);
        l.add(Component.literal("§8禁忌《" + r.act() + "》を越えた証"));
    }

    @Override
    public boolean isFoil(ItemStack s) {
        return true;
    }

    // ---- in the hand

    static boolean has(LivingEntity p, String id) {
        return p != null && (p.getOffhandItem().is(ITEMS.get(id)) || p.getMainHandItem().is(ITEMS.get(id)));
    }

    private static boolean wears(LivingEntity p, String id) {
        return p != null && p.getItemBySlot(id.equals("pk03") ? EquipmentSlot.CHEST : EquipmentSlot.HEAD).is(ITEMS.get(id));
    }

    static ItemStack carried(Player p, String id) {
        Item i = ITEMS.get(id);
        for (ItemStack s : p.getInventory().items) {
            if (s.is(i)) {
                return s;
            }
        }
        return p.getOffhandItem().is(i) ? p.getOffhandItem() : ItemStack.EMPTY;
    }

    private static CompoundTag data(ItemStack s) {
        return s.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
    }

    private static final Map<UUID, Float> STORED = new HashMap<>();

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player pl, InteractionHand hand) {
        ItemStack s = pl.getItemInHand(hand);
        if (this.thing.kind == Kind.OFF) {
            return InteractionResultHolder.pass(s);
        }
        if (!(level instanceof ServerLevel l) || !(pl instanceof ServerPlayer p)) {
            return InteractionResultHolder.sidedSuccess(s, level.isClientSide);
        }
        long now = l.getGameTime(), day = l.getServer().overworld().getDayTime() / 24000;
        CompoundTag d = data(s);
        switch (this.thing.id) {
            case "em01" -> {
                cut(l, p, leap(l, p, 12), 24);
                p.getCooldowns().addCooldown(this, 20);
            }
            case "ek03" -> {
                cut(l, p, leap(l, p, 22), 34);
                p.getCooldowns().addCooldown(this, 40);
            }
            case "em02" -> compass(l, p, s, d);
            case "eg01" -> {
                for (LivingEntity t : near(l, p, 6)) {
                    t.invulnerableTime = 0;
                    t.hurt(l.damageSources().playerAttack(p), 36);
                    t.knockback(1.4, p.getX() - t.getX(), p.getZ() - t.getZ());
                }
                l.sendParticles(ParticleTypes.SWEEP_ATTACK, p.getX(), p.getY() + 1, p.getZ(), 24, 3.5, .4, 3.5, 0);
                l.playSound(null, p.blockPosition(), SoundEvents.PLAYER_ATTACK_KNOCKBACK, SoundSource.PLAYERS, 2F, .5F);
                p.getCooldowns().addCooldown(this, 60);
            }
            case "pk01" -> {
                give(p, new ItemStack(Items.GOLD_INGOT, 8));
                l.playSound(null, p.blockPosition(), SoundEvents.CHAIN_PLACE, SoundSource.PLAYERS, 1F, 1.6F);
                p.getCooldowns().addCooldown(this, 100);
            }
            case "gk02" -> {
                if (d.getLong("Day") == day + 1) {
                    p.displayClientMessage(Component.literal("§7今日の上がりは、もう受け取った"), true);
                } else {
                    d.putLong("Day", day + 1);
                    s.set(DataComponents.CUSTOM_DATA, CustomData.of(d));
                    give(p, new ItemStack(Items.GOLD_INGOT, 64));
                    p.displayClientMessage(Component.literal("§6今日の上がりを受け取った"), true);
                }
            }
            case "mg01" -> {
                List<Holder<MobEffect>> q = List.of(MobEffects.DAMAGE_BOOST, MobEffects.DAMAGE_RESISTANCE, MobEffects.REGENERATION, MobEffects.MOVEMENT_SPEED, MobEffects.ABSORPTION, MobEffects.DIG_SPEED);
                MobEffectInstance e = new MobEffectInstance(q.get(p.getRandom().nextInt(q.size())), 900, 2 + p.getRandom().nextInt(2));
                p.addEffect(e);
                l.sendParticles(ParticleTypes.WITCH, p.getX(), p.getY() + 1, p.getZ(), 40, .5, .8, .5, .1);
                l.playSound(null, p.blockPosition(), SoundEvents.WITCH_DRINK, SoundSource.PLAYERS, 1.2F, .7F);
                p.getCooldowns().addCooldown(this, 1200);
            }
            case "mg02" -> {
                int n = d.getLong("Day") == day + 1 ? d.getInt("Left") : 3;
                if (n <= 0) {
                    p.displayClientMessage(Component.literal("§7今日はもう、運命は動かない"), true);
                } else if (p.getTags().contains(LUCKY)) {
                    p.displayClientMessage(Component.literal("§d次の賭けは、もう決まっている"), true);
                } else {
                    d.putLong("Day", day + 1);
                    d.putInt("Left", n - 1);
                    s.set(DataComponents.CUSTOM_DATA, CustomData.of(d));
                    p.addTag(LUCKY);
                    p.displayClientMessage(Component.literal("§d賽を握った――次の賭けは当たる（今日はあと" + (n - 1) + "回）"), true);
                }
            }
            default -> {
                return InteractionResultHolder.pass(s);
            }
        }
        return InteractionResultHolder.success(s);
    }

    /** Whose next stake is certain to win (the crooked dice). */
    static final String LUCKY = "oror_metro_lucky";

    static boolean lucky(Player p) {
        return p.removeTag(LUCKY);
    }

    private static void give(ServerPlayer p, ItemStack s) {
        if (!p.getInventory().add(s)) {
            p.drop(s, false);
        }
    }

    private static List<LivingEntity> near(ServerLevel l, Player p, double r) {
        return l.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(r), t -> foe(p, t) && t.distanceToSqr(p) < r * r);
    }

    private static boolean foe(Player p, LivingEntity t) {
        return t != p && t.isAlive() && !p.isAlliedTo(t) && !(t instanceof TamableAnimal a && a.isOwnedBy(p)) && !(t instanceof AbstractVillager) && (!(t instanceof Player q) || p.canHarmPlayer(q));
    }

    /** As far that way as there is room to stand. */
    private static Vec3 leap(ServerLevel l, ServerPlayer p, double far) {
        Vec3 from = p.position(), v = p.getLookAngle(), to = from;
        for (double d = .5; d <= far; d += .5) {
            Vec3 q = from.add(v.scale(d));
            if (!l.noCollision(p, p.getDimensions(p.getPose()).makeBoundingBox(q))) {
                break;
            }
            to = q;
        }
        p.teleportTo(to.x, to.y, to.z);
        p.fallDistance = 0;
        l.playSound(null, p.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 1F, 1.3F);
        return from;
    }

    private static void cut(ServerLevel l, ServerPlayer p, Vec3 from, float a) {
        Vec3 to = p.position(), v = to.subtract(from);
        for (int i = 0; i <= 24; i++) {
            Vec3 q = from.add(v.scale(i / 24.0));
            l.sendParticles(ParticleTypes.REVERSE_PORTAL, q.x, q.y + 1, q.z, 3, .1, .5, .1, .01);
            if (i % 4 == 0) {
                l.sendParticles(ParticleTypes.SWEEP_ATTACK, q.x, q.y + 1, q.z, 1, 0, 0, 0, 0);
            }
        }
        for (LivingEntity t : l.getEntitiesOfClass(LivingEntity.class, new AABB(from, to).inflate(2), t -> foe(p, t))) {
            if (t.getBoundingBox().inflate(1.3).clip(from.add(0, 1, 0), to.add(0, 1, 0)).isPresent() || t.distanceToSqr(p) < 4) {
                t.hurt(l.damageSources().playerAttack(p), a);
            }
        }
    }

    private void compass(ServerLevel l, ServerPlayer p, ItemStack s, CompoundTag d) {
        if (p.isShiftKeyDown()) {
            d.putString("World", l.dimension().location().toString());
            d.putLong("At", p.blockPosition().asLong());
            s.set(DataComponents.CUSTOM_DATA, CustomData.of(d));
            p.displayClientMessage(Component.literal("§b羅針盤が、この場所を覚えた"), true);
            return;
        }
        if (MetroTaboo.FIGHTS.values().stream().anyMatch(f -> f.l == l && f.b.distanceToSqr(p) < 150 * 150)) {
            p.displayClientMessage(Component.literal("§7禁忌の場では、針が定まらない"), true);
            return;
        }
        ResourceLocation w = d.contains("World") ? ResourceLocation.tryParse(d.getString("World")) : null;
        ServerLevel to = w == null ? null : l.getServer().getLevel(ResourceKey.create(Registries.DIMENSION, w));
        if (to == null) {
            p.displayClientMessage(Component.literal("§7まだ場所を覚えていない（しゃがんで右クリック）"), true);
            return;
        }
        BlockPos at = BlockPos.of(d.getLong("At"));
        p.teleportTo(to, at.getX() + .5, at.getY() + .1, at.getZ() + .5, p.getYRot(), p.getXRot());
        p.fallDistance = 0;
        to.playSound(null, at, SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1F, 1.5F);
        p.getCooldowns().addCooldown(this, 200);
    }

    // ---- what they do by themselves

    @SubscribeEvent
    public static void struck(LivingIncomingDamageEvent e) {
        LivingEntity v = e.getEntity();
        if (v.level().isClientSide || ITEMS.isEmpty()) {
            return;
        }
        if (v instanceof Player p) {
            if (e.getSource().is(DamageTypeTags.IS_FIRE) && has(p, "pm01")) {
                e.setCanceled(true);
                p.heal(e.getAmount());
                return;
            }
            if (wears(p, "pk03")) {
                e.setAmount(e.getAmount() * .2F);
            }
        }
        if (e.getSource().getDirectEntity() instanceof Player p && e.getSource().getEntity() == p) {
            float a = e.getAmount();
            if (has(p, "pg03")) {
                a *= 1 + 2 * (1 - p.getHealth() / p.getMaxHealth());
            }
            if (has(p, "eg02")) {
                Float s = STORED.remove(p.getUUID());
                a += s == null ? 0 : s;
            }
            if (has(p, "em03")) {                                       // what armour takes from it is given on top
                a += Math.min(200, a * .3F) * (1 + v.getArmorValue() / 25F);
            }
            e.setAmount(a);
        }
    }

    @SubscribeEvent
    public static void hurt(LivingDamageEvent.Post e) {
        LivingEntity v = e.getEntity();
        if (!(v.level() instanceof ServerLevel l) || ITEMS.isEmpty()) {
            return;
        }
        if (v instanceof Player p) {
            if (has(p, "eg02")) {
                STORED.merge(p.getUUID(), Math.min(400, e.getNewDamage() * .5F), (a, b) -> Math.min(400, a + b));
            }
            if (wears(p, "pk03") && e.getSource().getEntity() instanceof LivingEntity a && a != p && !e.getSource().is(net.minecraft.world.damagesource.DamageTypes.THORNS)) {
                a.hurt(l.damageSources().thorns(p), Math.min(400, e.getNewDamage() * 1.5F));
            }
        }
        if (!(e.getSource().getDirectEntity() instanceof ServerPlayer p) || e.getSource().getEntity() != p || p == v || BUSY) {
            return;
        }
        ItemStack s = p.getMainHandItem();
        BUSY = true;
        try {
            if (s.is(ITEMS.get("pm03"))) {
                l.sendParticles(ParticleTypes.LAVA, v.getX(), v.getY() + .5, v.getZ(), 14, .8, .3, .8, 0);
                l.sendParticles(ParticleTypes.FLAME, v.getX(), v.getY() + .3, v.getZ(), 30, .6, .2, .6, .12);
                v.igniteForSeconds(5);
                for (LivingEntity t : l.getEntitiesOfClass(LivingEntity.class, v.getBoundingBox().inflate(3), t -> t != v && foe(p, t))) {
                    t.hurt(l.damageSources().playerAttack(p), 14);
                    t.igniteForSeconds(4);
                }
            } else if (s.is(ITEMS.get("pg01"))) {
                if (v instanceof Player q && q.isBlocking()) {
                    q.disableShield();
                }
                v.knockback(2.2, p.getX() - v.getX(), p.getZ() - v.getZ());
                l.sendParticles(ParticleTypes.EXPLOSION, v.getX(), v.getY() + .6, v.getZ(), 2, .4, .2, .4, 0);
                l.playSound(null, v.blockPosition(), SoundEvents.MACE_SMASH_GROUND_HEAVY, SoundSource.PLAYERS, 1.4F, .7F);
            }
            if (wears(p, "mg03") && v.isAlive() && p.getRandom().nextFloat() < .02F) {
                boolean great = v.getMaxHealth() > 400 || v instanceof Player;
                v.invulnerableTime = 0;
                v.hurt(l.damageSources().indirectMagic(p, p), great ? v.getMaxHealth() * .03F : v.getMaxHealth() * 20);
                l.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, v.getX(), v.getY() + 1, v.getZ(), 30, .4, .8, .4, .4);
                p.displayClientMessage(Component.literal("§d７　７　７"), true);
            }
        } finally {
            BUSY = false;
        }
    }

    private static boolean BUSY;

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void dying(LivingDeathEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || e.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY) || ITEMS.isEmpty()) {
            return;
        }
        ItemStack s = carried(p, "pm02");
        if (s.isEmpty() || p.getCooldowns().isOnCooldown(s.getItem())) {
            return;
        }
        e.setCanceled(true);
        p.setHealth(p.getMaxHealth() / 2);
        p.removeAllEffects();
        p.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 400, 0));
        p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 2));
        p.getCooldowns().addCooldown(s.getItem(), 12000);
        p.serverLevel().sendParticles(ParticleTypes.FLAME, p.getX(), p.getY() + 1, p.getZ(), 90, .4, .9, .4, .12);
        p.serverLevel().playSound(null, p.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 1F, .8F);
    }

    @SubscribeEvent
    public static void eaten(LivingEntityUseItemEvent.Finish e) {
        if (e.getEntity() instanceof ServerPlayer p && has(p, "pg02") && (e.getItem().is(Items.GOLDEN_APPLE) || e.getItem().is(Items.ENCHANTED_GOLDEN_APPLE))) {
            boolean great = e.getItem().is(Items.ENCHANTED_GOLDEN_APPLE);
            p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, great ? 4800 : 4800, great ? 7 : 1));
            p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, great ? 800 : 200, 2));
        }
    }

    /** The master's chip: whoever trades asks him for one piece only. */
    @SubscribeEvent
    public static void trades(PlayerInteractEvent.EntityInteract e) {
        if (e.getEntity() instanceof ServerPlayer p && e.getTarget() instanceof AbstractVillager v && !carried(p, "gk01").isEmpty()) {
            v.getOffers().forEach(o -> o.setSpecialPriceDiff(-Math.max(0, o.getBaseCostA().getCount() - 1)));
        }
    }

    @SubscribeEvent
    public static void tick(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || p.tickCount % 5 != 0 || ITEMS.isEmpty()) {
            return;
        }
        ServerLevel l = p.serverLevel();
        if (p.tickCount % 40 == 0 && has(p, "pk02")) {
            for (LivingEntity t : l.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(16), t -> t == p || t instanceof Player || t instanceof IronGolem || t instanceof TamableAnimal a && a.isOwnedBy(p) || t instanceof AbstractVillager)) {
                t.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 100, 1, true, false));
                t.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 1, true, false));
                t.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 100, 0, true, false));
            }
        }
        if (wears(p, "gk03") && p.tickCount % 10 == 0) {
            Vec3 a = p.getEyePosition(), b = a.add(p.getLookAngle().scale(48));
            net.minecraft.world.phys.EntityHitResult h = net.minecraft.world.entity.projectile.ProjectileUtil.getEntityHitResult(l, p, a, b, p.getBoundingBox().expandTowards(p.getLookAngle().scale(48)).inflate(1), q -> q instanceof LivingEntity && q.isAlive() && !q.isSpectator());
            if (h != null && h.getEntity() instanceof LivingEntity t) {
                jp.oror.reborn.waza.WazaEngine.Cast c = t instanceof Mob m ? jp.oror.reborn.waza.WazaEngine.current(m) : null;
                p.displayClientMessage(Component.literal("§e" + t.getDisplayName().getString() + " §f" + (int) t.getHealth() + "/" + (int) t.getMaxHealth() + (c == null ? "" : " §d→ " + c.w.name())), true);
            }
        }
    }

    /** The dawn sword's wind: from a full swing, straight on. */
    @SubscribeEvent
    public static void swung(net.neoforged.neoforge.event.entity.player.AttackEntityEvent e) {
        if (e.getEntity() instanceof ServerPlayer p && p.getMainHandItem().is(ITEMS.get("ek03")) && p.getAttackStrengthScale(.5F) > .9F) {
            ServerLevel l = p.serverLevel();
            Vec3 a = p.getEyePosition(), v = p.getLookAngle();
            for (int i = 2; i < 18; i++) {
                Vec3 q = a.add(v.scale(i));
                l.sendParticles(ParticleTypes.SWEEP_ATTACK, q.x, q.y - .3, q.z, 1, 0, 0, 0, 0);
            }
            Vec3 b = a.add(v.scale(18));
            for (LivingEntity t : l.getEntitiesOfClass(LivingEntity.class, new AABB(a, b).inflate(1), t -> t != e.getTarget() && foe(p, t))) {
                if (t.getBoundingBox().inflate(.6).clip(a, b).isPresent()) {
                    t.hurt(l.damageSources().indirectMagic(p, p), 14);
                }
            }
        }
    }
}
