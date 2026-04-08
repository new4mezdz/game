import math
import random

import pygame

from game.core.state_manager import State
from game.settings import SCREEN_HEIGHT, SCREEN_WIDTH, WHITE, YELLOW


class TitleStateV2(State):
    def __init__(self, game):
        super().__init__(game)
        self.timer = 0
        self.selected = 0
        self.options = ["开始游戏", "退出"]
        self.background_surface = self._build_background_surface()
        self.title_surface = self.game.font_xl.render("时空旅者", True, WHITE)
        self.title_shadow_surface = self.game.font_xl.render("时空旅者", True, (60, 40, 100))
        self.subtitle_surface = self.game.font_md.render("Chronicle Traveler", True, (150, 150, 200))
        self.hint_surface = self.game.font_sm.render("方向键选择  空格/回车确认", True, (120, 120, 120))
        self.arrow_surface = self.game.font_lg.render("▶", True, YELLOW)
        self.option_surfaces = self._build_option_surfaces()
        self.particles = []
        for _ in range(60):
            self.particles.append(
                {
                    "x": random.randint(0, SCREEN_WIDTH),
                    "y": random.randint(0, SCREEN_HEIGHT),
                    "speed": random.uniform(0.3, 1.5),
                    "size": random.randint(1, 3),
                    "color": random.choice(
                        [
                            (100, 180, 255),
                            (180, 100, 255),
                            (255, 200, 100),
                            (100, 255, 200),
                        ]
                    ),
                }
            )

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
            else:
                self.game.running = False

    def update(self, dt):
        self.timer += dt
        for particle in self.particles:
            particle["y"] -= particle["speed"]
            if particle["y"] < -5:
                particle["y"] = SCREEN_HEIGHT + 5
                particle["x"] = random.randint(0, SCREEN_WIDTH)

    def draw(self, screen):
        screen.blit(self.background_surface, (0, 0))

        for particle in self.particles:
            pygame.draw.circle(screen, particle["color"], (int(particle["x"]), int(particle["y"])), particle["size"])

        title_y = 150 + math.sin(self.timer * 2) * 8
        screen.blit(self.title_shadow_surface, (SCREEN_WIDTH // 2 - self.title_surface.get_width() // 2 + 3, title_y + 3))
        screen.blit(self.title_surface, (SCREEN_WIDTH // 2 - self.title_surface.get_width() // 2, title_y))
        screen.blit(self.subtitle_surface, (SCREEN_WIDTH // 2 - self.subtitle_surface.get_width() // 2, title_y + 60))

        menu_y = 350
        for index, option in enumerate(self.options):
            surf = self.option_surfaces[(option, index == self.selected)]
            x = SCREEN_WIDTH // 2 - surf.get_width() // 2
            y = menu_y + index * 55
            if index == self.selected:
                screen.blit(self.arrow_surface, (x - 40, y))
            screen.blit(surf, (x, y))

        screen.blit(self.hint_surface, (SCREEN_WIDTH // 2 - self.hint_surface.get_width() // 2, SCREEN_HEIGHT - 40))

    def _build_background_surface(self):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(10 + 15 * ratio)
            g = int(5 + 10 * ratio)
            b = int(30 + 30 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        return surface

    def _build_option_surfaces(self):
        cache = {}
        for option in self.options:
            cache[(option, True)] = self.game.font_lg.render(option, True, YELLOW)
            cache[(option, False)] = self.game.font_lg.render(option, True, (180, 180, 180))
        return cache
