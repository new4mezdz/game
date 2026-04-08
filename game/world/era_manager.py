"""时代管理器 - 管理多个时代的地图和穿越逻辑"""

import random
import pygame
from game.world.tilemap import TileMap, TILE_SIZE, \
    TILE_GRASS, TILE_DIRT, TILE_STONE, TILE_WATER, TILE_WALL, TILE_TREE, TILE_PORTAL, TILE_EMPTY


def generate_map_for_era(era_id):
    """根据时代 ID 生成对应地图"""
    generators = {
        "ancient": _generate_ancient_map,
        "medieval": _generate_medieval_map,
        "steampunk": _generate_steampunk_map,
        "cyberpunk": _generate_cyberpunk_map,
    }
    gen = generators.get(era_id, _generate_medieval_map)
    return gen()


def _generate_medieval_map():
    """中世纪王国 - 草地、城堡墙壁、树林"""
    w, h = 40, 30
    tmap = TileMap(w, h)

    # 边界墙
    for x in range(w):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, h - 1, TILE_WALL)
    for y in range(h):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(w - 1, y, TILE_WALL)

    random.seed(42)

    # 散布树木
    for _ in range(40):
        tx = random.randint(2, w - 3)
        ty = random.randint(2, h - 3)
        tmap.set_tile(tx, ty, TILE_TREE)

    # 石板路
    for x in range(5, 35):
        tmap.set_tile(x, 15, TILE_STONE)
        tmap.set_tile(x, 16, TILE_STONE)

    # 水面
    for x in range(25, 30):
        for y in range(5, 10):
            tmap.set_tile(x, y, TILE_WATER)

    # 土地
    for x in range(8, 15):
        for y in range(8, 12):
            tmap.set_tile(x, y, TILE_DIRT)

    # 传送门
    tmap.set_tile(35, 15, TILE_PORTAL)

    # 安全出生点
    for x in range(9, 12):
        for y in range(14, 17):
            tmap.set_tile(x, y, TILE_GRASS)

    return tmap


def _generate_ancient_map():
    """远古荒原 - 大片空地、岩石、少量植被"""
    w, h = 45, 35
    tmap = TileMap(w, h)

    # 默认全是土地
    for y in range(h):
        for x in range(w):
            tmap.set_tile(x, y, TILE_DIRT)

    # 边界
    for x in range(w):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, h - 1, TILE_WALL)
    for y in range(h):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(w - 1, y, TILE_WALL)

    random.seed(100)

    # 散落的石块
    for _ in range(25):
        tx = random.randint(2, w - 3)
        ty = random.randint(2, h - 3)
        tmap.set_tile(tx, ty, TILE_STONE)

    # 少量草地（绿洲）
    cx, cy = 20, 18
    for x in range(cx - 4, cx + 5):
        for y in range(cy - 3, cy + 4):
            tmap.set_tile(x, y, TILE_GRASS)

    # 小水潭
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            tmap.set_tile(x, y, TILE_WATER)

    # 大岩石群（碰撞）
    for _ in range(15):
        tx = random.randint(3, w - 4)
        ty = random.randint(3, h - 4)
        tmap.set_tile(tx, ty, TILE_WALL)

    # 传送门
    tmap.set_tile(40, 17, TILE_PORTAL)

    # 安全出生点
    for x in range(5, 8):
        for y in range(16, 19):
            tmap.set_tile(x, y, TILE_DIRT)

    return tmap


def _generate_steampunk_map():
    """蒸汽朋克都市 - 大量石砖、工厂墙壁、管道"""
    w, h = 35, 30
    tmap = TileMap(w, h)

    # 默认石砖
    for y in range(h):
        for x in range(w):
            tmap.set_tile(x, y, TILE_STONE)

    # 边界
    for x in range(w):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, h - 1, TILE_WALL)
    for y in range(h):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(w - 1, y, TILE_WALL)

    random.seed(200)

    # 建筑物（墙壁方块）
    buildings = [
        (5, 3, 8, 6), (15, 2, 10, 5), (28, 3, 5, 7),
        (3, 20, 7, 5), (18, 22, 6, 4), (27, 20, 6, 6),
    ]
    for bx, by, bw, bh in buildings:
        for x in range(bx, bx + bw):
            for y in range(by, by + bh):
                if x < w and y < h:
                    tmap.set_tile(x, y, TILE_WALL)

    # 街道（空地通道）
    for x in range(1, w - 1):
        tmap.set_tile(x, 12, TILE_DIRT)
        tmap.set_tile(x, 13, TILE_DIRT)
    for y in range(1, h - 1):
        tmap.set_tile(17, y, TILE_DIRT)

    # 传送门
    tmap.set_tile(30, 13, TILE_PORTAL)

    # 出生点
    for x in range(3, 6):
        for y in range(12, 14):
            tmap.set_tile(x, y, TILE_DIRT)

    return tmap


def _generate_cyberpunk_map():
    """赛博未来 - 金属地面、全息墙壁"""
    w, h = 40, 30
    tmap = TileMap(w, h)

    # 默认空地（金属风）
    for y in range(h):
        for x in range(w):
            tmap.set_tile(x, y, TILE_EMPTY)

    # 边界
    for x in range(w):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, h - 1, TILE_WALL)
    for y in range(h):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(w - 1, y, TILE_WALL)

    random.seed(300)

    # 网格化道路
    for x in range(1, w - 1):
        if x % 6 == 0:
            for y in range(1, h - 1):
                tmap.set_tile(x, y, TILE_STONE)

    for y in range(1, h - 1):
        if y % 5 == 0:
            for x in range(1, w - 1):
                tmap.set_tile(x, y, TILE_STONE)

    # 建筑方块
    for _ in range(8):
        bx = random.randint(2, w - 6)
        by = random.randint(2, h - 5)
        bw = random.randint(2, 4)
        bh = random.randint(2, 3)
        for x in range(bx, bx + bw):
            for y in range(by, by + bh):
                tmap.set_tile(x, y, TILE_WALL)

    # 水/能量河
    for y in range(8, 12):
        for x in range(20, 35):
            tmap.set_tile(x, y, TILE_WATER)

    # 传送门
    tmap.set_tile(35, 20, TILE_PORTAL)

    # 出生点
    for x in range(3, 6):
        for y in range(14, 17):
            tmap.set_tile(x, y, TILE_STONE)

    return tmap


# 各时代 NPC 数据
ERA_NPCS = {
    "medieval": [
        {"name": "骑士 亚瑟", "tx": 15, "ty": 13, "color": (200, 180, 60),
         "companion_id": "arthur",
         "dialog": ["我是亚瑟，这个王国的守护骑士。", "如果你需要帮助，我可以加入你的队伍！", "【亚瑟加入了队伍！】"]},
        {"name": "商人", "tx": 20, "ty": 18, "color": (180, 120, 80),
         "dialog": ["欢迎光临！可惜我现在没什么好货。", "下次来的时候也许会有新东西。"]},
        {"name": "神秘老者", "tx": 33, "ty": 14, "color": (160, 160, 200),
         "dialog": ["那个传送门......连接着另一个时代。", "穿越时空的代价，你真的准备好了吗？"]},
    ],
    "ancient": [
        {"name": "部落猎手 凯", "tx": 12, "ty": 17, "color": (180, 140, 100),
         "companion_id": "kai",
         "dialog": ["你是从......别的世界来的？", "我是这片荒原最强的猎手！", "带我去看看外面的世界吧！"]},
        {"name": "先知", "tx": 20, "ty": 16, "color": (200, 200, 160),
         "dialog": ["星象显示......黑暗即将降临。", "穿越者啊，你肩负着重大的使命。"]},
    ],
    "steampunk": [
        {"name": "机械师 艾达", "tx": 10, "ty": 12, "color": (200, 160, 100),
         "companion_id": "ada",
         "dialog": ["哦！你的衣服好奇怪......你是从别的时代来的？", "我正在研究时空引擎！", "让我加入你，我想亲眼见证时空旅行！"]},
        {"name": "酒馆老板", "tx": 25, "ty": 12, "color": (160, 100, 80),
         "dialog": ["最近蒸汽管道总是出问题。", "听说是有人在暗中搞破坏。"]},
    ],
    "cyberpunk": [
        {"name": "黑客 零", "tx": 8, "ty": 15, "color": (60, 220, 200),
         "companion_id": "zero",
         "dialog": ["检测到时空异常信号......就是你吧。", "你的时空穿越技术很有意思。", "我的程序可以帮你分析时空裂缝的数据。"]},
        {"name": "信息贩子", "tx": 20, "ty": 20, "color": (180, 180, 60),
         "dialog": ["要情报？什么都有，就看你出得起价不。", "最近有个叫'时空猎人'的组织在追踪你。"]},
    ],
}

# 各时代出生点
ERA_NPCS = {
    "medieval": [
        {
            "name": "\u9a91\u58eb \u4e9a\u745f",
            "tx": 15,
            "ty": 13,
            "color": (200, 180, 60),
            "role": "ally",
            "companion_id": "arthur",
            "dialog": [
                "\u6211\u662f\u4e9a\u745f\uff0c\u8fd9\u4e2a\u738b\u56fd\u7684\u5b88\u62a4\u9a91\u58eb\u3002",
                "\u5982\u679c\u4f60\u9700\u8981\u5e2e\u52a9\uff0c\u6211\u53ef\u4ee5\u52a0\u5165\u4f60\u7684\u961f\u4f0d\uff01",
                "\u3010\u4e9a\u745f\u52a0\u5165\u4e86\u961f\u4f0d\uff01\u3011",
            ],
        },
        {
            "name": "\u5546\u4eba \u83b1\u62c9",
            "tx": 18,
            "ty": 16,
            "color": (190, 120, 80),
            "role": "merchant",
            "prompt_label": "\u4ea4\u6613",
            "dialog": [
                "\u6b22\u8fce\u6765\u5230\u5e02\u96c6\uff01\u6211\u6b63\u5728\u6574\u7406\u9002\u5408\u65f6\u7a7a\u65c5\u4eba\u7684\u8d27\u7269\u3002",
                "\u7b49\u6211\u628a\u8d27\u67dc\u51c6\u5907\u597d\uff0c\u5c31\u80fd\u6b63\u5f0f\u8ddf\u4f60\u505a\u4ea4\u6613\u4e86\u3002",
            ],
        },
        {
            "name": "\u5c45\u6c11 \u7c73\u5a05",
            "tx": 12,
            "ty": 16,
            "color": (120, 170, 110),
            "role": "villager",
            "dialog": [
                "\u5e7f\u573a\u8fd9\u51e0\u5929\u7279\u522b\u70ed\u95f9\uff0c\u5927\u5bb6\u90fd\u5728\u8c08\u8bba\u90a3\u9053\u65f6\u7a7a\u88c2\u7f1d\u3002",
                "\u8981\u662f\u4f60\u60f3\u6253\u542c\u6d88\u606f\uff0c\u8ddf\u5546\u4eba\u804a\u804a\u5f80\u5f80\u6700\u6709\u7528\u3002",
            ],
        },
        {
            "name": "\u5c45\u6c11 \u6258\u9a6c\u65af",
            "tx": 23,
            "ty": 16,
            "color": (110, 140, 185),
            "role": "villager",
            "dialog": [
                "\u6211\u6bcf\u5929\u90fd\u4f1a\u6765\u77f3\u677f\u8def\u901b\u4e00\u5708\uff0c\u770b\u770b\u5b69\u5b50\u4eec\u6709\u6ca1\u6709\u8dd1\u53bb\u4f20\u9001\u95e8\u9644\u8fd1\u3002",
                "\u8981\u662f\u4f60\u51c6\u5907\u51fa\u57ce\uff0c\u8bb0\u5f97\u5148\u8865\u7ed9\u4e00\u4e0b\uff0c\u91ce\u5916\u53ef\u4e0d\u5b89\u5168\u3002",
            ],
        },
        {
            "name": "\u795e\u79d8\u8001\u8005",
            "tx": 33,
            "ty": 14,
            "color": (160, 160, 200),
            "role": "sage",
            "prompt_label": "\u8bf7\u6559",
            "dialog": [
                "\u90a3\u4e2a\u4f20\u9001\u95e8......\u8fde\u63a5\u7740\u53e6\u4e00\u4e2a\u65f6\u4ee3\u3002",
                "\u7a7f\u8d8a\u65f6\u7a7a\u7684\u4ee3\u4ef7\uff0c\u4f60\u771f\u7684\u51c6\u5907\u597d\u4e86\u5417\uff1f",
            ],
        },
    ],
    "ancient": [
        {
            "name": "\u90e8\u843d\u730e\u624b \u51ef",
            "tx": 12,
            "ty": 17,
            "color": (180, 140, 100),
            "role": "ally",
            "companion_id": "kai",
            "dialog": [
                "\u4f60\u662f\u4ece......\u522b\u7684\u4e16\u754c\u6765\u7684\uff1f",
                "\u6211\u662f\u8fd9\u7247\u8352\u539f\u6700\u5f3a\u7684\u730e\u624b\uff01",
                "\u5e26\u6211\u53bb\u770b\u770b\u5916\u9762\u7684\u4e16\u754c\u5427\uff01",
            ],
        },
        {
            "name": "\u5148\u77e5",
            "tx": 20,
            "ty": 16,
            "color": (200, 200, 160),
            "role": "sage",
            "prompt_label": "\u8bf7\u6559",
            "dialog": [
                "\u661f\u8c61\u663e\u793a......\u9ed1\u6697\u5373\u5c06\u964d\u4e34\u3002",
                "\u7a7f\u8d8a\u8005\u554a\uff0c\u4f60\u80a9\u8d1f\u7740\u91cd\u5927\u7684\u4f7f\u547d\u3002",
            ],
        },
    ],
    "steampunk": [
        {
            "name": "\u673a\u68b0\u5e08 \u827e\u8fbe",
            "tx": 10,
            "ty": 12,
            "color": (200, 160, 100),
            "role": "ally",
            "companion_id": "ada",
            "dialog": [
                "\u54e6\uff01\u4f60\u7684\u8863\u670d\u597d\u5947\u602a......\u4f60\u662f\u4ece\u522b\u7684\u65f6\u4ee3\u6765\u7684\uff1f",
                "\u6211\u6b63\u5728\u7814\u7a76\u65f6\u7a7a\u5f15\u64ce\uff01",
                "\u8ba9\u6211\u52a0\u5165\u4f60\uff0c\u6211\u60f3\u4eb2\u773c\u89c1\u8bc1\u65f6\u7a7a\u65c5\u884c\uff01",
            ],
        },
        {
            "name": "\u9152\u9986\u8001\u677f",
            "tx": 25,
            "ty": 12,
            "color": (160, 100, 80),
            "role": "merchant",
            "prompt_label": "\u6253\u542c",
            "dialog": [
                "\u6700\u8fd1\u84b8\u6c7d\u7ba1\u9053\u603b\u662f\u51fa\u95ee\u9898\u3002",
                "\u542c\u8bf4\u662f\u6709\u4eba\u5728\u6697\u4e2d\u641e\u7834\u574f\u3002",
            ],
        },
    ],
    "cyberpunk": [
        {
            "name": "\u9ed1\u5ba2 \u96f6",
            "tx": 8,
            "ty": 15,
            "color": (60, 220, 200),
            "role": "ally",
            "companion_id": "zero",
            "dialog": [
                "\u68c0\u6d4b\u5230\u65f6\u7a7a\u5f02\u5e38\u4fe1\u53f7......\u5c31\u662f\u4f60\u5427\u3002",
                "\u4f60\u7684\u65f6\u7a7a\u7a7f\u8d8a\u6280\u672f\u5f88\u6709\u610f\u601d\u3002",
                "\u6211\u7684\u7a0b\u5e8f\u53ef\u4ee5\u5e2e\u4f60\u5206\u6790\u65f6\u7a7a\u88c2\u7f1d\u7684\u6570\u636e\u3002",
            ],
        },
        {
            "name": "\u4fe1\u606f\u8d29\u5b50",
            "tx": 20,
            "ty": 20,
            "color": (180, 180, 60),
            "role": "info",
            "prompt_label": "\u60c5\u62a5",
            "dialog": [
                "\u8981\u60c5\u62a5\uff1f\u4ec0\u4e48\u90fd\u6709\uff0c\u5c31\u770b\u4f60\u51fa\u5f97\u8d77\u4ef7\u4e0d\u3002",
                "\u6700\u8fd1\u6709\u4e2a\u53eb\u2018\u65f6\u7a7a\u730e\u4eba\u2019\u7684\u7ec4\u7ec7\u5728\u8ffd\u8e2a\u4f60\u3002",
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

# 时代穿越目标（传送门连接到哪个时代）
ERA_PORTAL_TARGETS = {
    "medieval": "ancient",
    "ancient": "steampunk",
    "steampunk": "cyberpunk",
    "cyberpunk": "medieval",
}
