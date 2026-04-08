import pygame
import random
import math
from game.entities.character import Character


class Enemy(Character):
    """敌人"""

    def __init__(self, name, hp, mp, atk, defense, spd, color, exp_reward=20, gold_reward=10,
                 shape="default"):
        super().__init__(name, 0, 0, hp, mp, atk, defense, spd, color)
        self.exp_reward = exp_reward
        self.gold_reward = gold_reward
        self.attack_patterns = []
        self.current_pattern = None
        self.idle_timer = random.uniform(0, 6.28)
        self.shape = shape

    def choose_action(self):
        if self.attack_patterns:
            self.current_pattern = random.choice(self.attack_patterns)
            return self.current_pattern
        return {"name": "攻击", "power": 1.0, "type": "physical"}

    def draw_battle(self, screen, x, y, scale=1.0):
        """在战斗画面中绘制——根据 shape 区分外观"""
        self.idle_timer += 0.04
        bob = math.sin(self.idle_timer * 2) * 3

        # 阴影
        shadow = pygame.Surface((int(50 * scale), int(12 * scale)), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), shadow.get_rect())
        screen.blit(shadow, (x - shadow.get_width() // 2, y + int(28 * scale)))

        draw_y = y + int(bob)

        if self.shape == "slime":
            self._draw_slime(screen, x, draw_y, scale)
        elif self.shape == "skeleton":
            self._draw_skeleton(screen, x, draw_y, scale)
        elif self.shape == "wolf":
            self._draw_wolf(screen, x, draw_y, scale)
        elif self.shape == "raptor":
            self._draw_raptor(screen, x, draw_y, scale)
        elif self.shape == "golem":
            self._draw_golem(screen, x, draw_y, scale)
        elif self.shape == "robot":
            self._draw_robot(screen, x, draw_y, scale)
        elif self.shape == "spider":
            self._draw_spider(screen, x, draw_y, scale)
        elif self.shape == "drone":
            self._draw_drone(screen, x, draw_y, scale)
        elif self.shape == "cyborg":
            self._draw_cyborg(screen, x, draw_y, scale)
        elif self.shape == "mage":
            self._draw_mage(screen, x, draw_y, scale)
        elif self.shape == "boss_knight":
            self._draw_boss(screen, x, draw_y, scale)
        else:
            self._draw_default(screen, x, draw_y, scale)

    def _draw_slime(self, screen, x, y, s):
        w, h = int(44 * s), int(32 * s)
        # 凝胶体
        squish = math.sin(self.idle_timer * 3) * 3
        pts = [
            (x - w // 2, y + h // 2),
            (x - w // 2 + 5, y - h // 2 + int(squish)),
            (x, y - h // 2 - 5 + int(squish)),
            (x + w // 2 - 5, y - h // 2 + int(squish)),
            (x + w // 2, y + h // 2),
        ]
        pygame.draw.polygon(screen, self.color, pts)
        # 高光
        lighter = tuple(min(255, c + 60) for c in self.color)
        pygame.draw.ellipse(screen, lighter, (x - 8, y - h // 4, 10, 6))
        # 眼睛
        pygame.draw.circle(screen, (255, 255, 255), (x - 7, y - 2), int(5 * s))
        pygame.draw.circle(screen, (255, 255, 255), (x + 7, y - 2), int(5 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x - 6, y - 1), int(3 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x + 8, y - 1), int(3 * s))
        # 嘴
        pygame.draw.arc(screen, (0, 0, 0), (x - 5, y + 3, 10, 6), 3.14, 6.28, 1)
        pygame.draw.polygon(screen, (0, 0, 0), pts, 1)

    def _draw_skeleton(self, screen, x, y, s):
        bone = (220, 210, 195)
        w, h = int(30 * s), int(50 * s)
        # 头骨
        pygame.draw.circle(screen, bone, (x, y - h // 3), int(14 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x, y - h // 3), int(14 * s), 1)
        # 眼窝
        pygame.draw.circle(screen, (40, 0, 0), (x - 5, y - h // 3 - 2), int(4 * s))
        pygame.draw.circle(screen, (40, 0, 0), (x + 5, y - h // 3 - 2), int(4 * s))
        # 红色瞳光
        pygame.draw.circle(screen, (255, 60, 60), (x - 5, y - h // 3 - 2), int(2 * s))
        pygame.draw.circle(screen, (255, 60, 60), (x + 5, y - h // 3 - 2), int(2 * s))
        # 鼻
        pygame.draw.polygon(screen, (40, 0, 0), [(x, y - h // 3 + 2), (x - 2, y - h // 3 + 5), (x + 2, y - h // 3 + 5)])
        # 颚
        pygame.draw.line(screen, (0, 0, 0), (x - 6, y - h // 3 + 7), (x + 6, y - h // 3 + 7), 1)
        # 肋骨
        for i in range(3):
            ry = y - 2 + i * 8
            pygame.draw.line(screen, bone, (x - 8, ry), (x + 8, ry), 2)
        # 脊柱
        pygame.draw.line(screen, bone, (x, y - h // 3 + 12), (x, y + h // 3), 2)
        # 剑
        sword_x = x + 16
        pygame.draw.line(screen, (180, 180, 190), (sword_x, y - 20), (sword_x, y + 10), 2)
        pygame.draw.line(screen, (140, 100, 60), (sword_x - 5, y - 6), (sword_x + 5, y - 6), 2)

    def _draw_wolf(self, screen, x, y, s):
        w = int(50 * s)
        # 身体
        body_pts = [
            (x - w // 2, y + 5), (x - w // 3, y - 12),
            (x + w // 4, y - 10), (x + w // 2, y),
            (x + w // 2 - 5, y + 12), (x - w // 2 + 5, y + 12),
        ]
        pygame.draw.polygon(screen, self.color, body_pts)
        pygame.draw.polygon(screen, (0, 0, 0), body_pts, 1)
        # 耳朵
        pygame.draw.polygon(screen, (60, 60, 80), [(x - 12, y - 12), (x - 8, y - 24), (x - 4, y - 12)])
        pygame.draw.polygon(screen, (60, 60, 80), [(x + 4, y - 12), (x + 8, y - 24), (x + 12, y - 12)])
        # 眼睛
        pygame.draw.circle(screen, (255, 200, 50), (x - 8, y - 6), int(4 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x - 8, y - 6), int(2 * s))
        pygame.draw.circle(screen, (255, 200, 50), (x + 4, y - 6), int(4 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x + 4, y - 6), int(2 * s))
        # 嘴巴/牙齿
        pygame.draw.line(screen, (200, 50, 50), (x + 16, y - 2), (x + 24, y + 2), 2)
        pygame.draw.polygon(screen, (255, 255, 255), [(x + 18, y - 1), (x + 20, y + 4), (x + 22, y - 1)])

    def _draw_raptor(self, screen, x, y, s):
        # 恐龙身体
        body_pts = [
            (x - 18, y + 10), (x - 12, y - 15),
            (x + 5, y - 18), (x + 15, y - 10),
            (x + 22, y + 5), (x + 10, y + 15), (x - 10, y + 15),
        ]
        pygame.draw.polygon(screen, self.color, body_pts)
        pygame.draw.polygon(screen, (0, 0, 0), body_pts, 1)
        # 头
        pygame.draw.ellipse(screen, (100, 120, 50), (x + 10, y - 22, 20, 14))
        # 眼
        pygame.draw.circle(screen, (255, 50, 50), (x + 22, y - 18), 3)
        pygame.draw.circle(screen, (0, 0, 0), (x + 22, y - 18), 1)
        # 嘴
        pygame.draw.line(screen, (80, 60, 30), (x + 28, y - 16), (x + 36, y - 14), 2)
        # 利爪
        for i in range(3):
            cx = x - 8 + i * 5
            pygame.draw.line(screen, (200, 200, 180), (cx, y + 15), (cx + 2, y + 22), 2)

    def _draw_golem(self, screen, x, y, s):
        w, h = int(52 * s), int(56 * s)
        # 巨大岩石身体
        pygame.draw.rect(screen, self.color, (x - w // 2, y - h // 3, w, h * 2 // 3), border_radius=6)
        pygame.draw.rect(screen, (0, 0, 0), (x - w // 2, y - h // 3, w, h * 2 // 3), 2, border_radius=6)
        # 岩石纹理
        darker = tuple(max(0, c - 30) for c in self.color)
        for i in range(4):
            rx = x - w // 3 + i * 12
            ry = y - h // 6 + (i % 2) * 8
            pygame.draw.circle(screen, darker, (rx, ry), 5, 1)
        # 头
        pygame.draw.rect(screen, self.color, (x - 15, y - h // 2, 30, 20), border_radius=4)
        # 发光眼
        glow = int(180 + 75 * math.sin(self.idle_timer * 2))
        pygame.draw.circle(screen, (glow, glow // 2, 0), (x - 7, y - h // 2 + 10), 4)
        pygame.draw.circle(screen, (glow, glow // 2, 0), (x + 7, y - h // 2 + 10), 4)
        # 手臂
        pygame.draw.rect(screen, darker, (x - w // 2 - 10, y - 5, 12, 25), border_radius=3)
        pygame.draw.rect(screen, darker, (x + w // 2 - 2, y - 5, 12, 25), border_radius=3)

    def _draw_robot(self, screen, x, y, s):
        w, h = int(36 * s), int(48 * s)
        # 金属身体
        pygame.draw.rect(screen, self.color, (x - w // 2, y - h // 3, w, h * 2 // 3), border_radius=3)
        # 铆钉
        for rx, ry in [(-12, -8), (12, -8), (-12, 12), (12, 12)]:
            pygame.draw.circle(screen, (200, 180, 120), (x + rx, y + ry), 2)
        # 头
        pygame.draw.rect(screen, (140, 120, 80), (x - 12, y - h // 2, 24, 18), border_radius=2)
        # 蒸汽管
        pygame.draw.line(screen, (120, 100, 70), (x - 14, y - h // 2 + 5), (x - 20, y - h // 2 - 5), 3)
        pygame.draw.line(screen, (120, 100, 70), (x + 14, y - h // 2 + 5), (x + 20, y - h // 2 - 5), 3)
        # 蒸汽粒子
        steam_y = y - h // 2 - 5 + math.sin(self.idle_timer * 4) * 3
        pygame.draw.circle(screen, (200, 200, 200), (x - 20, int(steam_y) - 5), 3)
        pygame.draw.circle(screen, (220, 220, 220), (x + 20, int(steam_y) - 8), 2)
        # 眼灯
        glow = int(200 + 55 * math.sin(self.idle_timer * 5))
        pygame.draw.circle(screen, (glow, glow, 0), (x - 5, y - h // 2 + 8), 3)
        pygame.draw.circle(screen, (glow, glow, 0), (x + 5, y - h // 2 + 8), 3)
        # 边框
        pygame.draw.rect(screen, (0, 0, 0), (x - w // 2, y - h // 3, w, h * 2 // 3), 1, border_radius=3)

    def _draw_spider(self, screen, x, y, s):
        # 身体
        pygame.draw.ellipse(screen, self.color, (x - 14, y - 8, 28, 20))
        pygame.draw.ellipse(screen, (0, 0, 0), (x - 14, y - 8, 28, 20), 1)
        # 头
        pygame.draw.circle(screen, (100, 80, 60), (x, y - 12), 8)
        # 眼（多只）
        for ex in [-5, -2, 2, 5]:
            pygame.draw.circle(screen, (255, 0, 0), (x + ex, y - 14), 2)
        # 腿（8条）
        leg_color = (90, 70, 50)
        phase = math.sin(self.idle_timer * 4) * 3
        for side in [-1, 1]:
            for i, (dx, dy) in enumerate([(10, -5), (14, 0), (12, 5), (8, 10)]):
                lx = x + side * dx
                ly = y + dy + (phase if i % 2 == 0 else -phase)
                pygame.draw.line(screen, leg_color, (x + side * 10, y), (lx + side * 6, ly), 2)

    def _draw_drone(self, screen, x, y, s):
        # 悬浮机体
        pygame.draw.ellipse(screen, self.color, (x - 20, y - 8, 40, 18))
        pygame.draw.ellipse(screen, (80, 80, 100), (x - 20, y - 8, 40, 18), 1)
        # 机翼旋转
        wing_angle = self.idle_timer * 10
        for a in [0, 1.57, 3.14, 4.71]:
            wx = x + int(math.cos(wing_angle + a) * 16)
            wy = y - 12 + int(math.sin(wing_angle + a) * 4)
            pygame.draw.line(screen, (120, 120, 140), (x, y - 10), (wx, wy), 1)
        # 中心
        pygame.draw.circle(screen, (40, 40, 60), (x, y - 2), 6)
        # 灯
        glow = int(200 + 55 * math.sin(self.idle_timer * 6))
        pygame.draw.circle(screen, (glow, 40, 40), (x, y - 2), 3)
        # 底部激光指示
        pygame.draw.line(screen, (255, 60, 60, 100), (x, y + 8), (x, y + 20), 1)

    def _draw_cyborg(self, screen, x, y, s):
        w, h = int(34 * s), int(50 * s)
        # 身体（半人半机械）
        # 左半人类
        pygame.draw.rect(screen, (180, 150, 120), (x - w // 2, y - h // 3, w // 2, h * 2 // 3))
        # 右半机械
        pygame.draw.rect(screen, (80, 80, 100), (x, y - h // 3, w // 2, h * 2 // 3))
        # 头
        pygame.draw.circle(screen, (180, 150, 120), (x - 4, y - h // 3 - 5), 10)
        # 机械半脸
        pygame.draw.arc(screen, (100, 100, 120), (x - 14, y - h // 3 - 15, 20, 20), -1.57, 1.57, 2)
        # 人类眼
        pygame.draw.circle(screen, (255, 255, 255), (x - 8, y - h // 3 - 6), 3)
        pygame.draw.circle(screen, (0, 0, 0), (x - 8, y - h // 3 - 6), 1)
        # 机械眼
        glow = int(200 + 55 * math.sin(self.idle_timer * 4))
        pygame.draw.circle(screen, (glow, 40, 40), (x + 2, y - h // 3 - 6), 3)
        # 等离子手臂
        pygame.draw.rect(screen, (60, 60, 80), (x + w // 2, y - 8, 14, 8), border_radius=2)
        # 能量刀光
        blade_alpha = int(150 + 80 * math.sin(self.idle_timer * 5))
        blade_surf = pygame.Surface((4, 20), pygame.SRCALPHA)
        blade_surf.fill((100, 200, 255, blade_alpha))
        screen.blit(blade_surf, (x + w // 2 + 5, y - 24))
        # 边框
        pygame.draw.rect(screen, (0, 0, 0), (x - w // 2, y - h // 3, w, h * 2 // 3), 1)

    def _draw_mage(self, screen, x, y, s):
        # 暗黑法师
        w, h = int(32 * s), int(48 * s)
        # 袍子
        robe_pts = [
            (x - w // 2, y + h // 3),
            (x - w // 3, y - h // 3),
            (x + w // 3, y - h // 3),
            (x + w // 2, y + h // 3),
            (x + w // 2 + 4, y + h // 2),
            (x - w // 2 - 4, y + h // 2),
        ]
        pygame.draw.polygon(screen, self.color, robe_pts)
        pygame.draw.polygon(screen, (0, 0, 0), robe_pts, 1)
        # 兜帽
        pygame.draw.polygon(screen, (70, 20, 90), [
            (x, y - h // 2 - 10), (x - 14, y - h // 4), (x + 14, y - h // 4)
        ])
        # 发光眼
        glow = int(180 + 75 * math.sin(self.idle_timer * 3))
        pygame.draw.circle(screen, (glow, 0, glow), (x - 5, y - h // 4 - 2), 3)
        pygame.draw.circle(screen, (glow, 0, glow), (x + 5, y - h // 4 - 2), 3)
        # 魔法球
        orb_x = x + 20
        orb_y = y - 5 + int(math.sin(self.idle_timer * 2) * 5)
        for r in range(8, 2, -2):
            alpha = 150 - r * 15
            orb_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(orb_surf, (200, 80, 255, alpha), (r, r), r)
            screen.blit(orb_surf, (orb_x - r, orb_y - r))

    def _draw_boss(self, screen, x, y, s):
        w, h = int(48 * s), int(60 * s)
        # 黑色盔甲
        pygame.draw.rect(screen, (40, 20, 20), (x - w // 2, y - h // 3, w, h * 2 // 3), border_radius=4)
        # 暗红装饰
        pygame.draw.rect(screen, (120, 30, 30), (x - w // 2 + 3, y - h // 6, w - 6, 4))
        pygame.draw.rect(screen, (120, 30, 30), (x - w // 2 + 3, y + h // 6, w - 6, 4))
        # 头盔
        pygame.draw.rect(screen, (50, 25, 25), (x - 16, y - h // 2, 32, 22), border_radius=3)
        pygame.draw.rect(screen, (30, 15, 15), (x - 14, y - h // 2 + 10, 28, 4))  # 面罩缝
        # 燃烧的眼
        glow = int(220 + 35 * math.sin(self.idle_timer * 4))
        pygame.draw.circle(screen, (glow, 50, 0), (x - 6, y - h // 2 + 8), 4)
        pygame.draw.circle(screen, (glow, 50, 0), (x + 6, y - h // 2 + 8), 4)
        # 大剑
        sword_x = x + w // 2 + 5
        pygame.draw.line(screen, (160, 160, 170), (sword_x, y - h // 2), (sword_x, y + h // 3), 3)
        pygame.draw.line(screen, (200, 200, 210), (sword_x - 1, y - h // 2), (sword_x - 1, y - h // 2 + 5), 2)
        pygame.draw.line(screen, (100, 60, 40), (sword_x - 8, y - 10), (sword_x + 8, y - 10), 3)
        # 暗红斗篷
        cape_pts = [
            (x - w // 2 - 3, y - h // 4),
            (x - w // 2 - 8, y + h // 2),
            (x - w // 2 + 5, y + h // 3),
        ]
        pygame.draw.polygon(screen, (80, 15, 15), cape_pts)
        # 边框
        pygame.draw.rect(screen, (0, 0, 0), (x - w // 2, y - h // 3, w, h * 2 // 3), 1, border_radius=4)

    def _draw_default(self, screen, x, y, s):
        w, h = int(44 * s), int(50 * s)
        pygame.draw.rect(screen, self.color, (x - w // 2, y - h // 2, w, h), border_radius=4)
        pygame.draw.rect(screen, (0, 0, 0), (x - w // 2, y - h // 2, w, h), 2, border_radius=4)
        eye_y = y - h // 6
        pygame.draw.circle(screen, (255, 50, 50), (x - w // 5, eye_y), int(5 * s))
        pygame.draw.circle(screen, (255, 50, 50), (x + w // 5, eye_y), int(5 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x - w // 5, eye_y), int(2 * s))
        pygame.draw.circle(screen, (0, 0, 0), (x + w // 5, eye_y), int(2 * s))


def create_enemy(enemy_id):
    """根据 ID 创建敌人"""
    enemies = {
        "slime": {
            "name": "史莱姆", "hp": 30, "mp": 0, "atk": 8, "defense": 3, "spd": 5,
            "color": (80, 200, 80), "exp": 15, "gold": 5, "shape": "slime",
            "patterns": [
                {"name": "撞击", "power": 1.0, "type": "physical"},
                {"name": "弹跳", "power": 0.8, "type": "physical"},
            ]
        },
        "skeleton": {
            "name": "骷髅兵", "hp": 50, "mp": 10, "atk": 14, "defense": 8, "spd": 8,
            "color": (200, 200, 190), "exp": 30, "gold": 12, "shape": "skeleton",
            "patterns": [
                {"name": "骨剑斩", "power": 1.2, "type": "physical"},
                {"name": "投骨", "power": 0.9, "type": "physical"},
                {"name": "诅咒", "power": 0.7, "type": "magic"},
            ]
        },
        "wolf": {
            "name": "暗狼", "hp": 40, "mp": 0, "atk": 16, "defense": 5, "spd": 14,
            "color": (80, 80, 100), "exp": 25, "gold": 8, "shape": "wolf",
            "patterns": [
                {"name": "利爪", "power": 1.1, "type": "physical"},
                {"name": "突袭", "power": 1.5, "type": "physical"},
            ]
        },
        "dark_mage": {
            "name": "暗黑法师", "hp": 35, "mp": 50, "atk": 6, "defense": 4, "spd": 10,
            "color": (100, 40, 120), "exp": 40, "gold": 20, "shape": "mage",
            "patterns": [
                {"name": "暗影弹", "power": 1.3, "type": "magic"},
                {"name": "生命吸取", "power": 1.0, "type": "magic"},
                {"name": "虚弱诅咒", "power": 0.6, "type": "debuff"},
            ]
        },
        "boss_knight": {
            "name": "堕落骑士", "hp": 150, "mp": 30, "atk": 22, "defense": 18, "spd": 9,
            "color": (60, 30, 30), "exp": 100, "gold": 50, "shape": "boss_knight",
            "patterns": [
                {"name": "重斩", "power": 1.5, "type": "physical"},
                {"name": "盾击", "power": 0.8, "type": "physical"},
                {"name": "暗黑冲锋", "power": 2.0, "type": "physical"},
                {"name": "治愈", "power": 0, "type": "heal"},
            ]
        },
        "raptor": {
            "name": "迅猛龙", "hp": 45, "mp": 0, "atk": 18, "defense": 6, "spd": 16,
            "color": (120, 140, 60), "exp": 28, "gold": 8, "shape": "raptor",
            "patterns": [
                {"name": "利爪撕裂", "power": 1.3, "type": "physical"},
                {"name": "跳扑", "power": 1.6, "type": "physical"},
            ]
        },
        "rock_golem": {
            "name": "岩石巨人", "hp": 80, "mp": 0, "atk": 12, "defense": 22, "spd": 3,
            "color": (140, 130, 110), "exp": 35, "gold": 15, "shape": "golem",
            "patterns": [
                {"name": "巨拳", "power": 1.5, "type": "physical"},
                {"name": "地震", "power": 1.0, "type": "physical"},
            ]
        },
        "steam_bot": {
            "name": "蒸汽机器人", "hp": 55, "mp": 0, "atk": 14, "defense": 14, "spd": 7,
            "color": (160, 140, 100), "exp": 32, "gold": 18, "shape": "robot",
            "patterns": [
                {"name": "蒸汽喷射", "power": 1.2, "type": "physical"},
                {"name": "齿轮投射", "power": 1.0, "type": "physical"},
                {"name": "自爆", "power": 2.5, "type": "physical"},
            ]
        },
        "clockwork_spider": {
            "name": "发条蜘蛛", "hp": 30, "mp": 0, "atk": 10, "defense": 6, "spd": 20,
            "color": (120, 100, 80), "exp": 20, "gold": 12, "shape": "spider",
            "patterns": [
                {"name": "毒牙", "power": 1.0, "type": "poison"},
                {"name": "丝线缠绕", "power": 0.6, "type": "debuff"},
            ]
        },
        "drone": {
            "name": "攻击无人机", "hp": 35, "mp": 0, "atk": 16, "defense": 4, "spd": 22,
            "color": (60, 60, 80), "exp": 30, "gold": 20, "shape": "drone",
            "patterns": [
                {"name": "激光射击", "power": 1.4, "type": "magic"},
                {"name": "导弹", "power": 1.8, "type": "physical"},
            ]
        },
        "cyborg": {
            "name": "改造人", "hp": 70, "mp": 20, "atk": 18, "defense": 12, "spd": 14,
            "color": (100, 80, 100), "exp": 45, "gold": 25, "shape": "cyborg",
            "patterns": [
                {"name": "等离子刀", "power": 1.5, "type": "physical"},
                {"name": "EMP冲击", "power": 1.2, "type": "magic"},
                {"name": "纳米修复", "power": 0, "type": "heal"},
            ]
        },
    }

    data = enemies.get(enemy_id, enemies["slime"])
    enemy = Enemy(
        data["name"], data["hp"], data["mp"], data["atk"], data["defense"], data["spd"],
        data["color"], data["exp"], data["gold"], data.get("shape", "default")
    )
    enemy.attack_patterns = data["patterns"]
    return enemy


def get_random_encounter(era="medieval"):
    encounters = {
        "medieval": [
            ["slime"],
            ["slime", "slime"],
            ["wolf"],
            ["skeleton"],
            ["skeleton", "slime"],
            ["wolf", "wolf"],
        ],
        "ancient": [
            ["raptor"],
            ["raptor", "raptor"],
            ["rock_golem"],
            ["wolf", "raptor"],
        ],
        "steampunk": [
            ["steam_bot"],
            ["clockwork_spider", "clockwork_spider"],
            ["steam_bot", "clockwork_spider"],
        ],
        "cyberpunk": [
            ["drone"],
            ["drone", "drone"],
            ["cyborg"],
            ["drone", "cyborg"],
        ],
    }
    group = random.choice(encounters.get(era, encounters["medieval"]))
    return [create_enemy(eid) for eid in group]
