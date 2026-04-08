from game.settings import ATB_MAX, ATB_FILL_RATE_BASE


class ATBUnit:
    """单个战斗单位的 ATB 状态"""

    def __init__(self, character):
        self.character = character
        self.atb = 0
        self.is_ready = False
        self.is_acting = False
        self.is_defending = False
        self.speed_modifier = 1.0

    @property
    def fill_rate(self):
        return ATB_FILL_RATE_BASE * (self.character.spd / 10.0) * self.speed_modifier

    def update(self, dt):
        """更新 ATB 值"""
        if self.is_acting or self.is_defending or not self.character.is_alive:
            return

        self.atb += self.fill_rate * dt * 60  # dt 是秒，转换为帧
        if self.atb >= ATB_MAX:
            self.atb = ATB_MAX
            self.is_ready = True

    def reset(self):
        """行动后重置"""
        self.atb = 0
        self.is_ready = False
        self.is_acting = False

    @property
    def fill_ratio(self):
        return min(1.0, self.atb / ATB_MAX)


class ATBSystem:
    """ATB 战斗时间系统"""

    def __init__(self):
        self.units = []
        self.paused = False

    def add_unit(self, character):
        unit = ATBUnit(character)
        self.units.append(unit)
        return unit

    def update(self, dt):
        if self.paused:
            return

        for unit in self.units:
            unit.update(dt)

    def get_ready_units(self):
        """获取所有准备好行动的单位"""
        return [u for u in self.units if u.is_ready and u.character.is_alive]

    def get_unit(self, character):
        """获取角色对应的 ATB 单位"""
        for unit in self.units:
            if unit.character is character:
                return unit
        return None

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False

    def remove_dead(self):
        """移除死亡单位"""
        self.units = [u for u in self.units if u.character.is_alive]
