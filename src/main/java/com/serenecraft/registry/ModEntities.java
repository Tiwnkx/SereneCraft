package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.entity.BasketballEntity;
import com.serenecraft.entity.ShuttlecockEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModEntities {
    public static final DeferredRegister<EntityType<?>> ENTITY_TYPES =
            DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, SereneCraft.MODID);

    public static final RegistryObject<EntityType<ShuttlecockEntity>> SHUTTLECOCK = ENTITY_TYPES.register("shuttlecock",
            () -> EntityType.Builder.<ShuttlecockEntity>of(ShuttlecockEntity::new, MobCategory.MISC)
                    .sized(0.35F, 0.35F)
                    .clientTrackingRange(8)
                    .updateInterval(10)
                    .build(SereneCraft.MODID + ":shuttlecock"));

    public static final RegistryObject<EntityType<BasketballEntity>> BASKETBALL = ENTITY_TYPES.register("basketball",
            () -> EntityType.Builder.<BasketballEntity>of(BasketballEntity::new, MobCategory.MISC)
                    .sized(0.55F, 0.55F)
                    .clientTrackingRange(8)
                    .updateInterval(5)
                    .build(SereneCraft.MODID + ":basketball"));

    public static void register(IEventBus bus) {
        ENTITY_TYPES.register(bus);
    }

    private ModEntities() {
    }
}
