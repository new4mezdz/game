import pygame


class InputHandler:
    """统一输入处理"""

    def __init__(self):
        self.keys_pressed = {}
        self.keys_just_pressed = {}
        self.keys_just_released = {}
        self.mouse_pos = (0, 0)
        self.mouse_pressed = [False, False, False]
        self.mouse_just_pressed = [False, False, False]
        self.quit_requested = False

    def update(self, events):
        self.keys_just_pressed.clear()
        self.keys_just_released.clear()
        self.mouse_just_pressed = [False, False, False]
        self.quit_requested = False

        for event in events:
            if event.type == pygame.QUIT:
                self.quit_requested = True
            elif event.type == pygame.KEYDOWN:
                self.keys_pressed[event.key] = True
                self.keys_just_pressed[event.key] = True
            elif event.type == pygame.KEYUP:
                self.keys_pressed[event.key] = False
                self.keys_just_released[event.key] = True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button <= 3:
                    self.mouse_pressed[event.button - 1] = True
                    self.mouse_just_pressed[event.button - 1] = True
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button <= 3:
                    self.mouse_pressed[event.button - 1] = False

        self.mouse_pos = pygame.mouse.get_pos()

    def is_pressed(self, key):
        return self.keys_pressed.get(key, False)

    def is_just_pressed(self, key):
        return self.keys_just_pressed.get(key, False)

    def is_just_released(self, key):
        return self.keys_just_released.get(key, False)

    def get_movement(self):
        """返回 (dx, dy) 方向向量"""
        dx, dy = 0, 0
        if self.is_pressed(pygame.K_LEFT) or self.is_pressed(pygame.K_a):
            dx -= 1
        if self.is_pressed(pygame.K_RIGHT) or self.is_pressed(pygame.K_d):
            dx += 1
        if self.is_pressed(pygame.K_UP) or self.is_pressed(pygame.K_w):
            dy -= 1
        if self.is_pressed(pygame.K_DOWN) or self.is_pressed(pygame.K_s):
            dy += 1
        return dx, dy
