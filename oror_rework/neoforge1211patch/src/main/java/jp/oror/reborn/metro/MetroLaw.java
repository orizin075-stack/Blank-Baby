package jp.oror.reborn.metro;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.saveddata.SavedData;

/**
 * (r118, SG-P01/P02, SG-E01/E04, SG-C) A great city's law, kept with its world: who has done violence there and until when he is sought, how loud the alarm is (0 peace ... 6 war), what each has given and earned there. The alarm
 * sinks by itself, a step every two minutes; nobody is sought for ever.
 */
public final class MetroLaw extends SavedData {
    /** Until which game time a player is sought. */
    private final Map<UUID, Long> sought = new HashMap<>();
    private final Map<UUID, CompoundTag> files = new HashMap<>();
    private int alarm;
    private long since;

    public static MetroLaw of(ServerLevel l) {
        return l.getDataStorage().computeIfAbsent(new SavedData.Factory<>(MetroLaw::new, MetroLaw::load, null), "oror_metro_law");
    }

    private static MetroLaw load(CompoundTag t, HolderLookup.Provider p) {
        MetroLaw m = new MetroLaw();
        for (Tag q : t.getList("Sought", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) q;
            m.sought.put(c.getUUID("Id"), c.getLong("Until"));
        }
        for (Tag q : t.getList("Files", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) q;
            m.files.put(c.getUUID("Id"), c.getCompound("File"));
        }
        m.alarm = t.getInt("Alarm");
        m.since = t.getLong("Since");
        return m;
    }

    @Override
    public CompoundTag save(CompoundTag t, HolderLookup.Provider p) {
        ListTag a = new ListTag(), b = new ListTag();
        this.sought.forEach((k, v) -> {
            CompoundTag c = new CompoundTag();
            c.putUUID("Id", k);
            c.putLong("Until", v);
            a.add(c);
        });
        this.files.forEach((k, v) -> {
            CompoundTag c = new CompoundTag();
            c.putUUID("Id", k);
            c.put("File", v);
            b.add(c);
        });
        t.put("Sought", a);
        t.put("Files", b);
        t.putInt("Alarm", this.alarm);
        t.putLong("Since", this.since);
        return t;
    }

    /** What the city remembers of that player: gifts, wins, storeys, victories. Tell it (setDirty) when you write into it. */
    public CompoundTag file(UUID id) {
        return this.files.computeIfAbsent(id, k -> new CompoundTag());
    }

    /** Who has chips, the richest first (those the city has never seen by name are left out). */
    List<Map.Entry<UUID, CompoundTag>> rich() {
        return this.files.entrySet().stream().filter(e -> e.getValue().contains("Name") && (e.getValue().getInt("Chips") > 0 || e.getValue().getInt("Laid") > 0)).sorted((a, b) -> Integer.compare(b.getValue().getInt("Chips"), a.getValue().getInt("Chips"))).toList();
    }

    void forget(UUID id) {
        this.files.remove(id);
        setDirty();
    }

    public int alarm() {
        return this.alarm;
    }

    public boolean sought(ServerLevel l, UUID id) {
        Long t = this.sought.get(id);
        return t != null && t > l.getGameTime();
    }

    static final String[] ALARM = {"平時", "警戒", "警報", "非常", "戒厳", "総力", "開戦"};

    /** He has hurt (or killed) one of the city's people. */
    void crime(ServerLevel l, Metro m, ServerPlayer p, boolean killed) {
        if (p.isCreative() || p.isSpectator()) {
            return;
        }
        long now = l.getGameTime();
        boolean anew = !sought(l, p.getUUID());
        this.sought.merge(p.getUUID(), now + (killed ? 6000 : 2400), Math::max);
        int before = this.alarm;
        this.alarm = Math.min(6, Math.max(this.alarm + (killed ? 1 : 0), 1));
        this.since = now;
        setDirty();
        if (anew || this.alarm != before) {
            l.playSound(null, p.blockPosition(), SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 3F, .6F);
            for (ServerPlayer q : l.players()) {
                q.displayClientMessage(Component.literal("§c《" + m.title + "》" + ALARM[this.alarm] + "　§7" + p.getGameProfile().getName() + " が追われています（" + (killed ? "5" : "2") + "分）"), true);
            }
        }
    }

    /** A word for the peace: he has paid, and is free. */
    void pardon(UUID id) {
        this.sought.remove(id);
        setDirty();
    }

    void raise(ServerLevel l, int to) {
        if (to > this.alarm) {
            this.alarm = to;
            this.since = l.getGameTime();
            setDirty();
        }
    }

    void tick(ServerLevel l) {
        long now = l.getGameTime();
        if (this.alarm > 0 && now - this.since > 2400) {
            this.alarm--;
            this.since = now;
            setDirty();
        }
        if (this.sought.values().removeIf(t -> t <= now)) {
            setDirty();
        }
    }
}
