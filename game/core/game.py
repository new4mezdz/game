import pygame
from game.settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BLACK, get_font_path
from game.core.state_manager import StateManager
from game.core.input_handler import InputHandler


class Game:
    """游戏主类"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # 字体
        font_path = get_font_path()
        if font_path:
            self.font_sm = pygame.font.Font(font_path, 16)
            self.font_md = pygame.font.Font(font_path, 24)
            self.font_lg = pygame.font.Font(font_path, 36)
            self.font_xl = pygame.font.Font(font_path, 48)
        else:
            self.font_sm = pygame.font.SysFont(None, 20)
            self.font_md = pygame.font.SysFont(None, 28)
            self.font_lg = pygame.font.SysFont(None, 40)
            self.font_xl = pygame.font.SysFont(None, 56)

        # 系统
        self.input = InputHandler()
        self.state_manager = StateManager()

        # 全局游戏数据
        self.player = None
        self.party = []  # 当前队伍

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # 秒

            events = pygame.event.get()
            self.input.update(events)

            if self.input.quit_requested:
                self.running = False
                break

            self.state_manager.handle_input(self.input)
            self.state_manager.update(dt)

            self.screen.fill(BLACK)
            self.state_manager.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
