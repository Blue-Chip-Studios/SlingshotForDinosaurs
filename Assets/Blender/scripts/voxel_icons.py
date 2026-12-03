"""
SlingshotForDinosaurs: block-art UI icons (HUD buttons, passes, products), in the same stud-voxel
style as the dinos and items. Replaces the smooth icons from icons.py.

Each builder returns voxel_sculpt.S shapes; shapes listed first win shared voxels, so details go
before the big masses. Rendered with voxel_items.item_icon (3/4 studio look, transparent PNG).
Output: Assets/Exports/Icons/blocks/Icon_<Name>.png
"""

import math
import os

exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_items.py").read())

ICON_OUT = r"C:/Users/santa/SlingshotForDinosaurs/Assets/Exports/Icons/blocks"
ICON_CELL = 0.1

ITEM_COLOURS.update({
    "Gold": "FFC531", "GoldDark": "D9900E", "GoldLight": "FFE98A",
    "Red": "F2334A", "RedDark": "B01E35", "Green": "3FD456", "GreenDark": "21993A", "GreenLight": "A9F07A",
    "Blue": "35A8FF", "BlueDark": "1F6FD1", "Purple": "A95CFF", "PurpleDark": "6A22C9", "Pink": "FF6FBF",
    "White": "F7F7F7", "Ink": "2A2238", "Brown": "A0663A", "BrownDark": "6E4022", "Orange": "FF9A1C",
    "OrangeDark": "D9640E", "Yellow": "FFE14D", "Grey": "B8C0CC", "GreyDark": "6E7684", "Glass": "BDEBFF",
    "Skin": "FFC99A", "Leaf": "3DCB3A", "Rock": "4A3A44", "Lava": "FF7A1A", "Flame": "FFD23F",
})
GLOW.update({"Lava", "Flame"})


def V3(x, y, z):
    return (x, y, z)


def bx_(r, c, h, rr=0.0):
    return S("box", r, c, h, rr)


def el(r, c, h):
    return S("ell", r, c, h)


def cp(r, a, b, ra, rb):
    return S("cap", r, a, b, ra, rb)


# ------------------------------------------------------------------------------------------- icons

def i_bag():
    return [cp("GoldDark", (-0.45, -0.32, 1.95), (-0.2, -0.32, 2.35), 0.09, 0.09),        # handle
            cp("GoldDark", (-0.2, -0.32, 2.35), (0.2, -0.32, 2.35), 0.09, 0.09),
            cp("GoldDark", (0.2, -0.32, 2.35), (0.45, -0.32, 1.95), 0.09, 0.09),
            bx_("Gold", (0, -0.5, 1.45), (0.22, 0.06, 0.16)),                                     # clasp
            bx_("GreenDark", (0, 0, 1.6), (0.95, 0.47, 0.12)),                                    # band
            bx_("Green", (0, 0, 1.0), (0.9, 0.45, 0.95), 0.12)]


def i_gift():
    return [el("Gold", (-0.3, 0, 2.15), (0.32, 0.14, 0.22)), el("Gold", (0.3, 0, 2.15), (0.32, 0.14, 0.22)),   # bow
            bx_("Gold", (0, 0, 1.0), (0.16, 0.86, 0.96)), bx_("Gold", (0, 0, 1.0), (0.86, 0.16, 0.96)),     # ribbons
            bx_("Gold", (0, 0, 1.92), (0.98, 0.16, 0.08)), bx_("Gold", (0, 0, 1.92), (0.16, 0.98, 0.08)),
            bx_("RedDark", (0, 0, 1.9), (0.96, 0.96, 0.12)),                                       # lid
            bx_("Red", (0, 0, 0.95), (0.85, 0.85, 0.9))]


def i_target():
    sh = [cp("Brown", (0.15, -0.5, 1.15), (0.9, -1.0, 1.75), 0.06, 0.06),                       # arrow
          bx_("Red", (0.95, -1.05, 1.8), (0.12, 0.06, 0.14))]
    for r, col in ((0.22, "Red"), (0.45, "White"), (0.7, "Red"), (0.95, "White")):
        sh.append(el(col, (0, 0, 1.1), (r, 0.16 + (0.95 - r) * 0.02, r)))
    return sh


def i_book():
    # Open-able book seen from the front-top: two blue boards with white pages between (visible on
    # top), a gold star on the cover.
    sh = []
    for k in range(5):
        a = math.radians(90 + k * 72)
        sh.append(cp("Gold", (0.05, -0.36, 1.05), (0.05 + math.cos(a) * 0.38, -0.36, 1.05 + math.sin(a) * 0.38), 0.15, 0.05))
    sh += [bx_("BlueDark", (0, -0.29, 1.0), (0.85, 0.07, 0.95)),                               # front board
           bx_("BlueDark", (0, 0.29, 1.0), (0.85, 0.07, 0.95)),                                # back board
           bx_("BlueDark", (-0.85, 0, 1.0), (0.08, 0.36, 0.95)),                               # spine
           bx_("White", (0.03, 0, 0.98), (0.78, 0.24, 0.93))]                                  # pages (show on top)
    sh[5] = bx_("Blue", (0, -0.29, 1.0), (0.85, 0.07, 0.95))
    return sh


def _star(col, dark, cz=1.1, R=1.0, t=0.18):
    sh = [el(dark, (0, -0.02, cz), (0.32, t + 0.03, 0.32))]
    for k in range(5):
        a = math.radians(90 + k * 72)
        sh.append(cp(col, (0, 0, cz), (math.cos(a) * R, 0, cz + math.sin(a) * R), 0.42, 0.1))
    return sh


def i_star():
    return _star("Gold", "GoldLight")


def i_meteor():
    sh = [bx_("Lava", (0.2, -0.55, 1.1), (0.1, 0.05, 0.3)), bx_("Lava", (-0.2, -0.55, 0.85), (0.25, 0.05, 0.08)),
          bx_("Lava", (0.05, -0.55, 1.35), (0.2, 0.05, 0.07))]
    sh += [cp("Flame", (0.55, 0, 1.45), (1.25, 0, 2.15), 0.42, 0.06), cp("Orange", (0.5, 0.05, 1.5), (1.35, 0.05, 2.35), 0.55, 0.08)]
    sh.append(el("Rock", (0, 0, 1.0), (0.62, 0.55, 0.62)))
    return sh


def i_potion():
    return [bx_("Brown", (0, 0, 2.15), (0.17, 0.17, 0.14)),                                    # cork
            bx_("White", (-0.25, -0.5, 1.1), (0.06, 0.04, 0.2)),                                 # shine
            el("Purple", (0, -0.02, 0.8), (0.58, 0.5, 0.42)),                                      # liquid
            bx_("Glass", (0, 0, 1.85), (0.17, 0.17, 0.25)),                                       # neck
            el("Glass", (0, 0, 1.0), (0.66, 0.58, 0.68))]


def i_gear():
    sh = [el("GreyDark", (0, -0.05, 1.1), (0.25, 0.3, 0.25))]
    for k in range(8):
        a = math.radians(k * 45)
        sh.append(bx_("Blue", (math.cos(a) * 0.82, 0, 1.1 + math.sin(a) * 0.82), (0.16, 0.2, 0.16)))
    sh.append(el("Blue", (0, 0, 1.1), (0.75, 0.22, 0.75)))
    return sh


def i_wrench():
    return [bx_("Ink", (0.62, -0.02, 1.78), (0.1, 0.26, 0.16)),                                # jaw gap
            cp("Grey", (-0.7, 0, 0.35), (0.45, 0, 1.55), 0.14, 0.14),
            el("Grey", (0.6, 0, 1.7), (0.36, 0.22, 0.36)),
            el("GreyDark", (-0.75, 0, 0.3), (0.2, 0.2, 0.2))]


def _bills(dz=0.0):
    sh = []
    for k in range(3):
        z = 0.55 + k * 0.22 + dz
        sh += [bx_("GreenLight", (0, -0.02, z), (0.25, 0.42, 0.1)), bx_("Green" if k % 2 == 0 else "GreenDark", (0, 0, z), (0.85, 0.42, 0.1))]
    return sh


def _coin(x, y, z, r=0.42):
    return [el("GoldDark", (x, y - 0.03, z), (r * 0.55, 0.12, r * 0.55)), el("Gold", (x, y, z), (r, 0.12, r))]


def i_cash():
    return _coin(0.45, -0.45, 1.45) + _bills()


def i_doublecash():
    return _coin(-0.35, -0.5, 1.6, 0.38) + _coin(0.45, -0.5, 1.75, 0.42) + _bills() + _bills(0.66)


def _bolt(x=0.0, s=1.0, col="Yellow", dark="GoldDark"):
    def p(a, b, c):
        return (x + a * s, b, c * s + 0.2)
    return [cp(dark, p(0.35, 0.06, 2.05), p(-0.25, 0.06, 1.1), 0.18 * s, 0.18 * s),
            cp(col, p(0.35, 0, 2.1), p(-0.25, 0, 1.1), 0.2 * s, 0.2 * s),
            cp(col, p(-0.25, 0, 1.1), p(0.35, 0, 1.1), 0.2 * s, 0.2 * s),
            cp(col, p(0.35, 0, 1.1), p(-0.25, 0, 0.1), 0.2 * s, 0.12 * s)]


def i_power():
    return _bolt()


def i_doublepower():
    # ONE bolt on a round blue badge. Never two bolts side by side: a pair of zigzag bolts reads
    # as the "SS" hate symbol and Roblox moderation flagged it (2026-12-03).
    return _bolt(0.0, 0.8) + [el("BlueDark", (0, 0.24, 1.05), (0.95, 0.1, 0.95)), el("Blue", (0, 0.18, 1.05), (0.85, 0.1, 0.85))]


def i_crown():
    sh = [el("Red", (0, -0.4, 0.85), (0.15, 0.08, 0.15)), el("Blue", (-0.55, -0.4, 0.85), (0.12, 0.08, 0.12)),
          el("Blue", (0.55, -0.4, 0.85), (0.12, 0.08, 0.12))]
    for x, h in ((-0.75, 1.75), (0, 2.05), (0.75, 1.75)):
        sh += [el("GoldLight", (x, 0, h + 0.1), (0.13, 0.13, 0.13)), cp("Gold", (x * 0.85, 0, 1.0), (x, 0, h), 0.3, 0.08)]
    sh.append(bx_("Gold", (0, 0, 0.85), (0.9, 0.38, 0.28), 0.06))
    return sh


def i_vault():
    # Safe: a round silver dial with a gold knob and one pointer, a gold lever handle. (No spokes:
    # a cross inside a circle can read as a hate symbol.)
    sh = [bx_("Gold", (0.62, -0.62, 1.05), (0.06, 0.06, 0.28)),                               # handle
          bx_("Ink", (-0.12, -0.64, 1.25), (0.04, 0.04, 0.1)),                                 # pointer
          el("Gold", (-0.12, -0.66, 1.05), (0.12, 0.06, 0.12))]
    sh += [el("Grey", (-0.12, -0.58, 1.05), (0.4, 0.06, 0.4)),
           bx_("GreyDark", (0, 0, 1.05), (0.9, 0.55, 0.95), 0.08)]
    return sh


def i_muscle():
    # A dumbbell (training). Replaces a raised flexed arm/fist, which can carry political meaning.
    return [bx_("GreyDark", (-0.75, 0, 1.0), (0.14, 0.5, 0.5)), bx_("GreyDark", (0.75, 0, 1.0), (0.14, 0.5, 0.5)),
            bx_("Red", (-0.5, 0, 1.0), (0.12, 0.62, 0.62)), bx_("Red", (0.5, 0, 1.0), (0.12, 0.62, 0.62)),
            cp("Grey", (-0.95, 0, 1.0), (0.95, 0, 1.0), 0.1, 0.1)]


def i_weights():
    # The Weights shop track: a white dumbbell, tinted per tier in game (UI.Icon Tint), so one image serves all tiers.
    return [bx_("White", (-0.75, 0, 1.0), (0.14, 0.5, 0.5)), bx_("White", (0.75, 0, 1.0), (0.14, 0.5, 0.5)),
            bx_("White", (-0.5, 0, 1.0), (0.12, 0.62, 0.62)), bx_("White", (0.5, 0, 1.0), (0.12, 0.62, 0.62)),
            cp("Grey", (-0.95, 0, 1.0), (0.95, 0, 1.0), 0.1, 0.1)]


def _old_muscle():
    return [el("Skin", (-0.05, -0.05, 1.35), (0.42, 0.36, 0.36)),                              # bicep
            cp("Skin", (-0.6, 0, 0.75), (0.15, 0, 1.15), 0.3, 0.3),                              # upper arm
            cp("Skin", (0.2, 0, 1.15), (0.55, 0, 1.95), 0.26, 0.24),                              # forearm
            el("Skin", (0.55, 0, 2.05), (0.3, 0.3, 0.28)),                                         # fist
            cp("Red", (-0.75, 0, 0.6), (-0.4, 0, 0.85), 0.36, 0.36)]                              # sleeve


def i_speed():
    sh = [bx_("White", (0.0, -0.4, 0.95), (0.06, 0.04, 0.18)), bx_("White", (0.25, -0.4, 0.88), (0.06, 0.04, 0.18)),
          bx_("Gold", (-0.35, -0.42, 0.85), (0.3, 0.04, 0.06))]
    for k, (l, ang) in enumerate(((0.75, 35), (0.6, 12), (0.45, -10))):                         # wing
        a = math.radians(ang)
        sh.append(cp("Gold", (-0.55, -0.1, 1.3), (-0.55 - math.cos(a) * l, -0.1, 1.3 + math.sin(a) * l), 0.14, 0.07))
    sh += [bx_("White", (0.05, 0, 0.4), (0.95, 0.4, 0.12)),                                    # sole
           el("Red", (0.45, 0, 0.75), (0.5, 0.38, 0.32)),
           bx_("Red", (-0.35, 0, 0.95), (0.42, 0.37, 0.45), 0.1)]
    for k, z in enumerate((0.55, 0.85, 1.15)):
        sh.append(bx_("Blue", (-1.25 - k * 0.1, 0.1, z), (0.25, 0.04, 0.05)))
    return sh


def i_park():
    sh = [el("Leaf", (0.35, 0, 1.75), (0.5, 0.45, 0.45)), bx_("BrownDark", (0.35, 0, 1.1), (0.1, 0.1, 0.4))]
    for x in (-0.8, -0.3, 0.2, 0.7):
        sh.append(bx_("Brown", (x, -0.45, 0.65), (0.07, 0.07, 0.35)))
    sh += [bx_("Brown", (0, -0.45, 0.8), (0.88, 0.05, 0.05)), bx_("Brown", (0, -0.45, 0.55), (0.88, 0.05, 0.05)),
           bx_("Green", (0, 0, 0.18), (1.0, 0.6, 0.15))]
    return sh


def i_news():
    # Megaphone: orange horn flaring to the right, white rim, handle, sound-wave blocks.
    sh = [bx_("White", (1.15, 0, 1.35), (0.06, 0.3, 0.55)), bx_("White", (1.45, 0, 1.35), (0.06, 0.24, 0.35))]   # waves
    sh += [el("White", (0.55, 0, 1.25), (0.12, 0.62, 0.62)),                                    # rim
           cp("Orange", (-0.55, 0, 1.25), (0.5, 0, 1.25), 0.22, 0.6),                          # horn
           bx_("OrangeDark", (-0.25, 0, 0.75), (0.1, 0.12, 0.3)),                               # handle
           bx_("Ink", (-0.75, 0, 1.25), (0.15, 0.2, 0.2))]
    return sh


def i_evolve():
    # Up arrow growing out of 3 eggs: merge 3 into 1 bigger.
    sh = []
    for x in (-0.6, 0.0, 0.6):
        sh += [bx_("GreenDark", (x + 0.1, -0.25, 0.42), (0.06, 0.04, 0.06)), el("White", (x, 0, 0.4), (0.24, 0.24, 0.32))]
    sh += [cp("Purple", (0, 0, 2.15), (-0.6, 0, 1.45), 0.18, 0.18), cp("Purple", (0, 0, 2.15), (0.6, 0, 1.45), 0.18, 0.18),
           cp("Purple", (0, 0, 0.85), (0, 0, 2.05), 0.22, 0.22)]
    sh += [bx_("Yellow", (-0.75, 0, 2.0), (0.06, 0.06, 0.14)), bx_("Yellow", (-0.75, 0, 2.0), (0.14, 0.06, 0.06)),
           bx_("Yellow", (0.8, 0, 1.0), (0.05, 0.05, 0.11)), bx_("Yellow", (0.8, 0, 1.0), (0.11, 0.05, 0.05))]
    return sh


ICONS = {"Bag": i_bag, "Gift": i_gift, "Target": i_target, "Book": i_book, "Star": i_star, "Meteor": i_meteor,
         "Potion": i_potion, "Gear": i_gear, "Wrench": i_wrench, "Cash": i_cash, "DoubleCash": i_doublecash,
         "Power": i_power, "DoublePower": i_doublepower, "Crown": i_crown, "Vault": i_vault, "Muscle": i_muscle,
         "Speed": i_speed, "Park": i_park, "News": i_news, "Evolve": i_evolve, "Weights": i_weights}


# per-icon camera (the book is seen from the right so its white page edge shows)
ICON_VIEWS = {"Book": (0.75, -1.0, 0.35)}


def build_icons(names=None):
    out = {}
    for n in names or ICONS:
        _sculpt_item("Icon_" + n, ICONS[n](), ICON_CELL)
        out[n] = "VX_Icon_" + n
    return out


def render_icons(names=None, size=512):
    os.makedirs(ICON_OUT, exist_ok=True)
    paths = []
    for n in names or ICONS:
        paths.append(item_icon("Icon_" + n, os.path.join(ICON_OUT, "Icon_%s.png" % n), size=size, view=ICON_VIEWS.get(n, (-0.35, -1.0, 0.3))))
    return paths
