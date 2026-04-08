# 《时空旅者》- 全局设置

# 窗口
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TITLE = "时空旅者 - Chronicle Traveler"

# 瓦片
TILE_SIZE = 32

# 颜色
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (220, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 220)
YELLOW = (240, 200, 40)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
ORANGE = (240, 160, 40)
PURPLE = (160, 60, 200)
CYAN = (60, 200, 220)

# UI 颜色
HP_COLOR = (220, 50, 50)
MP_COLOR = (50, 100, 220)
ATB_COLOR = (240, 200, 40)
EXP_COLOR = (100, 220, 100)
UI_BG = (20, 20, 30)
UI_BORDER = (100, 100, 140)
UI_TEXT = (240, 240, 240)

# 角色属性
PLAYER_SPEED = 3
PLAYER_START_HP = 100
PLAYER_START_MP = 50
PLAYER_START_ATK = 15
PLAYER_START_DEF = 10
PLAYER_START_SPD = 12

# ATB 战斗
ATB_MAX = 1000
ATB_FILL_RATE_BASE = 2.0  # 基础每帧充能

# QTE 判定
QTE_DODGE_WINDOW_MS = 300   # 闪避成功窗口（毫秒）
QTE_BLOCK_WINDOW_MS = 600   # 格挡成功窗口（毫秒）
QTE_TOTAL_TIME_MS = 1500    # QTE 总时间
QTE_DODGE_DAMAGE_MULT = 0.0   # 闪避成功：0伤害
QTE_DODGE_FAIL_MULT = 1.2     # 闪避失败：120%伤害
QTE_BLOCK_SUCCESS_MULT = 0.3  # 格挡成功：30%伤害
QTE_BLOCK_FAIL_MULT = 0.7     # 格挡失败：70%伤害

# 时代定义
ERAS = {
    "ancient": {"name": "远古荒原", "color": (139, 119, 80)},
    "medieval": {"name": "中世纪王国", "color": (80, 100, 140)},
    "steampunk": {"name": "蒸汽朋克都市", "color": (160, 120, 60)},
    "cyberpunk": {"name": "赛博未来", "color": (40, 180, 200)},
}

# 字体（Windows 中文字体路径）
import os
FONT_PATHS = [
    "C:/Windows/Fonts/msyh.ttc",     # 微软雅黑
    "C:/Windows/Fonts/simhei.ttf",    # 黑体
    "C:/Windows/Fonts/simsun.ttc",    # 宋体
]

def get_font_path():
    for p in FONT_PATHS:
        if os.path.exists(p):
            return p
    return None
