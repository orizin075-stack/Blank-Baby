package jp.oror.reborn.royal;

import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * (052) A kingdom guard's three weapons, and which one is in his hand. He used to carry nothing but his electric gun
 * (RoyalGuns), even with an enemy at his throat or out of its reach. Now he carries a sword and shield, a bow and a
 * pistol (Superb Warfare's Glock 17; the electric gun without it), and changes to the one the moment needs, taking half
 * a second over it:
 * <ul>
 * <li>an enemy within four blocks (and not far above or below): the sword and shield, and the royals' guard;</li>
 * <li>an enemy in sight within fifteen blocks: the pistol, kept at seven to fourteen blocks;</li>
 * <li>(059e) farther, in sight, within sixty-four blocks (or flying high): a rifle (Superb Warfare's M4), kept at twelve
 * to forty-eight blocks;</li>
 * <li>out of sight, or with no Superb Warfare: the bow, drawn for a second and loosed with the drop allowed for, kept at
 * eight to twenty-eight blocks.</li>
 * </ul>
 * With no enemy, the pistol in hand (059e: the sword and shield before; with no Superb Warfare, still them). A guard under the war's charge order keeps closing in whatever he holds; a
 * guard aboard a machine (a tank, an aircraft, a gun post) is left to it, with his guns as before.
 */
public final class RoyalArmory {
    enum Arm {
        MELEE, GUN, RIFLE, BOW
    }

    static final class State {
        Arm arm;
        int swap, draw, bowDelay, gunUntil = -1;
        /** An imperial guard's or a bodyguard's own sword and what he has in the other hand. */
        ItemStack sword, off;
    }

    private static final Map<RoyalMob, State> STATES = new WeakHashMap<>();
    private static Item pistol, rifle;
    private static boolean looked, lookedRifle;

    private RoyalArmory() {
    }

    /** The pistol the guards carry (null without Superb Warfare). */
    static Item pistol() {
        if (!looked) {
            looked = true;
            for (String id : new String[]{"superbwarfare:glock_17", "superbwarfare:taser"}) {
                Item item = BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
                if (item instanceof com.atsuishio.superbwarfare.item.gun.GunItem) {
                    pistol = item;
                    break;
                }
            }
        }
        return pistol;
    }

    /** (059e) The rifle the guards carry for the long shot (null without Superb Warfare: the bow then). */
    static Item rifle() {
        if (!lookedRifle) {
            lookedRifle = true;
            for (String id : new String[]{"superbwarfare:m_4", "superbwarfare:ak_47", "superbwarfare:hk_416", "superbwarfare:qbz_95", "superbwarfare:sks"}) {
                Item item = BuiltInRegistries.ITEM.get(ResourceLocation.parse(id));
                if (item instanceof com.atsuishio.superbwarfare.item.gun.GunItem) {
                    rifle = item;
                    break;
                }
            }
        }
        return rifle;
    }

    /** The arm a guard holds now (for the checks): melee, gun, rifle or bow; "" for a royal who is not a guard. */
    public static String arm(RoyalMob mob) {
        State s = STATES.get(mob);
        return s == null || s.arm == null ? "" : s.arm.name().toLowerCase(java.util.Locale.ROOT);
    }

    /**
     * A guard's tick, before his guns'. Returns null when this royal is not one of the guards (his guns go on as ever),
     * "" when he fights with the sword or the bow this tick (his guns stand aside), and the pistol's id when he fights
     * with it (his guns shoot it).
     */
    public static String tick(RoyalMob mob, RoyalGuns guns) {
        if (!mob.level().isClientSide && elite(mob)) {
            return elite(mob, guns);
        }
        if (mob.role() != RoyalRole.GUARD || mob.level().isClientSide) {
            return null;
        }
        State s = STATES.computeIfAbsent(mob, k -> new State());
        if (mob.isPassenger()) {
            // driving or crewing a machine (a tank, an aircraft, a gun post): his guns' own tick as ever, and his eyes
            // left to the machine (an aircraft goes where its pilot looks); he takes up his arms again on getting down
            s.arm = null;
            return null;
        }
        LivingEntity t = mob.getTarget();
        boolean fighting = t != null && t.isAlive() && mob.canAttack(t) && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
        Item gun = pistol();
        Item longGun = rifle();
        // (059e, the user: guards should carry guns) at rest the pistol, not the sword
        Arm want = gun != null ? Arm.GUN : Arm.MELEE;
        double d = 0;
        if (fighting) {
            d = mob.distanceTo(t);
            double dy = t.getY() - mob.getY();
            boolean sight = mob.getSensing().hasLineOfSight(t);
            boolean high = dy > 4 && !t.onGround();
            boolean close = d < (s.arm == Arm.MELEE ? 5.5 : 4.0) && Math.abs(dy) < 3;
            if (close) {
                want = Arm.MELEE;
            } else if (gun != null && sight && d <= (s.arm == Arm.GUN ? 18 : 15) && !(high && d > 10)) {
                want = Arm.GUN;
            } else if (longGun != null && sight && d <= (s.arm == Arm.RIFLE ? 72 : 64)) {
                // (059e) the rifle at range, and against what flies, in place of the bow
                want = Arm.RIFLE;
            } else {
                want = Arm.BOW;
            }
        }
        if (want != s.arm && s.swap <= 0) {
            equip(mob, guns, want, want == Arm.RIFLE ? longGun : gun);
            if (s.arm != null) {
                mob.level().playSound(null, mob.blockPosition(), SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.HOSTILE, 0.6F, 1.1F);
            }
            s.arm = want;
            s.swap = 10;
            s.draw = 0;
        }
        if (s.swap > 0) {
            s.swap--;
        }
        mob.setAggressive(fighting);
        if (fighting && mob.tickCount % 5 == 0 && s.arm != Arm.MELEE && !RoyalWarOrders.charging(mob)) {
            keep(mob, t, d, s.arm == Arm.GUN ? 7 : s.arm == Arm.RIFLE ? 12 : 8, s.arm == Arm.GUN ? 14 : s.arm == Arm.RIFLE ? 48 : 28);
        }
        if (s.arm == Arm.RIFLE) {
            // the rifle, shot by his guns as the pistol is (its reloads and rate of fire), out to 72 blocks
            // (RoyalGunsLoadoutMixin: his guns' guard range is 18). CI 21: through the armed mobs' gun use it never fired
            return s.swap > 4 || longGun == null ? "" : BuiltInRegistries.ITEM.getKey(longGun).toString();
        }
        if (s.arm == Arm.GUN) {
            // the half second of drawing the pistol, then his guns shoot it
            return s.swap > 4 || gun == null ? "" : BuiltInRegistries.ITEM.getKey(gun).toString();
        }
        if (s.arm == Arm.BOW && fighting && s.swap <= 0) {
            bow(mob, t, s);
        } else if (mob.isUsingItem() && s.arm != Arm.BOW) {
            mob.stopUsingItem();
        }
        return "";
    }

    private static final java.util.Map<RoyalRole, Item> ELITE = new java.util.EnumMap<>(RoyalRole.class);
    private static final String SWORD = "OrorOwnSword";

    /** (r113, the user: "近衛兵と側近にも銃") The imperial guards and the bodyguards: a gun of their own from the first, theirs whatever the country. */
    public static boolean elite(RoyalMob mob) {
        return (mob.role() == RoyalRole.IMPERIAL || mob.role() == RoyalRole.BODYGUARD) && eliteGun(mob.role()) != null;
    }

    /** A rifle for the imperial guards, a submachine gun for those who stand by the king; null without Superb Warfare. */
    static Item eliteGun(RoyalRole r) {
        if (!ELITE.containsKey(r)) {
            Item g = null;
            for (String id : r == RoyalRole.IMPERIAL ? new String[]{"hk_416", "m_4", "ak_47"} : new String[]{"vector", "mp_5", "m_4"}) {
                Item item = BuiltInRegistries.ITEM.get(ResourceLocation.parse("superbwarfare:" + id));
                if (item instanceof com.atsuishio.superbwarfare.item.gun.GunItem) {
                    g = item;
                    break;
                }
            }
            ELITE.put(r, g);
        }
        return ELITE.get(r);
    }

    /**
     * (then: "剣も使うし不利や強敵相手には使うよ") They are swordsmen still. Against a common foe the sword they had, as strong as it was, from the first step; the gun is for a strong one, and for when
     * things go against them: hurt, set upon by several, shot at from afar, or by one no sword reaches. Then they fire as they come on, and draw the sword at arm's length; badly hurt, they give ground and fire.
     */
    private static String elite(RoyalMob mob, RoyalGuns guns) {
        State s = STATES.computeIfAbsent(mob, k -> new State());
        ItemStack main = mob.getMainHandItem();
        boolean armed = main.getItem() instanceof com.atsuishio.superbwarfare.item.gun.GunItem;
        net.minecraft.nbt.CompoundTag d = mob.getPersistentData();
        if (s.sword == null) {
            if (!armed && !main.isEmpty()) {
                s.sword = main.copy();
                s.off = mob.getOffhandItem().copy();
                net.minecraft.nbt.CompoundTag k = new net.minecraft.nbt.CompoundTag();
                k.put("Main", s.sword.save(mob.registryAccess()));
                if (!s.off.isEmpty()) {
                    k.put("Off", s.off.save(mob.registryAccess()));
                }
                d.put(SWORD, k);
            } else if (d.contains(SWORD)) {                             // saved with the gun in his hand
                s.sword = ItemStack.parseOptional(mob.registryAccess(), d.getCompound(SWORD).getCompound("Main"));
                s.off = ItemStack.parseOptional(mob.registryAccess(), d.getCompound(SWORD).getCompound("Off"));
            } else if (mob.tickCount > 40) {
                s.sword = new ItemStack(Items.DIAMOND_SWORD);
                s.off = new ItemStack(Items.SHIELD);
            } else {
                return "";                                              // not dressed yet (RoyalMob.kit)
            }
        }
        if (mob.isPassenger()) {
            return "";
        }
        LivingEntity t = mob.getTarget();
        boolean fighting = t != null && t.isAlive() && mob.canAttack(t) && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
        double far = fighting ? mob.distanceTo(t) - t.getBbWidth() * 0.5 : 0, reach = mob.role() == RoyalRole.IMPERIAL ? 64 : 32;
        if (fighting && (mob.tickCount + mob.getId()) % 10 == 0) {
            if (strong(mob, t) || pressed(mob, t, far)) {
                s.gunUntil = mob.tickCount + 60;
            }
        }
        boolean gunning = fighting && mob.tickCount < s.gunUntil, spent = mob.getHealth() < mob.getMaxHealth() * 0.35F;
        double arms = spent ? 2.5 : s.arm == Arm.MELEE ? 6 : 4;
        Arm want = fighting && (!gunning || far < arms && Math.abs(t.getY() - mob.getY()) < 4) ? Arm.MELEE : Arm.RIFLE;
        if (gunning && spent && mob.tickCount % 5 == 0 && far < 10 && !RoyalWarOrders.charging(mob)) {
            keep(mob, t, far, 10, 10);
        }
        if (want != s.arm && s.swap <= 0) {
            if (want == Arm.MELEE) {
                mob.setItemSlot(EquipmentSlot.MAINHAND, s.sword.copy());
                mob.setItemSlot(EquipmentSlot.OFFHAND, s.off.copy());
            } else {
                mob.setItemSlot(EquipmentSlot.MAINHAND, guns.make(eliteGun(mob.role())));
                mob.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
            }
            if (s.arm != null) {
                mob.level().playSound(null, mob.blockPosition(), SoundEvents.ARMOR_EQUIP_NETHERITE.value(), SoundSource.HOSTILE, 0.6F, 1.1F);
            }
            s.arm = want;
            s.swap = 10;
        }
        if (s.swap > 0) {
            s.swap--;
        }
        return s.arm == Arm.RIFLE && s.swap <= 4 && fighting && far <= reach ? BuiltInRegistries.ITEM.getKey(eliteGun(mob.role())).toString() : "";
    }

    /** One no swordsman takes lightly: a god, a dragon, a lord of any kind, a man in a machine, a player in full armour, or whoever can take a great deal. */
    private static boolean strong(RoyalMob mob, LivingEntity t) {
        return t instanceof jp.oror.reborn.SupremeEntity || t instanceof RoyalMob || jp.oror.reborn.raid.WildFoe.dragon(t.getType()) || t.isPassenger() && !(t.getVehicle() instanceof LivingEntity)
            || t instanceof Player p && p.getArmorValue() >= 14 || t.getMaxHealth() >= 150 || t.getMaxHealth() >= mob.getMaxHealth() * 0.4F;
    }

    /** Whether it goes against him. */
    private static boolean pressed(RoyalMob mob, LivingEntity t, double far) {
        if (mob.getHealth() < mob.getMaxHealth() * 0.5F) {
            return true;
        }
        double dy = t.getY() - mob.getY();
        if (Math.abs(dy) > 4 && far > 5) {
            return true;                                                // on a wall, in the air: no sword reaches it
        }
        if (far > 10 && (t.getMainHandItem().getItem() instanceof net.minecraft.world.item.ProjectileWeaponItem || jp.oror.reborn.combat.Guns.held(t.getMainHandItem()))) {
            return true;                                                // it shoots, and he has the ground to cross
        }
        int at = 0;
        for (net.minecraft.world.entity.Mob m : mob.level().getEntitiesOfClass(net.minecraft.world.entity.Mob.class, mob.getBoundingBox().inflate(12, 5, 12), x -> x.isAlive() && x.getTarget() == mob)) {
            if (++at >= 3) {
                return true;
            }
        }
        return false;
    }

    private static void equip(RoyalMob mob, RoyalGuns guns, Arm arm, Item gun) {
        if (mob.isUsingItem()) {
            mob.stopUsingItem();
        }
        switch (arm) {
            case MELEE -> {
                mob.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.DIAMOND_SWORD));
                mob.setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Items.SHIELD));
            }
            case GUN, RIFLE -> {
                if (gun != null) {
                    mob.setItemSlot(EquipmentSlot.MAINHAND, guns.make(gun));
                }
                mob.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
            }
            case BOW -> {
                mob.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.BOW));
                mob.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
            }
        }
    }

    /** Keeps the guard between near and far of his enemy: backing off, standing to shoot, or closing in. */
    private static void keep(RoyalMob mob, LivingEntity t, double d, double near, double far) {
        if (d < near) {
            Vec3 away = mob.position().subtract(t.position()).multiply(1, 0, 1);
            away = away.lengthSqr() < 1.0E-4 ? mob.getLookAngle().scale(-1) : away.normalize();
            mob.getNavigation().moveTo(mob.getX() + away.x * 5, mob.getY(), mob.getZ() + away.z * 5, 1.0);
        } else if (d <= far) {
            mob.getNavigation().stop();
        } else {
            mob.getNavigation().moveTo(t, 1.0);
        }
    }

    /** Draws for a second and looses, allowing for the arrow's drop; needs a clear line to the enemy. */
    private static void bow(RoyalMob mob, LivingEntity t, State s) {
        mob.getLookControl().setLookAt(t, 30F, 30F);
        if (s.bowDelay > 0) {
            s.bowDelay--;
            return;
        }
        if (!mob.getSensing().hasLineOfSight(t) || mob.distanceTo(t) > 40) {
            if (mob.isUsingItem()) {
                mob.stopUsingItem();
            }
            s.draw = 0;
            return;
        }
        if (!mob.isUsingItem()) {
            mob.startUsingItem(InteractionHand.MAIN_HAND);
            s.draw = 0;
            return;
        }
        if (++s.draw < 20) {
            return;
        }
        ItemStack bow = mob.getMainHandItem();
        mob.stopUsingItem();
        s.draw = 0;
        s.bowDelay = 14;
        Arrow arrow = new Arrow(mob.level(), mob, new ItemStack(Items.ARROW), bow.isEmpty() ? null : bow);
        arrow.pickup = AbstractArrow.Pickup.DISALLOWED;
        arrow.setBaseDamage(5.0);
        double dx = t.getX() - mob.getX(), dz = t.getZ() - mob.getZ();
        double dy = t.getY(0.3333) - arrow.getY();
        double h = Math.sqrt(dx * dx + dz * dz);
        arrow.shoot(dx, dy + h * 0.14, dz, 2.2F, 4F);
        mob.level().addFreshEntity(arrow);
        mob.getPersistentData().putInt("OrorArrows", mob.getPersistentData().getInt("OrorArrows") + 1);
        mob.level().playSound(null, mob.blockPosition(), SoundEvents.ARROW_SHOOT, SoundSource.HOSTILE, 1.0F, 1.0F / (mob.getRandom().nextFloat() * 0.4F + 0.8F));
        mob.swing(InteractionHand.MAIN_HAND);
    }
}
