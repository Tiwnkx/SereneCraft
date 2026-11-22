package com.serenecraft.entity;

import com.serenecraft.registry.ModEntities;
import com.serenecraft.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.NetworkHooks;

public class BasketballEntity extends ThrowableItemProjectile {
    private int scoreCooldown;

    public BasketballEntity(EntityType<? extends BasketballEntity> type, Level level) {
        super(type, level);
    }

    public BasketballEntity(Level level, LivingEntity shooter) {
        super(ModEntities.BASKETBALL.get(), shooter, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModItems.BASKETBALL.get();
    }

    @Override
    protected float getGravity() {
        return 0.055F;
    }

    @Override
    public void tick() {
        super.tick();

        if (!level().isClientSide && scoreCooldown > 0) {
            scoreCooldown--;
        }
        if (!level().isClientSide && tickCount > 1200) {
            discard();
        }
    }

    @Override
    protected void onHitBlock(BlockHitResult result) {
        super.onHitBlock(result);

        Vec3 movement = getDeltaMovement();
        double vertical = Math.abs(movement.y) * 0.62D;
        if (vertical < 0.06D) {
            vertical = 0.0D;
        }
        setDeltaMovement(movement.x * 0.78D, vertical, movement.z * 0.78D);
    }

    /**
     * Called by {@link com.serenecraft.block.BasketballHoopBlock} when the ball
     * falls through the ring.
     */
    public void onPassThroughHoop(ServerLevel level, BlockPos pos) {
        if (scoreCooldown > 0 || getDeltaMovement().y >= -0.02D) {
            return;
        }
        scoreCooldown = 20;

        level.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.75F, 1.8F);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER,
                pos.getX() + 0.5D, pos.getY() - 0.15D, pos.getZ() + 0.5D,
                14, 0.35D, 0.2D, 0.35D, 0.02D);

        Entity owner = getOwner();
        if (owner instanceof Player player) {
            player.displayClientMessage(
                    Component.translatable("message.serenecraft.basketball_score")
                            .withStyle(ChatFormatting.GOLD),
                    true);
            player.giveExperiencePoints(1);
        }
    }

    @Override
    public void playerTouch(Player player) {
        if (!level().isClientSide && tickCount > 20) {
            if (player.getInventory().add(new ItemStack(getDefaultItem()))) {
                discard();
            }
        }
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return NetworkHooks.getEntitySpawningPacket(this);
    }
}
