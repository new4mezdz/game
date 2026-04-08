import math

import pygame

from game.settings import SCREEN_HEIGHT, SCREEN_WIDTH, UI_BG, UI_BORDER, UI_TEXT, WHITE, CYAN


class DialogSceneVN:
    def __init__(self, game):
        self.game = game
        self.lines = []
        self.index = 0
        self.active = False
        self.mode = "vn"
        self.speaker_name = "残响"
        self.portrait_cache = {}
        self.left_portrait = self._build_protagonist_portrait()
        self.right_portrait = None
        self.nameplate_surface = self.game.font_md.render(self.speaker_name, True, WHITE)
        self.hint_surface = self.game.font_sm.render("E / Space / Enter 继续", True, UI_TEXT)
        self.title_surface = self.game.font_sm.render("对话", True, CYAN)
        self.left_panel_surface = self._build_side_panel((26, 35, 58, 210))
        self.right_panel_surface = self._build_side_panel((44, 24, 34, 210))

    def open(self, lines, context=None):
        self.lines = [line for line in lines if line]
        self.index = 0
        self.active = bool(self.lines)
        context = context or {}

        self.mode = context.get("mode", "vn")
        self.speaker_name = context.get("speaker_name", "残响")
        self.nameplate_surface = self.game.font_md.render(self.speaker_name, True, WHITE)
        self.title_surface = self.game.font_sm.render("旁白" if self.mode == "narration" else "对话", True, CYAN)

        speaker_portrait = context.get("speaker_portrait")
        portrait_key = context.get("portrait_key") or self.speaker_name
        speaker_color = context.get("speaker_color", (180, 180, 200))
        self.right_portrait = self._get_speaker_portrait(portrait_key, speaker_portrait, speaker_color)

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

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((6, 8, 14, 185))
        screen.blit(dim, (0, 0))

        if self.mode == "vn":
            self._draw_vn_scene(screen)
        else:
            self._draw_narration_scene(screen)

        self._draw_text_box(screen)

    def _draw_vn_scene(self, screen):
        left_pos = (34, 44)
        right_pos = (SCREEN_WIDTH - 34 - self.right_panel_surface.get_width(), 36)
        screen.blit(self.left_panel_surface, left_pos)
        screen.blit(self.right_panel_surface, right_pos)

        self._blit_portrait(screen, self.left_portrait, pygame.Rect(42, 68, 290, 386), active=False)
        self._blit_portrait(screen, self.right_portrait, pygame.Rect(SCREEN_WIDTH - 332, 58, 290, 396), active=True)

        glitch_y = 84 + int(math.sin(pygame.time.get_ticks() / 180) * 6)
        pygame.draw.line(screen, (80, 220, 255), (68, glitch_y), (132, glitch_y), 2)
        pygame.draw.line(screen, (255, 120, 160), (SCREEN_WIDTH - 132, glitch_y + 18), (SCREEN_WIDTH - 68, glitch_y + 18), 2)

    def _draw_narration_scene(self, screen):
        center = pygame.Rect(SCREEN_WIDTH // 2 - 170, 70, 340, 210)
        panel = pygame.Surface((center.width, center.height), pygame.SRCALPHA)
        panel.fill((16, 22, 38, 210))
        screen.blit(panel, center.topleft)
        pygame.draw.rect(screen, (96, 126, 180), center, 1, border_radius=20)

        glyph = pygame.Surface((120, 120), pygame.SRCALPHA)
        for radius in range(46, 10, -8):
            pygame.draw.circle(glyph, (80 + radius * 2, 170, 255, 40), (60, 60), radius, 2)
        screen.blit(glyph, (center.centerx - 60, center.y + 24))

    def _draw_text_box(self, screen):
        box_rect = pygame.Rect(26, SCREEN_HEIGHT - 194, SCREEN_WIDTH - 52, 164)
        overlay = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
        overlay.fill((*UI_BG, 242))
        screen.blit(overlay, box_rect.topleft)
        pygame.draw.rect(screen, UI_BORDER, box_rect, 2, border_radius=16)

        name_rect = pygame.Rect(box_rect.x + 18, box_rect.y - 16, max(136, self.nameplate_surface.get_width() + 42), 38)
        pygame.draw.rect(screen, (18, 28, 50), name_rect, border_radius=18)
        pygame.draw.rect(screen, (106, 156, 228), name_rect, 1, border_radius=18)
        screen.blit(self.nameplate_surface, (name_rect.x + 18, name_rect.y + 8))
        screen.blit(self.title_surface, (box_rect.x + 22, box_rect.y + 22))

        text = self.current_line()
        wrapped = self._wrap_text(text, self.game.font_md, box_rect.width - 44)
        y = box_rect.y + 54
        for line in wrapped[:3]:
            surf = self.game.font_md.render(line, True, WHITE)
            screen.blit(surf, (box_rect.x + 22, y))
            y += 34

        screen.blit(self.hint_surface, (box_rect.right - self.hint_surface.get_width() - 20, box_rect.bottom - 28))

    def _build_side_panel(self, tint):
        width, height = 298, 426
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surface, tint, (0, 18, width, height - 18), border_radius=28)
        pygame.draw.rect(surface, (108, 140, 204), (0, 18, width, height - 18), 1, border_radius=28)
        pygame.draw.polygon(surface, (66, 96, 160, 210), [(24, 16), (96, 0), (180, 0), (274, 20)])
        return surface

    def _blit_portrait(self, screen, portrait, rect, active):
        if portrait is None:
            return
        surf = portrait.copy()
        if not active:
            surf.set_alpha(168)
        screen.blit(surf, rect.topleft)

    def _get_speaker_portrait(self, portrait_key, speaker_portrait, speaker_color):
        cache_key = f"{portrait_key}:{speaker_color}"
        if cache_key in self.portrait_cache:
            return self.portrait_cache[cache_key]

        if speaker_portrait:
            portrait = self._build_sprite_portrait(speaker_portrait, speaker_color)
        else:
            portrait = self._build_fallback_portrait(speaker_color)
        self.portrait_cache[cache_key] = portrait
        return portrait

    def _build_sprite_portrait(self, sprite_surface, aura_color):
        width, height = 290, 396
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        glow = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*aura_color, 72), (34, 20, 222, 332))
        surface.blit(glow, (0, 0))

        scaled_size = 236
        scaled = pygame.transform.scale(sprite_surface, (scaled_size, scaled_size))
        surface.blit(scaled, (width // 2 - scaled_size // 2, 92))

        pygame.draw.rect(surface, (120, 170, 255, 70), (20, 28, width - 40, height - 54), 2, border_radius=20)
        pygame.draw.line(surface, (255, 120, 180, 120), (42, 52), (120, 52), 2)
        return surface

    def _build_fallback_portrait(self, color):
        width, height = 290, 396
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        glow = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*color, 80), (40, 36, 210, 292))
        surface.blit(glow, (0, 0))

        pygame.draw.circle(surface, (230, 210, 190), (146, 132), 44)
        pygame.draw.polygon(surface, color, [(82, 362), (104, 196), (188, 196), (210, 362)])
        pygame.draw.rect(surface, (30, 40, 70), (104, 98, 84, 36), border_radius=18)
        return surface

    def _build_protagonist_portrait(self):
        width, height = 290, 396
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        glow = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (90, 190, 255, 70), (34, 22, 220, 316))
        surface.blit(glow, (0, 0))

        pygame.draw.circle(surface, (240, 214, 188), (145, 122), 42)
        pygame.draw.rect(surface, (34, 62, 112), (105, 90, 80, 32), border_radius=16)
        pygame.draw.polygon(surface, (28, 60, 104), [(76, 360), (104, 176), (186, 176), (214, 360)])
        pygame.draw.polygon(surface, (18, 42, 76), [(88, 360), (108, 186), (182, 186), (202, 360)])
        pygame.draw.rect(surface, (160, 120, 56), (116, 224, 58, 10), border_radius=4)
        pygame.draw.polygon(surface, (100, 208, 255), [(145, 210), (156, 224), (145, 238), (134, 224)])

        for offset in (0, 16, 32):
            pygame.draw.line(surface, (100, 180, 255, 120), (40 + offset, 54 + offset // 2), (94 + offset, 54 + offset // 2), 2)
        return surface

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
