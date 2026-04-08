import json
import os

import pygame

from game.core.state_manager import State
from game.settings import (
    CYAN,
    GRAY,
    GREEN,
    ORANGE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    UI_BG,
    UI_BORDER,
    UI_TEXT,
    WHITE,
    YELLOW,
)


SHOP_STOCKS = {
    "medieval": {
        "title": "石冠王城集市",
        "note": "药剂和补给会先保住你的命，至于命运，那得另算。",
        "items": ["potion_hp_s", "potion_mp_s", "potion_hp_m", "revive"],
    },
    "ancient": {
        "title": "荒原补给摊",
        "note": "这里卖的东西都很实在，能止血，能续命，也能撑你再走远一点。",
        "items": ["potion_hp_s", "potion_hp_m", "potion_mp_s"],
    },
    "steampunk": {
        "title": "工坊旧货架",
        "note": "蒸汽都市不相信祈祷，只相信备用药瓶和没被炸穿的肺。",
        "items": ["potion_hp_s", "potion_mp_s", "potion_mp_m", "revive"],
    },
    "cyberpunk": {
        "title": "霓虹黑市",
        "note": "效率就是仁慈。只要你付得起，最好的恢复剂今晚就属于你。",
        "items": ["potion_hp_m", "potion_hp_l", "potion_mp_m", "revive"],
    },
}


class ShopStateV2(State):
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
            with open(data_path, "r", encoding="utf-8") as handle:
                self.items = json.load(handle)
        except (FileNotFoundError, json.JSONDecodeError):
            self.items = {"consumables": {}}

    def enter(self, **kwargs):
        self.player = kwargs.get("player") or self.game.player
        self.merchant = kwargs.get("merchant") or {}
        self.era = kwargs.get("era") or getattr(self.player, "current_era", "medieval")
        self.cursor = 0
        self.message = ""
        self.message_timer = 0

        if getattr(self.game, "quest_manager", None):
            self.game.quest_manager.ensure_player_defaults(self.player)
        else:
            if not hasattr(self.player, "inventory"):
                self.player.inventory = {"potion_hp_s": 3, "potion_mp_s": 2}
            if not hasattr(self.player, "gold"):
                self.player.gold = 100

        shop_data = SHOP_STOCKS.get(self.era, SHOP_STOCKS["medieval"])
        self.title = shop_data["title"]
        self.note = shop_data["note"]
        item_ids = list(shop_data["items"])

        if getattr(self.game, "quest_manager", None):
            bonus = self.game.quest_manager.get_shop_bonus_stock(
                self.merchant.get("name", "商人"),
                self.era,
            )
            for item_id in bonus:
                if item_id not in item_ids:
                    item_ids.append(item_id)

        self.stock = self._build_stock(item_ids)

    def _build_stock(self, item_ids):
        consumables = self.items.get("consumables", {})
        stock = []
        for item_id in item_ids:
            item = consumables.get(item_id)
            if item:
                stock.append({"id": item_id, "data": item})
        return stock

    def _selected_item(self):
        if not self.stock:
            return None
        self.cursor = max(0, min(self.cursor, len(self.stock) - 1))
        return self.stock[self.cursor]

    def _set_message(self, text, duration=1.8):
        self.message = text
        self.message_timer = duration

    def _item_description(self, item):
        item_type = item.get("type", "")
        value = item.get("value", 0)
        if item_type == "heal_hp":
            return f"恢复 {value} HP"
        if item_type == "heal_mp":
            return f"恢复 {value} MP"
        if item_type == "revive":
            return f"复活并恢复 {value}% HP"
        return "旅途中使用的补给品"

    def _buy_selected(self):
        entry = self._selected_item()
        if not entry:
            self._set_message("这里暂时没有可购买的货物。")
            return

        item = entry["data"]
        item_id = entry["id"]
        price = item.get("price", 0)
        if self.player.gold < price:
            self._set_message("金币不够。莱拉只是耸了耸肩。")
            return

        self.player.gold -= price
        self.player.inventory[item_id] = self.player.inventory.get(item_id, 0) + 1
        self._set_message(f"获得 {item.get('name', item_id)} x1")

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
        overlay.fill((*UI_BG, 244))
        screen.blit(overlay, (0, 0))

        merchant_name = self.merchant.get("name", "商人")
        title = self.game.font_lg.render(merchant_name, True, WHITE)
        subtitle = self.game.font_sm.render(self.title, True, ORANGE)
        gold = self.game.font_md.render(f"金币 {getattr(self.player, 'gold', 0)}", True, YELLOW)
        screen.blit(title, (30, 24))
        screen.blit(subtitle, (32, 64))
        screen.blit(gold, (SCREEN_WIDTH - gold.get_width() - 30, 34))

        note_rect = pygame.Rect(30, 94, SCREEN_WIDTH - 60, 46)
        pygame.draw.rect(screen, (18, 24, 38), note_rect, border_radius=8)
        pygame.draw.rect(screen, UI_BORDER, note_rect, 1, border_radius=8)
        note = self.game.font_sm.render(self.note, True, (205, 216, 235))
        screen.blit(note, (44, 108))

        list_rect = pygame.Rect(30, 160, 380, 380)
        detail_rect = pygame.Rect(430, 160, SCREEN_WIDTH - 460, 380)
        pygame.draw.rect(screen, (16, 21, 34), list_rect, border_radius=10)
        pygame.draw.rect(screen, UI_BORDER, list_rect, 1, border_radius=10)
        pygame.draw.rect(screen, (16, 21, 34), detail_rect, border_radius=10)
        pygame.draw.rect(screen, UI_BORDER, detail_rect, 1, border_radius=10)

        header = self.game.font_md.render("货架", True, WHITE)
        screen.blit(header, (48, 174))

        if not self.stock:
            empty = self.game.font_md.render("暂时没有商品", True, GRAY)
            screen.blit(empty, (48, 220))
        else:
            y = 214
            for index, entry in enumerate(self.stock):
                item = entry["data"]
                selected = index == self.cursor
                if selected:
                    pygame.draw.rect(screen, (34, 44, 74), (42, y - 6, 356, 54), border_radius=8)
                    pygame.draw.rect(screen, (116, 160, 220), (42, y - 6, 356, 54), 1, border_radius=8)

                name = self.game.font_md.render(item.get("name", entry["id"]), True, YELLOW if selected else UI_TEXT)
                price = self.game.font_sm.render(f"{item.get('price', 0)} G", True, ORANGE if selected else GRAY)
                owned_count = self.player.inventory.get(entry["id"], 0)
                owned = self.game.font_sm.render(f"持有 x{owned_count}", True, GREEN if owned_count else GRAY)
                screen.blit(name, (56, y))
                screen.blit(price, (314, y + 4))
                screen.blit(owned, (56, y + 25))
                y += 62

        detail_title = self.game.font_md.render("商品详情", True, WHITE)
        screen.blit(detail_title, (448, 174))
        entry = self._selected_item()
        if entry:
            item = entry["data"]
            lines = [
                item.get("name", entry["id"]),
                self._item_description(item),
                f"价格: {item.get('price', 0)} G",
                f"持有: {self.player.inventory.get(entry['id'], 0)}",
                "按 Space 或 Enter 购买",
            ]
            colors = [YELLOW, UI_TEXT, ORANGE, GREEN, CYAN]
            y = 220
            for idx, line in enumerate(lines):
                font = self.game.font_md if idx == 0 else self.game.font_sm
                surf = font.render(line, True, colors[idx])
                screen.blit(surf, (452, y))
                y += 44 if idx == 0 else 30
        else:
            empty = self.game.font_md.render("先准备一些货物吧。", True, GRAY)
            screen.blit(empty, (452, 220))

        hint = self.game.font_sm.render("ESC 返回  |  ↑↓ 选择商品  |  Space / Enter 购买", True, (160, 170, 190))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 28))

        if self.message_timer > 0 and self.message:
            color = GREEN if "获得" in self.message else ORANGE
            msg = self.game.font_md.render(self.message, True, color)
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, 562))
