package jp.oror.reborn.people;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

/** (r113) What the realm keeps of each player: the purse at the money changer's, the guild's book, the arena's, what was had today. */
public final class PeopleData extends SavedData {
    private final Map<UUID, CompoundTag> all = new HashMap<>();
    /** Quiet places: x, z, until (Juno's seals). */
    public final ListTag quiet = new ListTag();

    public static PeopleData get(ServerLevel l) {
        return l.getServer().overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(PeopleData::new, PeopleData::load, null), "oror_people");
    }

    private static PeopleData load(CompoundTag t, HolderLookup.Provider p) {
        PeopleData d = new PeopleData();
        for (Tag q : t.getList("Players", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) q;
            d.all.put(c.getUUID("Id"), c.getCompound("Data"));
        }
        d.quiet.addAll(t.getList("Quiet", Tag.TAG_COMPOUND));
        return d;
    }

    @Override
    public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
        ListTag l = new ListTag();
        all.forEach((k, v) -> {
            CompoundTag c = new CompoundTag();
            c.putUUID("Id", k);
            c.put("Data", v);
            l.add(c);
        });
        t.put("Players", l);
        t.put("Quiet", quiet.copy());
        return t;
    }

    public CompoundTag of(UUID id) {
        this.setDirty();
        return all.computeIfAbsent(id, k -> new CompoundTag());
    }
}
