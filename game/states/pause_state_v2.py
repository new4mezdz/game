import json
import os

import pygame

from game.core.state_manager import State
from game.settings import (
    CYAN,
    ERAS,
    GRAY,
    GREEN,
    HP_COLOR,
    MP_COLOR,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    UI_BG,
    UI_BORDER,
    UI_TEXT,
    WHITE,
    YELLOW,
)


class PauseStateV2(State):
    def __init__(self, game):
        super().__init__(game)
        self.tabs = ["队伍", "装备", "道具", "残响", "存档"]
        self.current_tab = 0
        self.cursor = 0
        self.player = None
        self.items = {}
        self.save_message = ""
        self.save_timer = 0
        self._load_item_data()

    def _load_item_data(self):
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "items.json")
        try:
            with open(data_path, "r", encoding="utf-8") as handle:
                self.items = json.load(handle)
        except (FileNotFoundError, json.JSONDecodeError):
            self.items = {"weapons": {}, "armors": {}, "accessories": {}, "consumables": {}}

    def enter(self, **kwargs):
        self.player = self.game.player
        if getattr(self.game, "quest_manager", None):
            self.game.quest_manager.ensure_player_defaults(self.player)
        self.current_tab = 0
        self.cursor = 0

    def handle_input(self, input_handler):
        if input_handler.is_just_pressed(pygame.K_ESCAPE):
            self.game.state_manager.switch("explore")
            return

        if input_handler.is_just_pressed(pygame.K_LEFT) or input_handler.is_just_pressed(pygame.K_a):
            self.current_tab = (self.current_tab - 1) % len(self.tabs)
            self.cursor = 0
        if input_handler.is_just_pressed(pygame.K_RIGHT) or input_handler.is_just_pressed(pygame.K_d):
            self.current_tab = (self.current_tab + 1) % len(self.tabs)
            self.cursor = 0

        if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
            self.cursor = max(0, self.cursor - 1)
        if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
            self.cursor += 1

        if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
            self._handle_confirm()

    def _handle_confirm(self):
        tab = self.tabs[self.current_tab]
        if tab == "道具":
            self._use_selected_item()
        elif tab == "存档":
            self._save_game()

    def _inventory_entries(self):
        inventory = getattr(self.player, "inventory", {})
        return [(item_id, count) for item_id, count in inventory.items() if count > 0]

    def _use_selected_item(self):
        entries = self._inventory_entries()
        if not entries:
            return
        self.cursor = min(self.cursor, len(entries) - 1)
        item_id, _ = entries[self.cursor]
        item = self.items.get("consumables", {}).get(item_id)
        if not item:
            return

        if item.get("type") == "heal_hp" and self.player.inventory.get(item_id, 0) > 0:
            self.player.heal(item.get("value", 0))
            self.player.inventory[item_id] -= 1
            self._set_save_message(f"使用了 {item.get('name', item_id)}")
        elif item.get("type") == "heal_mp" and self.player.inventory.get(item_id, 0) > 0:
            self.player.mp = min(self.player.max_mp, self.player.mp + item.get("value", 0))
            self.player.inventory[item_id] -= 1
            self._set_save_message(f"使用了 {item.get('name', item_id)}")
        elif item.get("type") == "revive":
            for companion in [self.player] + list(getattr(self.player, "companions", [])):
                if not companion.is_alive and self.player.inventory.get(item_id, 0) > 0:
                    companion.is_alive = True
                    companion.hp = max(1, companion.max_hp * item.get("value", 50) // 100)
                    self.player.inventory[item_id] -= 1
                    self._set_save_message(f"复活了 {companion.name}")
                    break

    def _save_game(self):
        companions = []
        for companion in getattr(self.player, "companions", []):
            companions.append(
                {
                    "companion_id": getattr(companion, "companion_id", None),
                    "name": companion.name,
                    "hp": companion.hp,
                    "mp": companion.mp,
                    "is_alive": companion.is_alive,
                }
            )

        save_data = {
            "player": {
                "x": self.player.x,
                "y": self.player.y,
                "hp": self.player.hp,
                "mp": self.player.mp,
                "level": self.player.level,
                "exp": self.player.exp,
                "era": self.player.current_era,
                "gold": getattr(self.player, "gold", 0),
                "inventory": getattr(self.player, "inventory", {}),
            },
            "companions": companions,
            "quests": self.game.quest_manager.to_save_data() if getattr(self.game, "quest_manager", None) else {},
        }

        save_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "save.json")
        try:
            with open(save_path, "w", encoding="utf-8") as handle:
                json.dump(save_data, handle, ensure_ascii=False, indent=2)
            self._set_save_message("记录已写入")
        except OSError:
            self._set_save_message("存档失败")

    def _set_save_message(self, text):
        self.save_message = text
        self.save_timer = 2.2

    def update(self, dt):
        if self.save_timer > 0:
            self.save_timer -= dt

    def draw(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*UI_BG, 238))
        screen.blit(overlay, (0, 0))

        title = self.game.font_lg.render("营火菜单", True, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 18))

        tab_y = 66
        tab_w = SCREEN_WIDTH // len(self.tabs)
        for index, tab in enumerate(self.tabs):
            color = YELLOW if index == self.current_tab else GRAY
            surf = self.game.font_md.render(tab, True, color)
            tx = index * tab_w + tab_w // 2 - surf.get_width() // 2
            screen.blit(surf, (tx, tab_y))
            if index == self.current_tab:
                pygame.draw.line(screen, YELLOW, (index * tab_w + 18, tab_y + 30), ((index + 1) * tab_w - 18, tab_y + 30), 2)

        pygame.draw.line(screen, UI_BORDER, (0, tab_y + 38), (SCREEN_WIDTH, tab_y + 38), 1)
        content_y = 120

        tab = self.tabs[self.current_tab]
        if tab == "队伍":
            self._draw_party(screen, content_y)
        elif tab == "装备":
            self._draw_equipment(screen, content_y)
        elif tab == "道具":
            self._draw_inventory(screen, content_y)
        elif tab == "残响":
            self._draw_echoes(screen, content_y)
        elif tab == "存档":
            self._draw_save(screen, content_y)

        hint = self.game.font_sm.render("ESC 返回  |  ←→ 切页  |  ↑↓ 选择  |  Space / Enter 确认", True, (145, 152, 172))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 26))

        if self.save_timer > 0 and self.save_message:
            msg = self.game.font_md.render(self.save_message, True, GREEN)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, SCREEN_HEIGHT - 64))

    def _draw_party(self, screen, start_y):
        members = [self.player] + list(getattr(self.player, "companions", []))
        self.cursor = min(self.cursor, max(0, len(members) - 1))
        y = start_y

        for index, character in enumerate(members):
            selected = index == self.cursor
            if selected:
                pygame.draw.rect(screen, (30, 35, 55), (22, y - 8, SCREEN_WIDTH - 44, 74), border_radius=10)
                pygame.draw.rect(screen, UI_BORDER, (22, y - 8, SCREEN_WIDTH - 44, 74), 1, border_radius=10)

            role = "主角" if character is self.player else f"同伴 / {getattr(character, 'era', 'unknown')}"
            title = self.game.font_md.render(f"{character.name}  [{role}]  Lv.{character.level}", True, YELLOW if selected else WHITE)
            screen.blit(title, (36, y))

            hp_ratio = character.hp / max(1, character.max_hp)
            mp_ratio = character.mp / max(1, character.max_mp) if character.max_mp else 0
            pygame.draw.rect(screen, (40, 12, 12), (40, y + 30, 220, 10), border_radius=4)
            pygame.draw.rect(screen, HP_COLOR, (40, y + 30, int(220 * hp_ratio), 10), border_radius=4)
            pygame.draw.rect(screen, (10, 10, 40), (40, y + 48, 220, 10), border_radius=4)
            pygame.draw.rect(screen, MP_COLOR, (40, y + 48, int(220 * mp_ratio), 10), border_radius=4)

            stats = self.game.font_sm.render(
                f"HP {character.hp}/{character.max_hp}   MP {character.mp}/{character.max_mp}   ATK {character.get_total_atk()}   DEF {character.get_total_def()}   SPD {character.spd}",
                True,
                UI_TEXT,
            )
            screen.blit(stats, (290, y + 34))
            y += 88

    def _draw_equipment(self, screen, start_y):
        members = [self.player] + list(getattr(self.player, "companions", []))
        self.cursor = min(self.cursor, max(0, len(members) - 1))
        character = members[self.cursor]

        title = self.game.font_md.render(f"当前查看: {character.name}", True, YELLOW)
        screen.blit(title, (34, start_y))

        slots = [("weapon", "武器"), ("armor", "防具"), ("accessory", "饰品")]
        y = start_y + 52
        for slot_id, label in slots:
            equip = character.equipment.get(slot_id)
            if equip:
                text = f"{label}: {equip.get('name', '未知')}  ATK+{equip.get('atk', 0)} DEF+{equip.get('defense', 0)}"
                color = GREEN
            else:
                text = f"{label}: 未装备"
                color = GRAY
            surf = self.game.font_md.render(text, True, color)
            screen.blit(surf, (48, y))
            y += 40

        hint = self.game.font_sm.render("装备系统先保留展示位，后面我们可以继续做购买、替换和属性比较。", True, UI_TEXT)
        screen.blit(hint, (48, y + 20))

    def _draw_inventory(self, screen, start_y):
        gold = self.game.font_md.render(f"金币: {getattr(self.player, 'gold', 0)}", True, YELLOW)
        screen.blit(gold, (34, start_y))

        entries = self._inventory_entries()
        if not entries:
            empty = self.game.font_md.render("背包现在空着。", True, GRAY)
            screen.blit(empty, (34, start_y + 48))
            return

        self.cursor = min(self.cursor, len(entries) - 1)
        y = start_y + 56
        for index, (item_id, count) in enumerate(entries):
            item = self.items.get("consumables", {}).get(item_id, {})
            selected = index == self.cursor
            if selected:
                pygame.draw.rect(screen, (30, 35, 55), (24, y - 5, SCREEN_WIDTH - 48, 30), border_radius=8)
            name = item.get("name", item_id)
            desc = self._item_desc(item)
            surf = self.game.font_md.render(f"{name} x{count}", True, YELLOW if selected else WHITE)
            screen.blit(surf, (38, y))
            if desc:
                extra = self.game.font_sm.render(desc, True, CYAN if selected else UI_TEXT)
                screen.blit(extra, (320, y + 5))
            y += 36

    def _draw_echoes(self, screen, start_y):
        echoes = self.game.quest_manager.get_echoes() if getattr(self.game, "quest_manager", None) else []
        if not echoes:
            empty = self.game.font_md.render("还没有残响。去和人交谈，去捡起不该存在的东西。", True, GRAY)
            screen.blit(empty, (34, start_y))
            return

        self.cursor = min(self.cursor, len(echoes) - 1)
        label = self.game.font_md.render("残响记录", True, CYAN)
        screen.blit(label, (34, start_y))
        y = start_y + 44
        for index, echo in enumerate(echoes):
            selected = index == self.cursor
            color = YELLOW if selected else UI_TEXT
            prefix = ">" if selected else "-"
            lines = self._wrap_text(f"{prefix} {echo}", self.game.font_sm, SCREEN_WIDTH - 86)
            for line_index, line in enumerate(lines[:2]):
                surf = self.game.font_sm.render(line, True, color)
                screen.blit(surf, (42, y + line_index * 20))
            y += 48
            if y > SCREEN_HEIGHT - 80:
                break

    def _draw_save(self, screen, start_y):
        pygame.draw.rect(screen, (30, 35, 55), (28, start_y - 6, 250, 34), border_radius=8)
        pygame.draw.rect(screen, UI_BORDER, (28, start_y - 6, 250, 34), 1, border_radius=8)
        surf = self.game.font_md.render("保存记录", True, YELLOW)
        screen.blit(surf, (42, start_y))

        era_name = ERAS.get(self.player.current_era, {}).get("name", self.player.current_era)
        info_lines = [
            f"当前时代: {era_name}",
            f"队伍人数: {1 + len(getattr(self.player, 'companions', []))}",
            f"已发现残响: {len(self.game.quest_manager.get_echoes()) if getattr(self.game, 'quest_manager', None) else 0}",
            f"金币: {getattr(self.player, 'gold', 0)}",
        ]
        y = start_y + 60
        for line in info_lines:
            text = self.game.font_sm.render(line, True, UI_TEXT)
            screen.blit(text, (42, y))
            y += 24

    def _item_desc(self, item):
        item_type = item.get("type", "")
        value = item.get("value", 0)
        if item_type == "heal_hp":
            return f"恢复 {value} HP"
        if item_type == "heal_mp":
            return f"恢复 {value} MP"
        if item_type == "revive":
            return f"复活并恢复 {value}% HP"
        return ""

    def _wrap_text(self, text, font, max_width):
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
