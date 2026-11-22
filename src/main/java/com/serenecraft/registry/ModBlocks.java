package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.block.BadmintonNetBlock;
import com.serenecraft.block.BasketballHoopBlock;
import com.serenecraft.block.CuttingBoardBlock;
import com.serenecraft.block.SereneCropBlock;
import com.serenecraft.block.StoveBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(ForgeRegistries.BLOCKS, SereneCraft.MODID);

    public static final RegistryObject<Block> STOVE = BLOCKS.register("stove",
            () -> new StoveBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.STONE)
                    .sound(SoundType.STONE)
                    .strength(3.5F)
                    .requiresCorrectToolForDrops()));

    public static final RegistryObject<Block> CUTTING_BOARD = BLOCKS.register("cutting_board",
            () -> new CuttingBoardBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.WOOD)
                    .sound(SoundType.WOOD)
                    .strength(1.5F)
                    .noOcclusion()));

    public static final RegistryObject<Block> BASKETBALL_HOOP = BLOCKS.register("basketball_hoop",
            () -> new BasketballHoopBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.WOOD)
                    .sound(SoundType.WOOD)
                    .strength(1.5F)
                    .noOcclusion()
                    .noCollission()));

    public static final RegistryObject<Block> BADMINTON_NET = BLOCKS.register("badminton_net",
            () -> new BadmintonNetBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.WOOL)
                    .sound(SoundType.WOOL)
                    .strength(0.8F)
                    .noOcclusion()
                    .pushReaction(PushReaction.DESTROY)));

    public static final RegistryObject<Block> ANCIENT_LANTERN = BLOCKS.register("ancient_lantern",
            () -> new Block(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.STONE)
                    .sound(SoundType.STONE)
                    .strength(3.5F)
                    .lightLevel(state -> 14)
                    .requiresCorrectToolForDrops()));

    public static final RegistryObject<Block> RICE_CROP = BLOCKS.register("rice_crop",
            () -> new SereneCropBlock(cropProperties(), () -> ModItems.RICE_SEEDS.get(), true));

    public static final RegistryObject<Block> CHILI_CROP = BLOCKS.register("chili_crop",
            () -> new SereneCropBlock(cropProperties(), () -> ModItems.CHILI_SEEDS.get(), false));

    public static final RegistryObject<Block> SCALLION_CROP = BLOCKS.register("scallion_crop",
            () -> new SereneCropBlock(cropProperties(), () -> ModItems.SCALLION_SEEDS.get(), false));

    private static BlockBehaviour.Properties cropProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.PLANT)
                .noCollission()
                .randomTicks()
                .instabreak()
                .sound(SoundType.CROP)
                .pushReaction(PushReaction.DESTROY);
    }

    public static void register(IEventBus bus) {
        BLOCKS.register(bus);
    }

    private ModBlocks() {
    }
}
