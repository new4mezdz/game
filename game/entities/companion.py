import random
from game.entities.character import Character


class Companion(Character):
    """同伴 - 自动行动的队友"""

    def __init__(self, name, hp, mp, atk, defense, spd, color, era="medieval"):
        super().__init__(name, 0, 0, hp, mp, atk, defense, spd, color)
        self.era = era
        self.action_weights = {
            "attack": 50,
            "skill": 30,
            "defend": 10,
            "item": 10,
        }
        self.ai_personality = "balanced"  # balanced, aggressive, support

    def choose_auto_action(self, allies, enemies):
        """AI 随机选择行动"""
        available_actions = []

        # 普通攻击总是可用
        available_actions.append(("attack", self.action_weights["attack"]))

        # 技能
        usable_skills = [s for s in self.skills if s.get("mp_cost", 0) <= self.mp]
        if usable_skills:
            available_actions.append(("skill", self.action_weights["skill"]))

        # 防御
        available_actions.append(("defend", self.action_weights["defend"]))

        # 根据性格调整
        if self.ai_personality == "aggressive":
            # 攻击型：优先攻击
            available_actions = [(a, w * 2 if a in ("attack", "skill") else w)
                                 for a, w in available_actions]
        elif self.ai_personality == "support":
            # 辅助型：看血量决定
            low_hp_allies = [a for a in allies if a.hp < a.max_hp * 0.4]
            if low_hp_allies:
                available_actions.append(("heal", 60))

        # 加权随机选择
        total = sum(w for _, w in available_actions)
        roll = random.uniform(0, total)
        cumulative = 0
        chosen_type = "attack"
        for action, weight in available_actions:
            cumulative += weight
            if roll <= cumulative:
                chosen_type = action
                break

        # 构建行动
        if chosen_type == "skill" and usable_skills:
            skill = random.choice(usable_skills)
            target = random.choice(enemies) if enemies else None
            return {
                "type": "skill",
                "skill": skill,
                "target": target,
                "actor": self,
            }
        elif chosen_type == "heal":
            low_hp_allies = [a for a in allies if a.hp < a.max_hp * 0.5]
            target = min(low_hp_allies, key=lambda a: a.hp / a.max_hp) if low_hp_allies else allies[0]
            return {
                "type": "heal",
                "target": target,
                "actor": self,
                "amount": int(self.atk * 0.8),
            }
        elif chosen_type == "defend":
            return {
                "type": "defend",
                "actor": self,
            }
        else:
            target = random.choice(enemies) if enemies else None
            return {
                "type": "attack",
                "target": target,
                "actor": self,
            }


def create_companion(companion_id):
    """创建预设同伴"""
    companions = {
        "arthur": {
            "name": "骑士 亚瑟",
            "hp": 120, "mp": 20, "atk": 18, "defense": 16, "spd": 8,
            "color": (200, 180, 60),
            "era": "medieval",
            "personality": "aggressive",
            "skills": [
                {"name": "圣光斩", "power": 1.5, "type": "physical", "mp_cost": 8},
                {"name": "守护之盾", "power": 0, "type": "buff_def", "mp_cost": 5},
            ],
        },
        "luna": {
            "name": "弓手 露娜",
            "hp": 70, "mp": 40, "atk": 14, "defense": 6, "spd": 15,
            "color": (100, 200, 140),
            "era": "medieval",
            "personality": "balanced",
            "skills": [
                {"name": "连射", "power": 0.6, "hits": 3, "type": "physical", "mp_cost": 10},
                {"name": "毒箭", "power": 1.0, "type": "poison", "mp_cost": 7},
            ],
        },
        "elder_sage": {
            "name": "贤者 梅林",
            "hp": 60, "mp": 80, "atk": 8, "defense": 5, "spd": 10,
            "color": (160, 160, 220),
            "era": "medieval",
            "personality": "support",
            "skills": [
                {"name": "火球术", "power": 1.8, "type": "magic", "mp_cost": 12},
                {"name": "治愈术", "power": 0, "type": "heal", "mp_cost": 8, "heal_amount": 40},
                {"name": "冰冻术", "power": 1.2, "type": "magic", "mp_cost": 10},
            ],
        },
        "kai": {
            "name": "部落猎手 凯",
            "hp": 100, "mp": 15, "atk": 20, "defense": 10, "spd": 16,
            "color": (180, 140, 100),
            "era": "ancient",
            "personality": "aggressive",
            "skills": [
                {"name": "原始猛击", "power": 1.8, "type": "physical", "mp_cost": 7},
                {"name": "野性嚎叫", "power": 0, "type": "buff_atk", "mp_cost": 5},
            ],
        },
        "ada": {
            "name": "机械师 艾达",
            "hp": 75, "mp": 60, "atk": 12, "defense": 8, "spd": 11,
            "color": (200, 160, 100),
            "era": "steampunk",
            "personality": "balanced",
            "skills": [
                {"name": "蒸汽炮", "power": 1.6, "type": "magic", "mp_cost": 10},
                {"name": "修复装置", "power": 0, "type": "heal", "mp_cost": 12, "heal_amount": 50},
                {"name": "电磁脉冲", "power": 1.3, "type": "magic", "mp_cost": 8},
            ],
        },
        "zero": {
            "name": "黑客 零",
            "hp": 55, "mp": 90, "atk": 10, "defense": 4, "spd": 18,
            "color": (60, 220, 200),
            "era": "cyberpunk",
            "personality": "support",
            "skills": [
                {"name": "数据洪流", "power": 2.0, "type": "magic", "mp_cost": 15},
                {"name": "防火墙", "power": 0, "type": "buff_def", "mp_cost": 8},
                {"name": "系统入侵", "power": 1.5, "type": "debuff", "mp_cost": 10},
                {"name": "纳米修复", "power": 0, "type": "heal", "mp_cost": 10, "heal_amount": 45},
            ],
        },
    }

    data = companions.get(companion_id, companions["arthur"])
    comp = Companion(
        data["name"], data["hp"], data["mp"], data["atk"], data["defense"], data["spd"],
        data["color"], data.get("era", "medieval")
    )
    comp.ai_personality = data.get("personality", "balanced")
    comp.skills = data.get("skills", [])
    return comp
