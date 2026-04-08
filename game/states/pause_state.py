import pygame
import json
import os
from game.core.state_manager import State
from game.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, YELLOW, GREEN, RED,
    CYAN, ORANGE, GRAY, DARK_GRAY,
    HP_COLOR, MP_COLOR, UI_BG, UI_BORDER, UI_TEXT, ERAS,
)


class PauseState(State):
    """暂停菜单 - 队伍管理、装备、道具、存档"""

    def __init__(self, game):
        super().__init__(game)
        self.tabs = ["队伍", "装备", "道具", "存档"]
        self.current_tab = 0
        self.cursor = 0
        self.sub_cursor = 0
        self.selected_member = 0
        self.player = None
        self.items = {}
        self.inventory = []  # 玩家道具列表 [(item_id, count)]
        self.gold = 0

        # 加载物品数据
        self._load_item_data()

    def _load_item_data(self):
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "items.json")
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                self.items = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.items = {"weapons": {}, "armors": {}, "accessories": {}, "consumables": {}}

    def enter(self, **kwargs):
        self.player = self.game.player
        self.current_tab = 0
        self.cursor = 0
        self.sub_cursor = 0
        self.selected_member = 0

        # 初始化玩家背包（如果没有）
        if not hasattr(self.player, 'inventory'):
            self.player.inventory = {
                "potion_hp_s": 3,
                "potion_mp_s": 2,
            }
        if not hasattr(self.player, 'gold'):
            self.player.gold = 100

    def handle_input(self, input_handler):
        # ESC 返回探索
        if input_handler.is_just_pressed(pygame.K_ESCAPE):
            self.game.state_manager.switch("explore")
            return

        # Tab 切换
        if input_handler.is_just_pressed(pygame.K_LEFT) or input_handler.is_just_pressed(pygame.K_a):
            self.current_tab = (self.current_tab - 1) % len(self.tabs)
            self.cursor = 0
            self.sub_cursor = 0
        if input_handler.is_just_pressed(pygame.K_RIGHT) or input_handler.is_just_pressed(pygame.K_d):
            self.current_tab = (self.current_tab + 1) % len(self.tabs)
            self.cursor = 0
            self.sub_cursor = 0

        # 上下选择
        if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
            self.cursor = max(0, self.cursor - 1)
        if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
            self.cursor += 1

        # 确认
        if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
            self._handle_confirm()

    def _handle_confirm(self):
        tab = self.tabs[self.current_tab]

        if tab == "道具":
            # 使用消耗品
            inv_items = [(k, v) for k, v in self.player.inventory.items() if v > 0]
            if self.cursor < len(inv_items):
                item_id, count = inv_items[self.cursor]
                consumable = self.items.get("consumables", {}).get(item_id)
                if consumable:
                    self._use_consumable(item_id, consumable)

        elif tab == "存档":
            if self.cursor == 0:
                self._save_game()

    def _use_consumable(self, item_id, item_data):
        """使用消耗品"""
        if self.player.inventory.get(item_id, 0) <= 0:
            return

        item_type = item_data.get("type", "")
        value = item_data.get("value", 0)

        if item_type == "heal_hp":
            self.player.heal(value)
            self.player.inventory[item_id] -= 1
        elif item_type == "heal_mp":
            self.player.mp = min(self.player.max_mp, self.player.mp + value)
            self.player.inventory[item_id] -= 1

    def _save_game(self):
        """保存游戏"""
        save_data = {
            "player": {
                "x": self.player.x,
                "y": self.player.y,
                "hp": self.player.hp,
                "mp": self.player.mp,
                "level": self.player.level,
                "exp": self.player.exp,
                "era": self.player.current_era,
                "gold": getattr(self.player, 'gold', 0),
                "inventory": getattr(self.player, 'inventory', {}),
            },
            "companions": [
                {"name": c.name, "hp": c.hp, "mp": c.mp}
                for c in self.player.companions
            ],
        }

        save_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "save.json")
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            self._save_message = "保存成功！"
        except Exception:
            self._save_message = "保存失败！"
        self._save_timer = 2.0

    def update(self, dt):
        if hasattr(self, '_save_timer') and self._save_timer > 0:
            self._save_timer -= dt

    def draw(self, screen):
        # 背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*UI_BG, 240))
        screen.blit(overlay, (0, 0))

        # 标题
        title = self.game.font_lg.render("菜单", True, WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 15))

        # Tab 栏
        tab_y = 60
        tab_w = SCREEN_WIDTH // len(self.tabs)
        for i, tab in enumerate(self.tabs):
            color = YELLOW if i == self.current_tab else GRAY
            text = self.game.font_md.render(tab, True, color)
            tx = i * tab_w + tab_w // 2 - text.get_width() // 2
            screen.blit(text, (tx, tab_y))

            if i == self.current_tab:
                pygame.draw.line(screen, YELLOW, (i * tab_w + 10, tab_y + 30), ((i + 1) * tab_w - 10, tab_y + 30), 2)

        pygame.draw.line(screen, UI_BORDER, (0, tab_y + 35), (SCREEN_WIDTH, tab_y + 35), 1)

        # 内容区域
        content_y = 105
        tab = self.tabs[self.current_tab]

        if tab == "队伍":
            self._draw_party(screen, content_y)
        elif tab == "装备":
            self._draw_equipment(screen, content_y)
        elif tab == "道具":
            self._draw_inventory(screen, content_y)
        elif tab == "存档":
            self._draw_save(screen, content_y)

        # ESC 返回提示
        hint = self.game.font_sm.render("ESC 返回 | ←→ 切换页签 | ↑↓ 选择", True, (100, 100, 120))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 25))

        # 保存消息
        if hasattr(self, '_save_timer') and self._save_timer > 0:
            msg = self.game.font_md.render(self._save_message, True, GREEN)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, SCREEN_HEIGHT // 2))

    def _draw_party(self, screen, start_y):
        """队伍页"""
        members = [self.player] + self.player.companions
        y = start_y

        for i, char in enumerate(members):
            is_selected = i == self.cursor
            color = YELLOW if is_selected else UI_TEXT

            # 背景高亮
            if is_selected:
                pygame.draw.rect(screen, (30, 30, 50), (10, y - 5, SCREEN_WIDTH - 20, 70), border_radius=4)

            # 名字和等级
            tag = "★ 主角" if char is self.player else f"同伴 ({char.era if hasattr(char, 'era') else '?'})"
            name = self.game.font_md.render(f"{char.name}  [{tag}]  Lv.{char.level}", True, color)
            screen.blit(name, (25, y))

            # 属性条
            bar_x = 30
            bar_w = 200
            bar_h = 10
            bar_y_offset = y + 30

            # HP
            hp_r = char.hp / char.max_hp
            pygame.draw.rect(screen, (40, 10, 10), (bar_x, bar_y_offset, bar_w, bar_h))
            pygame.draw.rect(screen, HP_COLOR, (bar_x, bar_y_offset, int(bar_w * hp_r), bar_h))
            hp_t = self.game.font_sm.render(f"HP {char.hp}/{char.max_hp}", True, WHITE)
            screen.blit(hp_t, (bar_x + bar_w + 10, bar_y_offset - 3))

            # MP
            mp_r = char.mp / char.max_mp if char.max_mp > 0 else 0
            pygame.draw.rect(screen, (10, 10, 40), (bar_x, bar_y_offset + 15, bar_w, bar_h))
            pygame.draw.rect(screen, MP_COLOR, (bar_x, bar_y_offset + 15, int(bar_w * mp_r), bar_h))
            mp_t = self.game.font_sm.render(f"MP {char.mp}/{char.max_mp}", True, WHITE)
            screen.blit(mp_t, (bar_x + bar_w + 10, bar_y_offset + 12))

            # 属性数值
            stats_x = 500
            stats = [
                ("ATK", char.get_total_atk()),
                ("DEF", char.get_total_def()),
                ("SPD", char.spd),
            ]
            for j, (label, val) in enumerate(stats):
                st = self.game.font_sm.render(f"{label}: {val}", True, (180, 180, 200))
                screen.blit(st, (stats_x + j * 90, y + 5))

            # 技能列表
            if char.skills:
                sk_names = ", ".join(s["name"] for s in char.skills[:3])
                sk_text = self.game.font_sm.render(f"技能: {sk_names}", True, CYAN)
                screen.blit(sk_text, (stats_x, y + 30))

            y += 80

        # 限制 cursor
        self.cursor = min(self.cursor, len(members) - 1)

    def _draw_equipment(self, screen, start_y):
        """装备页"""
        members = [self.player] + self.player.companions
        self.cursor = min(self.cursor, len(members) - 1)
        char = members[self.cursor]

        # 角色选择
        y = start_y
        name = self.game.font_md.render(f"角色: {char.name} (↑↓切换)", True, YELLOW)
        screen.blit(name, (25, y))
        y += 40

        # 装备槽
        slots = [
            ("weapon", "武器"),
            ("armor", "防具"),
            ("accessory", "饰品"),
        ]

        for slot_id, slot_name in slots:
            equip = char.equipment.get(slot_id)
            if equip:
                equip_text = f"{slot_name}: {equip.get('name', '无')} (ATK+{equip.get('atk', 0)} DEF+{equip.get('defense', 0)})"
                color = GREEN
            else:
                equip_text = f"{slot_name}: (空)"
                color = GRAY

            text = self.game.font_md.render(equip_text, True, color)
            screen.blit(text, (40, y))
            y += 35

        # 提示
        hint = self.game.font_sm.render("（装备商店将在后续开放）", True, (120, 120, 120))
        screen.blit(hint, (40, y + 20))

    def _draw_inventory(self, screen, start_y):
        """道具页"""
        y = start_y

        gold_text = self.game.font_md.render(f"金币: {getattr(self.player, 'gold', 0)}", True, YELLOW)
        screen.blit(gold_text, (25, y))
        y += 35

        inv = getattr(self.player, 'inventory', {})
        inv_items = [(k, v) for k, v in inv.items() if v > 0]

        if not inv_items:
            empty = self.game.font_md.render("背包空空如也...", True, GRAY)
            screen.blit(empty, (25, y))
            return

        self.cursor = min(self.cursor, len(inv_items) - 1)

        for i, (item_id, count) in enumerate(inv_items):
            is_selected = i == self.cursor
            color = YELLOW if is_selected else UI_TEXT

            if is_selected:
                pygame.draw.rect(screen, (30, 30, 50), (15, y - 3, SCREEN_WIDTH - 30, 28), border_radius=3)

            # 查找物品名称
            item_name = item_id
            item_desc = ""
            for category in self.items.values():
                if item_id in category:
                    item_name = category[item_id].get("name", item_id)
                    item_type = category[item_id].get("type", "")
                    value = category[item_id].get("value", 0)
                    if item_type == "heal_hp":
                        item_desc = f"恢复 {value} HP"
                    elif item_type == "heal_mp":
                        item_desc = f"恢复 {value} MP"
                    elif item_type == "revive":
                        item_desc = f"复活并恢复 {value}% HP"
                    break

            text = self.game.font_md.render(f"{item_name} x{count}", True, color)
            screen.blit(text, (35, y))

            if item_desc and is_selected:
                desc = self.game.font_sm.render(item_desc, True, (150, 200, 150))
                screen.blit(desc, (350, y + 3))

            if is_selected:
                hint = self.game.font_sm.render("[空格使用]", True, GREEN)
                screen.blit(hint, (SCREEN_WIDTH - 120, y + 3))

            y += 30

    def _draw_save(self, screen, start_y):
        """存档页"""
        y = start_y

        options = ["保存游戏"]
        self.cursor = min(self.cursor, len(options) - 1)

        for i, opt in enumerate(options):
            is_selected = i == self.cursor
            color = YELLOW if is_selected else UI_TEXT

            if is_selected:
                pygame.draw.rect(screen, (30, 30, 50), (15, y - 3, SCREEN_WIDTH - 30, 30), border_radius=3)
                arrow = self.game.font_md.render("▶", True, YELLOW)
                screen.blit(arrow, (20, y))

            text = self.game.font_md.render(opt, True, color)
            screen.blit(text, (50, y))
            y += 35

        # 当前状态
        y += 20
        era_name = ERAS.get(self.player.current_era, {}).get("name", "???")
        info_lines = [
            f"当前时代: {era_name}",
            f"主角 HP: {self.player.hp}/{self.player.max_hp}",
            f"同伴数量: {len(self.player.companions)}",
            f"金币: {getattr(self.player, 'gold', 0)}",
        ]
        for line in info_lines:
            text = self.game.font_sm.render(line, True, (160, 160, 180))
            screen.blit(text, (50, y))
            y += 22
