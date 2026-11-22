package com.serenecraft.client.screen;

import com.serenecraft.menu.StoveMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

public class StoveScreen extends AbstractContainerScreen<StoveMenu> {
    private static final ResourceLocation TEXTURE =
            new ResourceLocation("serenecraft", "textures/gui/stove.png");

    public StoveScreen(StoveMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.imageWidth = 176;
        this.imageHeight = 166;
        this.inventoryLabelY = this.imageHeight - 94;
    }

    @Override
    protected void renderBg(GuiGraphics graphics, float partialTick, int mouseX, int mouseY) {
        int x = this.leftPos;
        int y = this.topPos;

        graphics.blit(TEXTURE, x, y, 0, 0, this.imageWidth, this.imageHeight);

        int lit = this.menu.getLitProgress();
        if (lit > 0) {
            graphics.blit(TEXTURE, x + 56, y + 36 + 12 - lit, 176, 12 - lit, 14, lit + 1);
        }

        int cook = this.menu.getCookProgress();
        if (cook > 0) {
            graphics.blit(TEXTURE, x + 79, y + 34, 176, 14, cook + 1, 16);
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        this.renderBackground(graphics);
        super.render(graphics, mouseX, mouseY, partialTick);
        this.renderTooltip(graphics, mouseX, mouseY);
    }
}
