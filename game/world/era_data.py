import random

from game.world.tilemap import (
    TileMap,
    TILE_DIRT,
    TILE_EMPTY,
    TILE_GRASS,
    TILE_PORTAL,
    TILE_STONE,
    TILE_TREE,
    TILE_WALL,
    TILE_WATER,
)


def generate_map_for_era(era_id):
    generators = {
        "ancient": _generate_ancient_map,
        "medieval": _generate_medieval_map,
        "steampunk": _generate_steampunk_map,
        "cyberpunk": _generate_cyberpunk_map,
    }
    return generators.get(era_id, _generate_medieval_map)()


def _generate_medieval_map():
    width, height = 40, 30
    tmap = TileMap(width, height)

    for x in range(width):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, height - 1, TILE_WALL)
    for y in range(height):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(width - 1, y, TILE_WALL)

    random.seed(42)
    for _ in range(40):
        tx = random.randint(2, width - 3)
        ty = random.randint(2, height - 3)
        tmap.set_tile(tx, ty, TILE_TREE)

    for x in range(5, 35):
        tmap.set_tile(x, 15, TILE_STONE)
        tmap.set_tile(x, 16, TILE_STONE)

    for x in range(25, 30):
        for y in range(5, 10):
            tmap.set_tile(x, y, TILE_WATER)

    for x in range(8, 15):
        for y in range(8, 12):
            tmap.set_tile(x, y, TILE_DIRT)

    tmap.set_tile(35, 15, TILE_PORTAL)

    for x in range(9, 12):
        for y in range(14, 17):
            tmap.set_tile(x, y, TILE_GRASS)

    return tmap


def _generate_ancient_map():
    width, height = 45, 35
    tmap = TileMap(width, height)

    for y in range(height):
        for x in range(width):
            tmap.set_tile(x, y, TILE_DIRT)

    for x in range(width):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, height - 1, TILE_WALL)
    for y in range(height):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(width - 1, y, TILE_WALL)

    random.seed(100)
    for _ in range(25):
        tx = random.randint(2, width - 3)
        ty = random.randint(2, height - 3)
        tmap.set_tile(tx, ty, TILE_STONE)

    cx, cy = 20, 18
    for x in range(cx - 4, cx + 5):
        for y in range(cy - 3, cy + 4):
            tmap.set_tile(x, y, TILE_GRASS)

    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            tmap.set_tile(x, y, TILE_WATER)

    for _ in range(15):
        tx = random.randint(3, width - 4)
        ty = random.randint(3, height - 4)
        tmap.set_tile(tx, ty, TILE_WALL)

    tmap.set_tile(40, 17, TILE_PORTAL)

    for x in range(5, 8):
        for y in range(16, 19):
            tmap.set_tile(x, y, TILE_DIRT)

    return tmap


def _generate_steampunk_map():
    width, height = 35, 30
    tmap = TileMap(width, height)

    for y in range(height):
        for x in range(width):
            tmap.set_tile(x, y, TILE_STONE)

    for x in range(width):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, height - 1, TILE_WALL)
    for y in range(height):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(width - 1, y, TILE_WALL)

    random.seed(200)
    buildings = [
        (5, 3, 8, 6),
        (15, 2, 10, 5),
        (28, 3, 5, 7),
        (3, 20, 7, 5),
        (18, 22, 6, 4),
        (27, 20, 6, 6),
    ]
    for bx, by, bw, bh in buildings:
        for x in range(bx, bx + bw):
            for y in range(by, by + bh):
                if x < width and y < height:
                    tmap.set_tile(x, y, TILE_WALL)

    for x in range(1, width - 1):
        tmap.set_tile(x, 12, TILE_DIRT)
        tmap.set_tile(x, 13, TILE_DIRT)
    for y in range(1, height - 1):
        tmap.set_tile(17, y, TILE_DIRT)

    tmap.set_tile(30, 13, TILE_PORTAL)

    for x in range(3, 6):
        for y in range(12, 14):
            tmap.set_tile(x, y, TILE_DIRT)

    return tmap


def _generate_cyberpunk_map():
    width, height = 40, 30
    tmap = TileMap(width, height)

    for y in range(height):
        for x in range(width):
            tmap.set_tile(x, y, TILE_EMPTY)

    for x in range(width):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, height - 1, TILE_WALL)
    for y in range(height):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(width - 1, y, TILE_WALL)

    random.seed(300)
    for x in range(1, width - 1):
        if x % 6 == 0:
            for y in range(1, height - 1):
                tmap.set_tile(x, y, TILE_STONE)

    for y in range(1, height - 1):
        if y % 5 == 0:
            for x in range(1, width - 1):
                tmap.set_tile(x, y, TILE_STONE)

    for _ in range(8):
        bx = random.randint(2, width - 6)
        by = random.randint(2, height - 5)
        bw = random.randint(2, 4)
        bh = random.randint(2, 3)
        for x in range(bx, bx + bw):
            for y in range(by, by + bh):
                tmap.set_tile(x, y, TILE_WALL)

    for y in range(8, 12):
        for x in range(20, 35):
            tmap.set_tile(x, y, TILE_WATER)

    tmap.set_tile(35, 20, TILE_PORTAL)

    for x in range(3, 6):
        for y in range(14, 17):
            tmap.set_tile(x, y, TILE_STONE)

    return tmap


ERA_NPCS = {
    "medieval": [
        {
            "name": "骑士 亚瑟",
            "tx": 15,
            "ty": 13,
            "color": (200, 180, 60),
            "role": "ally",
            "companion_id": "arthur",
            "prompt_label": "招募",
            "sprite_id": "arthur_knight",
            "dialog": [
                "我是亚瑟，这座石冠王城的守卫骑士。",
                "如果你敢直面裂缝，我会把剑借给你。",
            ],
        },
        {
            "name": "商人 莱拉",
            "tx": 18,
            "ty": 16,
            "color": (190, 120, 80),
            "role": "merchant",
            "prompt_label": "交易",
            "sprite_id": "merchant_laila",
            "dialog": [
                "想买补给吗？别嫌贵，城外连空气都在长牙。",
            ],
        },
        {
            "name": "居民 米娅",
            "tx": 12,
            "ty": 16,
            "color": (120, 170, 110),
            "role": "villager",
            "prompt_label": "交谈",
            "sprite_id": "villager_mia",
            "dialog": [
                "妈妈说别看天上那只铁鸟，可我昨晚还是看见了。",
            ],
        },
        {
            "name": "居民 托马斯",
            "tx": 23,
            "ty": 16,
            "color": (110, 140, 185),
            "role": "villager",
            "prompt_label": "交谈",
            "sprite_id": "villager_thomas",
            "dialog": [
                "咳，咳……最近风里总有铁锈味，真让人胸口发闷。",
            ],
        },
        {
            "name": "神秘老者",
            "tx": 33,
            "ty": 14,
            "color": (160, 160, 200),
            "role": "sage",
            "prompt_label": "请教",
            "sprite_id": "oracle_elder",
            "dialog": [
                "门不是门，那只是时代裂开的伤口。",
            ],
        },
    ],
    "ancient": [
        {
            "name": "部落猎手 凯",
            "tx": 12,
            "ty": 17,
            "color": (180, 140, 100),
            "role": "ally",
            "companion_id": "kai",
            "prompt_label": "招募",
            "dialog": [
                "你闻起来不像这片荒原的人。",
                "要是你不怕怪东西，我可以陪你狩猎。",
            ],
        },
        {
            "name": "先知",
            "tx": 20,
            "ty": 16,
            "color": (200, 200, 160),
            "role": "sage",
            "prompt_label": "请教",
            "dialog": [
                "星象正在倒转，有不该属于此地的铁火坠落下来。",
            ],
        },
    ],
    "steampunk": [
        {
            "name": "机械师 艾达",
            "tx": 10,
            "ty": 12,
            "color": (200, 160, 100),
            "role": "ally",
            "companion_id": "ada",
            "prompt_label": "招募",
            "dialog": [
                "我在研究裂缝边缘的蒸汽共鸣，你来的正好。",
            ],
        },
        {
            "name": "酒馆老板",
            "tx": 25,
            "ty": 12,
            "color": (160, 100, 80),
            "role": "merchant",
            "prompt_label": "打听",
            "dialog": [
                "这里的酒能压住噪音，却压不住那些怪梦。",
            ],
        },
    ],
    "cyberpunk": [
        {
            "name": "黑客 零",
            "tx": 8,
            "ty": 15,
            "color": (60, 220, 200),
            "role": "ally",
            "companion_id": "zero",
            "prompt_label": "招募",
            "dialog": [
                "你的数据流被多个时代同时标记了，很有研究价值。",
            ],
        },
        {
            "name": "信息贩子",
            "tx": 20,
            "ty": 20,
            "color": (180, 180, 60),
            "role": "info",
            "prompt_label": "情报",
            "dialog": [
                "我卖消息，也收秘密，只看你带来的东西够不够脏。",
            ],
        },
    ],
}


ERA_SPAWN = {
    "medieval": (10, 15),
    "ancient": (6, 17),
    "steampunk": (4, 13),
    "cyberpunk": (4, 15),
}


ERA_PORTAL_TARGETS = {
    "medieval": "ancient",
    "ancient": "steampunk",
    "steampunk": "cyberpunk",
    "cyberpunk": "medieval",
}
