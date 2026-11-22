package com.serenecraft.client;

import com.serenecraft.SereneCraft;
import com.serenecraft.client.screen.StoveScreen;
import com.serenecraft.registry.ModBlocks;
import com.serenecraft.registry.ModEntities;
import com.serenecraft.registry.ModMenus;
import net.minecraft.client.renderer.ItemBlockRenderTypes;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid = SereneCraft.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {
    @SubscribeEvent
    public static void clientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            MenuScreens.register(ModMenus.STOVE.get(), StoveScreen::new);

            ItemBlockRenderTypes.setRenderLayer(ModBlocks.RICE_CROP.get(), RenderType.cutout());
            ItemBlockRenderTypes.setRenderLayer(ModBlocks.CHILI_CROP.get(), RenderType.cutout());
            ItemBlockRenderTypes.setRenderLayer(ModBlocks.SCALLION_CROP.get(), RenderType.cutout());
            ItemBlockRenderTypes.setRenderLayer(ModBlocks.BADMINTON_NET.get(), RenderType.cutout());
            ItemBlockRenderTypes.setRenderLayer(ModBlocks.BASKETBALL_HOOP.get(), RenderType.cutout());
        });
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ModEntities.SHUTTLECOCK.get(), context -> new ThrownItemRenderer<>(context));
        event.registerEntityRenderer(ModEntities.BASKETBALL.get(), context -> new ThrownItemRenderer<>(context));
    }

    private ClientSetup() {
    }
}
