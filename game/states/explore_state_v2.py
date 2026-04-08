import json
import math
import os
import random

import pygame

from game.core.camera import Camera
from game.core.quest_manager import QuestManager
from game.core.state_manager import State
from game.entities.companion import create_companion
from game.entities.protagonist import Protagonist
from game.settings import (
    BLACK,
    CYAN,
    ERAS,
    ORANGE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TILE_SIZE,
    UI_BG,
    UI_BORDER,
    UI_TEXT,
    WHITE,
    YELLOW,
)
from game.ui.dialog_scene_vn import DialogSceneVN
from game.world.era_data import ERA_NPCS, ERA_PORTAL_TARGETS, ERA_SPAWN, generate_map_for_era
from game.world.tilemap import TILE_DIRT, TILE_GRASS, TILE_PORTAL, TileMap


SAVE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "save.json")


class ExploreStateV2(State):
    def __init__(self, game):
        super().__init__(game)
        self.player = None
        self.tilemap = None
        self.camera = None
        self.current_era = "medieval"
        self.npcs = []
        self.pois = []
        self.dialog_box = DialogSceneVN(game)
        self.pending_result = None
        self.target_info = None
        self.toast_text = ""
        self.toast_timer = 0
        self.portal_cooldown = 0
        self.encounter_meter = 0
        self.next_encounter = random.randint(200, 320)
        self.safe_center = (0, 0)
        self.ambient_particles = []
        self.npc_sprites = {}
        self.background_surface = None
        self.minimap_surface = None
        self.npc_shadow_surface = self._build_npc_shadow_surface()
        self.npc_ring_surface = self._build_npc_ring_surface()

    def enter(self, **kwargs):
        if kwargs.get("new_game") or not getattr(self.game, "quest_manager", None):
            self.game.quest_manager = QuestManager()

        self.player = None if kwargs.get("new_game") else (kwargs.get("player") or self.game.player)

        if self.player is None:
            self._start_new_game()
            intro_lines = self.game.quest_manager.get_intro_dialog()
            if intro_lines:
                self._start_dialog(
                    {
                        "lines": intro_lines,
                        "dialog_context": {
                            "mode": "narration",
                            "speaker_name": "旁白",
                            "speaker_color": (120, 170, 255),
                        },
                    }
                )
        else:
            self.game.quest_manager.ensure_player_defaults(self.player)

        self.game.player = self.player
        self.current_era = getattr(self.player, "current_era", "medieval")
        self.portal_cooldown = 0.45
        self._load_world()

    def handle_input(self, input_handler):
        if self.dialog_box.active:
            if self._interact_pressed(input_handler):
                if self.dialog_box.advance():
                    self._resolve_pending_result()
            return

        if input_handler.is_just_pressed(pygame.K_ESCAPE):
            self.game.state_manager.switch("pause")
            return

        if self._interact_pressed(input_handler):
            self._interact_with_target()

    def update(self, dt):
        if self.toast_timer > 0:
            self.toast_timer -= dt
        if self.portal_cooldown > 0:
            self.portal_cooldown -= dt

        self._update_ambient(dt)

        if self.dialog_box.active:
            self.camera.follow(self.player.x, self.player.y)
            self.target_info = self._find_target()
            return

        movement = self.game.input.get_movement()
        self.player.handle_movement(movement[0], movement[1], self.tilemap)
        self.camera.follow(self.player.x, self.player.y)
        self.target_info = self._find_target()

        if self.player.is_moving and self._can_trigger_encounter():
            self.encounter_meter += 1
            if self.encounter_meter >= self.next_encounter:
                self.encounter_meter = 0
                self.next_encounter = random.randint(220, 360)
                self.game.state_manager.switch("battle", player=self.player)

    def draw(self, screen):
        self._draw_background(screen)
        self.tilemap.draw(screen, self.camera)
        self._draw_ambient_world(screen)
        self._draw_pois(screen)
        self._draw_npcs(screen)
        self.player.draw(screen, self.camera.x, self.camera.y)
        self._draw_target_prompt(screen)
        self._draw_hud(screen)
        self.dialog_box.draw(screen)

    def _start_new_game(self):
        spawn_tx, spawn_ty = ERA_SPAWN["medieval"]
        player = Protagonist(spawn_tx * TILE_SIZE + TILE_SIZE // 2, spawn_ty * TILE_SIZE + TILE_SIZE // 2)
        player.current_era = "medieval"
        self.game.quest_manager.ensure_player_defaults(player)
        self.player = player
        self.game.player = player

    def _load_game(self):
        if not os.path.exists(SAVE_PATH):
            return False
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError):
            return False

        player_data = data.get("player", {})
        era = player_data.get("era", "medieval")
        spawn_tx, spawn_ty = ERA_SPAWN.get(era, ERA_SPAWN["medieval"])
        player = Protagonist(spawn_tx * TILE_SIZE + TILE_SIZE // 2, spawn_ty * TILE_SIZE + TILE_SIZE // 2)
        player.x = player_data.get("x", player.x)
        player.y = player_data.get("y", player.y)
        player.hp = player_data.get("hp", player.hp)
        player.mp = player_data.get("mp", player.mp)
        player.level = player_data.get("level", player.level)
        player.exp = player_data.get("exp", player.exp)
        player.current_era = era
        player.gold = player_data.get("gold", 100)
        player.inventory = player_data.get("inventory", {"potion_hp_s": 3, "potion_mp_s": 2})
        player.companions = []

        for companion_data in data.get("companions", []):
            companion_id = companion_data.get("companion_id") or self._resolve_companion_id(companion_data.get("name", ""))
            if not companion_id:
                continue
            companion = create_companion(companion_id)
            companion.companion_id = companion_id
            companion.hp = companion_data.get("hp", companion.hp)
            companion.mp = companion_data.get("mp", companion.mp)
            companion.is_alive = companion_data.get("is_alive", companion.hp > 0)
            player.companions.append(companion)

        self.player = player
        self.game.player = player
        self.game.quest_manager.load_save_data(data.get("quests", {}))
        return True

    def _load_world(self):
        self.tilemap = generate_map_for_era(self.current_era)
        if not isinstance(self.tilemap, TileMap):
            self.tilemap = generate_map_for_era("medieval")
            self.current_era = "medieval"
            self.player.current_era = "medieval"

        self.camera = Camera(self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.camera.follow(self.player.x, self.player.y)
        self.safe_center = ERA_SPAWN.get(self.current_era, ERA_SPAWN["medieval"])
        self.safe_center = (
            self.safe_center[0] * TILE_SIZE + TILE_SIZE // 2,
            self.safe_center[1] * TILE_SIZE + TILE_SIZE // 2,
        )
        self._refresh_interactives()
        self._build_ambient()
        self._build_background_surface()
        self._build_minimap_surface()
        self.target_info = self._find_target()

    def _refresh_interactives(self):
        npc_defs = self.game.quest_manager.get_npcs_for_era(self.current_era, ERA_NPCS.get(self.current_era, []))
        self.npcs = []
        for npc in npc_defs:
            world_x = npc["tx"] * TILE_SIZE + TILE_SIZE // 2
            world_y = npc["ty"] * TILE_SIZE + TILE_SIZE // 2 + 4
            built = dict(npc)
            built["x"] = world_x
            built["y"] = world_y
            built["rect"] = pygame.Rect(world_x - 14, world_y - 28, 28, 36)
            built["sprite"] = self._load_npc_sprite(npc.get("sprite_id"))
            self.npcs.append(built)

        self.pois = []
        for poi in self.game.quest_manager.get_pois_for_era(self.current_era):
            world_x = poi["tx"] * TILE_SIZE + TILE_SIZE // 2
            world_y = poi["ty"] * TILE_SIZE + TILE_SIZE // 2
            built = dict(poi)
            built["x"] = world_x
            built["y"] = world_y
            built["rect"] = pygame.Rect(world_x - 10, world_y - 10, 20, 20)
            self.pois.append(built)

    def _build_ambient(self):
        era_color = ERAS.get(self.current_era, {}).get("color", (80, 100, 140))
        self.ambient_particles = []
        rng = random.Random(hash(self.current_era) & 0xFFFF)
        for _ in range(28):
            self.ambient_particles.append(
                {
                    "x": rng.randint(0, self.tilemap.pixel_width),
                    "y": rng.randint(0, self.tilemap.pixel_height),
                    "speed": rng.uniform(8.0, 18.0),
                    "size": rng.randint(2, 5),
                    "color": (
                        min(255, era_color[0] + rng.randint(20, 80)),
                        min(255, era_color[1] + rng.randint(20, 80)),
                        min(255, era_color[2] + rng.randint(20, 80)),
                    ),
                }
            )

    def _update_ambient(self, dt):
        for particle in self.ambient_particles:
            particle["y"] -= particle["speed"] * dt
            if particle["y"] < 0:
                particle["y"] = self.tilemap.pixel_height

    def _draw_background(self, screen):
        if self.background_surface is None:
            self._build_background_surface()
        screen.blit(self.background_surface, (0, 0))

    def _draw_ambient_world(self, screen):
        for particle in self.ambient_particles:
            sx = int(particle["x"] - self.camera.x)
            sy = int(particle["y"] - self.camera.y)
            if -20 <= sx <= SCREEN_WIDTH + 20 and -20 <= sy <= SCREEN_HEIGHT + 20:
                pygame.draw.circle(screen, particle["color"], (sx, sy), particle["size"])

    def _draw_npcs(self, screen):
        for npc in self.npcs:
            sx = int(npc["x"] - self.camera.x)
            sy = int(npc["y"] - self.camera.y)
            targeted = self.target_info and self.target_info["kind"] == "npc" and self.target_info["target"] is npc

            screen.blit(self.npc_shadow_surface, (sx - 17, sy + 8))

            if targeted:
                screen.blit(self.npc_ring_surface, (sx - 28, sy + 2))

            sprite = npc.get("sprite")
            if sprite:
                rect = sprite.get_rect(midbottom=(sx, sy + 12))
                screen.blit(sprite, rect)
            else:
                pygame.draw.rect(screen, npc.get("color", (180, 180, 180)), (sx - 14, sy - 20, 28, 34), border_radius=5)
                pygame.draw.rect(screen, BLACK, (sx - 14, sy - 20, 28, 34), 1, border_radius=5)

            if targeted:
                label = self.game.font_sm.render(npc["name"], True, WHITE)
                screen.blit(label, (sx - label.get_width() // 2, sy - 44))

    def _draw_pois(self, screen):
        ticks = pygame.time.get_ticks() / 220.0
        for poi in self.pois:
            sx = int(poi["x"] - self.camera.x)
            sy = int(poi["y"] - self.camera.y)
            targeted = self.target_info and self.target_info["kind"] == "poi" and self.target_info["target"] is poi
            pulse = 4 + math.sin(ticks + poi["x"] * 0.01) * 1.5
            surf = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*poi["color"], 80), (16, 16), max(4, int(pulse)))
            screen.blit(surf, (sx - 16, sy - 16))
            pygame.draw.circle(screen, poi["color"], (sx, sy), 4)
            if targeted:
                label = self.game.font_sm.render(poi["label"], True, WHITE)
                screen.blit(label, (sx - label.get_width() // 2, sy - 28))

    def _draw_target_prompt(self, screen):
        if not self.target_info:
            return

        target = self.target_info["target"]
        if self.target_info["kind"] == "portal":
            world_x = self.player.x
            world_y = self.player.y - 36
            prompt_label = "跃入"
            title = "裂缝之门"
        else:
            world_x = target["x"]
            world_y = target["y"] - 36
            prompt_label = target.get("prompt_label", "交互")
            title = target.get("name") or target.get("label", "异物")

        sx = int(world_x - self.camera.x)
        sy = int(world_y - self.camera.y)
        prompt = f"E  {prompt_label}"
        width = max(108, self.game.font_sm.size(prompt)[0] + 26)
        bubble = pygame.Rect(sx - width // 2, sy - 24, width, 28)
        pygame.draw.rect(screen, (10, 14, 24), bubble, border_radius=14)
        pygame.draw.rect(screen, (110, 150, 210), bubble, 1, border_radius=14)
        text = self.game.font_sm.render(prompt, True, YELLOW)
        screen.blit(text, (bubble.x + bubble.width // 2 - text.get_width() // 2, bubble.y + 6))
        title_surf = self.game.font_sm.render(title, True, UI_TEXT)
        screen.blit(title_surf, (sx - title_surf.get_width() // 2, bubble.y - 18))

    def _draw_hud(self, screen):
        hud = pygame.Surface((SCREEN_WIDTH, 74), pygame.SRCALPHA)
        pygame.draw.rect(hud, (*UI_BG, 185), (16, 12, 360, 46), border_radius=12)
        pygame.draw.rect(hud, UI_BORDER, (16, 12, 360, 46), 1, border_radius=12)
        pygame.draw.rect(hud, (*UI_BG, 185), (SCREEN_WIDTH - 250, 12, 234, 46), border_radius=12)
        pygame.draw.rect(hud, UI_BORDER, (SCREEN_WIDTH - 250, 12, 234, 46), 1, border_radius=12)
        screen.blit(hud, (0, 0))

        era_name = ERAS.get(self.current_era, {}).get("name", self.current_era)
        title = self.game.font_md.render("序章：石冠王城的第一声枪响", True, WHITE)
        subtitle = self.game.font_sm.render(f"当前时代: {era_name}", True, CYAN)
        screen.blit(title, (30, 18))
        screen.blit(subtitle, (32, 42))

        gold = getattr(self.player, "gold", 0)
        echoes = len(self.game.quest_manager.get_echoes())
        hud_right = [
            f"金币 {gold}",
            f"残响 {echoes}",
            f"队伍 {1 + len(getattr(self.player, 'companions', []))}",
        ]
        x = SCREEN_WIDTH - 230
        for index, line in enumerate(hud_right):
            surf = self.game.font_sm.render(line, True, YELLOW if index == 0 else UI_TEXT)
            screen.blit(surf, (x, 18 + index * 14))

        hint = self.game.font_sm.render("WASD / 方向键移动   E 交互   ESC 菜单", True, (188, 194, 214))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 28))

        self._draw_minimap(screen)
        if self.toast_timer > 0 and self.toast_text:
            toast = self.game.font_md.render(self.toast_text, True, ORANGE)
            screen.blit(toast, (SCREEN_WIDTH // 2 - toast.get_width() // 2, 88))

    def _draw_minimap(self, screen):
        mini_w, mini_h = 150, 112
        map_rect = pygame.Rect(SCREEN_WIDTH - mini_w - 18, 74, mini_w, mini_h)
        if self.minimap_surface is None:
            self._build_minimap_surface()
        screen.blit(self.minimap_surface, map_rect.topleft)

        scale_x = mini_w / max(1, self.tilemap.pixel_width)
        scale_y = mini_h / max(1, self.tilemap.pixel_height)

        player_x = map_rect.x + int(self.player.x * scale_x)
        player_y = map_rect.y + int(self.player.y * scale_y)
        pygame.draw.circle(screen, CYAN, (player_x, player_y), 3)

    def _build_background_surface(self):
        era_color = ERAS.get(self.current_era, {}).get("color", (80, 100, 140))
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            ratio = y / max(1, SCREEN_HEIGHT - 1)
            color = (
                int(12 + era_color[0] * 0.16 + ratio * 18),
                int(8 + era_color[1] * 0.10 + ratio * 8),
                int(24 + era_color[2] * 0.12 + ratio * 22),
            )
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))
        self.background_surface = surface

    def _build_minimap_surface(self):
        mini_w, mini_h = 150, 112
        surface = pygame.Surface((mini_w, mini_h), pygame.SRCALPHA)
        pygame.draw.rect(surface, (14, 18, 30), (0, 0, mini_w, mini_h), border_radius=10)
        pygame.draw.rect(surface, UI_BORDER, (0, 0, mini_w, mini_h), 1, border_radius=10)

        scale_x = mini_w / max(1, self.tilemap.pixel_width)
        scale_y = mini_h / max(1, self.tilemap.pixel_height)
        for ty, row in enumerate(self.tilemap.tiles):
            for tx, tile in enumerate(row):
                if tile == TILE_PORTAL:
                    color = (170, 90, 220)
                elif tile in (TILE_GRASS, TILE_DIRT):
                    color = (78, 112, 68)
                else:
                    color = (90, 92, 110)
                px = int(tx * TILE_SIZE * scale_x)
                py = int(ty * TILE_SIZE * scale_y)
                pygame.draw.rect(
                    surface,
                    color,
                    (px, py, max(1, int(TILE_SIZE * scale_x)), max(1, int(TILE_SIZE * scale_y))),
                )
        self.minimap_surface = surface

    def _build_npc_shadow_surface(self):
        surface = pygame.Surface((34, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(surface, (0, 0, 0, 70), surface.get_rect())
        return surface

    def _build_npc_ring_surface(self):
        surface = pygame.Surface((56, 22), pygame.SRCALPHA)
        pygame.draw.ellipse(surface, (80, 220, 255, 120), surface.get_rect(), 2)
        return surface

    def _find_target(self):
        nearest = None
        best_dist = 999999.0
        px, py = self.player.x, self.player.y

        for npc in self.npcs:
            dist = math.hypot(npc["x"] - px, npc["y"] - py)
            if dist <= 70 and dist < best_dist:
                nearest = {"kind": "npc", "target": npc}
                best_dist = dist

        for poi in self.pois:
            dist = math.hypot(poi["x"] - px, poi["y"] - py)
            if dist <= 58 and dist < best_dist:
                nearest = {"kind": "poi", "target": poi}
                best_dist = dist

        if self.portal_cooldown <= 0 and self.tilemap.get_portal_at(self.player.rect):
            if best_dist > 42:
                nearest = {"kind": "portal", "target": {"label": "裂缝之门", "prompt_label": "跃入"}}

        return nearest

    def _interact_with_target(self):
        if not self.target_info:
            return

        kind = self.target_info["kind"]
        target = self.target_info["target"]
        if kind == "npc":
            result = self.game.quest_manager.interact_npc(self.current_era, target, self.player)
            if result and result.get("action") == "open_shop":
                result["merchant"] = target
            if result is not None:
                result.setdefault(
                    "dialog_context",
                    {
                        "mode": "vn",
                        "speaker_name": target.get("name", "陌生人"),
                        "speaker_portrait": target.get("sprite"),
                        "portrait_key": target.get("sprite_id") or target.get("name", "npc"),
                        "speaker_color": target.get("color", (190, 190, 210)),
                    },
                )
            self._start_dialog(result)
        elif kind == "poi":
            result = self.game.quest_manager.interact_poi(self.current_era, target["id"], self.player)
            if result is not None:
                result.setdefault(
                    "dialog_context",
                    {
                        "mode": "narration",
                        "speaker_name": target.get("label", "残响"),
                        "speaker_color": target.get("color", (120, 170, 255)),
                    },
                )
            self._start_dialog(result)
        elif kind == "portal":
            self._use_portal()

    def _start_dialog(self, result):
        if not result:
            return
        lines = result.get("lines", [])
        if not lines:
            self.pending_result = None
            self._resolve_pending_result()
            return
        self.pending_result = result
        self.dialog_box.open(lines, result.get("dialog_context"))
        self._refresh_interactives()

    def _resolve_pending_result(self):
        result = self.pending_result or {}
        self.pending_result = None

        if result.get("action") == "recruit":
            companion_id = result.get("companion_id")
            if companion_id and not self._has_companion(companion_id):
                companion = create_companion(companion_id)
                companion.companion_id = companion_id
                self.player.companions.append(companion)
                self._set_toast(f"{companion.name} 加入了队伍")

        if result.get("action") == "open_shop":
            merchant = result.get("merchant") or {}
            self._refresh_interactives()
            self.game.state_manager.switch("shop", player=self.player, merchant=merchant, era=self.current_era)
            return

        self._refresh_interactives()

    def _use_portal(self):
        if self.portal_cooldown > 0:
            return
        target_era = ERA_PORTAL_TARGETS.get(self.current_era, "medieval")
        spawn_tx, spawn_ty = ERA_SPAWN.get(target_era, ERA_SPAWN["medieval"])
        self.current_era = target_era
        self.player.current_era = target_era
        self.player.x = spawn_tx * TILE_SIZE + TILE_SIZE // 2
        self.player.y = spawn_ty * TILE_SIZE + TILE_SIZE // 2
        self.portal_cooldown = 0.8
        self.next_encounter = random.randint(200, 320)
        self._load_world()
        era_name = ERAS.get(target_era, {}).get("name", target_era)
        self._set_toast(f"裂缝将你拖入了 {era_name}")

    def _load_npc_sprite(self, sprite_id):
        if not sprite_id:
            return None
        if sprite_id in self.npc_sprites:
            return self.npc_sprites[sprite_id]

        sprite_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "assets",
            "sprites",
            "npcs",
            f"{sprite_id}.png",
        )
        if not os.path.exists(sprite_path):
            self.npc_sprites[sprite_id] = None
            return None

        try:
            image = pygame.image.load(sprite_path).convert_alpha()
            image = pygame.transform.scale(image, (48, 48))
        except pygame.error:
            image = None
        self.npc_sprites[sprite_id] = image
        return image

    def _can_trigger_encounter(self):
        if self.portal_cooldown > 0:
            return False
        tile_x = int(self.player.x // TILE_SIZE)
        tile_y = int(self.player.y // TILE_SIZE)
        tile = self.tilemap.get_tile(tile_x, tile_y)
        if tile not in (TILE_GRASS, TILE_DIRT):
            return False
        if math.hypot(self.player.x - self.safe_center[0], self.player.y - self.safe_center[1]) < TILE_SIZE * 5:
            return False
        return True

    def _resolve_companion_id(self, name):
        lookup = {
            "骑士 亚瑟": "arthur",
            "部落猎手 凯": "kai",
            "机械师 艾达": "ada",
            "黑客 零": "zero",
        }
        return lookup.get(name)

    def _has_companion(self, companion_id):
        for companion in getattr(self.player, "companions", []):
            if getattr(companion, "companion_id", None) == companion_id:
                return True
        return False

    def _interact_pressed(self, input_handler):
        return (
            input_handler.is_just_pressed(pygame.K_e)
            or input_handler.is_just_pressed(pygame.K_SPACE)
            or input_handler.is_just_pressed(pygame.K_RETURN)
        )

    def _set_toast(self, text, duration=2.2):
        self.toast_text = text
        self.toast_timer = duration
