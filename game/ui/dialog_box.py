import pygame
from game.settings import UI_BG, UI_BORDER, UI_TEXT, SCREEN_WIDTH, SCREEN_HEIGHT


class DialogBox:
    """对话框系统"""

    def __init__(self, game):
        self.game = game
        self.active = False
        self.lines = []
        self.current_line = 0
        self.char_index = 0
        self.char_timer = 0
        self.char_speed = 0.03  # 每个字符的间隔（秒）
        self.speaker = ""
        self.on_complete = None
        self.fully_shown = False

        # 对话框尺寸
        self.box_margin = 20
        self.box_height = 140
        self.box_y = SCREEN_HEIGHT - self.box_height - self.box_margin

    def show(self, speaker, lines, on_complete=None):
        self.active = True
        self.speaker = speaker
        self.lines = lines if isinstance(lines, list) else [lines]
        self.current_line = 0
        self.char_index = 0
        self.char_timer = 0
        self.fully_shown = False
        self.on_complete = on_complete

    def handle_input(self, input_handler):
        if not self.active:
            return

        if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
            if not self.fully_shown:
                # 快速显示完整文字
                self.char_index = len(self.lines[self.current_line])
                self.fully_shown = True
            else:
                # 下一行
                self.current_line += 1
                if self.current_line >= len(self.lines):
                    self.active = False
                    if self.on_complete:
                        self.on_complete()
                else:
                    self.char_index = 0
                    self.char_timer = 0
                    self.fully_shown = False

    def update(self, dt):
        if not self.active or self.fully_shown:
            return

        self.char_timer += dt
        line = self.lines[self.current_line]
        if self.char_timer >= self.char_speed:
            self.char_timer -= self.char_speed
            self.char_index += 1
            if self.char_index >= len(line):
                self.char_index = len(line)
                self.fully_shown = True

    def draw(self, screen):
        if not self.active:
            return

        x = self.box_margin
        w = SCREEN_WIDTH - self.box_margin * 2

        # 背景
        box_rect = pygame.Rect(x, self.box_y, w, self.box_height)
        bg_surf = pygame.Surface((w, self.box_height), pygame.SRCALPHA)
        bg_surf.fill((*UI_BG, 220))
        screen.blit(bg_surf, (x, self.box_y))

        # 边框
        pygame.draw.rect(screen, UI_BORDER, box_rect, 2, border_radius=4)

        # 说话者名字
        if self.speaker:
            name_surf = self.game.font_sm.render(self.speaker, True, (240, 200, 100))
            screen.blit(name_surf, (x + 15, self.box_y + 10))

        # 对话文字（逐字显示）
        line = self.lines[self.current_line]
        display_text = line[:self.char_index]
        text_surf = self.game.font_md.render(display_text, True, UI_TEXT)
        screen.blit(text_surf, (x + 15, self.box_y + 40))

        # 提示继续
        if self.fully_shown:
            hint = "▼ 按空格继续" if self.current_line < len(self.lines) - 1 else "▼ 按空格关闭"
            hint_surf = self.game.font_sm.render(hint, True, (180, 180, 180))
            screen.blit(hint_surf, (x + w - hint_surf.get_width() - 15, self.box_y + self.box_height - 28))
