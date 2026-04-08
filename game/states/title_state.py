import pygame
import math
import random
from game.core.state_manager import State
from game.settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW


class TitleState(State):
    """标题画面"""

    def __init__(self, game):
        super().__init__(game)
        self.timer = 0
        self.selected = 0
        self.background_surface = self._build_background_surface()
        self.options = ["开始游戏", "退出"]
        # 粒子效果（时空裂缝）
        self.particles = []
        for i in range(60):
            self.particles.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT),
                "speed": random.uniform(0.3, 1.5),
                "size": random.randint(1, 3),
                "color": random.choice([
                    (100, 180, 255),
                    (180, 100, 255),
                    (255, 200, 100),
                    (100, 255, 200),
                ]),
            })

    def enter(self, **kwargs):
        self.timer = 0
        self.selected = 0

    def handle_input(self, input_handler):
        if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
            self.selected = (self.selected - 1) % len(self.options)
        if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
            self.selected = (self.selected + 1) % len(self.options)
        if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
            if self.selected == 0:
                self.game.state_manager.switch("explore", new_game=True)
            elif self.selected == 1:
                self.game.running = False

    def update(self, dt):
        self.timer += dt
        for p in self.particles:
            p["y"] -= p["speed"]
            if p["y"] < -5:
                p["y"] = SCREEN_HEIGHT + 5
                p["x"] = random.randint(0, SCREEN_WIDTH)

    def draw(self, screen):
        # 背景渐变
        screen.blit(self.background_surface, (0, 0))

        # 粒子
        for p in self.particles:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["size"])

        # 标题
        title_y = 150 + math.sin(self.timer * 2) * 8
        title = self.game.font_xl.render("时 空 旅 者", True, WHITE)
        shadow = self.game.font_xl.render("时 空 旅 者", True, (60, 40, 100))
        screen.blit(shadow, (SCREEN_WIDTH // 2 - title.get_width() // 2 + 3, title_y + 3))
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, title_y))

        # 副标题
        sub = self.game.font_md.render("Chronicle Traveler", True, (150, 150, 200))
        screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, title_y + 60))

        # 菜单选项
        menu_y = 350
        for i, opt in enumerate(self.options):
            color = YELLOW if i == self.selected else (180, 180, 180)
            text = self.game.font_lg.render(opt, True, color)

            x = SCREEN_WIDTH // 2 - text.get_width() // 2
            y = menu_y + i * 55

            if i == self.selected:
                # 选中指示器
                arrow = self.game.font_lg.render("▶", True, YELLOW)
                screen.blit(arrow, (x - 40, y))

            screen.blit(text, (x, y))

        # 底部提示
        hint = self.game.font_sm.render("方向键选择  空格/回车确认", True, (120, 120, 120))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 40))
