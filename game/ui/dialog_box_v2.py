import pygame

from game.settings import SCREEN_HEIGHT, SCREEN_WIDTH, UI_BG, UI_BORDER, UI_TEXT, WHITE, CYAN


class DialogBoxV2:
    def __init__(self, game):
        self.game = game
        self.lines = []
        self.index = 0
        self.active = False

    def open(self, lines):
        self.lines = [line for line in lines if line]
        self.index = 0
        self.active = bool(self.lines)

    def advance(self):
        if not self.active:
            return False
        self.index += 1
        if self.index >= len(self.lines):
            self.active = False
            self.lines = []
            self.index = 0
            return True
        return False

    def current_line(self):
        if not self.active or not self.lines:
            return ""
        return self.lines[self.index]

    def draw(self, screen):
        if not self.active:
            return

        box_rect = pygame.Rect(24, SCREEN_HEIGHT - 164, SCREEN_WIDTH - 48, 126)
        overlay = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
        overlay.fill((*UI_BG, 236))
        screen.blit(overlay, box_rect.topleft)
        pygame.draw.rect(screen, UI_BORDER, box_rect, 2, border_radius=10)

        title = self.game.font_sm.render("残响", True, CYAN)
        screen.blit(title, (box_rect.x + 18, box_rect.y + 14))

        text = self.current_line()
        wrapped = self._wrap_text(text, self.game.font_md, box_rect.width - 36)
        y = box_rect.y + 42
        for line in wrapped[:3]:
            surf = self.game.font_md.render(line, True, WHITE)
            screen.blit(surf, (box_rect.x + 18, y))
            y += 30

        hint = self.game.font_sm.render("E / Space / Enter 继续", True, UI_TEXT)
        screen.blit(hint, (box_rect.right - hint.get_width() - 18, box_rect.bottom - 26))

    def _wrap_text(self, text, font, max_width):
        if not text:
            return []
        lines = []
        current = ""
        for char in text:
            candidate = current + char
            if font.size(candidate)[0] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = char
        if current:
            lines.append(current)
        return lines
