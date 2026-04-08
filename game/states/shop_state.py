import json
import os
import pygame

from game.core.state_manager import State
from game.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, GREEN, CYAN,
    UI_BG, UI_BORDER, UI_TEXT, ORANGE, GRAY,
)


SHOP_STOCKS = {
    "medieval": {
        "title": "城镇市集",
        "note": "新来的旅人，先把药水和补给带够再出城。",
        "items": ["potion_hp_s", "potion_mp_s", "potion_hp_m", "revive"],
    },
    "ancient": {
        "title": "荒原补给点",
        "note": "猎人们会用最实在的补给，帮你撑过危险的旅途。",
        "items": ["potion_hp_s", "potion_hp_m", "potion_mp_s"],
    },
    "steampunk": {
        "title": "蒸汽补给站",
        "note": "工坊刚补了一批高浓度药剂，长途冒险会很需要。",
        "items": ["potion_hp_s", "potion_mp_s", "potion_mp_m", "revive"],
    },
    "cyberpunk": {
        "title": "霓虹黑市",
        "note": "这里只讲效率。金币够，就能带走最好的恢复剂。",
        "items": ["potion_hp_m", "potion_hp_l", "potion_mp_m", "revive"],
    },
}


class ShopState(State):
    """商店界面"""

    def __init__(self, game):
        super().__init__(game)
        self.player = None
        self.merchant = None
        self.era = "medieval"
        self.title = ""
        self.note = ""
        self.cursor = 0
        self.stock = []
        self.message = ""
        self.message_timer = 0
        self.items = {}
        self._load_item_data()

    def _load_item_data(self):
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "items.json")
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                self.items = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.items = {"consumables": {}}

    def enter(self, **kwargs):
        self.player = kwargs.get("player") or self.game.player
        self.merchant = kwargs.get("merchant") or {}
        self.era = kwargs.get("era") or getattr(self.player, "current_era", "medieval")
        self.cursor = 0
        self.message = ""
        self.message_timer = 0

        if not hasattr(self.player, "inventory"):
            self.player.inventory = {
                "potion_hp_s": 3,
                "potion_mp_s": 2,
            }
        if not hasattr(self.player, "gold"):
            self.player.gold = 100

        shop_data = SHOP_STOCKS.get(self.era, SHOP_STOCKS["medieval"])
        self.title = shop_data["title"]
        self.note = shop_data["note"]
        self.stock = self._build_stock(shop_data["items"])

    def _build_stock(self, item_ids):
        consumables = self.items.get("consumables", {})
        stock = []
        for item_id in item_ids:
            item = consumables.get(item_id)
            if not item:
                continue
            stock.append({"id": item_id, "category": "consumables", "data": item})
        return stock

    def _set_message(self, text, duration=1.6):
        self.message = text
        self.message_timer = duration

    def _selected_item(self):
        if not self.stock:
            return None
        self.cursor = max(0, min(self.cursor, len(self.stock) - 1))
        return self.stock[self.cursor]

    def _item_description(self, item):
        item_type = item.get("type", "")
        value = item.get("value", 0)
        if item_type == "heal_hp":
            return f"恢复 {value} HP"
        if item_type == "heal_mp":
            return f"恢复 {value} MP"
        if item_type == "revive":
            return f"复活并恢复 {value}% HP"
        return "冒险中使用的补给品"

    def _buy_selected(self):
        selected = self._selected_item()
        if not selected:
            self._set_message("这里暂时没有可购买的商品。")
            return

        item_id = selected["id"]
        item = selected["data"]
        price = item.get("price", 0)
        if self.player.gold < price:
            self._set_message("金币不足，先去野外赚点赏金吧。")
            return

        self.player.gold -= price
        self.player.inventory[item_id] = self.player.inventory.get(item_id, 0) + 1
        self._set_message(f"购买了 {item.get('name', item_id)}")

    def handle_input(self, input_handler):
        if input_handler.is_just_pressed(pygame.K_ESCAPE):
            self.game.state_manager.switch("explore")
            return

        if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
            self.cursor = max(0, self.cursor - 1)
        if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
            self.cursor = min(max(0, len(self.stock) - 1), self.cursor + 1)

        if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
            self._buy_selected()

    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt

    def draw(self, screen):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*UI_BG, 242))
        screen.blit(overlay, (0, 0))

        merchant_name = self.merchant.get("name", "商人")
        title = self.game.font_lg.render(merchant_name, True, WHITE)
        subtitle = self.game.font_sm.render(self.title, True, ORANGE)
        gold = self.game.font_md.render(f"金币 {getattr(self.player, 'gold', 0)}", True, YELLOW)
        screen.blit(title, (30, 24))
        screen.blit(subtitle, (32, 62))
        screen.blit(gold, (SCREEN_WIDTH - gold.get_width() - 30, 34))

        note_bg = pygame.Surface((SCREEN_WIDTH - 60, 42), pygame.SRCALPHA)
        note_bg.fill((18, 24, 38, 190))
        pygame.draw.rect(note_bg, (90, 120, 160), (0, 0, SCREEN_WIDTH - 60, 42), 1, border_radius=6)
        screen.blit(note_bg, (30, 94))
        note = self.game.font_sm.render(self.note, True, (200, 215, 235))
        screen.blit(note, (44, 107))

        list_rect = pygame.Rect(30, 160, 360, 380)
        detail_rect = pygame.Rect(420, 160, SCREEN_WIDTH - 450, 380)
        pygame.draw.rect(screen, (16, 21, 34), list_rect, border_radius=8)
        pygame.draw.rect(screen, UI_BORDER, list_rect, 1, border_radius=8)
        pygame.draw.rect(screen, (16, 21, 34), detail_rect, border_radius=8)
        pygame.draw.rect(screen, UI_BORDER, detail_rect, 1, border_radius=8)

        header = self.game.font_md.render("货架", True, WHITE)
        screen.blit(header, (48, 174))

        if not self.stock:
            empty = self.game.font_md.render("暂时没有商品", True, GRAY)
            screen.blit(empty, (48, 220))
        else:
            y = 214
            for index, entry in enumerate(self.stock):
                item = entry["data"]
                is_selected = index == self.cursor
                if is_selected:
                    pygame.draw.rect(screen, (36, 44, 74), (42, y - 6, 336, 54), border_radius=6)
                    pygame.draw.rect(screen, (120, 160, 220), (42, y - 6, 336, 54), 1, border_radius=6)

                name = self.game.font_md.render(item.get("name", entry["id"]), True, YELLOW if is_selected else UI_TEXT)
                price = self.game.font_sm.render(f"{item.get('price', 0)} G", True, ORANGE if is_selected else GRAY)
                owned_count = self.player.inventory.get(entry["id"], 0)
                owned = self.game.font_sm.render(f"持有 x{owned_count}", True, GREEN if owned_count else GRAY)
                screen.blit(name, (56, y))
                screen.blit(price, (300, y + 3))
                screen.blit(owned, (56, y + 24))
                y += 62

        selected = self._selected_item()
        detail_title = self.game.font_md.render("商品详情", True, WHITE)
        screen.blit(detail_title, (438, 174))
        if selected:
            item = selected["data"]
            lines = [
                item.get("name", selected["id"]),
                self._item_description(item),
                f"价格: {item.get('price', 0)} G",
                f"持有: {self.player.inventory.get(selected['id'], 0)}",
                "按 空格 / 回车 购买 1 个",
            ]
            colors = [YELLOW, UI_TEXT, ORANGE, GREEN, CYAN]
            y = 220
            for text, color in zip(lines, colors):
                font = self.game.font_md if y == 220 else self.game.font_sm
                surf = font.render(text, True, color)
                screen.blit(surf, (442, y))
                y += 42 if y == 220 else 30
        else:
            empty = self.game.font_md.render("先准备一些货物吧。", True, GRAY)
            screen.blit(empty, (442, 220))

        hint = self.game.font_sm.render("ESC 返回探索  |  ↑↓ 选择商品  |  空格 / 回车 购买", True, (160, 170, 190))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 28))

        if self.message_timer > 0 and self.message:
            msg = self.game.font_md.render(self.message, True, GREEN if "购买" in self.message else ORANGE)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 560))
