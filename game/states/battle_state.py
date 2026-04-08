import pygame
import random
import math
from game.core.state_manager import State
from game.combat.atb_system import ATBSystem
from game.combat.action_judge import ActionJudge
from game.combat.damage_calc import calc_damage, calc_heal
from game.entities.enemy import get_random_encounter
from game.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, RED, GREEN, BLUE,
    YELLOW, ORANGE, CYAN, PURPLE, GRAY, DARK_GRAY,
    HP_COLOR, MP_COLOR, ATB_COLOR, UI_BG, UI_BORDER, UI_TEXT,
)


class BattlePhase:
    INTRO = "intro"
    FIGHTING = "fighting"
    PLAYER_MENU = "player_menu"
    QTE = "qte"
    ACTION_ANIM = "action_anim"
    VICTORY = "victory"
    DEFEAT = "defeat"


class BattleState(State):
    """战斗状态"""

    def __init__(self, game):
        super().__init__(game)
        self.phase = BattlePhase.INTRO
        self.atb = ATBSystem()
        self.qte = ActionJudge()

        self.player = None
        self.party = []     # 主角 + 同伴
        self.enemies = []

        self.atb_units_ally = []
        self.atb_units_enemy = []

        # 玩家菜单
        self.menu_options = ["攻击", "技能", "道具", "防御"]
        self.menu_cursor = 0
        self.skill_menu_open = False
        self.skill_cursor = 0
        self.target_cursor = 0

        # 动画
        self.intro_timer = 0
        self.action_queue = []
        self.current_action = None
        self.action_timer = 0
        self.damage_popups = []  # (x, y, text, color, timer)
        self.victory_timer = 0
        self.defeat_timer = 0

        # 战斗log
        self.battle_log = []
        self.log_timer = 0
        self.background_surface = None

    def enter(self, **kwargs):
        self.phase = BattlePhase.INTRO
        self.intro_timer = 0
        self.battle_log = []
        self.damage_popups = []
        self.action_queue = []
        self.current_action = None
        self.menu_cursor = 0
        self.skill_menu_open = False

        # 获取主角
        self.player = kwargs.get("player", self.game.player)

        # 队伍：主角 + 同伴
        self.party = [self.player]
        if hasattr(self.player, 'companions'):
            for comp in self.player.companions:
                if comp.is_alive:
                    self.party.append(comp)

        # 生成敌人
        era = getattr(self.player, 'current_era', 'medieval')
        self.enemies = kwargs.get("enemies", get_random_encounter(era))

        # 初始化 ATB
        self.atb = ATBSystem()
        self.atb_units_ally = []
        self.atb_units_enemy = []

        for char in self.party:
            unit = self.atb.add_unit(char)
            self.atb_units_ally.append(unit)

        for enemy in self.enemies:
            unit = self.atb.add_unit(enemy)
            self.atb_units_enemy.append(unit)

        self.background_surface = self._build_background_surface()

        enemy_names = "、".join(e.name for e in self.enemies)
        self._log(f"遭遇了 {enemy_names}！")

    def _log(self, text):
        self.battle_log.append(text)
        if len(self.battle_log) > 6:
            self.battle_log.pop(0)

    def _add_popup(self, x, y, text, color):
        self.damage_popups.append({
            "x": x, "y": y, "text": text, "color": color, "timer": 0
        })

    def handle_input(self, input_handler):
        if self.phase == BattlePhase.INTRO:
            if input_handler.is_just_pressed(pygame.K_SPACE):
                self.phase = BattlePhase.FIGHTING

        elif self.phase == BattlePhase.PLAYER_MENU:
            self._handle_menu_input(input_handler)

        elif self.phase == BattlePhase.QTE:
            self.qte.handle_input(input_handler)

        elif self.phase == BattlePhase.VICTORY:
            if input_handler.is_just_pressed(pygame.K_SPACE):
                self.game.state_manager.switch("explore")

        elif self.phase == BattlePhase.DEFEAT:
            if input_handler.is_just_pressed(pygame.K_SPACE):
                self.game.state_manager.switch("title")

    def _handle_menu_input(self, input_handler):
        if self.skill_menu_open:
            # 技能子菜单
            skills = self.player.skills
            if not skills:
                self.skill_menu_open = False
                return

            if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
                self.skill_cursor = (self.skill_cursor - 1) % len(skills)
            if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
                self.skill_cursor = (self.skill_cursor + 1) % len(skills)
            if input_handler.is_just_pressed(pygame.K_ESCAPE):
                self.skill_menu_open = False
            if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
                skill = skills[self.skill_cursor]
                if self.player.use_mp(skill.get("mp_cost", 0)):
                    target = self.enemies[self.target_cursor] if self.enemies else None
                    self._execute_player_action("skill", target, skill)
                else:
                    self._log("MP 不足！")
        else:
            # 主菜单
            if input_handler.is_just_pressed(pygame.K_UP) or input_handler.is_just_pressed(pygame.K_w):
                self.menu_cursor = (self.menu_cursor - 1) % len(self.menu_options)
            if input_handler.is_just_pressed(pygame.K_DOWN) or input_handler.is_just_pressed(pygame.K_s):
                self.menu_cursor = (self.menu_cursor + 1) % len(self.menu_options)

            # 左右切换目标
            if input_handler.is_just_pressed(pygame.K_LEFT) or input_handler.is_just_pressed(pygame.K_a):
                if self.enemies:
                    self.target_cursor = (self.target_cursor - 1) % len(self.enemies)
            if input_handler.is_just_pressed(pygame.K_RIGHT) or input_handler.is_just_pressed(pygame.K_d):
                if self.enemies:
                    self.target_cursor = (self.target_cursor + 1) % len(self.enemies)

            if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
                choice = self.menu_options[self.menu_cursor]
                if choice == "攻击":
                    target = self.enemies[self.target_cursor] if self.enemies else None
                    self._execute_player_action("attack", target)
                elif choice == "技能":
                    if self.player.skills:
                        self.skill_menu_open = True
                        self.skill_cursor = 0
                    else:
                        self._log("没有可用技能！")
                elif choice == "道具":
                    self._log("（道具系统开发中）")
                elif choice == "防御":
                    self._execute_player_action("defend", None)

    def _execute_player_action(self, action_type, target, skill=None):
        """执行玩家行动"""
        unit = self.atb.get_unit(self.player)
        if unit:
            unit.is_acting = True

        if action_type == "attack":
            if target and target.is_alive:
                dmg, hits = calc_damage(self.player, target)
                total_dmg = dmg * hits
                target.take_damage(total_dmg)
                self._log(f"时空旅者 攻击 {target.name}，造成 {total_dmg} 伤害！")
                ex, ey = self._get_enemy_pos(self.enemies.index(target))
                self._add_popup(ex, ey - 30, f"-{total_dmg}", RED)

        elif action_type == "skill":
            if target and target.is_alive and skill:
                dmg, hits = calc_damage(self.player, target, skill)
                total_dmg = dmg * hits
                target.take_damage(total_dmg)
                self._log(f"时空旅者 使用 {skill['name']}，对 {target.name} 造成 {total_dmg} 伤害！")
                ex, ey = self._get_enemy_pos(self.enemies.index(target))
                self._add_popup(ex, ey - 30, f"-{total_dmg}", PURPLE)

        elif action_type == "defend":
            if unit:
                unit.is_defending = True
            self._log("时空旅者 进入防御姿态！")

        # 重置 ATB
        if unit:
            unit.reset()

        self.phase = BattlePhase.FIGHTING
        self.skill_menu_open = False
        self._check_battle_end()

    def _execute_enemy_action(self, enemy):
        """敌人行动：触发 QTE"""
        if not enemy.is_alive or not self.player.is_alive:
            return

        pattern = enemy.choose_action()
        dmg, _ = calc_damage(enemy, self.player, pattern)

        # 检测防御状态
        unit = self.atb.get_unit(self.player)
        if unit and unit.is_defending:
            dmg = int(dmg * 0.5)
            unit.is_defending = False

        # 触发 QTE
        self.phase = BattlePhase.QTE
        self.atb.pause()

        def on_qte_complete(final_damage):
            if final_damage > 0:
                self.player.take_damage(final_damage)
                self._log(f"{enemy.name} 对你造成了 {final_damage} 伤害！")
            else:
                self._log(f"你完美闪避了 {enemy.name} 的攻击！")

            # 重置敌人 ATB
            enemy_unit = self.atb.get_unit(enemy)
            if enemy_unit:
                enemy_unit.reset()

            self.atb.resume()
            self.phase = BattlePhase.FIGHTING
            self._check_battle_end()

        self.qte.start(enemy.name, pattern["name"], dmg, on_qte_complete)

    def _execute_companion_action(self, companion):
        """同伴自动行动"""
        if not companion.is_alive:
            return

        alive_enemies = [e for e in self.enemies if e.is_alive]
        alive_allies = [c for c in self.party if c.is_alive]

        action = companion.choose_auto_action(alive_allies, alive_enemies)

        if action["type"] == "attack" and action["target"] and action["target"].is_alive:
            dmg, hits = calc_damage(companion, action["target"])
            total = dmg * hits
            action["target"].take_damage(total)
            self._log(f"{companion.name} 攻击 {action['target'].name}，造成 {total} 伤害！")
            if action["target"] in self.enemies:
                idx = self.enemies.index(action["target"])
                ex, ey = self._get_enemy_pos(idx)
                self._add_popup(ex, ey - 30, f"-{total}", ORANGE)

        elif action["type"] == "skill" and action.get("skill") and action["target"]:
            skill = action["skill"]
            companion.use_mp(skill.get("mp_cost", 0))
            dmg, hits = calc_damage(companion, action["target"], skill)
            total = dmg * hits
            action["target"].take_damage(total)
            self._log(f"{companion.name} 使用 {skill['name']}！造成 {total} 伤害！")
            if action["target"] in self.enemies:
                idx = self.enemies.index(action["target"])
                ex, ey = self._get_enemy_pos(idx)
                self._add_popup(ex, ey - 30, f"-{total}", PURPLE)

        elif action["type"] == "heal":
            amount = action.get("amount", 20)
            action["target"].heal(amount)
            self._log(f"{companion.name} 治疗了 {action['target'].name}，恢复 {amount} HP！")

        elif action["type"] == "defend":
            unit = self.atb.get_unit(companion)
            if unit:
                unit.is_defending = True
            self._log(f"{companion.name} 进入防御姿态！")

        # 重置 ATB
        unit = self.atb.get_unit(companion)
        if unit:
            unit.reset()

        self._check_battle_end()

    def _check_battle_end(self):
        """检查战斗是否结束"""
        # 清除死亡的敌人
        alive_enemies = [e for e in self.enemies if e.is_alive]
        if not alive_enemies:
            self.phase = BattlePhase.VICTORY
            self.victory_timer = 0
            total_exp = sum(e.exp_reward for e in self.enemies)
            total_gold = sum(e.gold_reward for e in self.enemies)
            # 发放奖励
            self.player.exp += total_exp
            if not hasattr(self.player, 'gold'):
                self.player.gold = 0
            self.player.gold += total_gold
            # 掉落药水
            if not hasattr(self.player, 'inventory'):
                self.player.inventory = {}
            import random as _rand
            if _rand.random() < 0.3:
                self.player.inventory["potion_hp_s"] = self.player.inventory.get("potion_hp_s", 0) + 1
                self._log("获得了 小治愈药水！")
            self._log(f"胜利！获得 {total_exp} EXP, {total_gold} Gold！")
            return

        if not self.player.is_alive:
            self.phase = BattlePhase.DEFEAT
            self.defeat_timer = 0
            self._log("你被击败了......")
            return

    def update(self, dt):
        if self.phase == BattlePhase.INTRO:
            self.intro_timer += dt
            if self.intro_timer > 2.0:
                self.phase = BattlePhase.FIGHTING

        elif self.phase == BattlePhase.FIGHTING:
            self.atb.update(dt)

            # 检查准备好的单位
            ready = self.atb.get_ready_units()
            for unit in ready:
                char = unit.character

                if char is self.player:
                    # 玩家准备好 → 打开菜单
                    self.phase = BattlePhase.PLAYER_MENU
                    self.menu_cursor = 0
                    self.target_cursor = 0
                    self.skill_menu_open = False
                    self.atb.pause()
                    break

                elif char in self.party:
                    # 同伴自动行动
                    self._execute_companion_action(char)
                    break

                elif char in self.enemies:
                    # 敌人行动
                    self._execute_enemy_action(char)
                    break

        elif self.phase == BattlePhase.QTE:
            self.qte.update(dt)

        elif self.phase == BattlePhase.VICTORY:
            self.victory_timer += dt

        elif self.phase == BattlePhase.DEFEAT:
            self.defeat_timer += dt

        # 更新伤害弹窗
        for popup in self.damage_popups:
            popup["timer"] += dt
            popup["y"] -= 30 * dt
        self.damage_popups = [p for p in self.damage_popups if p["timer"] < 1.5]

    def _get_enemy_pos(self, index):
        """获取敌人的屏幕位置"""
        alive = [e for e in self.enemies if e.is_alive]
        total = len(self.enemies)
        spacing = min(140, SCREEN_WIDTH // (total + 1))
        start_x = SCREEN_WIDTH // 2 - (total - 1) * spacing // 2
        x = start_x + index * spacing
        y = 200
        return x, y

    def _get_ally_pos(self, index):
        """获取队友的屏幕位置"""
        total = len(self.party)
        spacing = min(120, 400 // (total + 1))
        start_x = 100
        x = start_x + index * spacing
        y = 380
        return x, y

    def draw(self, screen):
        # 战斗背景
        self._draw_background(screen)

        # 敌人
        self._draw_enemies(screen)

        # 队伍
        self._draw_party(screen)

        # UI
        self._draw_battle_ui(screen)

        # 伤害弹窗
        self._draw_popups(screen)

        # 战斗log
        self._draw_log(screen)

        # 阶段特定绘制
        if self.phase == BattlePhase.INTRO:
            self._draw_intro(screen)
        elif self.phase == BattlePhase.PLAYER_MENU:
            self._draw_player_menu(screen)
        elif self.phase == BattlePhase.QTE:
            self.qte.draw(screen, self.game.font_sm, self.game.font_md, self.game.font_lg)
        elif self.phase == BattlePhase.VICTORY:
            self._draw_victory(screen)
        elif self.phase == BattlePhase.DEFEAT:
            self._draw_defeat(screen)

    def _draw_background(self, screen):
        """战斗背景"""
        # 渐变天空
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(20 + 30 * (1 - ratio))
            g = int(15 + 20 * (1 - ratio))
            b = int(40 + 40 * (1 - ratio))
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # 地面
        ground_y = 320
        pygame.draw.rect(screen, (50, 60, 40), (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
        # 地面纹理线
        for i in range(ground_y, SCREEN_HEIGHT, 15):
            shade = random.randint(-5, 5)
            pygame.draw.line(screen, (55 + shade, 65 + shade, 45 + shade), (0, i), (SCREEN_WIDTH, i))

    def _draw_enemies(self, screen):
        """绘制敌人"""
        for i, enemy in enumerate(self.enemies):
            if not enemy.is_alive:
                continue

            x, y = self._get_enemy_pos(i)
            enemy.draw_battle(screen, x, y)

            # HP 条
            bar_w = 50
            bar_h = 5
            bar_x = x - bar_w // 2
            bar_y = y + 35

            hp_ratio = enemy.hp / enemy.max_hp
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_w, bar_h))
            color = GREEN if hp_ratio > 0.5 else (YELLOW if hp_ratio > 0.25 else RED)
            pygame.draw.rect(screen, color, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))

            # 名字
            name = self.game.font_sm.render(enemy.name, True, WHITE)
            screen.blit(name, (x - name.get_width() // 2, y - 45))

            # 目标指示器
            if self.phase == BattlePhase.PLAYER_MENU and i == self.target_cursor:
                # 箭头指示
                arrow_y = y - 55 + math.sin(pygame.time.get_ticks() / 200) * 5
                points = [(x, arrow_y + 10), (x - 8, arrow_y), (x + 8, arrow_y)]
                pygame.draw.polygon(screen, YELLOW, points)

    def _draw_party(self, screen):
        """绘制队伍"""
        for i, char in enumerate(self.party):
            if not char.is_alive:
                continue

            x, y = self._get_ally_pos(i)

            if char is self.player:
                char.draw(screen, -x + char.width // 2, -y + char.height // 2)
            else:
                # 同伴简单绘制
                pygame.draw.rect(screen, char.color,
                                 (x - 14, y - 16, 28, 32), border_radius=3)
                pygame.draw.rect(screen, (0, 0, 0),
                                 (x - 14, y - 16, 28, 32), 1, border_radius=3)

    def _draw_battle_ui(self, screen):
        """绘制战斗 UI 面板"""
        panel_h = 120
        panel_y = SCREEN_HEIGHT - panel_h

        # 面板背景
        panel = pygame.Surface((SCREEN_WIDTH, panel_h), pygame.SRCALPHA)
        panel.fill((*UI_BG, 220))
        screen.blit(panel, (0, panel_y))
        pygame.draw.line(screen, UI_BORDER, (0, panel_y), (SCREEN_WIDTH, panel_y), 2)

        # 每个队伍成员的状态
        member_w = 200
        for i, char in enumerate(self.party):
            mx = 15 + i * (member_w + 15)
            my = panel_y + 10

            # 名字
            name_color = WHITE if char.is_alive else (100, 100, 100)
            name_surf = self.game.font_sm.render(char.name, True, name_color)
            screen.blit(name_surf, (mx, my))

            # HP 条
            bar_w = 160
            bar_h = 12
            bar_y = my + 22

            hp_ratio = char.hp / char.max_hp
            pygame.draw.rect(screen, (40, 10, 10), (mx, bar_y, bar_w, bar_h))
            pygame.draw.rect(screen, HP_COLOR, (mx, bar_y, int(bar_w * hp_ratio), bar_h))
            pygame.draw.rect(screen, UI_BORDER, (mx, bar_y, bar_w, bar_h), 1)
            hp_text = self.game.font_sm.render(f"{char.hp}/{char.max_hp}", True, WHITE)
            screen.blit(hp_text, (mx + bar_w + 5, bar_y - 2))

            # MP 条
            bar_y += 18
            mp_ratio = char.mp / char.max_mp if char.max_mp > 0 else 0
            pygame.draw.rect(screen, (10, 10, 40), (mx, bar_y, bar_w, bar_h))
            pygame.draw.rect(screen, MP_COLOR, (mx, bar_y, int(bar_w * mp_ratio), bar_h))
            pygame.draw.rect(screen, UI_BORDER, (mx, bar_y, bar_w, bar_h), 1)
            mp_text = self.game.font_sm.render(f"{char.mp}/{char.max_mp}", True, WHITE)
            screen.blit(mp_text, (mx + bar_w + 5, bar_y - 2))

            # ATB 条
            bar_y += 18
            unit = self.atb.get_unit(char)
            if unit:
                atb_ratio = unit.fill_ratio
                pygame.draw.rect(screen, (30, 30, 10), (mx, bar_y, bar_w, bar_h))
                atb_color = ATB_COLOR if atb_ratio < 1.0 else GREEN
                pygame.draw.rect(screen, atb_color, (mx, bar_y, int(bar_w * atb_ratio), bar_h))
                pygame.draw.rect(screen, UI_BORDER, (mx, bar_y, bar_w, bar_h), 1)

                if atb_ratio >= 1.0:
                    ready_text = self.game.font_sm.render("READY!", True, GREEN)
                    screen.blit(ready_text, (mx + bar_w + 5, bar_y - 2))

    def _draw_player_menu(self, screen):
        """绘制玩家操作菜单"""
        menu_x = SCREEN_WIDTH - 180
        menu_y = SCREEN_HEIGHT - 240
        menu_w = 160
        menu_h = 30

        # 菜单背景
        bg_h = len(self.menu_options) * menu_h + 20
        bg = pygame.Surface((menu_w + 20, bg_h), pygame.SRCALPHA)
        bg.fill((*UI_BG, 230))
        screen.blit(bg, (menu_x - 10, menu_y - 10))
        pygame.draw.rect(screen, UI_BORDER, (menu_x - 10, menu_y - 10, menu_w + 20, bg_h), 2, border_radius=4)

        for i, opt in enumerate(self.menu_options):
            y = menu_y + i * menu_h
            color = YELLOW if i == self.menu_cursor else UI_TEXT

            if i == self.menu_cursor:
                pygame.draw.rect(screen, (40, 40, 60), (menu_x, y, menu_w, menu_h - 2), border_radius=3)
                arrow = self.game.font_md.render("▶", True, YELLOW)
                screen.blit(arrow, (menu_x - 2, y + 2))

            text = self.game.font_md.render(opt, True, color)
            screen.blit(text, (menu_x + 25, y + 2))

        # 技能子菜单
        if self.skill_menu_open and self.player.skills:
            sk_x = menu_x - 200
            sk_y = menu_y

            sk_bg_h = len(self.player.skills) * menu_h + 20
            sk_bg = pygame.Surface((190, sk_bg_h), pygame.SRCALPHA)
            sk_bg.fill((*UI_BG, 230))
            screen.blit(sk_bg, (sk_x - 10, sk_y - 10))
            pygame.draw.rect(screen, UI_BORDER, (sk_x - 10, sk_y - 10, 190, sk_bg_h), 2, border_radius=4)

            for j, skill in enumerate(self.player.skills):
                y = sk_y + j * menu_h
                color = CYAN if j == self.skill_cursor else UI_TEXT

                if j == self.skill_cursor:
                    pygame.draw.rect(screen, (30, 40, 50), (sk_x, y, 170, menu_h - 2), border_radius=3)

                name = self.game.font_sm.render(f"{skill['name']} (MP:{skill.get('mp_cost', 0)})", True, color)
                screen.blit(name, (sk_x + 5, y + 4))

    def _draw_popups(self, screen):
        """绘制伤害弹窗"""
        for popup in self.damage_popups:
            alpha = max(0, 255 - int(popup["timer"] * 170))
            text = self.game.font_lg.render(popup["text"], True, popup["color"])
            text.set_alpha(alpha)
            screen.blit(text, (int(popup["x"]) - text.get_width() // 2, int(popup["y"])))

    def _draw_log(self, screen):
        """绘制战斗日志"""
        log_x = 10
        log_y = SCREEN_HEIGHT - 250
        for i, text in enumerate(self.battle_log[-4:]):
            alpha = 255 - i * 30
            surf = self.game.font_sm.render(text, True, (200, 200, 200))
            surf.set_alpha(alpha)
            screen.blit(surf, (log_x, log_y + i * 18))

    def _draw_intro(self, screen):
        """战斗开场"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        alpha = max(0, 200 - int(self.intro_timer * 100))
        overlay.fill((0, 0, 0, alpha))
        screen.blit(overlay, (0, 0))

        if self.intro_timer < 1.5:
            enemy_names = "、".join(e.name for e in self.enemies)
            text = self.game.font_lg.render(f"遭遇了 {enemy_names}！", True, RED)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))

        hint = self.game.font_sm.render("按空格开始战斗", True, (150, 150, 150))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT // 2 + 30))

    def _draw_victory(self, screen):
        """胜利画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))

        text = self.game.font_xl.render("胜利！", True, YELLOW)
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 180))

        total_exp = sum(e.exp_reward for e in self.enemies)
        total_gold = sum(e.gold_reward for e in self.enemies)
        exp = self.game.font_lg.render(f"获得 EXP: {total_exp}", True, GREEN)
        gold = self.game.font_lg.render(f"获得 Gold: {total_gold}", True, YELLOW)
        screen.blit(exp, (SCREEN_WIDTH // 2 - exp.get_width() // 2, 260))
        screen.blit(gold, (SCREEN_WIDTH // 2 - gold.get_width() // 2, 310))

        hint = self.game.font_md.render("按空格返回", True, (180, 180, 180))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 400))

    def _draw_defeat(self, screen):
        """战败画面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        text = self.game.font_xl.render("战败......", True, RED)
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 220))

        hint = self.game.font_md.render("按空格返回标题", True, (180, 180, 180))
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 320))
