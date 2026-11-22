package com.serenecraft;

import com.mojang.logging.LogUtils;
import com.serenecraft.registry.ModBlockEntities;
import com.serenecraft.registry.ModBlocks;
import com.serenecraft.registry.ModCreativeTabs;
import com.serenecraft.registry.ModEntities;
import com.serenecraft.registry.ModFeatures;
import com.serenecraft.registry.ModItems;
import com.serenecraft.registry.ModMenus;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

/**
 * SereneCraft / 悠然工艺
 *
 * A small, cosy content mod for Forge 1.20.1:
 * sports (badminton &amp; basketball), kitchen and farming, and ancient places to explore.
 */
@Mod(SereneCraft.MODID)
public final class SereneCraft {
    public static final String MODID = "serenecraft";
    public static final Logger LOGGER = LogUtils.getLogger();

    public SereneCraft() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();

        // Blocks first: block items resolve their block during item registration.
        ModBlocks.register(modBus);
        ModItems.register(modBus);
        ModBlockEntities.register(modBus);
        ModEntities.register(modBus);
        ModMenus.register(modBus);
        ModFeatures.register(modBus);
        ModCreativeTabs.register(modBus);

        modBus.addListener(this::commonSetup);
    }

    private void commonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> LOGGER.info("SereneCraft loaded: play a match, cook a meal, find a shrine."));
    }
}
