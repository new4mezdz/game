import json
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame


ROOT = Path(__file__).resolve().parents[1]
SPRITES_DIR = ROOT / "game" / "assets" / "sprites"
NPC_DIR = SPRITES_DIR / "npcs"
MONSTER_DIR = SPRITES_DIR / "monsters"
PREVIEW_DIR = SPRITES_DIR / "previews"
MANIFEST_PATH = SPRITES_DIR / "manifest.json"

SCALE = 4
NPC_SIZE = (32, 48)
MONSTER_SIZE = (40, 40)

SKIN = (236, 208, 182)
OUTLINE = (22, 24, 34)
SHADOW = (0, 0, 0, 60)
GLITCH_CYAN = (70, 214, 230)
GLITCH_MAGENTA = (212, 90, 235)
GOLD = (224, 182, 72)
STEEL = (132, 150, 176)
BROWN = (110, 72, 46)
BOOT = (58, 44, 40)


def make_surface(size):
    return pygame.Surface(size, pygame.SRCALPHA)


def rect(surf, color, rect_values, border=0, radius=0):
    pygame.draw.rect(surf, color, rect_values, border, border_radius=radius)


def circle(surf, color, center, radius, border=0):
    pygame.draw.circle(surf, color, center, radius, border)


def line(surf, color, start, end, width=1):
    pygame.draw.line(surf, color, start, end, width)


def poly(surf, color, points, border=0):
    pygame.draw.polygon(surf, color, points, border)


def shadow_ellipse(surf, x, y, w, h):
    ellipse = make_surface((w, h))
    pygame.draw.ellipse(ellipse, SHADOW, (0, 0, w, h))
    surf.blit(ellipse, (x, y))


def add_glitch_crack(surf, x, y):
    line(surf, GLITCH_CYAN, (x, y), (x + 3, y + 3), 1)
    line(surf, GLITCH_MAGENTA, (x + 2, y - 1), (x + 4, y + 2), 1)


def scale_and_save(surf, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    scaled = pygame.transform.scale(surf, (surf.get_width() * SCALE, surf.get_height() * SCALE))
    pygame.image.save(scaled, str(path))


def npc_base(body, hair, accent, accent2=None):
    surf = make_surface(NPC_SIZE)
    shadow_ellipse(surf, 7, 40, 18, 5)

    rect(surf, BOOT, (8, 40, 6, 5), radius=1)
    rect(surf, BOOT, (18, 40, 6, 5), radius=1)
    rect(surf, (56, 46, 66), (9, 31, 5, 10), radius=1)
    rect(surf, (56, 46, 66), (18, 31, 5, 10), radius=1)

    rect(surf, body, (7, 17, 18, 17), radius=2)
    rect(surf, tuple(max(0, c - 36) for c in body), (6, 21, 4, 13), radius=1)
    rect(surf, tuple(max(0, c - 36) for c in body), (22, 21, 4, 13), radius=1)
    rect(surf, accent2 or tuple(max(0, c - 22) for c in body), (8, 26, 16, 3), radius=1)
    rect(surf, BROWN, (7, 30, 18, 2))

    rect(surf, SKIN, (10, 8, 12, 10), radius=2)
    rect(surf, hair, (9, 5, 14, 6), radius=2)
    rect(surf, hair, (8, 8, 3, 5), radius=1)
    rect(surf, hair, (21, 8, 2, 4), radius=1)
    circle(surf, (255, 255, 255), (13, 13), 2)
    circle(surf, (255, 255, 255), (19, 13), 2)
    circle(surf, OUTLINE, (13, 13), 1)
    circle(surf, OUTLINE, (19, 13), 1)

    rect(surf, accent, (14, 22, 4, 5), radius=1)
    add_glitch_crack(surf, 15, 20)
    rect(surf, OUTLINE, (7, 17, 18, 17), border=1, radius=2)
    return surf


def draw_arthur():
    surf = npc_base((166, 156, 112), (86, 72, 48), (96, 218, 234), accent2=(74, 82, 104))
    rect(surf, STEEL, (6, 18, 6, 8), radius=2)
    rect(surf, STEEL, (20, 18, 6, 8), radius=2)
    rect(surf, (160, 196, 230), (14, 18, 4, 4), radius=1)
    line(surf, STEEL, (25, 19), (28, 36), 2)
    line(surf, GOLD, (23, 22), (28, 22), 2)
    return surf


def draw_laila():
    surf = npc_base((184, 110, 72), (82, 46, 30), GOLD, accent2=(218, 154, 84))
    rect(surf, (136, 88, 52), (21, 24, 6, 10), radius=1)
    rect(surf, (90, 136, 176), (10, 10, 3, 4), radius=1)
    circle(surf, GOLD, (25, 14), 2)
    line(surf, BROWN, (24, 25), (27, 29), 1)
    return surf


def draw_mia():
    surf = npc_base((96, 154, 108), (88, 58, 42), GLITCH_CYAN, accent2=(140, 190, 120))
    rect(surf, (144, 102, 64), (4, 25, 5, 7), radius=1)
    line(surf, (168, 124, 86), (5, 25), (8, 25), 1)
    rect(surf, GLITCH_CYAN, (22, 28, 4, 3), radius=1)
    circle(surf, (240, 130, 180), (18, 5), 2)
    return surf


def draw_thomas():
    surf = npc_base((94, 118, 174), (64, 54, 40), (240, 164, 88), accent2=(118, 150, 202))
    rect(surf, STEEL, (18, 35, 6, 6), radius=1)
    line(surf, STEEL, (4, 30), (8, 25), 2)
    line(surf, STEEL, (5, 24), (9, 24), 1)
    rect(surf, GLITCH_MAGENTA, (6, 18, 4, 4), radius=1)
    return surf


def draw_oracle():
    surf = npc_base((106, 88, 148), (180, 182, 206), GLITCH_CYAN, accent2=(72, 56, 104))
    poly(surf, (84, 70, 126), [(7, 34), (25, 34), (28, 40), (4, 40)])
    line(surf, (164, 130, 214), (25, 18), (30, 36), 2)
    circle(surf, GLITCH_CYAN, (30, 14), 3)
    line(surf, GOLD, (8, 6), (12, 3), 1)
    line(surf, GOLD, (20, 3), (24, 6), 1)
    line(surf, GOLD, (12, 2), (20, 2), 1)
    return surf


def monster_canvas():
    surf = make_surface(MONSTER_SIZE)
    shadow_ellipse(surf, 8, 31, 24, 6)
    return surf


def draw_relic_gunner():
    surf = monster_canvas()
    poly(surf, (120, 152, 86), [(7, 25), (14, 18), (24, 18), (31, 24), (26, 31), (13, 31)])
    poly(surf, (90, 118, 68), [(13, 18), (18, 10), (25, 16), (22, 22)])
    circle(surf, GOLD, (23, 17), 2)
    rect(surf, STEEL, (18, 20, 12, 3))
    rect(surf, BROWN, (29, 21, 5, 2))
    line(surf, GLITCH_CYAN, (17, 26), (12, 30), 1)
    line(surf, GLITCH_MAGENTA, (16, 27), (11, 31), 1)
    rect(surf, OUTLINE, (0, 0, 0, 0))
    return surf


def draw_cannon_crab():
    surf = monster_canvas()
    rect(surf, (188, 82, 62), (10, 18, 18, 10), radius=3)
    rect(surf, STEEL, (14, 12, 10, 8), radius=2)
    rect(surf, (74, 78, 90), (23, 14, 8, 4), radius=1)
    circle(surf, OUTLINE, (15, 20), 1)
    circle(surf, OUTLINE, (23, 20), 1)
    line(surf, (188, 82, 62), (10, 24), (4, 30), 2)
    line(surf, (188, 82, 62), (28, 24), (34, 30), 2)
    line(surf, (188, 82, 62), (13, 26), (8, 33), 2)
    line(surf, (188, 82, 62), (25, 26), (30, 33), 2)
    poly(surf, (210, 112, 82), [(8, 16), (3, 13), (6, 20)])
    poly(surf, (210, 112, 82), [(30, 16), (35, 13), (32, 20)])
    rect(surf, GLITCH_CYAN, (16, 15, 2, 2))
    return surf


def draw_skyship_wisp():
    surf = monster_canvas()
    circle(surf, (162, 208, 230), (20, 16), 8)
    rect(surf, (120, 154, 176), (15, 22, 10, 8), radius=3)
    poly(surf, STEEL, [(12, 16), (5, 11), (8, 20)])
    poly(surf, STEEL, [(28, 16), (35, 11), (32, 20)])
    rect(surf, (88, 98, 128), (17, 8, 6, 4), radius=1)
    line(surf, GLITCH_CYAN, (20, 12), (20, 25), 1)
    line(surf, GLITCH_MAGENTA, (18, 13), (22, 24), 1)
    circle(surf, GOLD, (20, 16), 2)
    return surf


def draw_ruin_boar():
    surf = monster_canvas()
    rect(surf, (108, 92, 82), (8, 19, 20, 10), radius=3)
    rect(surf, (84, 74, 66), (24, 17, 8, 7), radius=2)
    rect(surf, STEEL, (14, 17, 10, 5), radius=1)
    rect(surf, STEEL, (29, 18, 5, 3), radius=1)
    circle(surf, GLITCH_MAGENTA, (27, 20), 2)
    line(surf, (224, 214, 196), (31, 24), (36, 26), 2)
    line(surf, (224, 214, 196), (31, 21), (36, 18), 2)
    line(surf, (90, 72, 56), (12, 29), (10, 35), 2)
    line(surf, (90, 72, 56), (24, 29), (26, 35), 2)
    return surf


def render_preview(paths):
    card_w = 180
    card_h = 250
    cols = 3
    rows = (len(paths) + cols - 1) // cols
    sheet = make_surface((card_w * cols + 40, card_h * rows + 50))
    sheet.fill((14, 18, 28))

    for y in range(sheet.get_height()):
        alpha = int(18 + y / max(1, sheet.get_height()) * 24)
        line(sheet, (18, 30, 46, alpha), (0, y), (sheet.get_width(), y), 1)

    font = pygame.font.SysFont("consolas", 16)
    title_font = pygame.font.SysFont("consolas", 24, bold=True)
    title = title_font.render("time-glitch roster", True, (220, 232, 246))
    subtitle = font.render("medieval people, ancient-tech beasts, and era-collision silhouettes", True, (138, 180, 204))
    sheet.blit(title, (20, 10))
    sheet.blit(subtitle, (20, 36))

    for idx, item in enumerate(paths):
        col = idx % cols
        row = idx // cols
        x = 20 + col * card_w
        y = 66 + row * card_h
        rect(sheet, (22, 28, 40), (x, y, 160, 220), radius=8)
        rect(sheet, (60, 88, 118), (x, y, 160, 220), border=1, radius=8)

        image = pygame.image.load(str(item["path"]))
        iw, ih = image.get_size()
        scale = min(128 / iw, 150 / ih)
        preview = pygame.transform.scale(image, (int(iw * scale), int(ih * scale)))
        sheet.blit(preview, (x + 80 - preview.get_width() // 2, y + 22))

        label = font.render(item["name"], True, (232, 198, 112))
        role = font.render(item["kind"], True, (140, 188, 214))
        sheet.blit(label, (x + 12, y + 184))
        sheet.blit(role, (x + 12, y + 204))

    scale_and_save(sheet, PREVIEW_DIR / "time_glitch_roster.png")


def main():
    pygame.init()
    pygame.font.init()

    NPC_DIR.mkdir(parents=True, exist_ok=True)
    MONSTER_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    assets = [
        ("arthur_knight", "npc", draw_arthur(), "medieval guardian with a time crystal core"),
        ("merchant_laila", "npc", draw_laila(), "market merchant carrying a neon scanner and coin satchel"),
        ("villager_mia", "npc", draw_mia(), "town villager with a basket and future bracelet"),
        ("villager_thomas", "npc", draw_thomas(), "townsman with a tool wrench and mechanical brace"),
        ("oracle_elder", "npc", draw_oracle(), "mystic elder with a glowing chrono staff"),
        ("relic_gunner", "monster", draw_relic_gunner(), "ancient beast fused with a rusted rifle"),
        ("cannon_crab", "monster", draw_cannon_crab(), "crab creature carrying a cannon shell"),
        ("skyship_wisp", "monster", draw_skyship_wisp(), "floating spirit with broken airship fins"),
        ("ruin_boar", "monster", draw_ruin_boar(), "boar with scrap armor and a glitch eye"),
    ]

    manifest = {
        "theme": "time-glitch",
        "style": {
            "base": "readable pixel art silhouettes",
            "rule": "every design contains at least one era-wrong prop or material",
            "accent_colors": ["cyan", "magenta", "gold"],
        },
        "assets": [],
    }
    preview_items = []

    for name, kind, sprite, note in assets:
        target_dir = NPC_DIR if kind == "npc" else MONSTER_DIR
        target_path = target_dir / f"{name}.png"
        scale_and_save(sprite, target_path)
        manifest["assets"].append(
            {
                "id": name,
                "kind": kind,
                "path": str(target_path.relative_to(ROOT)).replace("\\", "/"),
                "note": note,
            }
        )
        preview_items.append({"name": name, "kind": kind, "path": target_path})

    render_preview(preview_items)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=True, indent=2), encoding="utf-8")
    pygame.quit()


if __name__ == "__main__":
    main()
