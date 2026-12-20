"""Generate the SereneCraft 1.1 "Summer Sports Festival" assets.

Run after tools/generate_assets.py; this script only adds/merges the new content
so the existing 1.0 assets stay untouched.
"""
import json
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "src" / "main" / "resources"
A = ROOT / "assets" / "serenecraft"
D = ROOT / "data" / "serenecraft"
M = ROOT / "data" / "minecraft"
for p in [A / "models" / "item", A / "models" / "block", A / "blockstates",
          A / "textures" / "item", A / "textures" / "block", A / "textures" / "entity",
          A / "lang", D / "recipes", D / "loot_tables" / "blocks",
          D / "loot_tables" / "chests", D / "worldgen" / "configured_feature",
          D / "worldgen" / "placed_feature", D / "forge" / "biome_modifier",
          D / "advancements"]:
    p.mkdir(parents=True, exist_ok=True)

BLACK = (28, 22, 18, 255)
DARK = (58, 43, 30, 255)
BROWN = (125, 82, 47, 255)
WHITE = (246, 243, 231, 255)
GRAY = (150, 150, 145, 255)
ORANGE = (214, 108, 38, 255)
GOLD = (235, 188, 62, 255)
DARKGOLD = (145, 98, 20, 255)
RED = (196, 55, 45, 255)
DARKRED = (97, 24, 22, 255)
GREEN = (74, 133, 58, 255)
DARKGREEN = (37, 78, 38, 255)
LIGHTGREEN = (137, 188, 92, 255)
BLUE = (48, 137, 168, 255)
DARKBLUE = (26, 75, 100, 255)
CYAN = (89, 220, 210, 255)
CREAM = (245, 226, 184, 255)
PINK = (239, 148, 142, 255)


def j(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def item_tex(name, fn):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    im.save(A / "textures" / "item" / name)


def block_tex(name, fn):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    im.save(A / "textures" / "block" / name)


# --------------------------------------------------------------------------
# item textures
# --------------------------------------------------------------------------
def volleyball(d):
    d.ellipse((1, 1, 14, 14), fill=WHITE, outline=BLACK)
    d.arc((0, 1, 15, 15), 200, 340, fill=BLUE, width=2)
    d.arc((0, 1, 15, 15), 20, 160, fill=BLUE, width=2)
    d.line((8, 2, 8, 13), fill=GRAY)
    d.line((2, 8, 13, 8), fill=GRAY)
    d.arc((3, 3, 12, 12), 200, 340, fill=BLUE, width=1)


def horn(d):
    d.polygon([(2, 12), (4, 7), (8, 3), (12, 2), (14, 4), (9, 7), (7, 10),
               (6, 14)], fill=GOLD, outline=DARKGOLD)
    d.polygon([(3, 12), (5, 8), (9, 4), (11, 4), (7, 8), (5, 13)],
              fill=(255, 235, 150, 255))
    d.line((8, 10, 12, 5), fill=DARKGOLD)
    d.rectangle((2, 12, 4, 15), fill=BROWN, outline=DARK)


def tomato(d):
    d.ellipse((2, 3, 13, 14), fill=(210, 58, 42, 255), outline=DARKRED)
    d.arc((3, 5, 12, 13), 200, 340, fill=(245, 125, 95, 255))
    d.polygon([(6, 3), (8, 1), (10, 3), (8, 5)], fill=GREEN, outline=DARKGREEN)
    d.line((8, 2, 8, 6), fill=DARKGREEN)
    d.point((5, 6), fill=(255, 185, 165, 255))


def cucumber(d):
    d.ellipse((6, 1, 10, 5), fill=GREEN, outline=DARKGREEN)
    d.polygon([(6, 4), (4, 8), (5, 14), (7, 15), (9, 14), (11, 8), (10, 4)],
              fill=(68, 132, 61, 255), outline=DARKGREEN)
    for x, y in [(6, 7), (9, 8), (7, 11), (10, 11), (7, 14)]:
        d.point((x, y), fill=(175, 215, 115, 255))
    d.line((5, 5, 7, 3), fill=LIGHTGREEN)


def tomato_seeds(d):
    for x, y in [(4, 4), (8, 3), (11, 6), (5, 9), (9, 10), (12, 12)]:
        d.ellipse((x, y, x + 2, y + 3), fill=(224, 187, 120, 255), outline=DARK)


def cucumber_seeds(d):
    for x, y in [(3, 5), (7, 3), (11, 5), (5, 9), (9, 10), (12, 12)]:
        d.ellipse((x, y, x + 2, y + 3), fill=(202, 221, 166, 255), outline=DARK)


def bowl(d, base_color, garnish_color=None, garnish2=None):
    d.ellipse((1, 6, 14, 15), fill=(220, 210, 190, 255), outline=(120, 85, 55, 255))
    d.ellipse((3, 7, 12, 12), fill=base_color, outline=(120, 85, 55, 255))
    if garnish_color:
        for x, y in [(5, 8), (8, 7), (10, 9)]:
            d.point((x, y), fill=garnish_color)
    if garnish2:
        for x, y in [(6, 10), (9, 10)]:
            d.point((x, y), fill=garnish2)
    d.arc((1, 9, 14, 16), 10, 170, fill=(160, 140, 110, 255))


def tomato_egg(d):
    bowl(d, (230, 177, 54, 255), RED, GREEN)


def cold_noodles(d):
    bowl(d, (238, 221, 168, 255), (94, 150, 63, 255), RED)
    for x in range(4, 12, 2):
        d.line((x, 8, x + 1, 11), fill=(212, 190, 125, 255))


def cucumber_salad(d):
    bowl(d, (106, 164, 76, 255), (222, 240, 190, 255), RED)


def bubble_tea(d):
    d.polygon([(4, 2), (11, 2), (10, 14), (5, 14)], fill=(196, 152, 103, 255),
              outline=(100, 65, 40, 255))
    d.rectangle((4, 2, 11, 4), fill=(236, 226, 210, 255), outline=(120, 100, 80, 255))
    d.line((9, 3, 11, 0), fill=(220, 90, 120, 255))
    for x, y in [(6, 11), (8, 12), (9, 10), (7, 13)]:
        d.point((x, y), fill=(48, 34, 28, 255))
    d.line((5, 6, 5, 10), fill=(225, 183, 135, 255))


def smoothie(d):
    d.polygon([(4, 2), (11, 2), (10, 14), (5, 14)], fill=PINK,
              outline=(120, 60, 65, 255))
    d.rectangle((4, 2, 11, 4), fill=WHITE, outline=(120, 100, 80, 255))
    d.line((9, 3, 11, 0), fill=GREEN)
    d.point((6, 6), fill=WHITE)
    d.point((9, 8), fill=(255, 200, 195, 255))


def ice_cream(d):
    d.polygon([(5, 7), (11, 7), (9, 15), (7, 15)], fill=(214, 170, 105, 255),
              outline=DARK)
    d.ellipse((3, 2, 8, 8), fill=PINK, outline=(150, 80, 80, 255))
    d.ellipse((7, 2, 12, 8), fill=CREAM, outline=(150, 120, 70, 255))
    d.ellipse((5, 1, 10, 6), fill=(245, 235, 220, 255), outline=(150, 120, 70, 255))
    d.point((6, 2), fill=RED)


item_tex("volleyball.png", volleyball)
item_tex("champion_horn.png", horn)
item_tex("tomato.png", tomato)
item_tex("cucumber.png", cucumber)
item_tex("tomato_seeds.png", tomato_seeds)
item_tex("cucumber_seeds.png", cucumber_seeds)
item_tex("tomato_egg.png", tomato_egg)
item_tex("cold_noodles.png", cold_noodles)
item_tex("cucumber_salad.png", cucumber_salad)
item_tex("pearl_milk_tea.png", bubble_tea)
item_tex("melon_smoothie.png", smoothie)
item_tex("ice_cream.png", ice_cream)


def volleyball_band(d):
    d.rectangle((0, 0, 15, 15), fill=(42, 96, 130, 255))
    d.rectangle((0, 5, 15, 9), fill=(236, 240, 235, 255))


block_tex("volleyball_band.png", volleyball_band)


# --------------------------------------------------------------------------
# crop textures
# --------------------------------------------------------------------------
def crop(kind, stage):
    def draw(d):
        height = 2 + stage * 1.7
        base = 15
        top = int(base - height)
        stem = DARKGREEN if kind == "tomato" else GREEN
        leaf = GREEN if kind == "tomato" else LIGHTGREEN
        d.line((8, base, 8, top), fill=stem)
        for i in range(1, 4):
            y = base - int(height * i / 4)
            d.line((8, y, 5, y - 1), fill=leaf)
            d.line((8, y, 11, y - 1), fill=leaf)
        if kind == "tomato" and stage >= 5:
            for x, y in [(5, top + 3), (9, top + 2), (11, top + 5)]:
                d.ellipse((x, y, x + 3, y + 3), fill=RED, outline=DARKRED)
                d.point((x + 1, y + 1), fill=(245, 125, 95, 255))
        if kind == "cucumber" and stage >= 5:
            for x, y in [(4, top + 4), (10, top + 2)]:
                d.ellipse((x, y, x + 2, y + 6), fill=(68, 132, 61, 255), outline=DARKGREEN)
                d.point((x + 1, y + 2), fill=LIGHTGREEN)
    return draw


for kind in ("tomato", "cucumber"):
    for stage in range(8):
        block_tex(f"{kind}_crop_stage{stage}.png", crop(kind, stage))


# --------------------------------------------------------------------------
# boss texture: tinted vanilla zombie skin (64x64)
# --------------------------------------------------------------------------
def find_client_jar() -> Path:
    """Locate the 1.20.1 client jar: env override, gradle cache, or launcher profile."""
    import os
    env = os.environ.get("MINECRAFT_CLIENT_JAR")
    if env:
        p = Path(env)
        if p.is_file():
            return p
    rel = Path("caches/forge_gradle/minecraft_repo/versions/1.20.1/client-extra.jar")
    for base in (Path.home() / ".gradle", Path.home() / "AppData" / "Local" / "forge_gradle"):
        p = base / rel
        if p.is_file():
            return p
    raise SystemExit(
        "未找到 1.20.1 客户端 jar：请设置环境变量 MINECRAFT_CLIENT_JAR 指向 client-extra.jar"
    )


client_jar = find_client_jar()
with zipfile.ZipFile(client_jar) as z:
    raw = z.read("assets/minecraft/textures/entity/zombie/zombie.png")
base = Image.open(__import__("io").BytesIO(raw)).convert("RGBA")
px = base.load()
for y in range(base.height):
    for x in range(base.width):
        r, g, b, a = px[x, y]
        if a:
            px[x, y] = (min(255, int(r * 1.10 + 25)),
                        min(255, int(g * 0.82 + 30)),
                        min(255, int(b * 0.45 + 15)), a)
# glowing eyes on the front face
for x, y in [(9, 11), (10, 11), (13, 11), (14, 11)]:
    if x < base.width and y < base.height:
        px[x, y] = (90, 240, 225, 255)
base.save(A / "textures" / "entity" / "ancient_champion.png")


# --------------------------------------------------------------------------
# models
# --------------------------------------------------------------------------
new_items = ["volleyball", "champion_horn", "tomato_seeds", "cucumber_seeds",
             "tomato", "cucumber", "tomato_egg", "cold_noodles", "cucumber_salad",
             "pearl_milk_tea", "melon_smoothie", "ice_cream"]
for name in new_items:
    j(A / "models" / "item" / f"{name}.json",
      {"parent": "minecraft:item/generated",
       "textures": {"layer0": f"serenecraft:item/{name}"}})

j(A / "models" / "item" / "volleyball_net.json", {"parent": "serenecraft:block/volleyball_net"})

faces = lambda t: {k: {"texture": t} for k in ("up", "down", "north", "south", "east", "west")}
j(A / "models" / "block" / "volleyball_net.json", {
    "textures": {"particle": "serenecraft:block/net", "net": "serenecraft:block/net",
                 "band": "serenecraft:block/volleyball_band",
                 "pole": "serenecraft:block/net_pole"},
    "elements": [
        {"from": [0, 0, 7], "to": [1, 16, 9], "faces": faces("#pole")},
        {"from": [15, 0, 7], "to": [16, 16, 9], "faces": faces("#pole")},
        {"from": [0, 1, 7.5], "to": [16, 15, 8.5], "faces": faces("#net")},
        {"from": [0, 15, 7.2], "to": [16, 16, 8.8], "faces": faces("#band")},
        {"from": [0, 8, 7.4], "to": [16, 9, 8.6], "faces": faces("#band")}
    ]})

for kind in ("tomato", "cucumber"):
    for stage in range(8):
        j(A / "models" / "block" / f"{kind}_crop_stage{stage}.json",
          {"parent": "minecraft:block/crop",
           "textures": {"crop": f"serenecraft:block/{kind}_crop_stage{stage}"}})

# blockstates
variants = {}
for facing, y in [("north", 0), ("east", 90), ("south", 180), ("west", 270)]:
    entry = {"model": "serenecraft:block/volleyball_net"}
    if y:
        entry["y"] = y
    variants[f"facing={facing}"] = entry
j(A / "blockstates" / "volleyball_net.json", {"variants": variants})
for kind in ("tomato", "cucumber"):
    j(A / "blockstates" / f"{kind}_crop.json", {"variants": {
        f"age={stage}": {"model": f"serenecraft:block/{kind}_crop_stage{stage}"}
        for stage in range(8)}})


# --------------------------------------------------------------------------
# recipes
# --------------------------------------------------------------------------
recipes = {}
recipes["volleyball"] = {"type": "minecraft:crafting_shaped",
    "pattern": ["LLL", "LBL", "LLL"],
    "key": {"L": {"item": "minecraft:leather"}, "B": {"item": "minecraft:blue_dye"}},
    "result": {"item": "serenecraft:volleyball"}}
recipes["volleyball_net"] = {"type": "minecraft:crafting_shaped",
    "pattern": ["SSS", "WBW", "SSS"],
    "key": {"S": {"item": "minecraft:stick"}, "W": {"item": "minecraft:white_wool"},
            "B": {"item": "minecraft:blue_dye"}},
    "result": {"item": "serenecraft:volleyball_net"}}
recipes["champion_horn"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:goat_horn"},
                    {"item": "serenecraft:ancient_coin"},
                    {"item": "minecraft:gold_ingot"}],
    "result": {"item": "serenecraft:champion_horn"}}
recipes["tomato_seeds"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:wheat_seeds"}, {"item": "minecraft:sweet_berries"}],
    "result": {"item": "serenecraft:tomato_seeds", "count": 2}}
recipes["cucumber_seeds"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:wheat_seeds"}, {"item": "minecraft:vine"}],
    "result": {"item": "serenecraft:cucumber_seeds", "count": 2}}
recipes["tomato_egg"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:bowl"}, {"item": "serenecraft:tomato"},
                    {"item": "minecraft:egg"}, {"item": "serenecraft:chopped_scallion"}],
    "result": {"item": "serenecraft:tomato_egg"}}
recipes["cold_noodles"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:bowl"}, {"item": "minecraft:wheat"},
                    {"item": "serenecraft:cucumber"},
                    {"item": "serenecraft:chopped_scallion"},
                    {"item": "serenecraft:chili_flakes"}],
    "result": {"item": "serenecraft:cold_noodles"}}
recipes["cucumber_salad"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:bowl"}, {"item": "serenecraft:cucumber"},
                    {"item": "serenecraft:chili_flakes"},
                    {"item": "serenecraft:chopped_scallion"}],
    "result": {"item": "serenecraft:cucumber_salad"}}
recipes["pearl_milk_tea"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:glass_bottle"}, {"item": "minecraft:milk_bucket"},
                    {"item": "minecraft:sugar"}, {"item": "minecraft:kelp"}],
    "result": {"item": "serenecraft:pearl_milk_tea"}}
recipes["melon_smoothie"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:glass_bottle"}, {"item": "minecraft:melon_slice"},
                    {"item": "minecraft:snowball"}, {"item": "minecraft:sugar"}],
    "result": {"item": "serenecraft:melon_smoothie"}}
recipes["ice_cream"] = {"type": "minecraft:crafting_shapeless",
    "ingredients": [{"item": "minecraft:snowball"}, {"item": "minecraft:sugar"},
                    {"item": "minecraft:milk_bucket"}],
    "result": {"item": "serenecraft:ice_cream"}}
for name, obj in recipes.items():
    j(D / "recipes" / f"{name}.json", obj)


# --------------------------------------------------------------------------
# loot
# --------------------------------------------------------------------------
j(D / "loot_tables" / "blocks" / "volleyball_net.json", {
    "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": "serenecraft:volleyball_net"}],
        "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    "random_sequence": "serenecraft:blocks/volleyball_net"})

for kind, lo, hi in [("tomato", 2, 3), ("cucumber", 2, 4)]:
    j(D / "loot_tables" / "blocks" / f"{kind}_crop.json", {
        "type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item",
                                      "name": f"serenecraft:{kind}_seeds"}],
             "conditions": [{"condition": "minecraft:survives_explosion"}]},
            {"rolls": 1, "entries": [{"type": "minecraft:item",
                                      "name": f"serenecraft:{kind}",
                "functions": [{"function": "minecraft:set_count",
                               "count": {"min": lo, "max": hi}}]}],
             "conditions": [{"condition": "minecraft:block_state_property",
                             "block": f"serenecraft:{kind}_crop",
                             "properties": {"age": "7"}},
                            {"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": f"serenecraft:blocks/{kind}_crop"})

j(D / "loot_tables" / "chests" / "beach_court.json", {
    "type": "minecraft:chest", "pools": [{"rolls": {"min": 3, "max": 5}, "entries": [
        {"type": "minecraft:item", "name": "serenecraft:volleyball", "weight": 10,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
        {"type": "minecraft:item", "name": "serenecraft:volleyball_net", "weight": 4},
        {"type": "minecraft:item", "name": "serenecraft:sports_drink", "weight": 6},
        {"type": "minecraft:item", "name": "serenecraft:pearl_milk_tea", "weight": 2},
        {"type": "minecraft:item", "name": "serenecraft:tomato_seeds", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
        {"type": "minecraft:item", "name": "serenecraft:cucumber_seeds", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
        {"type": "minecraft:item", "name": "minecraft:gold_ingot", "weight": 4,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
        {"type": "minecraft:empty", "weight": 5}
    ]}], "random_sequence": "serenecraft:chests/beach_court"})

# add the horn to the shrine chest without rewriting the whole table by hand
shrine = json.loads((D / "loot_tables" / "chests" / "ancient_shrine.json").read_text(encoding="utf-8"))
entries = shrine["pools"][0]["entries"]
if not any(e.get("name") == "serenecraft:champion_horn" for e in entries):
    entries.insert(0, {"type": "minecraft:item", "name": "serenecraft:champion_horn", "weight": 2})
j(D / "loot_tables" / "chests" / "ancient_shrine.json", shrine)


# --------------------------------------------------------------------------
# worldgen
# --------------------------------------------------------------------------
j(D / "worldgen" / "configured_feature" / "beach_court.json",
  {"type": "serenecraft:beach_court", "config": {}})
j(D / "worldgen" / "placed_feature" / "beach_court.json", {
    "feature": "serenecraft:beach_court", "placement": [
        {"type": "minecraft:rarity_filter", "chance": 18},
        {"type": "minecraft:in_square"},
        {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
        {"type": "minecraft:biome"}]})
j(D / "forge" / "biome_modifier" / "add_beach_court.json", {
    "type": "forge:add_features", "biomes": "#minecraft:is_beach",
    "features": "serenecraft:beach_court", "step": "surface_structures"})


# --------------------------------------------------------------------------
# tags
# --------------------------------------------------------------------------
def merge_tag(path, values):
    obj = json.loads(path.read_text(encoding="utf-8"))
    existing = obj.get("values", [])
    for value in values:
        if value not in existing:
            existing.append(value)
    obj["values"] = existing
    j(path, obj)


merge_tag(M / "tags" / "blocks" / "crops.json",
          ["serenecraft:tomato_crop", "serenecraft:cucumber_crop"])
merge_tag(M / "tags" / "blocks" / "mineable" / "axe.json",
          ["serenecraft:volleyball_net"])


# --------------------------------------------------------------------------
# advancements
# --------------------------------------------------------------------------
j(D / "advancements" / "volleyball_day.json", {
    "parent": "serenecraft:root",
    "display": {"icon": {"item": "serenecraft:volleyball"},
                "title": {"translate": "advancements.serenecraft.volleyball_day.title"},
                "description": {"translate": "advancements.serenecraft.volleyball_day.description"},
                "frame": "task", "show_toast": True, "announce_to_chat": True},
    "criteria": {"has_item": {"trigger": "minecraft:inventory_changed",
                              "conditions": {"items": [{"items": ["serenecraft:volleyball"]}]}}}})
j(D / "advancements" / "champion_slayer.json", {
    "parent": "serenecraft:root",
    "display": {"icon": {"item": "serenecraft:champion_trophy"},
                "title": {"translate": "advancements.serenecraft.champion_slayer.title"},
                "description": {"translate": "advancements.serenecraft.champion_slayer.description"},
                "frame": "challenge", "show_toast": True, "announce_to_chat": True},
    "criteria": {"kill": {"trigger": "minecraft:player_killed_entity",
                          "conditions": {"entity": {"type": "serenecraft:ancient_champion"}}}}})


# --------------------------------------------------------------------------
# lang merge
# --------------------------------------------------------------------------
en = {
    "block.serenecraft.volleyball_net": "Volleyball Net",
    "block.serenecraft.tomato_crop": "Tomato Plant",
    "block.serenecraft.cucumber_crop": "Cucumber Vine",
    "item.serenecraft.volleyball": "Volleyball",
    "item.serenecraft.champion_horn": "Champion's Horn",
    "item.serenecraft.tomato_seeds": "Tomato Seeds",
    "item.serenecraft.cucumber_seeds": "Cucumber Seeds",
    "item.serenecraft.tomato": "Tomato",
    "item.serenecraft.cucumber": "Cucumber",
    "item.serenecraft.tomato_egg": "Tomato & Egg",
    "item.serenecraft.cold_noodles": "Cold Noodles",
    "item.serenecraft.cucumber_salad": "Smashed Cucumber Salad",
    "item.serenecraft.pearl_milk_tea": "Pearl Milk Tea",
    "item.serenecraft.melon_smoothie": "Melon Smoothie",
    "item.serenecraft.ice_cream": "Ice Cream",
    "entity.serenecraft.ancient_champion": "Ancient Champion",
    "item.serenecraft.volleyball.desc": "A light ball that floats and bounces. Serve it over the net!",
    "item.serenecraft.champion_horn.desc": "Right-click to summon the Ancient Champion. Bring friends.",
    "item.serenecraft.pearl_milk_tea.desc": "Cold, sweet and chewy. A summer favourite.",
    "item.serenecraft.melon_smoothie.desc": "Icy melon blended with a little sugar.",
    "message.serenecraft.champion.summoned": "The Ancient Champion answers the horn!",
    "message.serenecraft.champion.no_space": "Not enough room to summon the champion.",
    "advancements.serenecraft.volleyball_day.title": "Beach Day",
    "advancements.serenecraft.volleyball_day.description": "Get a volleyball.",
    "advancements.serenecraft.champion_slayer.title": "Undisputed Champion",
    "advancements.serenecraft.champion_slayer.description": "Defeat the Ancient Champion.",
}
zh = {
    "block.serenecraft.volleyball_net": "排球网",
    "block.serenecraft.tomato_crop": "番茄",
    "block.serenecraft.cucumber_crop": "黄瓜",
    "item.serenecraft.volleyball": "排球",
    "item.serenecraft.champion_horn": "冠军号角",
    "item.serenecraft.tomato_seeds": "番茄种子",
    "item.serenecraft.cucumber_seeds": "黄瓜种子",
    "item.serenecraft.tomato": "番茄",
    "item.serenecraft.cucumber": "黄瓜",
    "item.serenecraft.tomato_egg": "番茄炒蛋",
    "item.serenecraft.cold_noodles": "凉面",
    "item.serenecraft.cucumber_salad": "拍黄瓜",
    "item.serenecraft.pearl_milk_tea": "珍珠奶茶",
    "item.serenecraft.melon_smoothie": "西瓜冰沙",
    "item.serenecraft.ice_cream": "冰淇淋",
    "entity.serenecraft.ancient_champion": "远古冠军",
    "item.serenecraft.volleyball.desc": "轻盈、会飘的球。把它打过网！",
    "item.serenecraft.champion_horn.desc": "右键召唤远古冠军。建议带上朋友。",
    "item.serenecraft.pearl_milk_tea.desc": "冰凉香甜，还有嚼劲。夏日限定。",
    "item.serenecraft.melon_smoothie.desc": "西瓜加冰打成的沙冰。",
    "message.serenecraft.champion.summoned": "远古冠军回应了号角！",
    "message.serenecraft.champion.no_space": "这里没有足够空间召唤冠军。",
    "advancements.serenecraft.volleyball_day.title": "海滩假日",
    "advancements.serenecraft.volleyball_day.description": "获得一个排球。",
    "advancements.serenecraft.champion_slayer.title": "无可争议的冠军",
    "advancements.serenecraft.champion_slayer.description": "击败远古冠军。",
}
for filename, additions in [("en_us.json", en), ("zh_cn.json", zh)]:
    path = A / "lang" / filename
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data.update(additions)
    j(path, data)


print("v1.1 assets generated")
