package com.serenecraft.registry;

import com.serenecraft.SereneCraft;
import com.serenecraft.item.BadmintonRacketItem;
import com.serenecraft.item.BasketballItem;
import com.serenecraft.item.KitchenKnifeItem;
import com.serenecraft.item.ShuttlecockItem;
import com.serenecraft.item.SportsDrinkItem;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.BowlFoodItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemNameBlockItem;
import net.minecraft.world.item.Rarity;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, SereneCraft.MODID);

    /* ------------------------------------------------------------------ */
    /* Sports                                                              */
    /* ------------------------------------------------------------------ */

    public static final RegistryObject<Item> BADMINTON_RACKET = ITEMS.register("badminton_racket",
            () -> new BadmintonRacketItem(new Item.Properties().durability(250)));

    public static final RegistryObject<Item> SHUTTLECOCK = ITEMS.register("shuttlecock",
            () -> new ShuttlecockItem(new Item.Properties().stacksTo(16)));

    public static final RegistryObject<Item> BASKETBALL = ITEMS.register("basketball",
            () -> new BasketballItem(new Item.Properties().stacksTo(16)));

    public static final RegistryObject<Item> SPORTS_DRINK = ITEMS.register("sports_drink",
            () -> new SportsDrinkItem(new Item.Properties()
                    .stacksTo(1)
                    .food(new FoodProperties.Builder()
                            .nutrition(2)
                            .saturationMod(0.4F)
                            .alwaysEat()
                            .effect(() -> new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 900, 0), 1.0F)
                            .effect(() -> new MobEffectInstance(MobEffects.SATURATION, 40, 0), 1.0F)
                            .build())));

    public static final RegistryObject<Item> CHAMPION_TROPHY = ITEMS.register("champion_trophy",
            () -> new Item(new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)));

    /* ------------------------------------------------------------------ */
    /* Kitchen and farming                                                 */
    /* ------------------------------------------------------------------ */

    public static final RegistryObject<Item> KITCHEN_KNIFE = ITEMS.register("kitchen_knife",
            () -> new KitchenKnifeItem(new Item.Properties().durability(180)));

    public static final RegistryObject<Item> RICE_SEEDS = ITEMS.register("rice_seeds",
            () -> new ItemNameBlockItem(ModBlocks.RICE_CROP.get(), new Item.Properties()));

    public static final RegistryObject<Item> CHILI_SEEDS = ITEMS.register("chili_seeds",
            () -> new ItemNameBlockItem(ModBlocks.CHILI_CROP.get(), new Item.Properties()));

    public static final RegistryObject<Item> SCALLION_SEEDS = ITEMS.register("scallion_seeds",
            () -> new ItemNameBlockItem(ModBlocks.SCALLION_CROP.get(), new Item.Properties()));

    public static final RegistryObject<Item> RICE = food("rice", 2, 0.3F);
    public static final RegistryObject<Item> CHILI = food("chili", 1, 0.2F);
    public static final RegistryObject<Item> SCALLION = food("scallion", 1, 0.2F);

    public static final RegistryObject<Item> CHILI_FLAKES = ITEMS.register("chili_flakes",
            () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> CHOPPED_SCALLION = ITEMS.register("chopped_scallion",
            () -> new Item(new Item.Properties()));
    public static final RegistryObject<Item> RAW_FRIES = ITEMS.register("raw_fries",
            () -> new Item(new Item.Properties()));

    public static final RegistryObject<Item> FRIES = food("fries", 5, 0.6F);
    public static final RegistryObject<Item> COOKED_RICE = food("cooked_rice", 4, 0.5F);

    public static final RegistryObject<Item> FRIED_RICE = ITEMS.register("fried_rice",
            () -> new BowlFoodItem(new Item.Properties().stacksTo(1)
                    .food(new FoodProperties.Builder().nutrition(9).saturationMod(0.8F).build())));

    public static final RegistryObject<Item> SCALLION_PANCAKE = food("scallion_pancake", 6, 0.7F);

    public static final RegistryObject<Item> RAW_DUMPLINGS = ITEMS.register("raw_dumplings",
            () -> new Item(new Item.Properties()));

    public static final RegistryObject<Item> DUMPLINGS = food("dumplings", 8, 0.8F);

    public static final RegistryObject<Item> HOTPOT = ITEMS.register("hotpot",
            () -> new BowlFoodItem(new Item.Properties().stacksTo(1)
                    .food(new FoodProperties.Builder()
                            .nutrition(12)
                            .saturationMod(1.0F)
                            .effect(() -> new MobEffectInstance(MobEffects.REGENERATION, 100, 0), 1.0F)
                            .build())));

    /* ------------------------------------------------------------------ */
    /* Exploration                                                         */
    /* ------------------------------------------------------------------ */

    public static final RegistryObject<Item> ANCIENT_COIN = ITEMS.register("ancient_coin",
            () -> new Item(new Item.Properties().rarity(Rarity.UNCOMMON)));
    public static final RegistryObject<Item> RELIC_FRAGMENT = ITEMS.register("relic_fragment",
            () -> new Item(new Item.Properties().rarity(Rarity.RARE)));

    /* ------------------------------------------------------------------ */
    /* Block items                                                         */
    /* ------------------------------------------------------------------ */

    public static final RegistryObject<Item> STOVE = blockItem("stove", ModBlocks.STOVE);
    public static final RegistryObject<Item> CUTTING_BOARD = blockItem("cutting_board", ModBlocks.CUTTING_BOARD);
    public static final RegistryObject<Item> BASKETBALL_HOOP = blockItem("basketball_hoop", ModBlocks.BASKETBALL_HOOP);
    public static final RegistryObject<Item> BADMINTON_NET = blockItem("badminton_net", ModBlocks.BADMINTON_NET);
    public static final RegistryObject<Item> ANCIENT_LANTERN = blockItem("ancient_lantern", ModBlocks.ANCIENT_LANTERN);

    private static RegistryObject<Item> food(String name, int nutrition, float saturation) {
        return ITEMS.register(name, () -> new Item(new Item.Properties()
                .food(new FoodProperties.Builder()
                        .nutrition(nutrition)
                        .saturationMod(saturation)
                        .build())));
    }

    private static RegistryObject<Item> blockItem(String name, RegistryObject<? extends net.minecraft.world.level.block.Block> block) {
        return ITEMS.register(name, () -> new BlockItem(block.get(), new Item.Properties()));
    }

    public static void register(IEventBus bus) {
        ITEMS.register(bus);
    }

    private ModItems() {
    }
}
