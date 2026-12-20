import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Documents\deepseek-harness\default-workspace\serenecraft\src\main\resources")
A = ROOT / "assets" / "serenecraft"
D = ROOT / "data" / "serenecraft"
M = ROOT / "data" / "minecraft"
for p in [A / "models" / "item", A / "models" / "block", A / "blockstates",
          A / "textures" / "item", A / "textures" / "block", A / "textures" / "gui",
          A / "lang", D / "recipes", D / "loot_tables" / "blocks", D / "loot_tables" / "chests",
          D / "worldgen" / "configured_feature", D / "worldgen" / "placed_feature",
          D / "forge" / "biome_modifier", D / "advancements",
          M / "tags" / "blocks" / "mineable"]:
    p.mkdir(parents=True, exist_ok=True)


def j(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def tex(name, fn, size=(16, 16)):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    im.save(A / "textures" / "block" / name if size != (176, 166) else A / "textures" / "gui" / name)


def item_tex(name, fn):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    im.save(A / "textures" / "item" / name)


BLACK = (28, 22, 18, 255)
DARK = (58, 43, 30, 255)
BROWN = (125, 82, 47, 255)
LIGHTBROWN = (185, 135, 80, 255)
WHITE = (246, 243, 231, 255)
GRAY = (150, 150, 145, 255)
LIGHT = (225, 225, 215, 255)
ORANGE = (214, 108, 38, 255)
DARKORANGE = (125, 53, 17, 255)
GOLD = (235, 188, 62, 255)
DARKGOLD = (145, 98, 20, 255)
RED = (196, 55, 45, 255)
DARKRED = (97, 24, 22, 255)
GREEN = (74, 133, 58, 255)
DARKGREEN = (37, 78, 38, 255)
LIGHTGREEN = (137, 188, 92, 255)
BLUE = (48, 137, 168, 255)
DARKBLUE = (26, 75, 100, 255)
SILVER = (190, 198, 200, 255)
STEEL = (105, 114, 118, 255)
CYAN = (89, 220, 210, 255)


def basket(d):
    d.ellipse((1, 1, 14, 14), fill=ORANGE, outline=BLACK)
    d.line((8, 2, 8, 13), fill=BLACK)
    d.line((2, 8, 13, 8), fill=BLACK)
    d.arc((0, 0, 15, 15), 205, 335, fill=BLACK)
    d.arc((0, 0, 15, 15), 25, 155, fill=BLACK)
    d.point((4, 4), fill=(250, 180, 110, 255))


def shuttle(d):
    d.ellipse((6, 1, 9, 4), fill=(220, 170, 105, 255), outline=BLACK)
    d.polygon([(6, 4), (3, 12), (5, 14), (8, 5)], fill=WHITE, outline=GRAY)
    d.polygon([(9, 4), (12, 12), (10, 14), (8, 5)], fill=WHITE, outline=GRAY)
    d.line((5, 6, 4, 11), fill=GRAY)
    d.line((10, 6, 11, 11), fill=GRAY)


def racket(d):
    d.line((2, 14, 8, 8), fill=BROWN, width=2)
    d.line((2, 14, 4, 15), fill=DARK, width=1)
    d.ellipse((5, 1, 14, 10), outline=SILVER, width=2)
    for x in range(7, 13, 2):
        d.line((x, 3, x, 8), fill=LIGHT)
    for y in range(3, 9, 2):
        d.line((6, y, 13, y), fill=LIGHT)


def trophy(d):
    d.rectangle((5, 3, 10, 9), fill=GOLD, outline=DARKGOLD)
    d.ellipse((4, 2, 11, 7), fill=GOLD, outline=DARKGOLD)
    d.arc((1, 3, 6, 9), 90, 270, fill=GOLD)
    d.arc((9, 3, 14, 9), 270, 90, fill=GOLD)
    d.rectangle((7, 9, 8, 12), fill=GOLD)
    d.rectangle((4, 12, 11, 14), fill=DARKGOLD)
    d.point((6, 4), fill=(255, 240, 160, 255))


def drink(d):
    d.rectangle((6, 3, 9, 14), fill=BLUE, outline=DARKBLUE)
    d.rectangle((6, 1, 9, 3), fill=ORANGE, outline=DARKORANGE)
    d.rectangle((6, 7, 9, 10), fill=WHITE)
    d.line((7, 8, 8, 9), fill=BLUE)
    d.point((7, 4), fill=(120, 210, 230, 255))


def knife(d):
    d.polygon([(1, 13), (9, 5), (11, 3), (12, 4), (10, 6), (2, 14)], fill=SILVER, outline=STEEL)
    d.rectangle((10, 2, 14, 5), fill=BROWN, outline=DARK)
    d.point((4, 11), fill=WHITE)


def seeds(d, color):
    spots = [(4, 5), (8, 3), (11, 7), (5, 10), (9, 11), (12, 12)]
    for x, y in spots:
        d.ellipse((x, y, x + 2, y + 3), fill=color, outline=DARK)


def rice(d):
    for i, (x, y) in enumerate([(3, 8), (6, 5), (9, 4), (11, 7), (5, 11), (8, 9), (10, 11)]):
        d.line((x, y, x + 2, y - 2), fill=WHITE if i % 2 else LIGHT, width=1)
        d.point((x + 1, y - 1), fill=(215, 205, 180, 255))


def chili(d):
    d.polygon([(7, 3), (10, 4), (12, 8), (10, 13), (7, 14), (5, 10), (6, 6)], fill=RED, outline=DARKRED)
    d.line((7, 4, 7, 2), fill=GREEN, width=2)
    d.line((8, 4, 10, 3), fill=GREEN)
    d.point((9, 7), fill=(240, 100, 80, 255))


def scallion(d):
    for x, top in [(5, 4), (8, 1), (11, 5)]:
        d.line((x, 13, x, top), fill=GREEN, width=2)
        d.line((x, top + 1, x - 2, top + 3), fill=LIGHTGREEN)
    d.rectangle((4, 12, 12, 14), fill=WHITE, outline=GRAY)


def flakes(d):
    for x, y, w, h in [(3, 10, 3, 2), (7, 8, 2, 3), (10, 10, 3, 2), (5, 12, 4, 2), (9, 13, 3, 2)]:
        d.rectangle((x, y, x + w, y + h), fill=RED, outline=DARKRED)


def rings(d):
    for x, y in [(3, 4), (9, 3), (5, 9), (10, 9), (7, 12)]:
        d.ellipse((x, y, x + 4, y + 3), outline=GREEN, width=1)
        d.point((x + 2, y + 1), fill=LIGHTGREEN)


def raw_fries(d):
    for x, y in [(3, 3), (6, 2), (9, 4), (11, 6)]:
        d.line((x, y, x + 2, y + 10), fill=(229, 200, 95, 255), width=2)


def fries(d):
    d.rectangle((4, 8, 12, 14), fill=RED, outline=DARKRED)
    d.polygon([(4, 8), (5, 5), (11, 5), (12, 8)], fill=RED, outline=DARKRED)
    for x, top in [(5, 3), (7, 1), (9, 3), (10, 2)]:
        d.line((x, 4, x, 10), fill=(240, 205, 90, 255), width=1)


def bowl(d, rice_color, garnish=False):
    d.ellipse((2, 7, 13, 14), fill=LIGHT, outline=GRAY)
    d.ellipse((4, 5, 11, 10), fill=rice_color, outline=(220, 210, 190, 255))
    if garnish:
        for x, y, c in [(6, 7, RED), (8, 6, GREEN), (9, 8, ORANGE), (7, 9, GREEN)]:
            d.point((x, y), fill=c)
    d.line((5, 3, 4, 1), fill=(230, 230, 230, 170))
    d.line((9, 3, 10, 1), fill=(230, 230, 230, 170))


def pancake(d):
    d.ellipse((1, 3, 14, 14), fill=(222, 173, 76, 255), outline=(150, 98, 33, 255))
    for x, y in [(4, 6), (9, 5), (6, 10), (10, 9), (7, 7)]:
        d.point((x, y), fill=GREEN)
    d.point((5, 4), fill=(250, 220, 130, 255))


def dumpling(d, cooked):
    color = (225, 186, 92, 255) if cooked else (238, 234, 220, 255)
    for x in (2, 8):
        d.pieslice((x, 5, x + 6, 14), 180, 360, fill=color, outline=(165, 130, 75, 255))
        d.line((x + 1, 10, x + 5, 10), fill=(190, 150, 85, 255))


def hotpot(d):
    d.rectangle((3, 6, 12, 14), fill=(78, 52, 45, 255), outline=BLACK)
    d.rectangle((1, 7, 3, 10), fill=(78, 52, 45, 255), outline=BLACK)
    d.rectangle((12, 7, 14, 10), fill=(78, 52, 45, 255), outline=BLACK)
    d.ellipse((3, 4, 12, 8), fill=(169, 52, 34, 255), outline=DARKRED)
    for x, y, c in [(5, 6, RED), (8, 5, GREEN), (10, 7, LIGHT)]:
        d.point((x, y), fill=c)
    d.line((5, 2, 4, 1), fill=(230, 230, 230, 140))
    d.line((9, 3, 10, 1), fill=(230, 230, 230, 140))


def coin(d):
    d.ellipse((1, 1, 14, 14), fill=GOLD, outline=DARKGOLD)
    d.ellipse((3, 3, 12, 12), outline=(180, 130, 45, 255))
    d.rectangle((6, 6, 9, 9), fill=DARK, outline=(120, 95, 45, 255))
    d.point((5, 4), fill=(255, 240, 160, 255))


def relic(d):
    d.polygon([(3, 12), (5, 4), (9, 2), (13, 7), (11, 13), (6, 14)], fill=CYAN,
              outline=(30, 100, 100, 255))
    d.line((5, 8, 9, 6), fill=GOLD)
    d.line((8, 6, 10, 11), fill=GOLD)
    d.point((7, 4), fill=WHITE)


def stone_bricks(d):
    d.rectangle((0, 0, 15, 15), fill=(88, 84, 80, 255))
    for y in (0, 5, 10):
        d.line((0, y, 15, y), fill=(55, 53, 51, 255))
    for y, offset in [(0, 0), (5, 4), (10, 0)]:
        d.line((offset, y, offset, y + 5), fill=(55, 53, 51, 255))
        d.line((offset + 8, y, offset + 8, y + 5), fill=(55, 53, 51, 255))
    for x, y in [(2, 2), (11, 7), (7, 12)]:
        d.point((x, y), fill=(110, 104, 96, 255))


def stove_front(d, lit):
    stone_bricks(d)
    d.rectangle((3, 1, 12, 4), fill=(60, 58, 55, 255), outline=BLACK)
    d.rectangle((5, 2, 7, 3), fill=(120, 60, 30, 255))
    d.rectangle((8, 2, 10, 3), fill=(120, 60, 30, 255))
    d.rectangle((4, 6, 11, 14), fill=(22, 20, 18, 255), outline=(45, 40, 35, 255))
    if lit:
        d.polygon([(5, 13), (6, 9), (7, 11), (8, 7), (9, 10), (10, 8), (11, 13)], fill=ORANGE)
        d.polygon([(6, 13), (7, 11), (8, 13)], fill=GOLD)
    else:
        d.line((5, 13, 10, 10), fill=(70, 45, 30, 255))


def stove_side(d):
    stone_bricks(d)
    d.rectangle((4, 6, 11, 11), fill=(70, 66, 61, 255), outline=(50, 47, 43, 255))
    d.line((6, 8, 9, 8), fill=(112, 100, 85, 255))


def stove_top(d):
    d.rectangle((0, 0, 15, 15), fill=(74, 70, 65, 255))
    d.ellipse((2, 2, 13, 13), outline=(45, 42, 38, 255), width=2)
    d.ellipse((5, 5, 10, 10), fill=(48, 40, 33, 255), outline=(30, 25, 20, 255))
    d.ellipse((6, 6, 9, 9), fill=(190, 80, 25, 255))
    d.arc((2, 2, 13, 13), 200, 340, fill=(105, 98, 88, 255))


def board_top(d):
    d.rectangle((0, 0, 15, 15), fill=(160, 105, 60, 255))
    for y in (2, 6, 10, 14):
        d.line((0, y, 15, y), fill=(125, 78, 43, 255))
    for x, y in [(4, 4), (9, 8), (11, 3)]:
        d.line((x, y, x + 3, y + 1), fill=(95, 60, 35, 255))
    d.line((3, 12, 6, 12), fill=(95, 60, 35, 255))
    d.point((13, 9), fill=GREEN)


def board_side(d):
    d.rectangle((0, 0, 15, 15), fill=(130, 84, 48, 255))
    for y in (1, 4, 8, 12):
        d.line((0, y, 15, y + 1), fill=(103, 65, 38, 255))


def backboard(d):
    d.rectangle((0, 0, 15, 15), fill=(235, 232, 220, 255), outline=(110, 110, 105, 255))
    d.rectangle((4, 4, 11, 11), outline=(210, 105, 35, 255), width=2)
    d.rectangle((7, 7, 8, 8), fill=(190, 85, 25, 255))


def rim(d):
    d.rectangle((0, 0, 15, 15), fill=ORANGE)
    d.line((0, 0, 15, 0), fill=(245, 150, 70, 255))
    d.line((0, 15, 15, 15), fill=DARKORANGE)


def net(d):
    for i in range(0, 16, 4):
        d.line((i, 0, i - 6, 15), fill=(245, 245, 235, 220))
        d.line((i, 0, i + 6, 15), fill=(220, 220, 210, 200))
    for y in range(0, 16, 5):
        d.line((0, y, 15, y), fill=(240, 240, 230, 180))


def net_band(d):
    d.rectangle((0, 0, 15, 15), fill=(238, 236, 225, 255))
    d.line((0, 2, 15, 2), fill=GRAY)
    d.line((0, 13, 15, 13), fill=GRAY)


def pole(d):
    d.rectangle((0, 0, 15, 15), fill=(125, 82, 47, 255))
    d.line((3, 0, 3, 15), fill=(85, 54, 30, 255))
    d.line((11, 0, 11, 15), fill=(155, 105, 62, 255))


def lantern(d):
    d.rectangle((0, 0, 15, 15), fill=(67, 70, 64, 255))
    for x, y in [(1, 1), (6, 3), (12, 2), (2, 11), (10, 13)]:
        d.rectangle((x, y, x + 2, y + 2), fill=(62, 92, 55, 255))
    d.rectangle((3, 3, 12, 12), fill=(45, 47, 44, 255), outline=(30, 32, 30, 255))
    d.rectangle((5, 5, 10, 10), fill=(25, 35, 30, 255))
    d.line((8, 4, 8, 11), fill=CYAN)
    d.line((5, 8, 10, 8), fill=CYAN)
    d.point((7, 6), fill=GOLD)
    d.point((6, 9), fill=GOLD)


def crop(kind, stage):
    def draw(d):
        h = 2 + stage * 1.7
        base = 15
        top = int(base - h)
        stem = {"rice": GREEN, "chili": DARKGREEN, "scallion": GREEN}[kind]
        leaf = {"rice": LIGHTGREEN, "chili": GREEN, "scallion": LIGHTGREEN}[kind]
        d.line((8, base, 8, top), fill=stem)
        for i in range(1, 4):
            y = base - int(h * i / 4)
            d.line((8, y, 5, y - 1), fill=leaf)
            d.line((8, y, 11, y - 1), fill=leaf)
        if kind == "rice" and stage >= 5:
            for x, y in [(6, top), (8, top - 1), (10, top)]:
                d.line((x, y, x, y + 3), fill=(224, 192, 96, 255))
                d.point((x + 1, y + 1), fill=GOLD)
        if kind == "chili" and stage >= 5:
            for x, y in [(5, top + 3), (10, top + 2)]:
                d.polygon([(x, y), (x + 2, y + 1), (x + 1, y + 4), (x - 1, y + 3)], fill=RED)
        if kind == "scallion":
            d.rectangle((7, 13, 9, 15), fill=(232, 228, 210, 255))
    return draw


# Items
item_tex("basketball.png", basket)
item_tex("shuttlecock.png", shuttle)
item_tex("badminton_racket.png", racket)
item_tex("champion_trophy.png", trophy)
item_tex("sports_drink.png", drink)
item_tex("kitchen_knife.png", knife)
item_tex("rice_seeds.png", lambda d: seeds(d, (214, 190, 125, 255)))
item_tex("chili_seeds.png", lambda d: seeds(d, (170, 80, 58, 255)))
item_tex("scallion_seeds.png", lambda d: seeds(d, (50, 50, 45, 255)))
item_tex("rice.png", rice)
item_tex("chili.png", chili)
item_tex("scallion.png", scallion)
item_tex("chili_flakes.png", flakes)
item_tex("chopped_scallion.png", rings)
item_tex("raw_fries.png", raw_fries)
item_tex("fries.png", fries)
item_tex("cooked_rice.png", lambda d: bowl(d, WHITE))
item_tex("fried_rice.png", lambda d: bowl(d, (232, 205, 120, 255), True))
item_tex("scallion_pancake.png", pancake)
item_tex("raw_dumplings.png", lambda d: dumpling(d, False))
item_tex("dumplings.png", lambda d: dumpling(d, True))
item_tex("hotpot.png", hotpot)
item_tex("ancient_coin.png", coin)
item_tex("relic_fragment.png", relic)

# Blocks
tex("stove_front.png", lambda d: stove_front(d, False))
tex("stove_front_on.png", lambda d: stove_front(d, True))
tex("stove_side.png", stove_side)
tex("stove_top.png", stove_top)
tex("cutting_board_top.png", board_top)
tex("cutting_board_side.png", board_side)
tex("hoop_backboard.png", backboard)
tex("hoop_rim.png", rim)
tex("hoop_net.png", net)
tex("net.png", net)
tex("net_band.png", net_band)
tex("net_pole.png", pole)
tex("ancient_lantern.png", lantern)
for kind in ("rice", "chili", "scallion"):
    for stage in range(8):
        tex(f"{kind}_crop_stage{stage}.png", crop(kind, stage))

# Logo
icon = Image.new("RGBA", (32, 32), (24, 48, 42, 255))
dd = ImageDraw.Draw(icon)
dd.rounded_rectangle((1, 1, 30, 30), 5, outline=(210, 190, 130, 255), width=2)
basket(dd)
dd.ellipse((19, 5, 27, 13), fill=GREEN, outline=DARKGREEN)
dd.line((23, 5, 23, 13), fill=DARKGREEN)
dd.line((19, 9, 27, 9), fill=DARKGREEN)
icon.resize((128, 128), Image.NEAREST).save(ROOT / "serenecraft.png")

# GUI
gui = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
g = ImageDraw.Draw(gui)
g.rectangle((0, 0, 175, 165), fill=(222, 207, 177, 255), outline=(78, 58, 38, 255), width=2)
g.rectangle((3, 3, 172, 162), outline=(246, 236, 213, 255))
g.line((5, 18, 170, 18), fill=(160, 138, 105, 255))


def slot(x, y):
    g.rectangle((x - 2, y - 2, x + 17, y + 17), fill=(90, 90, 88, 255), outline=(42, 42, 40, 255))
    g.rectangle((x - 1, y - 1, x + 16, y + 16), fill=(140, 140, 136, 255))
    g.rectangle((x, y, x + 15, y + 15), fill=(112, 112, 108, 255))


for x, y in [(56, 17), (56, 53), (116, 35)]:
    slot(x, y)
for row in range(3):
    for col in range(9):
        slot(8 + col * 18, 84 + row * 18)
for col in range(9):
    slot(8 + col * 18, 142)
# flame
g.rectangle((176, 0, 189, 13), fill=(0, 0, 0, 0))
g.polygon([(183, 13), (179, 8), (182, 8), (181, 3), (186, 8), (185, 6), (189, 11), (187, 13)],
          fill=ORANGE)
g.polygon([(183, 12), (182, 9), (184, 10), (184, 7), (186, 10), (185, 11), (187, 12)], fill=GOLD)
# arrow
g.rectangle((176, 14, 199, 29), fill=(0, 0, 0, 0))
g.rectangle((177, 20, 193, 23), fill=(150, 138, 116, 255))
g.polygon([(192, 16), (199, 21), (192, 26)], fill=(150, 138, 116, 255))
gui.save(A / "textures" / "gui" / "stove.png")

# ------------------------- models -------------------------
items = ["badminton_racket", "shuttlecock", "basketball", "sports_drink", "champion_trophy",
         "kitchen_knife", "rice_seeds", "chili_seeds", "scallion_seeds", "rice", "chili",
         "scallion", "chili_flakes", "chopped_scallion", "raw_fries", "fries", "cooked_rice",
         "fried_rice", "scallion_pancake", "raw_dumplings", "dumplings", "hotpot",
         "ancient_coin", "relic_fragment"]
for name in items:
    j(A / "models" / "item" / f"{name}.json",
      {"parent": "minecraft:item/generated", "textures": {"layer0": f"serenecraft:item/{name}"}})

for name in ["stove", "cutting_board", "basketball_hoop", "badminton_net", "ancient_lantern"]:
    j(A / "models" / "item" / f"{name}.json", {"parent": f"serenecraft:block/{name}"})

j(A / "models" / "block" / "stove.json", {
    "parent": "minecraft:block/orientable",
    "textures": {"front": "serenecraft:block/stove_front", "side": "serenecraft:block/stove_side",
                 "top": "serenecraft:block/stove_top"}})
j(A / "models" / "block" / "stove_on.json", {
    "parent": "minecraft:block/orientable",
    "textures": {"front": "serenecraft:block/stove_front_on", "side": "serenecraft:block/stove_side",
                 "top": "serenecraft:block/stove_top"}})
j(A / "models" / "block" / "ancient_lantern.json", {
    "parent": "minecraft:block/cube_all",
    "textures": {"all": "serenecraft:block/ancient_lantern"}})

j(A / "models" / "block" / "cutting_board.json", {
    "textures": {"particle": "serenecraft:block/cutting_board_side",
                 "top": "serenecraft:block/cutting_board_top",
                 "side": "serenecraft:block/cutting_board_side"},
    "elements": [
        {"from": [1, 0, 1], "to": [15, 3, 15],
         "faces": {"up": {"texture": "#top"}, "down": {"texture": "#side"},
                   "north": {"texture": "#side"}, "south": {"texture": "#side"},
                   "east": {"texture": "#side"}, "west": {"texture": "#side"}}},
        {"from": [2, 3, 2], "to": [14, 4, 14],
         "faces": {"up": {"texture": "#top"}, "down": {"texture": "#side"},
                   "north": {"texture": "#side"}, "south": {"texture": "#side"},
                   "east": {"texture": "#side"}, "west": {"texture": "#side"}}}
    ]})

hoop_faces = lambda t: {k: {"texture": t} for k in ("up", "down", "north", "south", "east", "west")}
j(A / "models" / "block" / "basketball_hoop.json", {
    "textures": {"particle": "serenecraft:block/hoop_backboard",
                 "backboard": "serenecraft:block/hoop_backboard",
                 "rim": "serenecraft:block/hoop_rim",
                 "net": "serenecraft:block/hoop_net"},
    "elements": [
        {"from": [1, 4, 14], "to": [15, 16, 15], "faces": {
            "up": {"texture": "#backboard"}, "down": {"texture": "#backboard"},
            "north": {"texture": "#backboard"}, "south": {"texture": "#backboard"},
            "east": {"texture": "#backboard"}, "west": {"texture": "#backboard"}}},
        {"from": [4, 9, 5], "to": [12, 10, 6], "faces": hoop_faces("#rim")},
        {"from": [4, 9, 12], "to": [12, 10, 13], "faces": hoop_faces("#rim")},
        {"from": [4, 9, 6], "to": [5, 10, 12], "faces": hoop_faces("#rim")},
        {"from": [11, 9, 6], "to": [12, 10, 12], "faces": hoop_faces("#rim")},
        {"from": [4, 4, 6], "to": [5, 9, 12], "faces": hoop_faces("#net")},
        {"from": [11, 4, 6], "to": [12, 9, 12], "faces": hoop_faces("#net")},
        {"from": [5, 4, 5], "to": [11, 9, 6], "faces": hoop_faces("#net")},
        {"from": [5, 4, 12], "to": [11, 9, 13], "faces": hoop_faces("#net")}
    ]})

j(A / "models" / "block" / "badminton_net.json", {
    "textures": {"particle": "serenecraft:block/net", "net": "serenecraft:block/net",
                 "band": "serenecraft:block/net_band", "pole": "serenecraft:block/net_pole"},
    "elements": [
        {"from": [0, 0, 7], "to": [1, 16, 9], "faces": hoop_faces("#pole")},
        {"from": [15, 0, 7], "to": [16, 16, 9], "faces": hoop_faces("#pole")},
        {"from": [0, 1, 7.5], "to": [16, 15, 8.5], "faces": hoop_faces("#net")},
        {"from": [0, 15, 7.2], "to": [16, 16, 8.8], "faces": hoop_faces("#band")}
    ]})

for kind in ("rice", "chili", "scallion"):
    for stage in range(8):
        j(A / "models" / "block" / f"{kind}_crop_stage{stage}.json",
          {"parent": "minecraft:block/crop",
           "textures": {"crop": f"serenecraft:block/{kind}_crop_stage{stage}"}})

# blockstates
stove = {"variants": {}}
for facing, y in [("north", 0), ("east", 90), ("south", 180), ("west", 270)]:
    for lit, model in [(False, "stove"), (True, "stove_on")]:
        stove["variants"][f"facing={facing},lit={str(lit).lower()}"] = (
            {"model": f"serenecraft:block/{model}"} if y == 0 else
            {"model": f"serenecraft:block/{model}", "y": y})
j(A / "blockstates" / "stove.json", stove)

for name in ("cutting_board", "basketball_hoop"):
    variants = {}
    for facing, y in [("north", 0), ("east", 90), ("south", 180), ("west", 270)]:
        variants[f"facing={facing}"] = {"model": f"serenecraft:block/{name}"} if y == 0 else {
            "model": f"serenecraft:block/{name}", "y": y}
    j(A / "blockstates" / f"{name}.json", {"variants": variants})

variants = {}
for facing, y in [("north", 0), ("east", 90), ("south", 180), ("west", 270)]:
    variants[f"facing={facing}"] = {"model": "serenecraft:block/badminton_net"} if y == 0 else {
        "model": "serenecraft:block/badminton_net", "y": y}
j(A / "blockstates" / "badminton_net.json", {"variants": variants})
j(A / "blockstates" / "ancient_lantern.json", {"variants": {"": {"model": "serenecraft:block/ancient_lantern"}}})
for kind in ("rice", "chili", "scallion"):
    j(A / "blockstates" / f"{kind}_crop.json", {"variants": {
        f"age={stage}": {"model": f"serenecraft:block/{kind}_crop_stage{stage}"} for stage in range(8)}})

# ------------------------- recipes -------------------------
recipes = {}
recipes["badminton_racket"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:stick"}, {"item": "minecraft:stick"}, {"item": "minecraft:string"},
    {"item": "minecraft:string"}, {"item": "minecraft:string"}, {"item": "minecraft:leather"}],
    "result": {"item": "serenecraft:badminton_racket"}}
recipes["shuttlecock"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:feather"}, {"item": "minecraft:feather"}, {"item": "minecraft:slime_ball"},
    {"item": "minecraft:white_wool"}], "result": {"item": "serenecraft:shuttlecock", "count": 2}}
recipes["basketball"] = {"type": "minecraft:crafting_shaped", "pattern": ["LLL", "LDL", "LLL"],
    "key": {"L": {"item": "minecraft:leather"}, "D": {"item": "minecraft:orange_dye"}},
    "result": {"item": "serenecraft:basketball"}}
recipes["basketball_hoop"] = {"type": "minecraft:crafting_shaped", "pattern": ["III", "I I", " S "],
    "key": {"I": {"item": "minecraft:iron_ingot"}, "S": {"item": "minecraft:stick"}},
    "result": {"item": "serenecraft:basketball_hoop"}}
recipes["badminton_net"] = {"type": "minecraft:crafting_shaped", "pattern": ["SSS", "WWW", "SSS"],
    "key": {"S": {"item": "minecraft:stick"}, "W": {"item": "minecraft:white_wool"}},
    "result": {"item": "serenecraft:badminton_net"}}
recipes["sports_drink"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:glass_bottle"}, {"item": "minecraft:sugar"},
    {"item": "minecraft:sweet_berries"}, {"item": "minecraft:snowball"}],
    "result": {"item": "serenecraft:sports_drink"}}
recipes["champion_trophy"] = {"type": "minecraft:crafting_shaped", "pattern": [" G ", "GAG", " G "],
    "key": {"G": {"item": "minecraft:gold_ingot"}, "A": {"item": "serenecraft:ancient_coin"}},
    "result": {"item": "serenecraft:champion_trophy"}}
recipes["kitchen_knife"] = {"type": "minecraft:crafting_shaped", "pattern": ["  I", " I ", "S  "],
    "key": {"I": {"item": "minecraft:iron_ingot"}, "S": {"item": "minecraft:stick"}},
    "result": {"item": "serenecraft:kitchen_knife"}}
recipes["cutting_board"] = {"type": "minecraft:crafting_shaped", "pattern": ["PPP", "P P"],
    "key": {"P": {"item": "minecraft:oak_planks"}},
    "result": {"item": "serenecraft:cutting_board"}}
recipes["stove"] = {"type": "minecraft:crafting_shaped", "pattern": ["BBB", "BFB", "BBB"],
    "key": {"B": {"item": "minecraft:stone_bricks"}, "F": {"item": "minecraft:furnace"}},
    "result": {"item": "serenecraft:stove"}}
recipes["rice_seeds"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:wheat_seeds"}, {"item": "minecraft:kelp"}],
    "result": {"item": "serenecraft:rice_seeds", "count": 2}}
recipes["chili_seeds"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:wheat_seeds"}, {"item": "minecraft:red_dye"}],
    "result": {"item": "serenecraft:chili_seeds", "count": 2}}
recipes["scallion_seeds"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:wheat_seeds"}, {"item": "minecraft:green_dye"}],
    "result": {"item": "serenecraft:scallion_seeds", "count": 2}}
recipes["fried_rice"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:bowl"}, {"item": "serenecraft:cooked_rice"},
    {"item": "serenecraft:chili_flakes"}, {"item": "serenecraft:chopped_scallion"}],
    "result": {"item": "serenecraft:fried_rice"}}
recipes["scallion_pancake"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:wheat"}, {"item": "minecraft:wheat"},
    {"item": "serenecraft:chopped_scallion"}, {"item": "minecraft:egg"}],
    "result": {"item": "serenecraft:scallion_pancake", "count": 2}}
recipes["raw_dumplings"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:wheat"}, {"item": "serenecraft:cooked_rice"},
    {"item": "serenecraft:chopped_scallion"}, {"item": "minecraft:chicken"}],
    "result": {"item": "serenecraft:raw_dumplings", "count": 2}}
recipes["hotpot"] = {"type": "minecraft:crafting_shapeless", "ingredients": [
    {"item": "minecraft:bowl"}, {"item": "serenecraft:chili"},
    {"item": "serenecraft:chopped_scallion"}, {"item": "serenecraft:cooked_rice"},
    {"item": "minecraft:cooked_beef"}], "result": {"item": "serenecraft:hotpot"}}
recipes["ancient_lantern"] = {"type": "minecraft:crafting_shaped", "pattern": [" R ", "RGR", " R "],
    "key": {"R": {"item": "serenecraft:relic_fragment"}, "G": {"item": "minecraft:glowstone"}},
    "result": {"item": "serenecraft:ancient_lantern"}}
for name, obj in recipes.items():
    j(D / "recipes" / f"{name}.json", obj)
for name, ing, result, exp, time in [
    ("cooked_rice", "serenecraft:rice", "serenecraft:cooked_rice", 0.2, 100),
    ("fries", "serenecraft:raw_fries", "serenecraft:fries", 0.2, 100),
    ("dumplings", "serenecraft:raw_dumplings", "serenecraft:dumplings", 0.35, 120)]:
    j(D / "recipes" / f"{name}_from_smelting.json", {
        "type": "minecraft:smelting", "category": "food",
        "ingredient": {"item": ing}, "result": result,
        "experience": exp, "cookingtime": time})

# ------------------------- loot -------------------------
def self_loot(name, block=True):
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": f"serenecraft:{name}"}],
        "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": f"serenecraft:blocks/{name}"}

for name in ("stove", "cutting_board", "basketball_hoop", "badminton_net", "ancient_lantern"):
    j(D / "loot_tables" / "blocks" / f"{name}.json", self_loot(name))

for kind, produce, lo, hi in [("rice", "rice", 1, 3), ("chili", "chili", 2, 4), ("scallion", "scallion", 2, 3)]:
    j(D / "loot_tables" / "blocks" / f"{kind}_crop.json", {
        "type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"serenecraft:{kind}_seeds"}],
             "conditions": [{"condition": "minecraft:survives_explosion"}]},
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"serenecraft:{produce}",
                "functions": [{"function": "minecraft:set_count", "count": {"min": lo, "max": hi}}]}],
             "conditions": [{"condition": "minecraft:block_state_property",
                             "block": f"serenecraft:{kind}_crop", "properties": {"age": "7"}},
                            {"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": f"serenecraft:blocks/{kind}_crop"})

j(D / "loot_tables" / "chests" / "ancient_shrine.json", {
    "type": "minecraft:chest", "pools": [{"rolls": {"min": 3, "max": 5}, "entries": [
        {"type": "minecraft:item", "name": "serenecraft:ancient_coin", "weight": 10,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 4}}]},
        {"type": "minecraft:item", "name": "serenecraft:relic_fragment", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 2}}]},
        {"type": "minecraft:item", "name": "serenecraft:ancient_lantern", "weight": 2},
        {"type": "minecraft:item", "name": "minecraft:gold_ingot", "weight": 5,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
        {"type": "minecraft:item", "name": "minecraft:emerald", "weight": 4,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 2}}]},
        {"type": "minecraft:item", "name": "minecraft:golden_apple", "weight": 2},
        {"type": "minecraft:item", "name": "minecraft:name_tag", "weight": 2},
        {"type": "minecraft:item", "name": "minecraft:enchanted_book", "weight": 1,
         "functions": [{"function": "minecraft:enchant_randomly"}]},
        {"type": "minecraft:item", "name": "minecraft:air", "weight": 4}
    ]}], "random_sequence": "serenecraft:chests/ancient_shrine"})

j(D / "loot_tables" / "chests" / "abandoned_camp.json", {
    "type": "minecraft:chest", "pools": [{"rolls": {"min": 2, "max": 4}, "entries": [
        {"type": "minecraft:item", "name": "minecraft:bread", "weight": 8,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
        {"type": "minecraft:item", "name": "minecraft:torch", "weight": 8,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
        {"type": "minecraft:item", "name": "minecraft:leather", "weight": 5,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
        {"type": "minecraft:item", "name": "serenecraft:rice_seeds", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
        {"type": "minecraft:item", "name": "serenecraft:chili_seeds", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
        {"type": "minecraft:item", "name": "serenecraft:scallion_seeds", "weight": 6,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
        {"type": "minecraft:item", "name": "minecraft:iron_ingot", "weight": 3,
         "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 2}}]},
        {"type": "minecraft:item", "name": "serenecraft:ancient_coin", "weight": 3},
        {"type": "minecraft:item", "name": "minecraft:air", "weight": 5}
    ]}], "random_sequence": "serenecraft:chests/abandoned_camp"})

# ------------------------- worldgen -------------------------
for name in ("ancient_shrine", "abandoned_camp"):
    j(D / "worldgen" / "configured_feature" / f"{name}.json",
      {"type": f"serenecraft:{name}", "config": {}})
    chance = 70 if name == "ancient_shrine" else 45
    j(D / "worldgen" / "placed_feature" / f"{name}.json", {
        "feature": f"serenecraft:{name}", "placement": [
            {"type": "minecraft:rarity_filter", "chance": chance},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
            {"type": "minecraft:biome"}]})
    j(D / "forge" / "biome_modifier" / f"add_{name}.json", {
        "type": "forge:add_features", "biomes": "#minecraft:is_overworld",
        "features": f"serenecraft:{name}", "step": "surface_structures"})

# ------------------------- tags -------------------------
j(M / "tags" / "blocks" / "mineable" / "pickaxe.json", {"values": [
    "serenecraft:stove", "serenecraft:ancient_lantern"]})
j(M / "tags" / "blocks" / "mineable" / "axe.json", {"values": [
    "serenecraft:cutting_board", "serenecraft:basketball_hoop", "serenecraft:badminton_net"]})
j(M / "tags" / "blocks" / "needs_stone_tool.json", {"values": [
    "serenecraft:stove", "serenecraft:ancient_lantern"]})
j(M / "tags" / "blocks" / "crops.json", {"values": [
    "serenecraft:rice_crop", "serenecraft:chili_crop", "serenecraft:scallion_crop"]})

# ------------------------- advancements -------------------------
j(D / "advancements" / "root.json", {
    "display": {"icon": {"item": "serenecraft:basketball"},
                "title": {"translate": "advancements.serenecraft.root.title"},
                "description": {"translate": "advancements.serenecraft.root.description"},
                "background": "minecraft:textures/gui/advancements/backgrounds/stone.png",
                "frame": "task", "show_toast": False, "announce_to_chat": False},
    "criteria": {"tick": {"trigger": "minecraft:tick"}}})

for name, icon, title, desc, item in [
    ("sports_day", "serenecraft:basketball", "sports_day", "sports_day", "serenecraft:basketball"),
    ("home_cooking", "serenecraft:fried_rice", "home_cooking", "home_cooking", "serenecraft:fried_rice"),
    ("relic_hunter", "serenecraft:relic_fragment", "relic_hunter", "relic_hunter",
     "serenecraft:relic_fragment")]:
    j(D / "advancements" / f"{name}.json", {
        "parent": "serenecraft:root",
        "display": {"icon": {"item": icon},
                    "title": {"translate": f"advancements.serenecraft.{title}.title"},
                    "description": {"translate": f"advancements.serenecraft.{desc}.description"},
                    "frame": "task", "show_toast": True, "announce_to_chat": True},
        "criteria": {"has_item": {"trigger": "minecraft:inventory_changed",
                                  "conditions": {"items": [{"items": [item]}]}}}})

# ------------------------- lang -------------------------
en = {
    "itemGroup.serenecraft": "SereneCraft",
    "block.serenecraft.stove": "Stone Stove",
    "block.serenecraft.cutting_board": "Cutting Board",
    "block.serenecraft.basketball_hoop": "Basketball Hoop",
    "block.serenecraft.badminton_net": "Badminton Net",
    "block.serenecraft.ancient_lantern": "Ancient Lantern",
    "block.serenecraft.rice_crop": "Rice",
    "block.serenecraft.chili_crop": "Chili",
    "block.serenecraft.scallion_crop": "Scallion",
    "item.serenecraft.badminton_racket": "Badminton Racket",
    "item.serenecraft.shuttlecock": "Shuttlecock",
    "item.serenecraft.basketball": "Basketball",
    "item.serenecraft.sports_drink": "Sports Drink",
    "item.serenecraft.champion_trophy": "Champion's Trophy",
    "item.serenecraft.kitchen_knife": "Kitchen Knife",
    "item.serenecraft.rice_seeds": "Rice Seeds",
    "item.serenecraft.chili_seeds": "Chili Seeds",
    "item.serenecraft.scallion_seeds": "Scallion Seeds",
    "item.serenecraft.rice": "Rice",
    "item.serenecraft.chili": "Chili",
    "item.serenecraft.scallion": "Scallion",
    "item.serenecraft.chili_flakes": "Chili Flakes",
    "item.serenecraft.chopped_scallion": "Chopped Scallion",
    "item.serenecraft.raw_fries": "Raw Fries",
    "item.serenecraft.fries": "Fries",
    "item.serenecraft.cooked_rice": "Cooked Rice",
    "item.serenecraft.fried_rice": "Fried Rice",
    "item.serenecraft.scallion_pancake": "Scallion Pancake",
    "item.serenecraft.raw_dumplings": "Raw Dumplings",
    "item.serenecraft.dumplings": "Dumplings",
    "item.serenecraft.hotpot": "Hotpot",
    "item.serenecraft.ancient_coin": "Ancient Coin",
    "item.serenecraft.relic_fragment": "Relic Fragment",
    "container.serenecraft.stove": "Stone Stove",
    "item.serenecraft.badminton_racket.desc": "Right-click to swing at nearby shuttlecocks and basketballs.",
    "item.serenecraft.shuttlecock.desc": "Throw it, then keep it in the air with a racket.",
    "item.serenecraft.basketball.desc": "Throw it through a hoop to score. Bounces off blocks.",
    "item.serenecraft.sports_drink.desc": "A sweet, icy drink for a quick burst of energy.",
    "item.serenecraft.sports_drink.effect": "Speed and Saturation",
    "item.serenecraft.kitchen_knife.desc": "Hold an ingredient in your off hand and use it on a cutting board.",
    "message.serenecraft.basketball_score": "Swish! +1 point",
    "message.serenecraft.cutting_board.knife": "Hold a kitchen knife in your main hand.",
    "message.serenecraft.cutting_board.ingredient": "Hold something cuttable in your off hand.",
    "advancements.serenecraft.root.title": "SereneCraft",
    "advancements.serenecraft.root.description": "Sports, cooking, and quiet places to explore.",
    "advancements.serenecraft.sports_day.title": "Sports Day",
    "advancements.serenecraft.sports_day.description": "Get a basketball.",
    "advancements.serenecraft.home_cooking.title": "Home Cooking",
    "advancements.serenecraft.home_cooking.description": "Make a bowl of fried rice.",
    "advancements.serenecraft.relic_hunter.title": "Relic Hunter",
    "advancements.serenecraft.relic_hunter.description": "Find a fragment of an ancient relic.",
}
zh = {
    "itemGroup.serenecraft": "悠然工艺",
    "block.serenecraft.stove": "石灶",
    "block.serenecraft.cutting_board": "砧板",
    "block.serenecraft.basketball_hoop": "篮球架",
    "block.serenecraft.badminton_net": "羽毛球网",
    "block.serenecraft.ancient_lantern": "远古灯",
    "block.serenecraft.rice_crop": "水稻",
    "block.serenecraft.chili_crop": "辣椒",
    "block.serenecraft.scallion_crop": "小葱",
    "item.serenecraft.badminton_racket": "羽毛球拍",
    "item.serenecraft.shuttlecock": "羽毛球",
    "item.serenecraft.basketball": "篮球",
    "item.serenecraft.sports_drink": "运动饮料",
    "item.serenecraft.champion_trophy": "冠军奖杯",
    "item.serenecraft.kitchen_knife": "菜刀",
    "item.serenecraft.rice_seeds": "稻种",
    "item.serenecraft.chili_seeds": "辣椒种子",
    "item.serenecraft.scallion_seeds": "小葱种子",
    "item.serenecraft.rice": "稻米",
    "item.serenecraft.chili": "辣椒",
    "item.serenecraft.scallion": "小葱",
    "item.serenecraft.chili_flakes": "辣椒碎",
    "item.serenecraft.chopped_scallion": "葱花",
    "item.serenecraft.raw_fries": "生薯条",
    "item.serenecraft.fries": "薯条",
    "item.serenecraft.cooked_rice": "米饭",
    "item.serenecraft.fried_rice": "炒饭",
    "item.serenecraft.scallion_pancake": "葱油饼",
    "item.serenecraft.raw_dumplings": "生饺子",
    "item.serenecraft.dumplings": "饺子",
    "item.serenecraft.hotpot": "小火锅",
    "item.serenecraft.ancient_coin": "远古钱币",
    "item.serenecraft.relic_fragment": "遗迹碎片",
    "container.serenecraft.stove": "石灶",
    "item.serenecraft.badminton_racket.desc": "右键挥拍，击飞附近的羽毛球和篮球。",
    "item.serenecraft.shuttlecock.desc": "投掷出去，再用球拍把它打回来。",
    "item.serenecraft.basketball.desc": "投进篮筐得分，会在地面和篮板上弹跳。",
    "item.serenecraft.sports_drink.desc": "冰甜的运动饮料，快速补充体力。",
    "item.serenecraft.sports_drink.effect": "速度与饱和",
    "item.serenecraft.kitchen_knife.desc": "副手拿食材，对砧板使用即可切配。",
    "message.serenecraft.basketball_score": "空心入网！+1 分",
    "message.serenecraft.cutting_board.knife": "主手需要拿一把菜刀。",
    "message.serenecraft.cutting_board.ingredient": "副手需要拿可切的食材。",
    "advancements.serenecraft.root.title": "悠然工艺",
    "advancements.serenecraft.root.description": "运动、下厨，还有安静的远方。",
    "advancements.serenecraft.sports_day.title": "运动日",
    "advancements.serenecraft.sports_day.description": "获得一个篮球。",
    "advancements.serenecraft.home_cooking.title": "家常味道",
    "advancements.serenecraft.home_cooking.description": "做一碗炒饭。",
    "advancements.serenecraft.relic_hunter.title": "遗迹猎人",
    "advancements.serenecraft.relic_hunter.description": "找到一块遗迹碎片。",
}
j(A / "lang" / "en_us.json", en)
j(A / "lang" / "zh_cn.json", zh)

print("assets generated")
