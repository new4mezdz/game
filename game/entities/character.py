import pygame


class Character:
    """角色基类"""

    def __init__(self, name, x, y, hp, mp, atk, defense, spd, color=(255, 255, 255)):
        self.name = name
        self.x = x
        self.y = y
        self.width = 28
        self.height = 32

        # 属性
        self.max_hp = hp
        self.hp = hp
        self.max_mp = mp
        self.mp = mp
        self.atk = atk
        self.defense = defense
        self.spd = spd
        self.level = 1
        self.exp = 0

        # 装备槽
        self.equipment = {
            "weapon": None,
            "armor": None,
            "accessory": None,
        }

        # 技能列表
        self.skills = []

        # 显示
        self.color = color
        self.direction = "down"  # up, down, left, right
        self.is_alive = True

        # 动画
        self.anim_timer = 0
        self.anim_frame = 0

    @property
    def rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2,
                           self.width, self.height)

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        if self.hp <= 0:
            self.is_alive = False
        return amount

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def use_mp(self, cost):
        if self.mp >= cost:
            self.mp -= cost
            return True
        return False

    def get_total_atk(self):
        bonus = 0
        if self.equipment["weapon"]:
            bonus += self.equipment["weapon"].get("atk", 0)
        return self.atk + bonus

    def get_total_def(self):
        bonus = 0
        if self.equipment["armor"]:
            bonus += self.equipment["armor"].get("defense", 0)
        return self.defense + bonus

    def draw(self, screen, cam_x, cam_y):
        """绘制角色（简单矩形 + 方向指示）"""
        sx = self.x - self.width // 2 - cam_x
        sy = self.y - self.height // 2 - cam_y

        # 身体
        pygame.draw.rect(screen, self.color, (sx, sy, self.width, self.height))
        # 边框
        pygame.draw.rect(screen, (0, 0, 0), (sx, sy, self.width, self.height), 1)

        # 方向指示（眼睛）
        eye_color = (0, 0, 0)
        eye_size = 3
        cx = sx + self.width // 2
        cy = sy + self.height // 3

        if self.direction == "down":
            pygame.draw.circle(screen, eye_color, (cx - 5, cy + 2), eye_size)
            pygame.draw.circle(screen, eye_color, (cx + 5, cy + 2), eye_size)
        elif self.direction == "up":
            pygame.draw.circle(screen, eye_color, (cx - 5, cy - 2), eye_size)
            pygame.draw.circle(screen, eye_color, (cx + 5, cy - 2), eye_size)
        elif self.direction == "left":
            pygame.draw.circle(screen, eye_color, (cx - 6, cy), eye_size)
            pygame.draw.circle(screen, eye_color, (cx - 2, cy + 5), eye_size)
        elif self.direction == "right":
            pygame.draw.circle(screen, eye_color, (cx + 6, cy), eye_size)
            pygame.draw.circle(screen, eye_color, (cx + 2, cy + 5), eye_size)
