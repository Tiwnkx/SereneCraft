package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.worldgen.AbandonedCampFeature;
import com.serenecraft.worldgen.AncientShrineFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModFeatures {
    public static final DeferredRegister<Feature<?>> FEATURES =
            DeferredRegister.create(ForgeRegistries.FEATURES, SereneCraft.MODID);

    public static final RegistryObject<Feature<NoneFeatureConfiguration>> ANCIENT_SHRINE =
            FEATURES.register("ancient_shrine", () -> new AncientShrineFeature(NoneFeatureConfiguration.CODEC));

    public static final RegistryObject<Feature<NoneFeatureConfiguration>> ABANDONED_CAMP =
            FEATURES.register("abandoned_camp", () -> new AbandonedCampFeature(NoneFeatureConfiguration.CODEC));

    public static void register(IEventBus bus) {
        FEATURES.register(bus);
    }

    private ModFeatures() {
    }
}
