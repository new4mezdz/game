from game.settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Camera:
    """摄像机，跟随目标并限制在地图范围内"""

    def __init__(self, map_width, map_height):
        self.x = 0
        self.y = 0
        self.map_width = map_width
        self.map_height = map_height

    def follow(self, target_x, target_y):
        """跟随目标，使其居中"""
        self.x = target_x - SCREEN_WIDTH // 2
        self.y = target_y - SCREEN_HEIGHT // 2

        # 限制在地图范围内
        self.x = max(0, min(self.x, self.map_width - SCREEN_WIDTH))
        self.y = max(0, min(self.y, self.map_height - SCREEN_HEIGHT))

    def apply(self, x, y):
        """将世界坐标转为屏幕坐标"""
        return x - self.x, y - self.y

    def apply_rect(self, rect):
        """将世界 rect 转为屏幕 rect"""
        import pygame
        return pygame.Rect(rect.x - self.x, rect.y - self.y, rect.width, rect.height)

    def update_bounds(self, map_width, map_height):
        self.map_width = map_width
        self.map_height = map_height
