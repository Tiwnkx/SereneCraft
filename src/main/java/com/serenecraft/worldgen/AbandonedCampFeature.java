package com.serenecraft.worldgen;

import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

public class AbandonedCampFeature extends Feature<NoneFeatureConfiguration> {
    public AbandonedCampFeature(Codec<NoneFeatureConfiguration> codec) {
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
        for (int x = -2; x <= 2; x++) {
            for (int z = -2; z <= 2; z++) {
                for (int y = 0; y < 4; y++) {
                    BlockPos pos = cursor.setWithOffset(origin, x, y, z);
                    if (!level.isEmptyBlock(pos)) {
                        level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
                    }
                }
            }
        }

        // A little three-sided wool tent, opening toward the campfire.
        for (int x = -2; x <= 0; x++) {
            for (int z = -2; z <= 0; z++) {
                level.setBlock(cursor.setWithOffset(origin, x, 2, z), Blocks.WHITE_WOOL.defaultBlockState(), 2);
                if (x == -2 || x == 0 || z == -2) {
                    level.setBlock(cursor.setWithOffset(origin, x, 1, z), Blocks.WHITE_WOOL.defaultBlockState(), 2);
                }
            }
        }

        level.setBlock(cursor.setWithOffset(origin, -1, 0, -1), Blocks.CHEST.defaultBlockState()
                .setValue(ChestBlock.FACING, Direction.SOUTH), 2);
        BlockEntity chestEntity = level.getBlockEntity(cursor.setWithOffset(origin, -1, 0, -1));
        if (chestEntity instanceof ChestBlockEntity chest) {
            chest.setLootTable(new ResourceLocation("serenecraft", "chests/abandoned_camp"), random.nextLong());
        }

        level.setBlock(cursor.setWithOffset(origin, 2, 0, 0), Blocks.CAMPFIRE.defaultBlockState()
                .setValue(CampfireBlock.LIT, true), 2);

        BlockState logX = Blocks.OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.X);
        BlockState logZ = Blocks.OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.Z);
        level.setBlock(cursor.setWithOffset(origin, 2, 0, 1), logX, 2);
        level.setBlock(cursor.setWithOffset(origin, 2, 0, -1), logX, 2);
        level.setBlock(cursor.setWithOffset(origin, 1, 0, 0), logZ, 2);

        return true;
    }
}
