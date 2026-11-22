package com.serenecraft.entity;

import com.serenecraft.registry.ModEntities;
import com.serenecraft.registry.ModItems;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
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

public class ShuttlecockEntity extends ThrowableItemProjectile {
    public ShuttlecockEntity(EntityType<? extends ShuttlecockEntity> type, Level level) {
        super(type, level);
    }

    public ShuttlecockEntity(Level level, LivingEntity shooter) {
        super(ModEntities.SHUTTLECOCK.get(), shooter, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModItems.SHUTTLECOCK.get();
    }

    @Override
    protected float getGravity() {
        return 0.018F;
    }

    @Override
    public void tick() {
        super.tick();

        if (!level().isClientSide) {
            Vec3 movement = getDeltaMovement();
            setDeltaMovement(movement.x * 0.94D, movement.y * 0.97D, movement.z * 0.94D);
            if (tickCount > 300) {
                discard();
            }
        }
    }

    @Override
    protected void onHitBlock(BlockHitResult result) {
        super.onHitBlock(result);
        Vec3 movement = getDeltaMovement();
        setDeltaMovement(movement.x * 0.55D, Math.abs(movement.y) * 0.25D + 0.05D, movement.z * 0.55D);
    }

    @Override
    public void playerTouch(Player player) {
        if (!level().isClientSide && tickCount > 4) {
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
