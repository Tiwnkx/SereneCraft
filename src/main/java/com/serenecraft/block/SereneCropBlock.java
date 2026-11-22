package com.serenecraft.block;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.Supplier;

public class SereneCropBlock extends CropBlock {
    private final Supplier<ItemLike> seeds;
    private final boolean waterLover;

    public SereneCropBlock(Properties properties, Supplier<ItemLike> seeds, boolean waterLover) {
        super(properties);
        this.seeds = seeds;
        this.waterLover = waterLover;
    }

    @Override
    protected ItemLike getBaseSeedId() {
        return this.seeds.get();
    }

    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        super.randomTick(state, level, pos, random);

        if (this.waterLover && random.nextInt(4) == 0 && hasWaterNearby(level, pos)) {
            int age = this.getAge(state);
            if (age < this.getMaxAge()) {
                level.setBlock(pos, this.getStateForAge(age + 1), 2);
            }
        }
    }

    private static boolean hasWaterNearby(ServerLevel level, BlockPos pos) {
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int x = -4; x <= 4; x++) {
            for (int y = -1; y <= 1; y++) {
                for (int z = -4; z <= 4; z++) {
                    cursor.setWithOffset(pos, x, y, z);
                    if (level.getFluidState(cursor).is(FluidTags.WATER)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }
}
