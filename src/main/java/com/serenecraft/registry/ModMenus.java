package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.menu.StoveMenu;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> MENUS =
            DeferredRegister.create(ForgeRegistries.MENU_TYPES, SereneCraft.MODID);

    public static final RegistryObject<MenuType<StoveMenu>> STOVE =
            MENUS.register("stove", () -> new MenuType<>(StoveMenu::new, FeatureFlags.VANILLA_SET));

    public static void register(IEventBus bus) {
        MENUS.register(bus);
    }

    private ModMenus() {
    }
}
