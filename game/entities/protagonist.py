import pygame
import math
from game.entities.character import Character
from game.settings import PLAYER_SPEED, PLAYER_START_HP, PLAYER_START_MP, \
    PLAYER_START_ATK, PLAYER_START_DEF, PLAYER_START_SPD, TILE_SIZE


class Protagonist(Character):
    """主角 - 时空旅者"""

    def __init__(self, x, y):
        super().__init__(
            name="时空旅者",
            x=x, y=y,
            hp=PLAYER_START_HP,
            mp=PLAYER_START_MP,
            atk=PLAYER_START_ATK,
            defense=PLAYER_START_DEF,
            spd=PLAYER_START_SPD,
            color=(60, 180, 220),
        )
        self.speed = PLAYER_SPEED
        self.companions = []
        self.current_era = "medieval"

        # 初始技能
        self.skills = [
            {"name": "时空斩", "power": 1.4, "type": "physical", "mp_cost": 8},
            {"name": "次元波动", "power": 1.6, "type": "magic", "mp_cost": 12},
            {"name": "时间减速", "power": 1.0, "type": "debuff", "mp_cost": 6},
        ]

        # 动画
        self.walk_timer = 0
        self.is_moving = False
        self.idle_timer = 0
        self.trail_particles = []

    def handle_movement(self, dx, dy, tilemap):
        self.is_moving = dx != 0 or dy != 0

        if not self.is_moving:
            return

        if abs(dx) >= abs(dy):
            self.direction = "right" if dx > 0 else "left"
        else:
            self.direction = "down" if dy > 0 else "up"

        if dx != 0 and dy != 0:
            factor = 0.707
            dx *= factor
            dy *= factor

        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed

        test_rect = pygame.Rect(new_x - self.width // 2, self.y - self.height // 2,
                                self.width, self.height)
        if not tilemap.check_collision(test_rect):
            self.x = new_x

        test_rect = pygame.Rect(self.x - self.width // 2, new_y - self.height // 2,
                                self.width, self.height)
        if not tilemap.check_collision(test_rect):
            self.y = new_y

    def draw(self, screen, cam_x, cam_y):
        sx = self.x - self.width // 2 - cam_x
        sy = self.y - self.height // 2 - cam_y
        self.idle_timer += 0.06

        # 移动拖尾粒子
        if self.is_moving:
            self.trail_particles.append({
                "x": sx + self.width // 2,
                "y": sy + self.height,
                "life": 1.0,
                "color": (80, 160, 220),
            })
        self.trail_particles = [p for p in self.trail_particles if p["life"] > 0]
        for p in self.trail_particles:
            p["life"] -= 0.08
            alpha = max(0, int(p["life"] * 120))
            r = max(1, int(3 * p["life"]))
            surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p["color"], alpha), (r, r), r)
            screen.blit(surf, (int(p["x"]) - r, int(p["y"]) - r))

        # 阴影
        shadow_surf = pygame.Surface((self.width + 4, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 60), (0, 0, self.width + 4, 6))
        screen.blit(shadow_surf, (sx - 2, sy + self.height - 2))

        # 呼吸偏移
        bob = math.sin(self.idle_timer * 1.5) * 1.5 if not self.is_moving else 0
        sy_draw = sy + int(bob)

        # 斗篷
        cloak_color = (25, 60, 100)
        cloak_pts = [
            (sx - 3, sy_draw + 4),
            (sx + self.width + 3, sy_draw + 4),
            (sx + self.width + 5, sy_draw + self.height + 4),
            (sx - 5, sy_draw + self.height + 4),
        ]
        pygame.draw.polygon(screen, cloak_color, cloak_pts)
        pygame.draw.polygon(screen, (15, 40, 70), cloak_pts, 1)

        # 身体
        body_color = self.color
        pygame.draw.rect(screen, body_color, (sx, sy_draw, self.width, self.height), border_radius=3)

        # 衣领
        collar_y = sy_draw + 6
        pygame.draw.rect(screen, (40, 120, 180), (sx + 2, collar_y, self.width - 4, 5), border_radius=2)

        # 腰带 + 扣
        belt_y = sy_draw + self.height * 2 // 3
        pygame.draw.rect(screen, (160, 120, 50), (sx, belt_y, self.width, 4))
        pygame.draw.rect(screen, (220, 180, 60), (sx + self.width // 2 - 3, belt_y - 1, 6, 6), border_radius=1)

        # 头发
        hair_color = (30, 50, 90)
        pygame.draw.rect(screen, hair_color, (sx + 2, sy_draw - 2, self.width - 4, 8), border_radius=3)
        # 刘海
        pygame.draw.rect(screen, hair_color, (sx + 3, sy_draw + 2, 8, 5), border_radius=2)

        # 肤色面部区域
        face_y = sy_draw + 6
        face_color = (240, 210, 180)
        pygame.draw.rect(screen, face_color, (sx + 5, face_y, self.width - 10, 10), border_radius=2)

        # 眼睛
        eye_white = (255, 255, 255)
        pupil_color = (30, 80, 160)
        cx = sx + self.width // 2
        cy = face_y + 5

        eye_offsets = {
            "down":  [(-5, 1), (5, 1)],
            "up":    [(-5, -1), (5, -1)],
            "left":  [(-6, 0), (-1, 0)],
            "right": [(1, 0), (6, 0)],
        }
        pupil_shift = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}
        px_off, py_off = pupil_shift[self.direction]

        for ex, ey in eye_offsets[self.direction]:
            pygame.draw.ellipse(screen, eye_white, (cx + ex - 3, cy + ey - 2, 6, 5))
            pygame.draw.circle(screen, pupil_color, (cx + ex + px_off, cy + ey + py_off), 2)

        # 嘴巴
        if self.direction == "down":
            pygame.draw.line(screen, (180, 120, 100), (cx - 2, cy + 5), (cx + 2, cy + 5), 1)

        # 时空纹章（胸口发光符号）
        glow_alpha = int(120 + 60 * math.sin(self.idle_timer * 3))
        gem_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.diamond = lambda: None  # placeholder
        pygame.draw.polygon(gem_surf, (100, 200, 255, glow_alpha),
                            [(4, 0), (8, 4), (4, 8), (0, 4)])
        screen.blit(gem_surf, (sx + self.width // 2 - 4, belt_y - 10))

        # 行走动画 - 腿部
        if self.is_moving:
            self.walk_timer += 1
            phase = (self.walk_timer // 8) % 2
            boot_color = (50, 40, 35)
            foot_y = sy_draw + self.height
            if phase == 0:
                pygame.draw.rect(screen, boot_color, (sx + 3, foot_y - 1, 9, 5), border_radius=2)
                pygame.draw.rect(screen, boot_color, (sx + self.width - 12, foot_y + 1, 9, 5), border_radius=2)
            else:
                pygame.draw.rect(screen, boot_color, (sx + 3, foot_y + 1, 9, 5), border_radius=2)
                pygame.draw.rect(screen, boot_color, (sx + self.width - 12, foot_y - 1, 9, 5), border_radius=2)
        else:
            boot_color = (50, 40, 35)
            foot_y = sy_draw + self.height
            pygame.draw.rect(screen, boot_color, (sx + 3, foot_y, 9, 4), border_radius=2)
            pygame.draw.rect(screen, boot_color, (sx + self.width - 12, foot_y, 9, 4), border_radius=2)

        # 轮廓描边
        pygame.draw.rect(screen, (20, 40, 60), (sx, sy_draw, self.width, self.height), 1, border_radius=3)
