package jp.oror.reborn.purge;

import java.util.List;
import java.util.UUID;
import jp.oror.reborn.realm.Realm;
import jp.oror.reborn.realm.Realms;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;

/** (r113) A place of the raiders': a camp or town they have built (Realms), one the world was made with, or simply where they are gathered. tier: 1 a camp, 2 a fort, 3 a city. */
public record Den(String kind, String name, BlockPos center, int radius, int tier, UUID realm) {
    private static final String[][] HOMES = {{"oror_supreme_bosses:illager_city", "邪悪な都", "3"}, {"oror_supreme_bosses:illager_fortress", "邪悪な要塞", "2"},
        {"minecraft:mansion", "森の洋館", "2"}, {"minecraft:pillager_outpost", "ピリジャーの前哨基地", "1"}};

    /** The raiders' place there, or null. */
    public static Den find(ServerLevel l, BlockPos p) {
        if (l.dimension().equals(Level.OVERWORLD)) {
            Realm r = Realms.get(l).at(p);
            if (r != null && r.dark()) {
                int s = r.stage();
                return new Den("realm", Realms.name(l, r), r.center, r.reach() + 6, s <= 1 ? 1 : s <= 3 ? 2 : 3, r.id());
            }
        }
        var reg = l.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (String[] h : HOMES) {
            Structure s = reg.get(ResourceLocation.parse(h[0]));
            if (s == null) {
                continue;
            }
            for (int[] o : new int[][] {{0, 0}, {28, 0}, {-28, 0}, {0, 28}, {0, -28}}) {
                BlockPos q = p.offset(o[0], 0, o[1]);
                if (!l.isLoaded(q)) {
                    continue;
                }
                for (StructureStart st : l.structureManager().startsForStructure(SectionPos.of(q), s)) {
                    if (!st.isValid()) {
                        continue;
                    }
                    BoundingBox b = st.getBoundingBox();
                    if (q.getX() < b.minX() - 8 || q.getX() > b.maxX() + 8 || q.getZ() < b.minZ() - 8 || q.getZ() > b.maxZ() + 8) {
                        continue;
                    }
                    BlockPos c = new BlockPos((b.minX() + b.maxX()) / 2, p.getY(), (b.minZ() + b.maxZ()) / 2);
                    return new Den(h[0], h[1], ground(l, c), Math.max(28, Math.min(120, Math.max(b.getXSpan(), b.getZSpan()) / 2 + 6)), Integer.parseInt(h[2]), null);
                }
            }
        }
        List<Raider> near = l.getEntitiesOfClass(Raider.class, new AABB(p).inflate(36, 24, 36), LivingEntity::isAlive);
        if (near.size() < 5) {
            return null;
        }
        double x = 0, z = 0;
        for (Raider r : near) {
            x += r.getX() / near.size();
            z += r.getZ() / near.size();
        }
        return new Den("camp", "襲撃者の野営", ground(l, BlockPos.containing(x, p.getY(), z)), 36, near.size() >= 16 ? 2 : 1, null);
    }

    static BlockPos ground(ServerLevel l, BlockPos c) {
        return l.isLoaded(c) ? new BlockPos(c.getX(), l.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ()), c.getZ()) : c;
    }

    /** The raiders that hold it. */
    List<Raider> raiders(ServerLevel l) {
        return l.getEntitiesOfClass(Raider.class, new AABB(this.center).inflate(this.radius + 24, 72, this.radius + 24), LivingEntity::isAlive);
    }

    boolean within(BlockPos p, int more) {
        return Math.hypot(p.getX() - this.center.getX(), p.getZ() - this.center.getZ()) <= this.radius + more;
    }

    CompoundTag save() {
        CompoundTag t = new CompoundTag();
        t.putString("Kind", this.kind);
        t.putString("Name", this.name);
        t.putLong("At", this.center.asLong());
        t.putInt("Radius", this.radius);
        t.putInt("Tier", this.tier);
        if (this.realm != null) {
            t.putUUID("Realm", this.realm);
        }
        return t;
    }

    static Den load(CompoundTag t) {
        return t.contains("At") ? new Den(t.getString("Kind"), t.getString("Name"), BlockPos.of(t.getLong("At")), t.getInt("Radius"), t.getInt("Tier"), t.hasUUID("Realm") ? t.getUUID("Realm") : null) : null;
    }
}
