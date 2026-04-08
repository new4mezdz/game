import pygame
import random
import math
from game.core.state_manager import State
from game.core.camera import Camera
from game.entities.protagonist import Protagonist
from game.entities.companion import create_companion
from game.world.tilemap import TILE_SIZE
from game.world.era_manager import (
    generate_map_for_era, ERA_NPCS, ERA_SPAWN, ERA_PORTAL_TARGETS,
)
from game.ui.dialog_box import DialogBox
from game.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, UI_BG, UI_BORDER, UI_TEXT,
    YELLOW, GREEN, RED, HP_COLOR, MP_COLOR, ERAS, CYAN, ORANGE, GRAY,
)

INTERACT_DISTANCE = 56

NPC_ROLE_STYLES = {
    "companion": {
        "prompt": "\u62db\u52df",
        "badge": "\u2605",
        "accent": YELLOW,
        "name_color": (255, 235, 170),
        "minimap_color": YELLOW,
    },
    "ally": {
        "prompt": "\u4ea4\u8c08",
        "badge": "+",
        "accent": (230, 210, 120),
        "name_color": (250, 235, 190),
        "minimap_color": (220, 210, 120),
    },
    "merchant": {
        "prompt": "\u4ea4\u6613",
        "badge": "$",
        "accent": ORANGE,
        "name_color": (255, 220, 180),
        "minimap_color": ORANGE,
    },
    "villager": {
        "prompt": "\u4ea4\u8c08",
        "badge": "\u2022",
        "accent": (120, 210, 140),
        "name_color": (220, 240, 220),
        "minimap_color": GREEN,
    },
    "sage": {
        "prompt": "\u8bf7\u6559",
        "badge": "!",
        "accent": CYAN,
        "name_color": (210, 240, 255),
        "minimap_color": CYAN,
    },
    "info": {
        "prompt": "\u60c5\u62a5",
        "badge": "i",
        "accent": CYAN,
        "name_color": (200, 240, 255),
        "minimap_color": CYAN,
    },
}


class ExploreState(State):
    """地图探索状态"""

    def __init__(self, game):
        super().__init__(game)
        self.tilemap = None
        self.camera = None
        self.player = None
        self.dialog = DialogBox(game)
        self.npcs = []
        self.encounter_timer = 0
        self.encounter_steps = 0
        self.show_minimap = True
        self.portal_cooldown = 0
        self.initialized = False
        self.transition_alpha = 0
        self.transitioning = False
        self.transition_target_era = None
        self.ambient_particles = []
        self.anim_timer = 0  # 全局动画计时器
        self.ambient_particles = []  # 氛围粒子
        self.nearby_npc = None  # 当前靠近的 NPC

    def enter(self, **kwargs):
        if self.initialized:
            # 从战斗返回：恢复状态
            self.camera.follow(self.player.x, self.player.y)
            return

        self.initialized = True

        # 首次进入
        self._load_era("medieval")

        # 创建主角
        spawn = ERA_SPAWN["medieval"]
        spawn_x = spawn[0] * TILE_SIZE + TILE_SIZE // 2
        spawn_y = spawn[1] * TILE_SIZE + TILE_SIZE // 2
        self.player = Protagonist(spawn_x, spawn_y)
        self.game.player = self.player

        # 开场对话
        self.dialog.show("???", [
            "你醒了......这里是中世纪王国。",
            "你似乎拥有穿越时空的能力。",
            "去探索这个世界吧！找到传送门可以前往其他时代。",
            "小心！野外会遇到敌人。按 E 与 NPC 对话。",
        ])

    def _load_era(self, era_id):
        """加载指定时代的地图和 NPC"""
        self.tilemap = generate_map_for_era(era_id)
        self.camera = Camera(self.tilemap.pixel_width, self.tilemap.pixel_height)
        self._spawn_npcs(era_id)

    def _spawn_npcs(self, era_id):
        """根据时代生成 NPC"""
        self.npcs = []
        npc_defs = ERA_NPCS.get(era_id, [])
        for npc_def in npc_defs:
            self.npcs.append({
                "name": npc_def["name"],
                "x": npc_def["tx"] * TILE_SIZE + TILE_SIZE // 2,
                "y": npc_def["ty"] * TILE_SIZE + TILE_SIZE // 2,
                "width": 24,
                "height": 28,
                "color": npc_def["color"],
                "dialog": list(npc_def["dialog"]),
                "role": npc_def.get("role", "villager"),
                "prompt_label": npc_def.get("prompt_label"),
                "interact_radius": npc_def.get("interact_radius", INTERACT_DISTANCE),
                "companion_id": npc_def.get("companion_id"),
                "recruited": False,
                "idle_timer": random.random() * 6.28,  # 随机初始相位
            })

    def _get_npc_role(self, npc):
        if npc.get("companion_id"):
            return "companion" if not npc.get("recruited") else "ally"
        return npc.get("role", "villager")

    def _get_npc_style(self, npc):
        role = self._get_npc_role(npc)
        style = dict(NPC_ROLE_STYLES.get(role, NPC_ROLE_STYLES["villager"]))
        if npc.get("prompt_label"):
            style["prompt"] = npc["prompt_label"]
        return style

    def _get_nearest_npc(self):
        nearest_npc = None
        nearest_distance = None
        for npc in self.npcs:
            distance = math.hypot(self.player.x - npc["x"], self.player.y - npc["y"])
            if distance > npc.get("interact_radius", INTERACT_DISTANCE):
                continue
            if nearest_distance is None or distance < nearest_distance:
                nearest_npc = npc
                nearest_distance = distance
        return nearest_npc

    def handle_input(self, input_handler):
        if self.dialog.active:
            self.dialog.handle_input(input_handler)
            return

        if self.transitioning:
            return

        # 移动
        dx, dy = input_handler.get_movement()
        self.player.handle_movement(dx, dy, self.tilemap)

        # 与 NPC 交互
        if input_handler.is_just_pressed(pygame.K_e):
            self._try_interact()

        # 小地图切换
        if input_handler.is_just_pressed(pygame.K_m):
            self.show_minimap = not self.show_minimap

        # ESC 打开暂停菜单
        if input_handler.is_just_pressed(pygame.K_ESCAPE):
            self.game.state_manager.switch("pause")

    def _try_interact(self):
        """尝试与附近 NPC 交互"""
        target_npc = self.nearby_npc or self._get_nearest_npc()
        if not target_npc:
            return
        player_rect = self.player.rect.inflate(INTERACT_DISTANCE * 2, INTERACT_DISTANCE * 2)
        for npc in [target_npc]:
            npc_rect = pygame.Rect(
                npc["x"] - npc["width"] // 2,
                npc["y"] - npc["height"] // 2,
                npc["width"], npc["height"]
            )
            if player_rect.colliderect(npc_rect):
                # 可招募的同伴
                npc_role = self._get_npc_role(npc)
                if npc_role == "merchant":
                    self.game.state_manager.switch("shop", player=self.player, merchant=npc, era=self.player.current_era)
                    return

                comp_id = npc.get("companion_id")
                if comp_id and not npc.get("recruited"):
                    # 检查是否已经招募过
                    already = any(c.name == npc["name"] for c in self.player.companions)
                    if already:
                        npc["recruited"] = True
                        npc["dialog"] = [f"我已经是你的同伴了！一起战斗吧！"]
                        self.dialog.show(npc["name"], npc["dialog"])
                    else:
                        captured_npc = npc
                        captured_comp_id = comp_id

                        def recruit():
                            comp = create_companion(captured_comp_id)
                            self.player.companions.append(comp)
                            captured_npc["recruited"] = True
                            captured_npc["dialog"] = [f"我已经是你的同伴了！一起战斗吧！"]
                            self.dialog.show("系统", [
                                f"{captured_npc['name']} 加入了队伍！",
                                "同伴会在战斗中自动行动。"
                            ])

                        self.dialog.show(npc["name"], npc["dialog"], on_complete=recruit)
                else:
                    self.dialog.show(npc["name"], npc["dialog"])
                return

    def update(self, dt):
        self.anim_timer += dt
        self.dialog.update(dt)

        # 更新 NPC idle 动画
        for npc in self.npcs:
            npc["idle_timer"] += dt * 2

        if self.dialog.active:
            return

        # 时代转换动画
        if self.transitioning:
            self.transition_alpha += dt * 400
            if self.transition_alpha >= 255:
                self._complete_era_transition()
            return

        # 摄像机跟随
        self.camera.follow(self.player.x, self.player.y)

        # 检测靠近的 NPC（用于显示交互提示）
        self.nearby_npc = self._get_nearest_npc()

        # 氛围粒子
        self._update_ambient_particles(dt)

        # 传送门检测
        if self.portal_cooldown > 0:
            self.portal_cooldown -= dt
        else:
            portal = self.tilemap.get_portal_at(self.player.rect)
            if portal:
                self.portal_cooldown = 2.0
                current_era = self.player.current_era
                target_era = ERA_PORTAL_TARGETS.get(current_era, "medieval")
                era_name = ERAS.get(target_era, {}).get("name", target_era)

                self.transition_target_era = target_era

                def start_transition():
                    self.transitioning = True
                    self.transition_alpha = 0

                self.dialog.show("系统", [
                    "时空裂缝开始震动......",
                    f"你被卷入了通往 [{era_name}] 的时空漩涡！",
                ], on_complete=start_transition)

        # 随机遇敌
        if self.player.is_moving:
            self.encounter_steps += 1
            if self.encounter_steps > 80 and random.random() < 0.01:
                self.encounter_steps = 0
                self._start_battle()

    def _update_ambient_particles(self, dt):
        """更新氛围粒子（萤火虫/尘埃/光点等）"""
        # 随机生成新粒子
        if random.random() < 0.15:
            cam_x, cam_y = int(self.camera.x), int(self.camera.y)
            self.ambient_particles.append({
                "x": random.randint(cam_x - 20, cam_x + SCREEN_WIDTH + 20),
                "y": random.randint(cam_y - 20, cam_y + SCREEN_HEIGHT + 20),
                "vx": random.uniform(-8, 8),
                "vy": random.uniform(-12, -3),
                "life": random.uniform(2.0, 5.0),
                "max_life": 0,  # 将在下面设置
                "size": random.uniform(1.5, 3.0),
                "color": self._get_era_particle_color(),
            })
            self.ambient_particles[-1]["max_life"] = self.ambient_particles[-1]["life"]

        # 更新已有粒子
        alive = []
        for p in self.ambient_particles:
            p["life"] -= dt
            if p["life"] <= 0:
                continue
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vx"] += math.sin(self.anim_timer * 2 + p["y"] * 0.01) * dt * 3
            alive.append(p)
        self.ambient_particles = alive[-80:]  # 限制数量

    def _get_era_particle_color(self):
        """根据当前时代返回粒子颜色"""
        era = self.player.current_era if self.player else "medieval"
        colors = {
            "medieval": [(180, 220, 140), (140, 200, 100), (200, 230, 160)],
            "ancient": [(200, 180, 120), (180, 160, 100), (220, 200, 140)],
            "steampunk": [(220, 180, 100), (200, 160, 80), (240, 200, 120)],
            "cyberpunk": [(60, 200, 240), (100, 220, 255), (40, 180, 220)],
        }
        return random.choice(colors.get(era, colors["medieval"]))

    def _complete_era_transition(self):
        """完成时代转换"""
        target = self.transition_target_era
        self.transitioning = False
        self.transition_alpha = 0

        # 更新玩家时代
        self.player.current_era = target

        # 加载新时代
        self._load_era(target)

        # 设置出生点
        spawn = ERA_SPAWN.get(target, (5, 15))
        self.player.x = spawn[0] * TILE_SIZE + TILE_SIZE // 2
        self.player.y = spawn[1] * TILE_SIZE + TILE_SIZE // 2

        self.camera.update_bounds(self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.camera.follow(self.player.x, self.player.y)

        era_name = ERAS.get(target, {}).get("name", target)
        self.dialog.show("系统", [
            f"你来到了 [{era_name}]。",
            "去探索这个时代吧！找到新的伙伴和传送门。",
        ])

    def _start_battle(self):
        """触发战斗"""
        from game.entities.enemy import get_random_encounter
        era = self.player.current_era
        enemies = get_random_encounter(era)
        self.game.state_manager.switch("battle", player=self.player, enemies=enemies)

    def draw(self, screen):
        # 地图
        self.tilemap.draw(screen, self.camera)

        # 氛围粒子（地图层之上、角色之下）
        cam_x, cam_y = int(self.camera.x), int(self.camera.y)
        for p in self.ambient_particles:
            px = int(p["x"]) - cam_x
            py = int(p["y"]) - cam_y
            if -10 < px < SCREEN_WIDTH + 10 and -10 < py < SCREEN_HEIGHT + 10:
                ratio = p["life"] / p["max_life"] if p["max_life"] > 0 else 0
                alpha = int(180 * ratio * (0.5 + 0.5 * math.sin(self.anim_timer * 4 + p["x"])))
                alpha = max(0, min(255, alpha))
                r = max(1, int(p["size"] * ratio))
                surf = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(surf, (*p["color"], alpha), (r + 1, r + 1), r)
                screen.blit(surf, (px - r - 1, py - r - 1))

        # NPC
        for npc in self.npcs:
            if npc is self.nearby_npc and not self.dialog.active:
                self._draw_npc_focus(screen, npc, cam_x, cam_y)
            self._draw_npc(screen, npc, cam_x, cam_y)

        # 主角
        self.player.draw(screen, cam_x, cam_y)

        # NPC 交互提示气泡（绘制在主角之上）
        if self.nearby_npc and not self.dialog.active:
            self._draw_interact_prompt(screen, self.nearby_npc, cam_x, cam_y)

        # HUD
        self._draw_hud(screen)

        # 小地图
        if self.show_minimap:
            self._draw_minimap(screen)

        # 对话框
        self.dialog.draw(screen)

        # 时代转换效果
        if self.transitioning:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            alpha = min(255, int(self.transition_alpha))
            overlay.fill((0, 0, 0, alpha))
            screen.blit(overlay, (0, 0))

            if alpha > 200:
                era_name = ERAS.get(self.transition_target_era, {}).get("name", "")
                text = self.game.font_lg.render(f"穿越至 {era_name}...", True, (200, 200, 255))
                screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))

    def _draw_npc_focus(self, screen, npc, cam_x, cam_y):
        style = self._get_npc_style(npc)
        accent = style["accent"]
        sx = npc["x"] - cam_x
        sy = npc["y"] + npc["height"] // 2 - cam_y
        pulse = 0.5 + 0.5 * math.sin(self.anim_timer * 6)
        halo_w = npc["width"] + 10 + int(pulse * 6)
        halo_h = 10 + int(pulse * 2)
        halo = pygame.Surface((halo_w + 8, halo_h + 8), pygame.SRCALPHA)
        pygame.draw.ellipse(halo, (*accent, 50 + int(pulse * 35)), (4, 4, halo_w, halo_h))
        pygame.draw.ellipse(halo, (*accent, 190), (4, 4, halo_w, halo_h), 2)
        screen.blit(halo, (sx - (halo_w + 8) // 2, sy - 2))

    def _draw_npc(self, screen, npc, cam_x, cam_y):
        """绘制 NPC（更精致的像素角色）"""
        sx = npc["x"] - npc["width"] // 2 - cam_x
        sy = npc["y"] - npc["height"] // 2 - cam_y
        w, h = npc["width"], npc["height"]
        t = npc["idle_timer"]
        bob = int(math.sin(t * 1.5) * 1.5)
        sy_draw = sy + bob

        # 阴影
        shadow = pygame.Surface((w + 4, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), (0, 0, w + 4, 6))
        screen.blit(shadow, (sx - 2, sy + h - 2))

        color = npc["color"]
        style = self._get_npc_style(npc)
        role = self._get_npc_role(npc)
        is_recruitable = role == "companion"
        accent = style["accent"]
        dark = tuple(max(0, c - 40) for c in color)

        # 身体
        pygame.draw.rect(screen, color, (sx, sy_draw, w, h), border_radius=3)

        # 衣领/装饰条
        pygame.draw.rect(screen, dark, (sx + 2, sy_draw + 5, w - 4, 4), border_radius=1)

        # 腰带
        belt_y = sy_draw + h * 2 // 3
        pygame.draw.rect(screen, (80, 60, 40), (sx, belt_y, w, 3))

        # 肤色头部区域
        face_color = (240, 210, 180)
        pygame.draw.rect(screen, face_color, (sx + 4, sy_draw + 4, w - 8, 10), border_radius=2)

        # 眼睛（朝向玩家方向）
        cx = sx + w // 2
        cy = sy_draw + 9
        eye_color = (40, 40, 40)
        pygame.draw.circle(screen, (255, 255, 255), (cx - 4, cy), 3)
        pygame.draw.circle(screen, (255, 255, 255), (cx + 4, cy), 3)
        # 瞳孔朝向玩家
        if self.player:
            dx = self.player.x - npc["x"]
            dy = self.player.y - npc["y"]
            dist = max(1, (dx * dx + dy * dy) ** 0.5)
            px_off = int(dx / dist * 1.5)
            py_off = int(dy / dist * 1.5)
        else:
            px_off, py_off = 0, 0
        pygame.draw.circle(screen, eye_color, (cx - 4 + px_off, cy + py_off), 1)
        pygame.draw.circle(screen, eye_color, (cx + 4 + px_off, cy + py_off), 1)

        # 头发
        hair_color = tuple(max(0, c - 60) for c in color)
        pygame.draw.rect(screen, hair_color, (sx + 2, sy_draw - 2, w - 4, 7), border_radius=3)

        if role == "merchant":
            pygame.draw.rect(screen, accent, (sx + 3, sy_draw + 2, w - 6, 3), border_radius=2)
            pygame.draw.rect(screen, (120, 80, 40), (sx + w - 8, sy_draw + 12, 6, 10), border_radius=2)
        elif role == "villager":
            pygame.draw.rect(screen, accent, (sx + 4, sy_draw + 13, w - 8, 3), border_radius=2)
        elif role == "sage":
            pygame.draw.line(screen, accent, (sx + 5, sy_draw + h - 4), (sx + w - 5, sy_draw + 6), 2)
        elif role == "info":
            pygame.draw.rect(screen, accent, (sx + 4, sy_draw + 10, w - 8, 4), border_radius=2)

        # 脚
        boot_color = (50, 40, 35)
        foot_y = sy_draw + h
        pygame.draw.rect(screen, boot_color, (sx + 3, foot_y, 8, 4), border_radius=2)
        pygame.draw.rect(screen, boot_color, (sx + w - 11, foot_y, 8, 4), border_radius=2)

        # 轮廓
        pygame.draw.rect(screen, (30, 30, 30), (sx, sy_draw, w, h), 1, border_radius=3)

        # 名字标签（带背景）
        name_surf = self.game.font_sm.render(npc["name"], True, style["name_color"])
        name_w = name_surf.get_width()
        name_x = sx + w // 2 - name_w // 2
        name_y = sy_draw - 22

        name_bg = pygame.Surface((name_w + 8, 18), pygame.SRCALPHA)
        name_bg.fill((0, 0, 0, 100))
        screen.blit(name_bg, (name_x - 4, name_y - 2))
        screen.blit(name_surf, (name_x, name_y))

        badge = style.get("badge")
        if badge and not is_recruitable:
            badge_alpha = 150
            if npc is self.nearby_npc:
                badge_alpha = min(255, badge_alpha + 55)
            badge_surf = self.game.font_sm.render(badge, True, accent)
            temp = pygame.Surface(badge_surf.get_size(), pygame.SRCALPHA)
            temp.blit(badge_surf, (0, 0))
            temp.set_alpha(badge_alpha)
            screen.blit(temp, (sx + w // 2 - badge_surf.get_width() // 2, name_y - 16))

        # 可招募闪烁星标
        if is_recruitable:
            star_alpha = int(180 + 75 * math.sin(t * 3))
            star_surf = self.game.font_sm.render("★", True, YELLOW)
            temp = pygame.Surface(star_surf.get_size(), pygame.SRCALPHA)
            temp.blit(star_surf, (0, 0))
            temp.set_alpha(star_alpha)
            screen.blit(temp, (sx + w // 2 - 5, name_y - 16))

    def _draw_interact_prompt(self, screen, npc, cam_x, cam_y):
        """在 NPC 头顶绘制交互提示气泡"""
        sx = npc["x"] - cam_x
        sy = npc["y"] - npc["height"] // 2 - cam_y
        style = self._get_npc_style(npc)
        accent = style["accent"]

        # 气泡浮动效果
        float_off = int(math.sin(self.anim_timer * 4) * 3)
        bubble_y = sy - 52 + float_off

        # 气泡内容
        key_text = self.game.font_sm.render("E", True, WHITE)
        label_text = self.game.font_sm.render("对话", True, (200, 220, 255))
        label_text = self.game.font_sm.render(style["prompt"], True, (220, 235, 255))
        total_w = key_text.get_width() + label_text.get_width() + 18
        bubble_h = 24
        bubble_x = sx - total_w // 2

        # 气泡背景（圆角矩形 + 小三角）
        bubble_surf = pygame.Surface((total_w + 8, bubble_h + 10), pygame.SRCALPHA)
        pygame.draw.rect(bubble_surf, (20, 30, 60, 220), (0, 0, total_w + 8, bubble_h), border_radius=6)
        pygame.draw.rect(bubble_surf, (80, 140, 220, 200), (0, 0, total_w + 8, bubble_h), 1, border_radius=6)
        # 小三角指示器
        tri_cx = (total_w + 8) // 2
        pygame.draw.polygon(bubble_surf, (20, 30, 60, 220), [
            (tri_cx - 5, bubble_h),
            (tri_cx + 5, bubble_h),
            (tri_cx, bubble_h + 8),
        ])
        screen.blit(bubble_surf, (bubble_x - 4, bubble_y - 2))

        # E 键框
        key_box_x = bubble_x + 4
        key_box_y = bubble_y + 3
        key_box_w = key_text.get_width() + 8
        key_box_h = 18
        pygame.draw.rect(screen, (60, 120, 200), (key_box_x, key_box_y, key_box_w, key_box_h), border_radius=3)
        pygame.draw.rect(screen, (100, 180, 255), (key_box_x, key_box_y, key_box_w, key_box_h), 1, border_radius=3)
        key_border = tuple(min(255, int(c * 0.9) + 30) for c in accent)
        pygame.draw.rect(screen, key_border, (key_box_x, key_box_y, key_box_w, key_box_h), 1, border_radius=3)
        screen.blit(key_text, (key_box_x + 4, key_box_y + 1))

        # "对话" 文字
        screen.blit(label_text, (key_box_x + key_box_w + 6, bubble_y + 4))

    def _draw_hud(self, screen):
        """绘制探索 HUD（带面板背景）"""
        # 左上角状态面板
        panel_w, panel_h = 220, 65
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel_surf.fill((10, 15, 30, 180))
        pygame.draw.rect(panel_surf, (60, 80, 120, 150), (0, 0, panel_w, panel_h), 1, border_radius=4)
        screen.blit(panel_surf, (8, 8))

        bar_x, bar_y = 18, 15
        bar_w, bar_h = 180, 14

        # 角色名 + 等级
        name_text = self.game.font_sm.render(
            f"Lv.{self.player.level} {self.player.name}", True, (200, 220, 255))
        screen.blit(name_text, (bar_x, bar_y - 2))

        bar_y += 18

        # HP 条
        hp_ratio = self.player.hp / self.player.max_hp
        pygame.draw.rect(screen, (40, 10, 10), (bar_x, bar_y, bar_w, bar_h), border_radius=2)
        if hp_ratio > 0:
            pygame.draw.rect(screen, HP_COLOR, (bar_x, bar_y, max(4, int(bar_w * hp_ratio)), bar_h), border_radius=2)
        pygame.draw.rect(screen, (120, 60, 60), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=2)
        hp_text = self.game.font_sm.render(f"HP {self.player.hp}/{self.player.max_hp}", True, WHITE)
        screen.blit(hp_text, (bar_x + 5, bar_y - 1))

        bar_y += 18

        # MP 条
        mp_ratio = self.player.mp / self.player.max_mp
        pygame.draw.rect(screen, (10, 10, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=2)
        if mp_ratio > 0:
            pygame.draw.rect(screen, MP_COLOR, (bar_x, bar_y, max(4, int(bar_w * mp_ratio)), bar_h), border_radius=2)
        pygame.draw.rect(screen, (60, 60, 120), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=2)
        mp_text = self.game.font_sm.render(f"MP {self.player.mp}/{self.player.max_mp}", True, WHITE)
        screen.blit(mp_text, (bar_x + 5, bar_y - 1))

        # 右上角：时代信息面板
        era_info = ERAS.get(self.player.current_era, {})
        era_name = era_info.get("name", self.player.current_era)
        era_color = era_info.get("color", (200, 200, 240))
        era_text = self.game.font_sm.render(era_name, True, era_color)

        comp_count = len(self.player.companions)
        lines = [era_text]
        if comp_count > 0:
            comp_text = self.game.font_sm.render(f"同伴: {comp_count}", True, (160, 200, 160))
            lines.append(comp_text)

        rp_w = max(t.get_width() for t in lines) + 20
        rp_h = len(lines) * 20 + 10
        rp_x = SCREEN_WIDTH - rp_w - 8
        rp_surf = pygame.Surface((rp_w, rp_h), pygame.SRCALPHA)
        rp_surf.fill((10, 15, 30, 180))
        pygame.draw.rect(rp_surf, (60, 80, 120, 150), (0, 0, rp_w, rp_h), 1, border_radius=4)
        screen.blit(rp_surf, (rp_x, 8))

        for i, txt in enumerate(lines):
            screen.blit(txt, (rp_x + 10, 14 + i * 20))

        # 底部操作提示栏
        hint_text = "WASD 移动  |  E 交互  |  M 小地图  |  ESC 菜单"
        hint = self.game.font_sm.render(hint_text, True, (160, 170, 190))
        hint_w = hint.get_width() + 20
        hint_bg = pygame.Surface((hint_w, 22), pygame.SRCALPHA)
        hint_bg.fill((10, 15, 30, 150))
        pygame.draw.rect(hint_bg, (60, 80, 120, 100), (0, 0, hint_w, 22), 1, border_radius=3)
        screen.blit(hint_bg, (SCREEN_WIDTH // 2 - hint_w // 2, SCREEN_HEIGHT - 28))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 26))

    def _draw_minimap(self, screen):
        """绘制右下角小地图"""
        mm_w = 140
        mm_h = int(mm_w * self.tilemap.height / self.tilemap.width)
        mm_x = SCREEN_WIDTH - mm_w - 15
        mm_y = SCREEN_HEIGHT - mm_h - 35

        # 背景
        mm_surf = pygame.Surface((mm_w, mm_h), pygame.SRCALPHA)
        mm_surf.fill((0, 0, 0, 160))

        # 瓦片
        scale_x = mm_w / self.tilemap.width
        scale_y = mm_h / self.tilemap.height
        from game.world.tilemap import TILE_COLORS, TILE_GRASS
        for ty in range(self.tilemap.height):
            for tx in range(self.tilemap.width):
                tile = self.tilemap.tiles[ty][tx]
                if tile == TILE_GRASS:
                    continue
                color = TILE_COLORS.get(tile, (100, 100, 100))
                px = int(tx * scale_x)
                py = int(ty * scale_y)
                if 0 <= px < mm_w and 0 <= py < mm_h:
                    mm_surf.set_at((px, py), (*color, 255))

        screen.blit(mm_surf, (mm_x, mm_y))

        # 玩家位置
        px = mm_x + int(self.player.x / self.tilemap.pixel_width * mm_w)
        py = mm_y + int(self.player.y / self.tilemap.pixel_height * mm_h)
        pygame.draw.circle(screen, YELLOW, (px, py), 3)

        # NPC 位置
        for npc in self.npcs:
            nx = mm_x + int(npc["x"] / self.tilemap.pixel_width * mm_w)
            ny = mm_y + int(npc["y"] / self.tilemap.pixel_height * mm_h)
            color = self._get_npc_style(npc)["minimap_color"]
            radius = 3 if npc is self.nearby_npc else 2
            pygame.draw.circle(screen, color, (nx, ny), radius)

        # 边框
        pygame.draw.rect(screen, UI_BORDER, (mm_x, mm_y, mm_w, mm_h), 1)
