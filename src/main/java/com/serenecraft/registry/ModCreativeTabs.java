package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(net.minecraft.core.registries.Registries.CREATIVE_MODE_TAB, SereneCraft.MODID);

    public static final RegistryObject<CreativeModeTab> SERENECRAFT = TABS.register("serenecraft",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.serenecraft"))
                    .icon(() -> new ItemStack(ModItems.BASKETBALL.get()))
                    .displayItems((parameters, output) -> {
                        // Sports
                        output.accept(ModItems.BADMINTON_RACKET.get());
                        output.accept(ModItems.SHUTTLECOCK.get());
                        output.accept(ModItems.BASKETBALL.get());
                        output.accept(ModItems.BASKETBALL_HOOP.get());
                        output.accept(ModItems.BADMINTON_NET.get());
                        output.accept(ModItems.SPORTS_DRINK.get());
                        output.accept(ModItems.CHAMPION_TROPHY.get());

                        // Kitchen and farming
                        output.accept(ModItems.KITCHEN_KNIFE.get());
                        output.accept(ModItems.CUTTING_BOARD.get());
                        output.accept(ModItems.STOVE.get());
                        output.accept(ModItems.RICE_SEEDS.get());
                        output.accept(ModItems.CHILI_SEEDS.get());
                        output.accept(ModItems.SCALLION_SEEDS.get());
                        output.accept(ModItems.RICE.get());
                        output.accept(ModItems.CHILI.get());
                        output.accept(ModItems.SCALLION.get());
                        output.accept(ModItems.CHILI_FLAKES.get());
                        output.accept(ModItems.CHOPPED_SCALLION.get());
                        output.accept(ModItems.RAW_FRIES.get());
                        output.accept(ModItems.FRIES.get());
                        output.accept(ModItems.COOKED_RICE.get());
                        output.accept(ModItems.FRIED_RICE.get());
                        output.accept(ModItems.SCALLION_PANCAKE.get());
                        output.accept(ModItems.RAW_DUMPLINGS.get());
                        output.accept(ModItems.DUMPLINGS.get());
                        output.accept(ModItems.HOTPOT.get());

                        // Exploration
                        output.accept(ModItems.ANCIENT_COIN.get());
                        output.accept(ModItems.RELIC_FRAGMENT.get());
                        output.accept(ModItems.ANCIENT_LANTERN.get());
                    }).build());

    public static void register(IEventBus bus) {
        TABS.register(bus);
    }

    private ModCreativeTabs() {
    }
}
