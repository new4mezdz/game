#!/usr/bin/env python3
"""时空旅者 - Chronicle Traveler"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game.core.game import Game
from game.core.quest_manager import QuestManager
from game.states.title_state_v2 import TitleStateV2

from game.states.explore_state_v2 import ExploreStateV2
from game.states.battle_state_v2 import BattleStateV2

from game.states.pause_state_v2 import PauseStateV2
from game.states.shop_state_v2 import ShopStateV2


def main():
    game = Game()
    game.quest_manager = QuestManager()

    # 注册状态
    game.state_manager.register("title", TitleStateV2(game))
    game.state_manager.register("explore", ExploreStateV2(game))
    game.state_manager.register("battle", BattleStateV2(game))
    game.state_manager.register("pause", PauseStateV2(game))
    game.state_manager.register("shop", ShopStateV2(game))

    # 从标题画面开始
    game.state_manager.switch("title")

    # 主循环
    game.run()


if __name__ == "__main__":
    main()
