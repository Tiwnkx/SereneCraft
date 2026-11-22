package com.serenecraft.util;

import com.serenecraft.registry.ModItems;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.Map;

/**
 * Small, intentionally data-free prep table for the cutting board.
 * Keeping it in code makes the cutting board useful without a GUI and
 * lets us ship a compact, dependency-free first version.
 */
public final class CuttingRecipes {
    private static final Map<Item, ItemStack> RESULTS = Map.of(
            Items.POTATO, new ItemStack(ModItems.RAW_FRIES.get(), 2),
            ModItems.CHILI.get(), new ItemStack(ModItems.CHILI_FLAKES.get(), 2),
            ModItems.SCALLION.get(), new ItemStack(ModItems.CHOPPED_SCALLION.get(), 2)
    );

    public static ItemStack resultFor(ItemStack input) {
        if (input.isEmpty()) {
            return ItemStack.EMPTY;
        }
        ItemStack result = RESULTS.get(input.getItem());
        return result == null ? ItemStack.EMPTY : result.copy();
    }

    public static boolean canCut(ItemStack input) {
        return !resultFor(input).isEmpty();
    }

    private CuttingRecipes() {
    }
}
