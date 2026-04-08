import random


def calc_damage(attacker, target, skill=None):
    """计算伤害"""
    power = 1.0
    is_magic = False

    if skill:
        power = skill.get("power", 1.0)
        is_magic = skill.get("type") in ("magic", "poison", "debuff")

    atk = attacker.get_total_atk()
    defense = target.get_total_def()

    if is_magic:
        # 魔法伤害：忽略部分物理防御
        base = atk * power * 1.2 - defense * 0.3
    else:
        # 物理伤害
        base = atk * power - defense * 0.5

    # 最低伤害为 1
    base = max(1, base)

    # 随机浮动 ±10%
    variance = random.uniform(0.9, 1.1)
    final = int(base * variance)

    # 多段攻击
    hits = skill.get("hits", 1) if skill else 1

    return max(1, final), hits


def calc_heal(healer, skill=None):
    """计算治疗量"""
    if skill and "heal_amount" in skill:
        base = skill["heal_amount"]
    else:
        base = healer.get_total_atk() * 0.8

    variance = random.uniform(0.9, 1.1)
    return int(base * variance)
