package jp.oror.reborn.metro.client;

import net.minecraft.client.renderer.DimensionSpecialEffects;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterDimensionSpecialEffectsEvent;

/** (r118) The skies of the great cities: without the Nether's and the End's own near fog and without clouds, for a city of two thousand blocks is there to be seen (MetroFar). */
@EventBusSubscriber(modid = "oror_supreme_bosses", value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class MetroSky {
    private MetroSky() {
    }

    @SubscribeEvent
    public static void register(RegisterDimensionSpecialEffectsEvent e) {
        e.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "purgatory"), new Plain(DimensionSpecialEffects.SkyType.NONE, false, true));
        e.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "jackpot"), new Plain(DimensionSpecialEffects.SkyType.NORMAL, false, false));
        e.register(ResourceLocation.fromNamespaceAndPath("oror_supreme_bosses", "terminus"), new Plain(DimensionSpecialEffects.SkyType.END, true, false));
    }

    private static final class Plain extends DimensionSpecialEffects {
        Plain(SkyType sky, boolean bright, boolean even) {
            super(Float.NaN, true, sky, bright, even);
        }

        @Override
        public Vec3 getBrightnessDependentFogColor(Vec3 colour, float brightness) {
            return colour;
        }

        @Override
        public boolean isFoggyAt(int x, int z) {
            return false;
        }
    }
}
