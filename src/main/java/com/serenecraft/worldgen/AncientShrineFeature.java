package com.serenecraft.worldgen;

import com.mojang.serialization.Codec;
import com.serenecraft.registry.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

public class AncientShrineFeature extends Feature<NoneFeatureConfiguration> {
    public AncientShrineFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        RandomSource random = context.random();
        BlockPos origin = context.origin();

        if (!level.getFluidState(origin).isEmpty() || !level.getFluidState(origin.above()).isEmpty()) {
            return false;
        }
        if (!level.getBlockState(origin.below()).isFaceSturdy(level, origin.below(), Direction.UP)) {
            return false;
        }
        if (!level.isEmptyBlock(origin) || !level.isEmptyBlock(origin.above())) {
            return false;
        }

        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();

        for (int x = -3; x <= 3; x++) {
            for (int z = -3; z <= 3; z++) {
                level.setBlock(cursor.setWithOffset(origin, x, -1, z), ruinedBrick(random), 2);

                for (int y = 0; y < 5; y++) {
                    BlockPos pos = cursor.setWithOffset(origin, x, y, z);
                    if (!level.isEmptyBlock(pos)) {
                        level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
                    }
                }

                boolean edge = Math.abs(x) == 3 || Math.abs(z) == 3;
                if (Math.abs(x) == 3 && Math.abs(z) == 3) {
                    level.setBlock(cursor.setWithOffset(origin, x, 0, z),
                            Blocks.CHISELED_STONE_BRICKS.defaultBlockState(), 2);
                    level.setBlock(cursor.setWithOffset(origin, x, 1, z),
                            Blocks.STONE_BRICK_WALL.defaultBlockState(), 2);
                } else if (edge && random.nextFloat() < 0.5F) {
                    level.setBlock(cursor.setWithOffset(origin, x, 0, z), ruinedBrick(random), 2);
                }
            }
        }

        level.setBlock(origin, Blocks.CHISELED_STONE_BRICKS.defaultBlockState(), 2);
        level.setBlock(origin.above(), ModBlocks.ANCIENT_LANTERN.get().defaultBlockState(), 3);

        BlockPos chestPos = origin.offset(0, 0, 2);
        level.setBlock(chestPos, Blocks.CHEST.defaultBlockState().setValue(ChestBlock.FACING, Direction.NORTH), 2);
        BlockEntity blockEntity = level.getBlockEntity(chestPos);
        if (blockEntity instanceof ChestBlockEntity chest) {
            chest.setLootTable(new ResourceLocation("serenecraft", "chests/ancient_shrine"), random.nextLong());
        }

        for (int x = -2; x <= 2; x++) {
            for (int z = -2; z <= 2; z++) {
                if ((Math.abs(x) <= 1 || Math.abs(z) <= 1) && random.nextFloat() < 0.75F) {
                    level.setBlock(cursor.setWithOffset(origin, x, 4, z),
                            Blocks.STONE_BRICK_SLAB.defaultBlockState(), 2);
                }
            }
        }

        return true;
    }

    private static BlockState ruinedBrick(RandomSource random) {
        float roll = random.nextFloat();
        if (roll < 0.55F) {
            return Blocks.STONE_BRICKS.defaultBlockState();
        }
        if (roll < 0.78F) {
            return Blocks.MOSSY_STONE_BRICKS.defaultBlockState();
        }
        if (roll < 0.92F) {
            return Blocks.CRACKED_STONE_BRICKS.defaultBlockState();
        }
        return Blocks.COBBLESTONE.defaultBlockState();
    }
}
