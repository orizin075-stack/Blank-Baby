package jp.oror.reborn.metro;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;

/**
 * (r119, SG-C07 C16 C33 C34) What lies on one table while it is played at: cards standing large over the cloth, a word, a stack of chips, and one of the house behind it. Everything that is shown is shown to all about it; what is hidden is
 * not in it at all. A handful of pieces a table, gone when the game is.
 */
final class MetroFelt {
    private static final String[] SUIT = {"§0♠", "§c♥", "§0♣", "§c♦"};
    final ServerLevel level;
    final BlockPos middle;
    /** From the table to him who plays. */
    final Direction side;
    private final List<Entity> cards = new ArrayList<>(), chips = new ArrayList<>();
    private Entity dealer, word;
    private String said = "";

    MetroFelt(ServerLevel l, BlockPos middle, Direction side) {
        this.level = l;
        this.middle = middle;
        this.side = side;
    }

    static String face(int c) {
        return SUIT[c / 13] + MetroPlay.card(c % 13 + 1);
    }

    Entity dealer() {
        return this.dealer;
    }

    /** One of the house, across the cloth from him. */
    void dealer(String name) {
        for (int k = 2; k < 5 && this.dealer == null; k++) {
            BlockPos q = this.middle.relative(this.side.getOpposite(), k).below();
            if (this.level.getBlockState(q).getCollisionShape(this.level, q).max(Direction.Axis.Y) < .1 && this.level.getBlockState(q.above()).getCollisionShape(this.level, q.above()).isEmpty()   // (the great halls are carpeted)
                && this.level.getBlockState(q.below()).isFaceSturdy(this.level, q.below(), Direction.UP)) {
                this.dealer = MetroTaboo.show(this.level, String.format(Locale.ROOT, "{id:\"minecraft:villager\",NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:'\"%s\"',VillagerData:{type:\"minecraft:swamp\",profession:\"minecraft:none\",level:1},Rotation:[%.1ff,0f]}",
                    name, this.side.toYRot()), q.getX() + .5, q.getY(), q.getZ() + .5);
                if (this.dealer instanceof Mob m) {
                    m.setYBodyRot(this.side.toYRot());
                    m.setYHeadRot(this.side.toYRot());
                }
            }
        }
    }

    private Entity show(String snbt, double along, double toHim, double up) {
        Direction a = this.side.getClockWise();
        return MetroTaboo.show(this.level, snbt, this.middle.getX() + .5 + a.getStepX() * along + this.side.getStepX() * toHim, this.middle.getY() + up, this.middle.getZ() + .5 + a.getStepZ() * along + this.side.getStepZ() * toHim);
    }

    /** Takes the cards up. */
    void clear() {
        this.cards.forEach(Entity::discard);
        this.cards.clear();
    }

    /** A row of cards (-1: its back): 0 the house's, over the far edge; 1 in the middle; 2 his own, just over the cloth before him; and what is said of it, at its left. */
    void row(int row, int[] of, String told) {
        double to = new double[] {-.95, -.2, .55}[row], up = new double[] {1.08, .58, .12}[row];
        float size = java.util.Arrays.stream(of).allMatch(c -> c < 0) ? 1.15F : 1.6F;
        double wide = Math.min(size * .44, 4.2 / Math.max(1, of.length));
        for (int i = 0; i < of.length; i++) {
            boolean back = of[i] < 0;
            String t = MetroTaboo.text(back ? "§4 ▒ " : face(of[i]), size).replace("background:1610612736", back ? "background:-5636096" : "background:-1");
            this.cards.add(this.show(t, (i - (of.length - 1) / 2.0) * wide, to, up));
        }
        if (told != null) {
            this.cards.add(this.show(MetroTaboo.text(told, .8F), (of.length / 2.0) * wide + .62, to, up + .12));
        }
    }

    /** One line over the middle of the cloth, changed in place. */
    void say(String s, float size) {
        if (this.word == null || this.word.isRemoved()) {
            this.word = this.show(MetroTaboo.text(s, size), 0, -.2, .55);
            this.said = s;
        } else if (!s.equals(this.said)) {
            this.said = s;
            say(this.word, s);
        }
    }

    static void say(Entity e, String s) {
        try {
            CompoundTag all = e.saveWithoutId(new CompoundTag());
            String j = Component.Serializer.toJson(Component.literal(s), net.minecraft.core.RegistryAccess.EMPTY).replace("\\", "\\\\").replace("'", "\\'");
            all.merge(TagParser.parseTag("{text:'" + j + "'}"));
            e.load(all);
        } catch (CommandSyntaxException ex) {
            throw new IllegalStateException(s, ex);
        }
    }

    /** What he has laid, the more the higher. */
    void chips(int n) {
        this.chips.forEach(Entity::discard);
        this.chips.clear();
        String[] c = {"white_concrete", "red_concrete", "blue_concrete", "black_concrete", "yellow_concrete"};
        int[] of = {10, 50, 200, 1000, 5000};
        int i = 0;
        for (int k = of.length - 1; k >= 0 && i < 3; k--) {
            int m = Math.min(8, n / of[k]);
            if (m > 0) {
                n -= m * of[k];
                double at = -1.35 - i++ * .34;
                this.chips.add(this.show(MetroTaboo.block(c[k], -.14F, 0, -.14F, .28F, .07F * m, .28F, 1F), at, .3, .07));
                this.chips.add(this.show(MetroTaboo.block(k == 0 ? "gold_block" : "smooth_quartz", -.145F, .035F * m, -.145F, .29F, .022F, .29F, 1F), at, .3, .07));   // (the pale band round it)
            }
        }
    }

    void sound(net.minecraft.sounds.SoundEvent e, float pitch) {
        this.level.playSound(null, this.middle, e, SoundSource.BLOCKS, 1F, pitch);
    }

    /** Those who look on are glad with him, or not; the greater the gain the louder. */
    void crowd(int laid, int won) {
        if (won > laid) {
            this.sound(won >= laid * 8 || won >= 1000 ? SoundEvents.UI_TOAST_CHALLENGE_COMPLETE : SoundEvents.PLAYER_LEVELUP, 1.3F);
            this.level.sendParticles(ParticleTypes.WAX_ON, this.middle.getX() + .5, this.middle.getY() + 1.2, this.middle.getZ() + .5, 24, .8, .4, .8, .1);
        }
        int n = 0;
        for (Mob m : MetroLife.all(this.level)) {
            if (n < 8 && m.distanceToSqr(this.middle.getX() + .5, this.middle.getY(), this.middle.getZ() + .5) < 81) {
                n++;
                this.level.sendParticles(won > laid ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.SMOKE, m.getX(), m.getEyeY() + .5, m.getZ(), 5, .3, .2, .3, 0);
                if (won > laid && laid >= 40) {
                    this.level.playSound(null, m.blockPosition(), SoundEvents.VILLAGER_CELEBRATE, SoundSource.NEUTRAL, .7F, .9F + this.level.getRandom().nextFloat() * .3F);
                }
            }
        }
    }

    /** Everything off the table. */
    void gone() {
        this.clear();
        this.chips.forEach(Entity::discard);
        this.chips.clear();
        if (this.word != null) {
            this.word.discard();
            this.word = null;
        }
        if (this.dealer != null) {
            this.dealer.discard();
            this.dealer = null;
        }
    }

    /** (the checks) How many pieces lie there; a hundred more for him behind it. */
    int pieces() {
        return this.cards.size() + this.chips.size() + (this.word == null ? 0 : 1) + (this.dealer == null ? 0 : 100);
    }
}
