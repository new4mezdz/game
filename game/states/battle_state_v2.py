import random

import pygame

from game.settings import SCREEN_HEIGHT, SCREEN_WIDTH
from game.states.battle_state import BattleState


class BattleStateV2(BattleState):
    def __init__(self, game):
        super().__init__(game)
        self.background_surface = None

    def enter(self, **kwargs):
        super().enter(**kwargs)
        self.background_surface = self._build_background_surface()

    def _draw_background(self, screen):
        if self.background_surface is None:
            self.background_surface = self._build_background_surface()
        screen.blit(self.background_surface, (0, 0))

    def _build_background_surface(self):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(20 + 30 * (1 - ratio))
            g = int(15 + 20 * (1 - ratio))
            b = int(40 + 40 * (1 - ratio))
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        ground_y = 320
        pygame.draw.rect(surface, (50, 60, 40), (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
        for i in range(ground_y, SCREEN_HEIGHT, 15):
            shade = random.randint(-5, 5)
            pygame.draw.line(surface, (55 + shade, 65 + shade, 45 + shade), (0, i), (SCREEN_WIDTH, i))
        return surface
