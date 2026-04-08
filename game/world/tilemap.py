import pygame
import random
from game.settings import TILE_SIZE


# 瓦片类型
TILE_EMPTY = 0
TILE_GRASS = 1
TILE_DIRT = 2
TILE_STONE = 3
TILE_WATER = 4   # 碰撞
TILE_WALL = 5    # 碰撞
TILE_TREE = 6    # 碰撞
TILE_PORTAL = 7  # 特殊：传送门

# 碰撞瓦片
SOLID_TILES = {TILE_WATER, TILE_WALL, TILE_TREE}

# 瓦片颜色
TILE_COLORS = {
    TILE_EMPTY: (20, 20, 30),
    TILE_GRASS: (60, 140, 60),
    TILE_DIRT: (140, 110, 70),
    TILE_STONE: (130, 130, 140),
    TILE_WATER: (40, 80, 180),
    TILE_WALL: (80, 80, 90),
    TILE_TREE: (30, 100, 30),
    TILE_PORTAL: (180, 60, 220),
}


class TileMap:
    """瓦片地图"""

    def __init__(self, width_tiles, height_tiles):
        self.width = width_tiles
        self.height = height_tiles
        self.tiles = [[TILE_GRASS for _ in range(width_tiles)] for _ in range(height_tiles)]
        self.pixel_width = width_tiles * TILE_SIZE
        self.pixel_height = height_tiles * TILE_SIZE

        # 预渲染的瓦片表面缓存
        self._tile_surfaces = {}
        self._generate_tile_surfaces()

    def _generate_tile_surfaces(self):
        """预渲染每种瓦片的小图"""
        for tile_type, base_color in TILE_COLORS.items():
            surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
            surf.fill(base_color)

            # 给每种瓦片加一些细节
            if tile_type == TILE_GRASS:
                # 草地加几根草
                for _ in range(4):
                    gx = random.randint(2, TILE_SIZE - 4)
                    gy = random.randint(2, TILE_SIZE - 4)
                    shade = random.randint(-20, 20)
                    c = (60 + shade, 140 + shade, 60 + shade)
                    pygame.draw.line(surf, c, (gx, gy), (gx, gy - 4), 1)

            elif tile_type == TILE_WATER:
                # 水面加波纹
                for i in range(0, TILE_SIZE, 8):
                    pygame.draw.line(surf, (70, 120, 220), (i, TILE_SIZE // 2), (i + 5, TILE_SIZE // 2 - 2), 1)

            elif tile_type == TILE_WALL:
                # 墙壁加砖缝
                pygame.draw.line(surf, (60, 60, 70), (0, TILE_SIZE // 2), (TILE_SIZE, TILE_SIZE // 2), 1)
                pygame.draw.line(surf, (60, 60, 70), (TILE_SIZE // 2, 0), (TILE_SIZE // 2, TILE_SIZE // 2), 1)

            elif tile_type == TILE_TREE:
                # 树冠
                pygame.draw.rect(surf, (50, 80, 30), (0, 0, TILE_SIZE, TILE_SIZE))
                pygame.draw.circle(surf, (40, 120, 40), (TILE_SIZE // 2, TILE_SIZE // 3), 10)
                pygame.draw.circle(surf, (30, 100, 30), (TILE_SIZE // 2 - 5, TILE_SIZE // 3 + 3), 7)
                # 树干
                pygame.draw.rect(surf, (100, 70, 40), (TILE_SIZE // 2 - 3, TILE_SIZE // 2, 6, TILE_SIZE // 2))

            elif tile_type == TILE_PORTAL:
                # 传送门旋涡
                cx, cy = TILE_SIZE // 2, TILE_SIZE // 2
                for r in range(12, 2, -2):
                    c = (180 + r * 3, 60 + r * 5, 220)
                    c = tuple(min(255, v) for v in c)
                    pygame.draw.circle(surf, c, (cx, cy), r, 1)

            elif tile_type == TILE_STONE:
                # 石地加纹理
                for _ in range(3):
                    px = random.randint(4, TILE_SIZE - 6)
                    py = random.randint(4, TILE_SIZE - 6)
                    pygame.draw.circle(surf, (120, 120, 130), (px, py), 2)

            self._tile_surfaces[tile_type] = surf

    def set_tile(self, tx, ty, tile_type):
        if 0 <= tx < self.width and 0 <= ty < self.height:
            self.tiles[ty][tx] = tile_type

    def get_tile(self, tx, ty):
        if 0 <= tx < self.width and 0 <= ty < self.height:
            return self.tiles[ty][tx]
        return TILE_WALL  # 地图外视为墙

    def is_solid(self, tx, ty):
        return self.get_tile(tx, ty) in SOLID_TILES

    def check_collision(self, rect):
        """检测 rect 是否与任何实体瓦片碰撞"""
        left = max(0, rect.left // TILE_SIZE)
        right = min(self.width - 1, rect.right // TILE_SIZE)
        top = max(0, rect.top // TILE_SIZE)
        bottom = min(self.height - 1, rect.bottom // TILE_SIZE)

        for ty in range(top, bottom + 1):
            for tx in range(left, right + 1):
                if self.is_solid(tx, ty):
                    tile_rect = pygame.Rect(tx * TILE_SIZE, ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if rect.colliderect(tile_rect):
                        return True
        return False

    def get_portal_at(self, rect):
        """检测 rect 是否踩在传送门上"""
        cx = rect.centerx // TILE_SIZE
        cy = rect.centery // TILE_SIZE
        if self.get_tile(cx, cy) == TILE_PORTAL:
            return (cx, cy)
        return None

    def draw(self, screen, camera):
        """只绘制摄像机可见的瓦片"""
        start_x = max(0, int(camera.x) // TILE_SIZE)
        start_y = max(0, int(camera.y) // TILE_SIZE)
        end_x = min(self.width, (int(camera.x) + screen.get_width()) // TILE_SIZE + 2)
        end_y = min(self.height, (int(camera.y) + screen.get_height()) // TILE_SIZE + 2)

        for ty in range(start_y, end_y):
            for tx in range(start_x, end_x):
                tile = self.tiles[ty][tx]
                sx = tx * TILE_SIZE - int(camera.x)
                sy = ty * TILE_SIZE - int(camera.y)
                screen.blit(self._tile_surfaces[tile], (sx, sy))


def generate_medieval_map():
    """生成中世纪风格的测试地图"""
    w, h = 40, 30
    tmap = TileMap(w, h)

    # 边界墙
    for x in range(w):
        tmap.set_tile(x, 0, TILE_WALL)
        tmap.set_tile(x, h - 1, TILE_WALL)
    for y in range(h):
        tmap.set_tile(0, y, TILE_WALL)
        tmap.set_tile(w - 1, y, TILE_WALL)

    # 随机散布树木
    random.seed(42)
    for _ in range(40):
        tx = random.randint(2, w - 3)
        ty = random.randint(2, h - 3)
        tmap.set_tile(tx, ty, TILE_TREE)

    # 一条石板路
    for x in range(5, 35):
        tmap.set_tile(x, 15, TILE_STONE)
        tmap.set_tile(x, 16, TILE_STONE)

    # 几块水面
    for x in range(25, 30):
        for y in range(5, 10):
            tmap.set_tile(x, y, TILE_WATER)

    # 一些土地
    for x in range(8, 15):
        for y in range(8, 12):
            tmap.set_tile(x, y, TILE_DIRT)

    # 传送门
    tmap.set_tile(35, 15, TILE_PORTAL)

    # 确保主角出生点附近安全
    for x in range(9, 12):
        for y in range(14, 17):
            tmap.set_tile(x, y, TILE_GRASS)

    return tmap
