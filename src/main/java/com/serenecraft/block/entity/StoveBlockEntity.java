package com.serenecraft.block.entity;

import com.serenecraft.block.StoveBlock;
import com.serenecraft.menu.StoveMenu;
import com.serenecraft.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SmeltingRecipe;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.ForgeHooks;
import org.jetbrains.annotations.Nullable;

import java.util.Optional;

public class StoveBlockEntity extends BaseContainerBlockEntity implements WorldlyContainer {
    public static final int SLOT_INPUT = 0;
    public static final int SLOT_FUEL = 1;
    public static final int SLOT_OUTPUT = 2;
    private static final int[] SLOTS = {SLOT_INPUT, SLOT_FUEL, SLOT_OUTPUT};

    private NonNullList<ItemStack> items = NonNullList.withSize(3, ItemStack.EMPTY);
    private int litTime;
    private int litDuration;
    private int cookingProgress;
    private int cookingTotalTime;

    private final ContainerData data = new ContainerData() {
        @Override
        public int get(int index) {
            return switch (index) {
                case 0 -> StoveBlockEntity.this.litTime;
                case 1 -> StoveBlockEntity.this.litDuration;
                case 2 -> StoveBlockEntity.this.cookingProgress;
                case 3 -> StoveBlockEntity.this.cookingTotalTime;
                default -> 0;
            };
        }

        @Override
        public void set(int index, int value) {
            switch (index) {
                case 0 -> StoveBlockEntity.this.litTime = value;
                case 1 -> StoveBlockEntity.this.litDuration = value;
                case 2 -> StoveBlockEntity.this.cookingProgress = value;
                case 3 -> StoveBlockEntity.this.cookingTotalTime = value;
                default -> {
                }
            }
        }

        @Override
        public int getCount() {
            return 4;
        }
    };

    public StoveBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.STOVE.get(), pos, state);
    }

    public ContainerData getData() {
        return this.data;
    }

    public static void tick(Level level, BlockPos pos, BlockState state, StoveBlockEntity stove) {
        if (level.isClientSide) {
            return;
        }

        boolean wasLit = stove.litTime > 0;
        boolean changed = false;

        if (stove.litTime > 0) {
            stove.litTime--;
            changed = true;
        }

        ItemStack input = stove.items.get(SLOT_INPUT);
        ItemStack fuel = stove.items.get(SLOT_FUEL);
        boolean canCook = stove.canCook();

        if (stove.litTime == 0 && canCook && !fuel.isEmpty()) {
            int burnTime = ForgeHooks.getBurnTime(fuel, RecipeType.SMELTING);
            if (burnTime > 0) {
                stove.litTime = burnTime;
                stove.litDuration = burnTime;
                ItemStack remainder = fuel.getCraftingRemainingItem();
                fuel.shrink(1);
                if (fuel.isEmpty()) {
                    stove.items.set(SLOT_FUEL, remainder);
                }
                changed = true;
            }
        }

        if (stove.litTime > 0 && canCook) {
            stove.cookingProgress++;
            if (stove.cookingProgress >= stove.cookingTotalTime) {
                stove.cookingProgress = 0;
                stove.cook();
                changed = true;
            }
        } else if (stove.cookingProgress > 0) {
            stove.cookingProgress = Math.max(0, stove.cookingProgress - 2);
            changed = true;
        }

        boolean isLit = stove.litTime > 0;
        if (wasLit != isLit) {
            level.setBlock(pos, state.setValue(StoveBlock.LIT, isLit), 3);
        }
        if (changed) {
            stove.setChanged();
        }
    }

    private Optional<SmeltingRecipe> findRecipe() {
        if (this.level == null) {
            return Optional.empty();
        }
        ItemStack input = this.items.get(SLOT_INPUT);
        if (input.isEmpty()) {
            return Optional.empty();
        }
        return this.level.getRecipeManager()
                .getRecipeFor(RecipeType.SMELTING, new SimpleContainer(input), this.level);
    }

    private boolean canCook() {
        Optional<SmeltingRecipe> recipe = this.findRecipe();
        if (recipe.isEmpty()) {
            return false;
        }

        ItemStack result = recipe.get().getResultItem(this.level.registryAccess());
        if (result.isEmpty()) {
            return false;
        }

        ItemStack output = this.items.get(SLOT_OUTPUT);
        if (!output.isEmpty()) {
            if (!ItemStack.isSameItemSameTags(output, result)) {
                return false;
            }
            if (output.getCount() + result.getCount() > output.getMaxStackSize()) {
                return false;
            }
        }

        this.cookingTotalTime = Math.max(60, recipe.get().getCookingTime() / 2);
        return true;
    }

    private void cook() {
        Optional<SmeltingRecipe> recipe = this.findRecipe();
        if (recipe.isEmpty()) {
            return;
        }

        ItemStack result = recipe.get().getResultItem(this.level.registryAccess()).copy();
        ItemStack output = this.items.get(SLOT_OUTPUT);
        if (output.isEmpty()) {
            this.items.set(SLOT_OUTPUT, result);
        } else {
            output.grow(result.getCount());
        }

        ItemStack input = this.items.get(SLOT_INPUT);
        input.shrink(1);
        if (input.isEmpty()) {
            this.items.set(SLOT_INPUT, ItemStack.EMPTY);
        }
    }

    @Override
    public int[] getSlotsForFace(Direction side) {
        return SLOTS;
    }

    @Override
    public boolean canPlaceItemThroughFace(int index, ItemStack stack, @Nullable Direction direction) {
        return this.canPlaceItem(index, stack);
    }

    @Override
    public boolean canTakeItemThroughFace(int index, ItemStack stack, Direction direction) {
        return index == SLOT_OUTPUT;
    }

    @Override
    public int getContainerSize() {
        return this.items.size();
    }

    @Override
    public boolean isEmpty() {
        for (ItemStack stack : this.items) {
            if (!stack.isEmpty()) {
                return false;
            }
        }
        return true;
    }

    @Override
    public ItemStack getItem(int slot) {
        return this.items.get(slot);
    }

    @Override
    public ItemStack removeItem(int slot, int amount) {
        ItemStack result = ContainerHelper.removeItem(this.items, slot, amount);
        if (!result.isEmpty()) {
            this.setChanged();
        }
        return result;
    }

    @Override
    public ItemStack removeItemNoUpdate(int slot) {
        return ContainerHelper.takeItem(this.items, slot);
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        this.items.set(slot, stack);
        if (stack.getCount() > this.getMaxStackSize()) {
            stack.setCount(this.getMaxStackSize());
        }
        this.setChanged();
    }

    @Override
    public boolean stillValid(Player player) {
        return Container.stillValidBlockEntity(this, player);
    }

    @Override
    public void clearContent() {
        this.items = NonNullList.withSize(3, ItemStack.EMPTY);
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        if (slot == SLOT_OUTPUT) {
            return false;
        }
        if (slot == SLOT_FUEL) {
            return ForgeHooks.getBurnTime(stack, RecipeType.SMELTING) > 0;
        }
        return true;
    }

    @Override
    public Component getName() {
        return Component.translatable("container.serenecraft.stove");
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable("container.serenecraft.stove");
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new StoveMenu(id, inventory, this, this.data);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        this.items = NonNullList.withSize(3, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, this.items);
        this.litTime = tag.getInt("LitTime");
        this.litDuration = tag.getInt("LitDuration");
        this.cookingProgress = tag.getInt("CookingProgress");
        this.cookingTotalTime = tag.getInt("CookingTotalTime");
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        ContainerHelper.saveAllItems(tag, this.items);
        tag.putInt("LitTime", this.litTime);
        tag.putInt("LitDuration", this.litDuration);
        tag.putInt("CookingProgress", this.cookingProgress);
        tag.putInt("CookingTotalTime", this.cookingTotalTime);
    }
}
