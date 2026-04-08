"""
闪避/格挡 QTE 判定系统 - 游戏核心玩法

当敌人攻击时，玩家需要选择：
- 闪避（按 ← 或 A）：高风险高回报，需要在精确时间窗口内按空格
  - 成功：完全回避伤害
  - 失败：受 120% 伤害
- 格挡（按 → 或 D）：低风险低回报，按住防御键即可
  - 成功：减少 70% 伤害
  - 失败：减少 30% 伤害
"""

import pygame
import math
from game.settings import (
    QTE_DODGE_WINDOW_MS, QTE_BLOCK_WINDOW_MS, QTE_TOTAL_TIME_MS,
    QTE_DODGE_DAMAGE_MULT, QTE_DODGE_FAIL_MULT,
    QTE_BLOCK_SUCCESS_MULT, QTE_BLOCK_FAIL_MULT,
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, RED, YELLOW, GREEN, BLUE, ORANGE, CYAN,
)


class QTEPhase:
    CHOOSE = "choose"       # 选择闪避或格挡
    DODGE = "dodge"          # 闪避 QTE
    BLOCK = "block"          # 格挡 QTE
    RESULT = "result"        # 显示结果
    DONE = "done"            # 完成


class ActionJudge:
    """闪避/格挡 QTE 判定系统"""

    def __init__(self):
        self.active = False
        self.phase = QTEPhase.DONE
        self.enemy_name = ""
        self.attack_name = ""
        self.base_damage = 0
        self.final_damage = 0

        # 计时
        self.phase_timer = 0
        self.total_time = QTE_TOTAL_TIME_MS
        self.choose_time = 1500  # 选择阶段时间（毫秒）

        # 闪避 QTE
        self.dodge_marker_pos = 0.0   # 移动标记的位置 [0, 1]
        self.dodge_target_start = 0.4  # 目标区域开始
        self.dodge_target_end = 0.6    # 目标区域结束
        self.dodge_speed = 1.5         # 标记速度
        self.dodge_pressed = False
        self.dodge_success = False

        # 格挡 QTE
        self.block_hold_time = 0       # 按住时间
        self.block_required_time = 400  # 需要按住的时间（毫秒）
        self.block_success = False
        self.block_holding = False

        # 选择指示
        self.choice_highlight = 0  # 0=闪避, 1=格挡

        # 结果
        self.result_timer = 0
        self.result_text = ""
        self.result_color = WHITE
        self.on_complete = None  # 回调

        # 动画
        self.shake_timer = 0
        self.flash_alpha = 0

    def start(self, enemy_name, attack_name, base_damage, on_complete=None):
        """开始 QTE 判定"""
        self.active = True
        self.phase = QTEPhase.CHOOSE
        self.enemy_name = enemy_name
        self.attack_name = attack_name
        self.base_damage = base_damage
        self.final_damage = base_damage
        self.on_complete = on_complete

        self.phase_timer = 0
        self.dodge_marker_pos = 0.0
        self.dodge_pressed = False
        self.dodge_success = False
        self.block_hold_time = 0
        self.block_success = False
        self.block_holding = False
        self.choice_highlight = 0
        self.result_timer = 0
        self.flash_alpha = 200

    def handle_input(self, input_handler):
        if not self.active:
            return

        if self.phase == QTEPhase.CHOOSE:
            # 左右选择
            if input_handler.is_just_pressed(pygame.K_LEFT) or input_handler.is_just_pressed(pygame.K_a):
                self.choice_highlight = 0
            if input_handler.is_just_pressed(pygame.K_RIGHT) or input_handler.is_just_pressed(pygame.K_d):
                self.choice_highlight = 1
            # 确认选择
            if input_handler.is_just_pressed(pygame.K_SPACE) or input_handler.is_just_pressed(pygame.K_RETURN):
                if self.choice_highlight == 0:
                    self.phase = QTEPhase.DODGE
                else:
                    self.phase = QTEPhase.BLOCK
                self.phase_timer = 0

        elif self.phase == QTEPhase.DODGE:
            # 闪避：在正确时间按空格
            if input_handler.is_just_pressed(pygame.K_SPACE) and not self.dodge_pressed:
                self.dodge_pressed = True
                # 判断标记是否在目标区域内
                if self.dodge_target_start <= self.dodge_marker_pos <= self.dodge_target_end:
                    self.dodge_success = True
                    self.final_damage = int(self.base_damage * QTE_DODGE_DAMAGE_MULT)
                    self.result_text = "完美闪避！"
                    self.result_color = CYAN
                else:
                    self.dodge_success = False
                    self.final_damage = int(self.base_damage * QTE_DODGE_FAIL_MULT)
                    self.result_text = "闪避失败！"
                    self.result_color = RED
                self.phase = QTEPhase.RESULT
                self.result_timer = 0

        elif self.phase == QTEPhase.BLOCK:
            # 格挡：按住空格
            if input_handler.is_pressed(pygame.K_SPACE):
                self.block_holding = True
            else:
                self.block_holding = False

    def update(self, dt):
        if not self.active:
            return

        dt_ms = dt * 1000
        self.phase_timer += dt_ms

        if self.phase == QTEPhase.CHOOSE:
            # 选择超时 → 默认受伤
            if self.phase_timer >= self.choose_time:
                self.final_damage = self.base_damage
                self.result_text = "未反应！"
                self.result_color = RED
                self.phase = QTEPhase.RESULT
                self.result_timer = 0

        elif self.phase == QTEPhase.DODGE:
            # 标记移动
            self.dodge_marker_pos += self.dodge_speed * dt
            if self.dodge_marker_pos > 1.0 and not self.dodge_pressed:
                # 超时没按
                self.dodge_success = False
                self.final_damage = int(self.base_damage * QTE_DODGE_FAIL_MULT)
                self.result_text = "闪避失败！"
                self.result_color = RED
                self.phase = QTEPhase.RESULT
                self.result_timer = 0

        elif self.phase == QTEPhase.BLOCK:
            # 格挡计时
            if self.block_holding:
                self.block_hold_time += dt_ms

            if self.phase_timer >= QTE_BLOCK_WINDOW_MS:
                # 格挡时间结束，判定
                if self.block_hold_time >= self.block_required_time:
                    self.block_success = True
                    self.final_damage = int(self.base_damage * QTE_BLOCK_SUCCESS_MULT)
                    self.result_text = "格挡成功！"
                    self.result_color = GREEN
                else:
                    self.block_success = False
                    self.final_damage = int(self.base_damage * QTE_BLOCK_FAIL_MULT)
                    self.result_text = "格挡不完全"
                    self.result_color = YELLOW
                self.phase = QTEPhase.RESULT
                self.result_timer = 0

        elif self.phase == QTEPhase.RESULT:
            self.result_timer += dt_ms
            if self.result_timer >= 1200:
                self.phase = QTEPhase.DONE
                self.active = False
                if self.on_complete:
                    self.on_complete(self.final_damage)

        # 闪烁动画
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - dt * 400)

    def draw(self, screen, font_sm, font_md, font_lg):
        if not self.active:
            return

        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))

        # 敌人攻击提示
        attack_text = f"{self.enemy_name} 使用了 {self.attack_name}！"
        text_surf = font_md.render(attack_text, True, RED)
        screen.blit(text_surf, (SCREEN_WIDTH // 2 - text_surf.get_width() // 2, 80))

        if self.phase == QTEPhase.CHOOSE:
            self._draw_choose(screen, font_md, font_lg)
        elif self.phase == QTEPhase.DODGE:
            self._draw_dodge(screen, font_md, font_lg)
        elif self.phase == QTEPhase.BLOCK:
            self._draw_block(screen, font_md, font_lg)
        elif self.phase == QTEPhase.RESULT:
            self._draw_result(screen, font_lg)

        # 初始闪光
        if self.flash_alpha > 0:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 100, 100, int(self.flash_alpha)))
            screen.blit(flash, (0, 0))

    def _draw_choose(self, screen, font_md, font_lg):
        """绘制选择阶段"""
        prompt = font_lg.render("选择应对方式！", True, WHITE)
        screen.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 160))

        # 倒计时条
        remaining = max(0, 1.0 - self.phase_timer / self.choose_time)
        bar_w = 300
        bar_x = SCREEN_WIDTH // 2 - bar_w // 2
        bar_y = 220
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, 8))
        color = GREEN if remaining > 0.5 else (YELLOW if remaining > 0.25 else RED)
        pygame.draw.rect(screen, color, (bar_x, bar_y, int(bar_w * remaining), 8))

        # 两个选项
        box_w, box_h = 200, 120
        gap = 60
        left_x = SCREEN_WIDTH // 2 - box_w - gap // 2
        right_x = SCREEN_WIDTH // 2 + gap // 2
        box_y = 270

        # 闪避选项
        dodge_color = CYAN if self.choice_highlight == 0 else (80, 80, 100)
        border = 3 if self.choice_highlight == 0 else 1
        pygame.draw.rect(screen, (20, 20, 40), (left_x, box_y, box_w, box_h), border_radius=8)
        pygame.draw.rect(screen, dodge_color, (left_x, box_y, box_w, box_h), border, border_radius=8)

        dodge_title = font_lg.render("闪避", True, CYAN)
        dodge_desc = font_md.render("← 按A选择", True, (180, 180, 180))
        dodge_info = font_md.render("高风险高回报", True, (150, 150, 150))
        screen.blit(dodge_title, (left_x + box_w // 2 - dodge_title.get_width() // 2, box_y + 15))
        screen.blit(dodge_desc, (left_x + box_w // 2 - dodge_desc.get_width() // 2, box_y + 55))
        screen.blit(dodge_info, (left_x + box_w // 2 - dodge_info.get_width() // 2, box_y + 85))

        # 格挡选项
        block_color = ORANGE if self.choice_highlight == 1 else (80, 80, 100)
        border = 3 if self.choice_highlight == 1 else 1
        pygame.draw.rect(screen, (20, 20, 40), (right_x, box_y, box_w, box_h), border_radius=8)
        pygame.draw.rect(screen, block_color, (right_x, box_y, box_w, box_h), border, border_radius=8)

        block_title = font_lg.render("格挡", True, ORANGE)
        block_desc = font_md.render("→ 按D选择", True, (180, 180, 180))
        block_info = font_md.render("安全稳定", True, (150, 150, 150))
        screen.blit(block_title, (right_x + box_w // 2 - block_title.get_width() // 2, box_y + 15))
        screen.blit(block_desc, (right_x + box_w // 2 - block_desc.get_width() // 2, box_y + 55))
        screen.blit(block_info, (right_x + box_w // 2 - block_info.get_width() // 2, box_y + 85))

        # 空格确认
        confirm = font_md.render("空格确认", True, YELLOW)
        screen.blit(confirm, (SCREEN_WIDTH // 2 - confirm.get_width() // 2, box_y + box_h + 20))

    def _draw_dodge(self, screen, font_md, font_lg):
        """绘制闪避 QTE - 移动标记对准目标"""
        title = font_lg.render("闪避！在标记进入绿色区域时按空格！", True, CYAN)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 160))

        # 时间轴
        bar_w = 500
        bar_h = 40
        bar_x = SCREEN_WIDTH // 2 - bar_w // 2
        bar_y = 280

        # 背景
        pygame.draw.rect(screen, (40, 40, 50), (bar_x, bar_y, bar_w, bar_h), border_radius=6)

        # 目标区域（绿色）
        target_x = bar_x + int(bar_w * self.dodge_target_start)
        target_w = int(bar_w * (self.dodge_target_end - self.dodge_target_start))
        pygame.draw.rect(screen, (30, 120, 30), (target_x, bar_y, target_w, bar_h), border_radius=4)
        pygame.draw.rect(screen, GREEN, (target_x, bar_y, target_w, bar_h), 2, border_radius=4)

        # "PERFECT" 文字
        perf = font_md.render("PERFECT", True, GREEN)
        screen.blit(perf, (target_x + target_w // 2 - perf.get_width() // 2, bar_y + 8))

        # 移动标记
        marker_x = bar_x + int(bar_w * min(1.0, self.dodge_marker_pos))
        # 标记三角形
        marker_points = [
            (marker_x, bar_y - 5),
            (marker_x - 8, bar_y - 20),
            (marker_x + 8, bar_y - 20),
        ]
        pygame.draw.polygon(screen, YELLOW, marker_points)
        # 标记线
        pygame.draw.line(screen, YELLOW, (marker_x, bar_y), (marker_x, bar_y + bar_h), 3)

        # 边框
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=6)

        # 提示
        hint = font_md.render("按 空格 闪避！", True, YELLOW)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, bar_y + bar_h + 20))

    def _draw_block(self, screen, font_md, font_lg):
        """绘制格挡 QTE - 按住空格"""
        title = font_lg.render("格挡！按住空格防御！", True, ORANGE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 160))

        # 进度条
        bar_w = 400
        bar_h = 50
        bar_x = SCREEN_WIDTH // 2 - bar_w // 2
        bar_y = 280

        # 背景
        pygame.draw.rect(screen, (40, 40, 50), (bar_x, bar_y, bar_w, bar_h), border_radius=8)

        # 填充
        fill = min(1.0, self.block_hold_time / self.block_required_time)
        fill_color = GREEN if fill >= 1.0 else ORANGE
        pygame.draw.rect(screen, fill_color, (bar_x + 3, bar_y + 3, int((bar_w - 6) * fill), bar_h - 6),
                         border_radius=6)

        # 边框
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=8)

        # 百分比
        pct = font_lg.render(f"{int(fill * 100)}%", True, WHITE)
        screen.blit(pct, (SCREEN_WIDTH // 2 - pct.get_width() // 2, bar_y + 5))

        # 时间剩余
        remaining = max(0, QTE_BLOCK_WINDOW_MS - self.phase_timer) / 1000
        time_text = font_md.render(f"剩余 {remaining:.1f}s", True, YELLOW)
        screen.blit(time_text, (SCREEN_WIDTH // 2 - time_text.get_width() // 2, bar_y + bar_h + 15))

        # 状态
        if self.block_holding:
            state = font_md.render("防御中...", True, GREEN)
        else:
            state = font_md.render("按住空格！", True, RED)
        screen.blit(state, (SCREEN_WIDTH // 2 - state.get_width() // 2, bar_y + bar_h + 45))

    def _draw_result(self, screen, font_lg):
        """绘制结果"""
        # 结果文字（放大效果）
        scale = min(1.0, self.result_timer / 300)
        result = font_lg.render(self.result_text, True, self.result_color)
        screen.blit(result, (SCREEN_WIDTH // 2 - result.get_width() // 2, 220))

        # 伤害数字
        if self.final_damage > 0:
            dmg = font_lg.render(f"-{self.final_damage} HP", True, RED)
            screen.blit(dmg, (SCREEN_WIDTH // 2 - dmg.get_width() // 2, 290))
        else:
            miss = font_lg.render("MISS!", True, CYAN)
            screen.blit(miss, (SCREEN_WIDTH // 2 - miss.get_width() // 2, 290))
