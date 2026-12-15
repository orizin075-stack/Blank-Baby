package jp.oror.reborn.mixin;

import net.minecraft.world.level.Level;
import net.minecraft.world.level.dimension.DimensionType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

/**
 * (r102) A level keeps the bottom and the height of its world instead of reading them from its dimension's registry entry
 * on every block it is asked about: every block read in a chunk asks the level for its bottom (to find the section), near
 * a hundredth of the server's tick in the standing check. A level's dimension never changes, so the numbers are the same.
 */
@Mixin(Level.class)
public abstract class LevelHeightCacheMixin {
    @Unique
    private int oror$minY = Integer.MIN_VALUE;
    @Unique
    private int oror$height;

    @Shadow
    public abstract DimensionType dimensionType();

    public int getMinBuildHeight() {
        int v = this.oror$minY;
        if (v == Integer.MIN_VALUE) {
            v = this.dimensionType().minY();
            this.oror$minY = v;
        }
        return v;
    }

    public int getHeight() {
        int v = this.oror$height;
        if (v == 0) {
            v = this.dimensionType().height();
            this.oror$height = v;
        }
        return v;
    }
}
