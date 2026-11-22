package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.block.entity.StoveBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModBlockEntities {
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, SereneCraft.MODID);

    public static final RegistryObject<BlockEntityType<StoveBlockEntity>> STOVE =
            BLOCK_ENTITIES.register("stove", () -> BlockEntityType.Builder
                    .of(StoveBlockEntity::new, ModBlocks.STOVE.get())
                    .build(null));

    public static void register(IEventBus bus) {
        BLOCK_ENTITIES.register(bus);
    }

    private ModBlockEntities() {
    }
}
