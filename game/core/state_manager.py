class State:
    """游戏状态基类"""

    def __init__(self, game):
        self.game = game

    def enter(self, **kwargs):
        """进入此状态时调用"""
        pass

    def exit(self):
        """离开此状态时调用"""
        pass

    def handle_input(self, input_handler):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass


class StateManager:
    """场景/状态管理器"""

    def __init__(self):
        self.states = {}
        self.current_state = None
        self.current_name = None

    def register(self, name, state):
        self.states[name] = state

    def switch(self, name, **kwargs):
        if self.current_state:
            self.current_state.exit()
        self.current_name = name
        self.current_state = self.states[name]
        self.current_state.enter(**kwargs)

    def handle_input(self, input_handler):
        if self.current_state:
            self.current_state.handle_input(input_handler)

    def update(self, dt):
        if self.current_state:
            self.current_state.update(dt)

    def draw(self, screen):
        if self.current_state:
            self.current_state.draw(screen)
