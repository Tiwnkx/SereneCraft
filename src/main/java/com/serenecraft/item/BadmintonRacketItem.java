package com.serenecraft.item;

import com.serenecraft.entity.BasketballEntity;
import com.serenecraft.entity.ShuttlecockEntity;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * A light racket. Right-click to swing at nearby shuttlecocks and basketballs.
 */
public class BadmintonRacketItem extends SwordItem {
    public BadmintonRacketItem(Properties properties) {
        super(Tiers.WOOD, 2, -2.2F, properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) {
            return InteractionResultHolder.pass(stack);
        }

        player.swing(hand);
        if (!level.isClientSide) {
            Vec3 look = player.getLookAngle();
            Vec3 eye = player.getEyePosition();
            AABB area = player.getBoundingBox().inflate(3.2D);
            boolean hit = false;

            for (ShuttlecockEntity shuttlecock : level.getEntitiesOfClass(ShuttlecockEntity.class, area)) {
                hit |= strike(player, shuttlecock, look, eye);
            }
            for (BasketballEntity basketball : level.getEntitiesOfClass(BasketballEntity.class, area)) {
                hit |= strike(player, basketball, look, eye);
            }

            if (hit) {
                level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP,
                        SoundSource.PLAYERS, 1.0F, 1.25F);
                player.getCooldowns().addCooldown(this, 8);
                stack.hurtAndBreak(1, player, p -> p.broadcastBreakEvent(hand));
            } else {
                level.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_NODAMAGE,
                        SoundSource.PLAYERS, 0.35F, 1.6F);
                player.getCooldowns().addCooldown(this, 4);
            }
        }

        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    private static boolean strike(Player player, Entity target, Vec3 look, Vec3 eye) {
        Vec3 toTarget = target.position().add(0.0D, target.getBbHeight() * 0.5D, 0.0D).subtract(eye);
        if (toTarget.lengthSqr() < 1.0E-4D) {
            return false;
        }
        if (toTarget.normalize().dot(look) < 0.2D) {
            return false;
        }

        target.setDeltaMovement(look.x * 1.25D, 0.55D, look.z * 1.25D);
        target.hurtMarked = true;
        player.playSound(SoundEvents.ITEM_BREAK, 0.35F, 1.4F);
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.serenecraft.badminton_racket.desc")
                .withStyle(ChatFormatting.GRAY));
    }
}
