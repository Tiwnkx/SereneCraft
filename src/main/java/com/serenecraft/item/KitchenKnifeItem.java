package com.serenecraft.item;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

public class KitchenKnifeItem extends SwordItem {
    public KitchenKnifeItem(Properties properties) {
        super(Tiers.IRON, 1, -1.6F, properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.serenecraft.kitchen_knife.desc")
                .withStyle(ChatFormatting.GRAY));
    }
}
