"""
SlingshotForDinosaurs: the 30 stud-voxel dinos, built from body plans (voxel_sculpt.S shapes).

Design rules (what makes them work in the category look and for players):
  - Silhouette first: each species' signature feature (frill, plates, sail, crest, neck, horns,
    wings) is exaggerated ~1.3x so it reads from the rim and in a tiny Index card.
  - Real anatomy: legs bend the right way, tails balance heads, quadrupeds stand on pillars.
  - Faces with character: big readable eyes with a dark brow line; hunters show teeth, plant
    eaters get bills and beaks with a friendlier look.
  - Strong two/three-colour schemes (body, belly, markings) so every area's trio contrasts.
  - Same rig as before: Head / Jaw / Tail pieces with Joint markers, LegL/LegR or LegFL/FR/BL/BR.
All face -Y, feet on z = 0. Units are arbitrary: the game rescales to each species' height.
"""

import math

from mathutils import Vector

V = Vector


def _add(a, b, k=1.0):
    return tuple(a[i] + b[i] * k for i in range(3))


# ======================================================================= theropods & ornithopods

def biped(**k):
    """Two-legged plan (hunters, raptors, duck-bills, ostrich dinos). Returns (shapes, joints)."""
    g = lambda n, d: k.get(n, d)
    hip = g("hip", 3.9)          # hip height
    w = g("w", 1.0)              # body width
    bl = g("body", 1.0)          # body length
    ch = g("chest", 1.0)         # chest depth
    nl = g("neck", 1.0)          # neck length
    nr = g("neck_rise", 0.75)    # neck rise per unit length
    H = g("head", 1.0)           # head scale
    sn = g("snout", 1.0)         # snout length
    hh = g("head_h", 1.0)        # head height
    jo = g("jaw", 0.55)          # jaw open 0..1
    tl = g("tail", 1.0)
    tr = g("tail_rise", 0.0)
    lb = g("legs", 1.0)          # leg bulk
    arms = g("arms", "tiny")
    feats = set(g("feats", ()))
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    f = hip / 3.9
    sh = []
    S_ = S
    # ---- body
    sh += [S_("ell", B, (0, 0.4 * bl, hip - 0.15), (1.3 * w, 2.4 * bl, 1.3 * ch)),
           S_("ell", B, (0, -1.4 * bl, hip - 0.55 * ch), (1.2 * w, 1.4 * bl, 1.35 * ch)),
           S_("ell", B, (0, 1.6 * bl, hip + 0.05), (1.15 * w, 1.3 * bl, 1.1))]
    n0 = (0, -2.1 * bl, hip - 0.2)
    n1 = _add(n0, (0, -0.9 * nl, 0.75 * nl * nr / 0.75))
    sh.append(S_("cap", B, n0, n1, 1.05 * w * min(1, 0.6 + 0.4 * H), 0.92 * min(1, 0.55 + 0.45 * H)))
    if nl > 1.3:   # long necks get a middle bulge so they stay smooth
        sh.append(S_("cap", B, n0, _add(n0, (0, -0.45 * nl, 0.38 * nl * nr / 0.75)), 0.95 * w, 0.8))
    # ---- head (anchor A = centre of the back of the skull)
    A = _add(n1, (0, -0.65 * H, 0.4 * H))

    def at(off, kx=1.0, ky=1.0, kz=1.0):
        return _add(A, (off[0] * H * kx, off[1] * H * ky, off[2] * H * kz))

    def hv(v, ky=1.0, kz=1.0):
        return (v[0] * H, v[1] * H * ky, v[2] * H * kz)

    sh += [S_("box", B, at((0, 0, 0)), hv((1.0, 0.7, 0.72), kz=hh), 0.3 * H, group=G),
           S_("box", B, at((0, -1.1 * sn, -0.1)), hv((0.82, 0.85 * sn, 0.58), kz=hh), 0.25 * H, group=G)]
    if g("bill", False):
        sh += [S_("box", B, at((0, -1.9 * sn, -0.3)), hv((0.7, 0.5 * sn, 0.4)), 0.2 * H, group=G),
               S_("box", "Belly", at((0, -2.45 * sn, -0.5)), hv((0.85, 0.55, 0.22)), 0.15 * H, group=G)]   # duck bill
    elif g("beak", False):
        sh += [S_("cap", "Belly", at((0, -1.7 * sn, -0.35)), at((0, -2.7 * sn, -0.55)), 0.42 * H, 0.12 * H, group=G)]
    else:
        sh += [S_("box", B, at((0, -2.2 * sn, -0.25)), hv((0.66, 0.5 * sn, 0.45), kz=hh), 0.22 * H, group=G),
               S_("box", B, at((0, -1.25 * sn, -0.58)), hv((0.74, 1.4 * sn, 0.16)), 0.08 * H, group=G),
               S_("box", "Accent", at((0.42, -2.4 * sn, 0.0)), hv((0.08, 0.1, 0.08)), mirror=True, group=G)]
    # eyes: big and readable, with a brow line (angrier on hunters)
    ex = 0.97
    sh += [S_("box", "EyeWhite", at((ex, -0.35, 0.22)), hv((0.09, 0.32, 0.28)), mirror=True, group=G),
           S_("box", "Pupil", at((ex + 0.05, -0.45, 0.2)), hv((0.06, 0.14, 0.18)), mirror=True, group=G),
           S_("box", "Accent", at((ex, -0.33, 0.55)), hv((0.1, 0.38, 0.08)), mirror=True, group=G)]
    if not g("bill", False) and not g("beak", False):
        sh.append(S_("box", "Accent", at((0, -0.95 * sn, 0.55)), hv((0.5, 1.2 * sn, 0.12)), 0.06 * H, group=G))
    # mouth + teeth
    if g("teeth", True) and not g("bill", False):
        sh.append(S_("box", "Mouth", at((0, -1.1 * sn, -0.85)), hv((0.6, 1.25 * sn, 0.22)), 0.1 * H, group=G))
        nt = max(3, int(7 * sn))
        for i in range(nt):
            y = -0.2 - i * 0.33 * sn * 7 / nt
            sh.append(S_("cap", "EyeWhite", at((0.62 - i * 0.02, y, -0.7)), at((0.6 - i * 0.02, y, -1.15)), 0.13 * H, 0.04 * H, mirror=True, group=G))
    # jaw
    jd = -1.0 - 1.3 * jo
    jl = 2.05 * sn if not g("bill", False) else 2.3 * sn
    sh.append(S_("cap", B, at((0, 0.1, -1.0)), at((0, -jl, jd)), 0.62 * H, 0.42 * H, group=J))
    if g("bill", False):
        sh.append(S_("box", "Belly", at((0, -jl - 0.1, jd - 0.05)), hv((0.75, 0.45, 0.16)), 0.1 * H, group=J))
    if g("teeth", True) and not g("bill", False) and jo > 0.15:
        sh.append(S_("cap", "Mouth", at((0, -0.05, -0.73)), at((0, -jl + 0.25, jd + 0.55)), 0.42 * H, 0.3 * H, group=J))
        for i in range(max(3, int(6 * sn))):
            t = (i + 0.5) / max(3, int(6 * sn))
            p = V(at((0.5, 0.1 + (-jl - 0.1) * t, -1.0 + (jd + 1.0) * t)))
            sh.append(S_("cap", "EyeWhite", tuple(p), tuple(p + V((0, -0.03, 0.42 * H))), 0.11 * H, 0.035 * H, mirror=True, group=J))
    joints = {"Head": n1, "Jaw": at((0, 0.1, -0.95)), "Tail": (0, 2.4 * bl, hip + 0.05)}
    # ---- head features
    if "double_crest" in feats:
        for sx in (-0.35, 0.35):
            sh.append(S_("box", "Accent", at((sx, -1.0, 0.95)), hv((0.09, 1.05, 0.42)), 0.08 * H, group=G))
    if "frill" in feats:
        sh.append(S_("ell", "Accent", at((0, 0.75, -0.3)), hv((2.0, 0.14, 1.6)), group=G))
        sh.append(S_("ell", "Belly", at((0, 0.85, -0.3)), hv((1.5, 0.12, 1.2)), paint=True, group=G))
    if "fan_crest" in feats:
        for i, x in enumerate((-0.6, -0.3, 0.0, 0.3, 0.6)):
            sh.append(S_("box", "Accent", at((x, -0.6, 0.95 + 0.6 - abs(x) * 0.8)), hv((0.14, 0.16, 0.7 - abs(x) * 0.4)), group=G))
    if "brow_horns" in feats:
        sh.append(S_("cap", "Accent", at((0.62, -0.35, 0.6)), at((0.62, -0.25, 1.1)), 0.24 * H, 0.06 * H, mirror=True, group=G))
    if "bull_horns" in feats:
        sh.append(S_("cap", "Accent", at((0.62, -0.1, 0.55)), at((1.45, 0.05, 1.15)), 0.26 * H, 0.08 * H, mirror=True, group=G))
    if "snout_ridge" in feats:
        sh.append(S_("box", "Accent", at((0, -1.4 * sn, 0.62)), hv((0.18, 0.8 * sn, 0.16)), group=G))
    if "tube_crest" in feats:
        sh.append(S_("cap", "Accent", at((0, -0.3, 0.5)), at((0, 2.8, 1.9)), 0.42 * H, 0.36 * H, group=G))   # big readable tube
    if "helmet" in feats:
        sh.append(S_("ell", "Accent", at((0, -0.3, 0.95)), hv((0.32, 0.95, 0.8)), group=G))
    if "dome" in feats:
        sh.append(S_("ell", "Accent", at((0, 0.0, 0.55)), hv((1.12, 0.98, 0.85)), group=G))
        for i in range(8):
            a = i * math.pi / 4
            sh.append(S_("box", "Belly", at((math.cos(a) * 1.05, math.sin(a) * 0.9, 0.1)), hv((0.14, 0.14, 0.14)), group=G))
    if "head_tuft" in feats:
        for x, h in ((-0.25, 0.7), (0.0, 0.95), (0.25, 0.7)):
            sh.append(S_("cap", "Accent", at((x, 0.1, 0.6)), at((x * 1.3, 0.7, 0.6 + h)), 0.16 * H, 0.06 * H, group=G))
    # ---- arms
    if arms == "tiny":
        sh += [S_("cap", B, (0.9 * w, -1.9 * bl, hip - 0.8), (1.05 * w, -2.45 * bl, hip - 1.15), 0.24, 0.18, mirror=True)]
        for cz in (-0.05, 0.15):
            sh.append(S_("cap", "Accent", (1.05 * w, -2.55 * bl, hip - 1.15 + cz), (1.05 * w, -2.8 * bl, hip - 1.25 + cz), 0.07, 0.03, mirror=True))
    elif arms in ("normal", "long", "scythe", "thumb", "spike"):
        L = {"normal": 1.0, "long": 1.5, "scythe": 1.5, "thumb": 1.15, "spike": 1.1}[arms]
        s0 = (0.95 * w, -1.9 * bl, hip - 0.55)
        e0 = _add(s0, (0.15, -0.55 * L, -0.55 * L))
        h0 = _add(e0, (0.05, -0.5 * L, 0.05))
        sh += [S_("cap", B, s0, e0, 0.32, 0.24, mirror=True), S_("cap", B, e0, h0, 0.24, 0.2, mirror=True)]
        if arms == "scythe":
            for dz in (-0.18, 0.0, 0.18):
                sh.append(S_("cap", "Accent", _add(h0, (0, 0, dz)), _add(h0, (0.05, -1.9, dz - 0.5)), 0.15, 0.04, mirror=True))
        elif arms == "thumb":
            sh.append(S_("cap", "Accent", h0, _add(h0, (0.05, -0.75, 0.2)), 0.14, 0.04, mirror=True))
        elif arms == "spike":
            sh.append(S_("cap", "Accent", h0, _add(h0, (0.1, -0.1, 0.6)), 0.15, 0.04, mirror=True))
        else:
            for dz in (-0.1, 0.1):
                sh.append(S_("cap", "Accent", _add(h0, (0, -0.1, dz)), _add(h0, (0, -0.35, dz - 0.12)), 0.08, 0.03, mirror=True))
    elif arms == "wings":
        s0 = (0.95 * w, -1.7 * bl, hip - 0.4)
        e0 = _add(s0, (1.0, -0.4, 0.1))
        h0 = _add(e0, (1.0, 0.2, 0.0))
        sh += [S_("cap", B, s0, e0, 0.3, 0.22, mirror=True), S_("cap", B, e0, h0, 0.22, 0.16, mirror=True)]
        for i in range(5):                                       # feather fan under the arm
            p = V(s0).lerp(V(h0), 0.2 + 0.2 * i)
            sh.append(S_("box", "Accent", tuple(p + V((0, 0.55, -0.55 - 0.05 * i))), (0.2, 0.55, 0.6 + 0.08 * i), 0.08, mirror=True))
    # ---- legs (thigh, shin angled back, metatarsus forward, 3-toed foot), mid stride
    for sx, dy in ((-1, -0.75), (1, 0.75)):
        leg = "LegL" if sx < 0 else "LegR"
        x = sx * 1.05 * w
        sh += [S_("ell", leg, (x, 0.9 * bl + dy * 0.35, hip - 0.75 * f), (0.72 * lb, 1.15 * lb, 1.3 * f * lb)),
               S_("cap", leg, (x, 0.3 + dy * 0.6, 2.2 * f), (x, 1.15 + dy, 1.0 * f), 0.6 * lb, 0.4 * lb),
               S_("cap", leg, (x, 1.15 + dy, 1.0 * f), (x, 0.75 + dy, 0.3), 0.36 * lb, 0.32 * lb),
               S_("box", leg, (x, 0.2 + dy, 0.2), (0.48 * lb, 0.6, 0.2), 0.1)]
        for cx in (-0.3, 0.0, 0.3):
            sh.append(S_("box", leg, (x + cx * lb, -0.35 + dy, 0.17), (0.12, 0.25, 0.17), 0.05))
            sh.append(S_("cap", "Accent", (x + cx * lb, -0.6 + dy, 0.2), (x + cx * lb, -0.82 + dy, 0.08), 0.1, 0.04))
        if "sickle" in feats:   # raptor's raised killing claw
            sh.append(S_("cap", "Accent", (x - sx * 0.3, -0.2 + dy, 0.35), (x - sx * 0.3, -0.55 + dy, 0.95), 0.12, 0.04))
    # ---- tail
    t0 = (0, 2.5 * bl, hip + 0.05)
    t1 = _add(t0, (0, 2.5 * tl, 0.1 + tr * 0.4))
    t2 = _add(t1, (0, 2.5 * tl, -0.2 + tr * 0.4))
    t3 = _add(t2, (0, 1.7 * tl, -0.35 + tr * 0.3))
    sh += [S_("cap", B, t0, t1, 1.05 * w, 0.72 * w, group=T),
           S_("cap", B, t1, t2, 0.72 * w, 0.38 * w, group=T),
           S_("cap", B, t2, t3, 0.38 * w, 0.12, group=T)]
    if "tail_fan" in feats:   # feathered tail tip
        for x in (-0.45, 0.0, 0.45):
            sh.append(S_("box", "Accent", _add(t3, (x, 0.3, 0.05)), (0.22, 0.75, 0.08), 0.05, group=T))
    # ---- back features
    if "sail" in feats:
        sz = g("sail_h", 2.2)
        sh.append(S_("ell", "Accent", (0, 0.5 * bl, hip + 0.7 + sz * 0.5), (0.24, 3.1 * bl, sz)))   # long low arch along the back
        sh.append(S_("ell", B, (0, 0.4 * bl, hip + 0.4 + sz * 0.3), (0.3, 2.3 * bl, sz * 0.55), paint=True))
    if "back_spikes" in feats:
        for i, y in enumerate((-1.8, -0.9, 0.0, 0.9, 1.8)):
            sh.append(S_("cap", "Accent", (0, y * bl, hip + 1.0), (0, y * bl + 0.25, hip + 1.65 - abs(y) * 0.1), 0.28, 0.06))
        for i, y in enumerate((0.8, 1.9, 3.0)):
            sh.append(S_("cap", "Accent", _add(t0, (0, 2.5 * tl * y / 3, 0.75 - 0.15 * i)), _add(t0, (0, 2.5 * tl * y / 3 + 0.2, 1.25 - 0.2 * i)), 0.22, 0.05, group=T))
    if "feathers" in feats:   # fluffy feather mane down the neck and back
        for i in range(2, 7):          # start below the head so small heads stay visible
            p = V(n1).lerp(V(t0), i / 6.0)
            sh.append(S_("box", "Accent", tuple(p + V((0, 0, 0.95))), (0.45, 0.4, 0.35), 0.12))
    # ---- paint: belly / throat, then markings
    sh += [S_("ell", "Belly", (0, -1.0 * bl, hip - 1.35 * ch), (1.4 * w, 2.9 * bl, 1.0 * ch), paint=True),
           S_("ell", "Belly", _add(n0, (0, -0.4, -0.25)), (1.1 * w, 0.95, 0.6), paint=True),
           S_("cap", "Belly", _add(t0, (0, 0.1, -0.95 * w)), _add(t2, (0, 0, -0.55 * w)), 0.62 * w, 0.18, paint=True, group=T)]
    mk = g("marks", "stripes")
    if mk == "stripes":
        ys = [y * bl for y in (-1.8, -0.8, 0.2, 1.2)] + [t0[1] + 2.5 * tl * k for k in (0.15, 0.6, 1.05, 1.5, 1.9)]
        for y in ys:
            gr = T if y > t0[1] else ""
            sh.append(S_("box", "Accent", (0, y, hip + 1.5), (1.8 * w, 0.2, 1.1), paint=True, group=gr))
    elif mk == "spots":
        import random
        rnd = random.Random(int(hip * 100 + bl * 10))
        for _ in range(16):
            y = rnd.uniform(-2.2 * bl, 2.6 * bl)
            sh.append(S_("ell", "Accent", (rnd.choice((-1, 1)) * rnd.uniform(0.7, 1.3) * w, y, hip + rnd.uniform(-0.2, 1.1)), (0.42, 0.42, 0.42), paint=True))
    elif mk == "saddle":
        sh.append(S_("ell", "Accent", (0, 0.4 * bl, hip + 1.2), (1.6 * w, 2.6 * bl, 0.7), paint=True))
    return sh, joints


# ======================================================================= four-legged plans

def quad(**k):
    """Four-legged plan: ceratopsians, stegosaurs, ankylosaurs, sauropods (by `kind`)."""
    g = lambda n, d: k.get(n, d)
    kind = g("kind", "cera")
    hb = g("hip", 3.6)                 # body centre height
    w = g("w", 1.5)
    bl = g("body", 1.0)
    fl = g("front", 1.0)               # front leg length factor (Brachio > 1)
    tl = g("tail", 1.0)
    H = g("head", 1.0)
    feats = set(g("feats", ()))
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    sh = []
    # body: a big barrel, higher at the hips (or shoulders for Brachio)
    sh += [S("ell", B, (0, 0.2 * bl, hb), (1.25 * w, 2.7 * bl, 1.55)),
           S("ell", B, (0, -1.6 * bl, hb - 0.1 + 0.6 * (fl - 1)), (1.15 * w, 1.4 * bl, 1.4)),
           S("ell", B, (0, 1.7 * bl, hb + 0.2), (1.15 * w, 1.4 * bl, 1.35))]
    # legs: pillars with toe blocks
    lt = hb - 0.6
    for name, sx, y, L in (("LegFL", -1, -1.7 * bl, fl), ("LegFR", 1, -1.7 * bl, fl), ("LegBL", -1, 1.7 * bl, 1.0), ("LegBR", 1, 1.7 * bl, 1.0)):
        x = sx * 0.95 * w
        top = lt + 0.5 * (L - 1) * hb
        sh += [S("ell", name, (x, y, top), (0.62, 0.85, 0.9)),
               S("cap", name, (x, y, top - 0.3), (x, y - 0.1, 0.5), 0.52, 0.48),
               S("box", name, (x, y - 0.25, 0.25), (0.55, 0.65, 0.25), 0.1)]
        for cx in (-0.28, 0.0, 0.28):
            sh.append(S("box", "Belly", (x + cx, y - 0.85, 0.15), (0.11, 0.1, 0.15), 0.04))
    t0 = (0, 2.9 * bl, hb + 0.2)
    if kind == "sauro":
        # long neck to a small head; Brachio: neck nearly upright; Diplo: long and level
        style = g("style", "up")
        if style == "up":
            pts = [(0, -2.6 * bl, hb + 0.6), (0, -3.6 * bl, hb + 3.0), (0, -4.2 * bl, hb + 5.6), (0, -4.6 * bl, hb + 7.6)]
        else:
            pts = [(0, -2.6 * bl, hb + 0.3), (0, -4.4 * bl, hb + 1.2), (0, -6.2 * bl, hb + 2.0), (0, -7.6 * bl, hb + 2.6)]
        rads = [1.05, 0.85, 0.7, 0.6]
        for a, b, ra, rb in zip(pts, pts[1:], rads, rads[1:]):
            sh.append(S("cap", B, a, b, ra, rb))
        n1 = pts[-1]
        A = _add(n1, (0, -0.55 * H, 0.2 * H))
        sh += [S("box", B, A, (0.62 * H, 0.75 * H, 0.55 * H), 0.25 * H, group=G),
               S("box", B, _add(A, (0, -0.85 * H, -0.12 * H)), (0.52 * H, 0.45 * H, 0.38 * H), 0.2 * H, group=G)]
        if "nasal" in feats:
            sh.append(S("ell", "Accent", _add(A, (0, -0.25 * H, 0.6 * H)), (0.45 * H, 0.55 * H, 0.42 * H), group=G))
        sh.append(S("cap", B, _add(A, (0, 0.0, -0.55 * H)), _add(A, (0, -1.15 * H, -0.65 * H)), 0.4 * H, 0.3 * H, group=J))
        if "neck_spines" in feats:
            for a, b in zip(pts, pts[1:]):
                for t in (0.25, 0.75):
                    p = V(a).lerp(V(b), t)
                    sh.append(S("cap", "Accent", tuple(p + V((0.25, 0.1, 0.5))), tuple(p + V((0.45, 0.4, 2.0))), 0.13, 0.04, mirror=True))
        # belly paint along the neck underside
        for a, b, ra in zip(pts, pts[1:], rads):
            sh.append(S("cap", "Belly", _add(a, (0, -0.55, -0.3)), _add(b, (0, -0.45, -0.3)), ra * 0.6, ra * 0.5, paint=True))
        tail = [t0, _add(t0, (0, 3.0 * tl, 0.2)), _add(t0, (0, 6.0 * tl, -0.6)), _add(t0, (0, 9.0 * tl, -1.6))]
        trad = [1.05, 0.7, 0.35, 0.1]
    else:
        # short neck, big low head
        n1 = (0, -3.4 * bl, hb + 0.2)
        sh.append(S("cap", B, (0, -2.6 * bl, hb), n1, 1.0, 0.85))
        A = _add(n1, (0, -0.9 * H, 0.0))
        if kind == "cera":
            sh += [S("box", B, A, (0.9 * H, 0.95 * H, 0.8 * H), 0.3 * H, group=G),
                   S("box", B, _add(A, (0, -1.2 * H, -0.2 * H)), (0.65 * H, 0.6 * H, 0.6 * H), 0.25 * H, group=G),
                   S("cap", "Accent", _add(A, (0, -1.7 * H, -0.3 * H)), _add(A, (0, -2.25 * H, -0.65 * H)), 0.42 * H, 0.12 * H, group=G)]   # parrot beak
            fr = g("frill", 1.0)
            sh.append(S("ell", "Accent", _add(A, (0, 0.85 * H, 0.75 * H)), (2.0 * H * fr, 0.22 * H, 1.75 * H * fr), group=G))
            sh.append(S("ell", "Belly", _add(A, (0, 0.95 * H, 0.75 * H)), (1.45 * H * fr, 0.2 * H, 1.25 * H * fr), paint=True, group=G))
            for i in range(9):                                   # frill rim knobs
                a = math.radians(-120 + 30 * i)
                p = _add(A, (math.sin(a) * 2.0 * H * fr, 0.85 * H, 0.75 * H + math.cos(a) * 1.75 * H * fr))
                if "frill_spikes" in feats and 2 <= i <= 6:
                    q = _add(A, (math.sin(a) * 3.3 * H * fr, 1.1 * H, 0.75 * H + math.cos(a) * 2.9 * H * fr))
                    sh.append(S("cap", "EyeWhite", p, q, 0.22 * H, 0.06 * H, group=G))
                else:
                    sh.append(S("box", "Body", p, (0.2 * H, 0.24 * H, 0.2 * H), group=G))
            horns = g("horns", "tri")
            if horns == "tri":
                sh.append(S("cap", "EyeWhite", _add(A, (0.5 * H, -0.45 * H, 0.65 * H)), _add(A, (0.75 * H, -1.9 * H, 1.65 * H)), 0.24 * H, 0.06 * H, mirror=True, group=G))
            if horns in ("tri", "styraco"):
                L = 1.6 if horns == "styraco" else 0.9
                sh.append(S("cap", "EyeWhite", _add(A, (0, -1.35 * H, 0.35 * H)), _add(A, (0, -1.6 * H, (0.35 + L) * H)), 0.24 * H, 0.06 * H, group=G))
            eye = (0.9, -0.45, 0.35)
        else:
            # small low head (stegosaur, ankylosaur)
            sh += [S("box", B, A, (0.7 * H, 0.75 * H, 0.6 * H), 0.25 * H, group=G),
                   S("box", B, _add(A, (0, -0.9 * H, -0.15 * H)), (0.55 * H, 0.5 * H, 0.45 * H), 0.2 * H, group=G),
                   S("box", "Accent", _add(A, (0, -1.3 * H, -0.3 * H)), (0.45 * H, 0.2 * H, 0.25 * H), 0.1 * H, group=G)]
            if kind == "ankylo":
                sh.append(S("cap", "Accent", _add(A, (0.6 * H, 0.3 * H, 0.4 * H)), _add(A, (1.1 * H, 0.8 * H, 0.65 * H)), 0.2 * H, 0.05 * H, mirror=True, group=G))
            eye = (0.7, -0.35, 0.25)
        sh += [S("box", "EyeWhite", _add(A, (eye[0] * H, eye[1] * H, eye[2] * H)), (0.08 * H, 0.24 * H, 0.2 * H), mirror=True, group=G),
               S("box", "Pupil", _add(A, ((eye[0] + 0.05) * H, (eye[1] - 0.08) * H, (eye[2] - 0.02) * H)), (0.06 * H, 0.1 * H, 0.13 * H), mirror=True, group=G),
               S("box", "Accent", _add(A, (eye[0] * H, eye[1] * H, (eye[2] + 0.27) * H)), (0.1 * H, 0.3 * H, 0.07 * H), mirror=True, group=G)]
        sh.append(S("cap", B, _add(A, (0, 0.0, -0.6 * H)), _add(A, (0, -1.6 * H, -0.75 * H)), 0.45 * H, 0.32 * H, group=J))
        tail = [t0, _add(t0, (0, 2.4 * tl, -0.2)), _add(t0, (0, 4.6 * tl, -0.8)), _add(t0, (0, 6.0 * tl, -1.3))]
        trad = [1.0, 0.65, 0.35, 0.15]
    if kind == "sauro":
        eA = A
        sh += [S("box", "EyeWhite", _add(eA, (0.6 * H, -0.3 * H, 0.18 * H)), (0.07 * H, 0.2 * H, 0.17 * H), mirror=True, group=G),
               S("box", "Pupil", _add(eA, (0.64 * H, -0.36 * H, 0.16 * H)), (0.05 * H, 0.09 * H, 0.11 * H), mirror=True, group=G)]
    for a, b, ra, rb in zip(tail, tail[1:], trad, trad[1:]):
        sh.append(S("cap", B, a, b, ra, rb, group=T))
    joints = {"Head": n1, "Jaw": _add(A, (0, 0.0, -0.55 * H)), "Tail": t0}
    # back armour
    if kind == "stego":
        n = g("plates", 7)
        for i in range(n):
            t = i / (n - 1)
            y = -2.4 * bl + t * (2.9 * bl + 2.4 * tl)
            z = hb + 1.3 - 0.9 * abs(t - 0.4) * 1.4
            hgt = (1.6 if not "kentro" in feats or t < 0.45 else 0.0) * (1.0 - 0.6 * abs(t - 0.38))
            side = 0.32 if i % 2 else -0.32
            gr = T if y > t0[1] else ""
            if hgt > 0:
                sh.append(S("ell", "Accent", (side, y, z + hgt * 0.9), (0.2, 0.36 + 0.14 * hgt, hgt), group=gr))   # narrow, so each plate stands apart
            else:
                sh.append(S("cap", "Accent", (side * 2, y, z + 0.4), (side * 5, y + 0.2, z + 2.2), 0.2, 0.05, group=gr))
        tip = tail[-1]
        for sx in (-1, 1):                                       # thagomizer
            for dy in (-0.6, 0.2):
                sh.append(S("cap", "EyeWhite", _add(tip, (0, dy - 0.4, 0.1)), _add(tip, (sx * 1.5, dy - 0.2, 1.0)), 0.26, 0.06, group=T))
        if "kentro" in feats:
            for sx in (-1, 1):
                sh.append(S("cap", "EyeWhite", (sx * 1.2 * w, -1.4 * bl, hb + 0.4), (sx * 2.4 * w, -1.0 * bl, hb + 0.9), 0.18, 0.04))
    if kind == "ankylo":
        sh.append(S("ell", "Accent", (0, 0.2 * bl, hb + 0.45), (1.4 * w, 2.9 * bl, 1.35)))   # armour shell
        for iy in range(-4, 5):
            for ix in (-2, -1, 0, 1, 2):
                if (iy + ix) % 2 == 0:
                    sh.append(S("box", "Belly", (ix * 0.55 * w, iy * 0.62 * bl, hb + 1.72 - abs(ix) * 0.35), (0.18, 0.18, 0.14), 0.05))
        for iy in range(-3, 4):
            for sx in (-1, 1):
                sh.append(S("cap", "EyeWhite", (sx * 1.55 * w, iy * 0.8 * bl, hb + 0.25), (sx * 2.15 * w, iy * 0.8 * bl + 0.15, hb + 0.45), 0.2, 0.05))
        sh.append(S("ell", "Accent", _add(tail[-1], (0, 0.4, 0.0)), (1.0, 0.75, 0.6), group=T))      # tail club
        for i, (a, b) in enumerate(zip(tail[:-1], tail[1:])):
            sh.append(S("box", "Accent", _add(V(a).lerp(V(b), 0.5)[:], (0, 0, trad[i] * 0.7)), (0.2, 0.25, 0.14), group=T))
    # belly paint + markings
    sh.append(S("ell", "Belly", (0, 0.0, hb - 1.15), (1.15 * w, 2.9 * bl, 0.75), paint=True))
    mk = g("marks", None)
    if mk == "spots":
        import random
        rnd = random.Random(int(hb * 100 + bl * 10 + w * 7))
        for _ in range(18):
            sh.append(S("ell", "Accent", (rnd.choice((-1, 1)) * rnd.uniform(0.8, 1.3) * w, rnd.uniform(-2.5, 2.8) * bl, hb + rnd.uniform(-0.3, 1.2)), (0.45, 0.45, 0.45), paint=True))
    elif mk == "stripes":
        for y in (-2.0, -1.0, 0.0, 1.0, 2.0):
            sh.append(S("box", "Accent", (0, y * bl, hb + 1.6), (1.9 * w, 0.22, 1.2), paint=True))
    return sh, joints


# ======================================================================= flyers

def pterosaur(**k):
    g = lambda n, d: k.get(n, d)
    span = g("span", 1.0)
    nl = g("neck", 1.0)
    cr = g("crest", 1.0)
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    hb = 2.6
    sh = [S("ell", B, (0, 0.2, hb), (0.85, 1.5, 0.85)),
          S("ell", B, (0, -0.7, hb + 0.2), (0.8, 0.9, 0.85))]
    n0 = (0, -1.2, hb + 0.4)
    n1 = _add(n0, (0, -0.8 * nl, 1.1 * nl))
    sh.append(S("cap", B, n0, n1, 0.55, 0.45))
    A = _add(n1, (0, -0.35, 0.3))
    sh += [S("box", B, A, (0.55, 0.6, 0.5), 0.2, group="Head"),
           S("cap", "Accent", _add(A, (0, -0.4, 0.05)), _add(A, (0, -3.0, -0.25)), 0.38, 0.06, group="Head"),       # long beak
           S("cap", "Accent", _add(A, (0, 0.2, 0.3)), _add(A, (0, 0.2 + 2.0 * cr, 0.7 + 0.9 * cr)), 0.32, 0.08, group="Head"),   # crest
           S("box", "EyeWhite", _add(A, (0.56, -0.2, 0.12)), (0.07, 0.2, 0.17), mirror=True, group="Head"),
           S("box", "Pupil", _add(A, (0.6, -0.26, 0.1)), (0.05, 0.09, 0.11), mirror=True, group="Head"),
           S("box", "Accent", _add(A, (0.56, -0.2, 0.36)), (0.08, 0.26, 0.06), mirror=True, group="Head")]
    sh.append(S("cap", "Accent", _add(A, (0, -0.3, -0.35)), _add(A, (0, -2.6, -0.5)), 0.28, 0.05, group="Jaw"))
    # wings: arm bones + a broad membrane triangle, spread out
    for sx in (-1, 1):
        s0 = (sx * 0.7, -0.6, hb + 0.4)
        e0 = (sx * 2.4 * span, -0.9, hb + 0.9)
        t0 = (sx * 5.2 * span, -0.6, hb + 0.6)
        sh += [S("cap", B, s0, e0, 0.3, 0.22), S("cap", B, e0, t0, 0.22, 0.08)]
        # membrane: one broad flat ellipse from the body to the wing tip, a lighter band along it
        mid = ((s0[0] + t0[0]) / 2, 0.15, hb + 0.35)
        sh.append(S("ell", B, mid, (abs(t0[0] - s0[0]) / 2 + 0.3, 1.25, 0.16)))
        sh.append(S("ell", "Belly", (mid[0], 0.55, hb + 0.35), (abs(t0[0] - s0[0]) / 2 - 0.4, 0.55, 0.3), paint=True))
        sh.append(S("cap", "Accent", t0, _add(t0, (sx * 0.4, -0.3, -0.2)), 0.1, 0.03))
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        sh += [S("cap", leg, (sx * 0.45, 0.8, hb - 0.5), (sx * 0.5, 0.6, 0.35), 0.24, 0.18),
               S("box", leg, (sx * 0.5, 0.35, 0.15), (0.3, 0.45, 0.15), 0.05)]
    sh.append(S("cap", B, (0, 1.6, hb), (0, 2.4, hb - 0.2), 0.3, 0.08, group="Tail"))
    sh.append(S("ell", "Belly", (0, -0.4, hb - 0.55), (0.7, 1.4, 0.45), paint=True))
    return sh, {"Head": n1, "Jaw": _add(A, (0, -0.3, -0.3)), "Tail": (0, 1.5, hb)}


# ======================================================================= the roster

R = {
    # Jungle
    "Compy": (biped, dict(hip=3.6, w=0.7, body=0.85, neck=1.5, neck_rise=0.9, head=0.95, snout=0.8, jaw=0.35, arms="normal",
                          tail=1.25, tail_rise=0.6, legs=0.75, marks="stripes")),
    "Velociraptor": (biped, dict(hip=3.7, w=0.75, body=0.95, neck=1.3, neck_rise=0.85, head=0.9, snout=1.35, head_h=0.8, jaw=0.5,
                                 arms="normal", tail=1.3, tail_rise=0.8, legs=0.75, feats=("sickle", "head_tuft", "tail_fan", "feathers"), marks="stripes")),
    "Parasaurolophus": (biped, dict(hip=4.2, w=1.05, body=1.0, neck=1.5, neck_rise=1.1, head=0.85, snout=1.0, bill=True, teeth=False,
                                    jaw=0.1, arms="normal", tail=1.05, legs=1.0, feats=("tube_crest",), marks="saddle")),
    # Swamp
    "Dilophosaurus": (biped, dict(hip=3.9, w=0.85, body=0.95, neck=1.3, neck_rise=0.95, head=0.9, snout=1.1, jaw=0.6, arms="normal",
                                  tail=1.15, legs=0.85, feats=("double_crest", "frill"), marks="spots")),
    "Baryonyx": (biped, dict(hip=3.9, w=0.95, body=1.05, neck=1.35, neck_rise=0.7, head=0.95, snout=1.8, head_h=0.75, jaw=0.45,
                             arms="thumb", tail=1.15, legs=0.9, marks="spots")),
    "Spinosaurus": (biped, dict(hip=3.9, w=1.0, body=1.15, neck=1.3, neck_rise=0.8, head=1.0, snout=1.9, head_h=0.75, jaw=0.45,
                                arms="normal", tail=1.25, legs=0.9, feats=("sail",), sail_h=2.6, marks=None)),
    # Tar Pits
    "Pachycephalosaurus": (biped, dict(hip=3.8, w=1.0, body=0.95, neck=1.0, neck_rise=1.0, head=1.05, snout=0.65, teeth=False, beak=True,
                                       jaw=0.05, arms="normal", tail=1.0, legs=0.95, feats=("dome",), marks="stripes")),
    "Ankylosaurus": (quad, dict(kind="ankylo", hip=2.7, w=1.8, body=1.0, tail=1.1, head=0.95)),
    "Triceratops": (quad, dict(kind="cera", hip=3.5, w=1.55, body=1.05, tail=0.85, head=1.15, horns="tri", frill=1.0)),
    # Badlands
    "Protoceratops": (quad, dict(kind="cera", hip=3.2, w=1.35, body=0.9, tail=0.85, head=1.15, horns="none", frill=0.75, marks="spots")),
    "Gallimimus": (biped, dict(hip=5.0, w=0.75, body=0.85, neck=2.2, neck_rise=1.25, head=0.85, snout=0.9, teeth=False, beak=True,
                               jaw=0.05, arms="normal", tail=1.15, legs=0.8, feats=("feathers",), marks="stripes")),
    "Stegosaurus": (quad, dict(kind="stego", hip=3.6, w=1.4, body=1.1, tail=1.15, head=0.8, plates=9)),
    # Coral Coast
    "Iguanodon": (biped, dict(hip=4.2, w=1.1, body=1.05, neck=1.3, neck_rise=1.0, head=0.9, snout=1.05, teeth=False, beak=True,
                              jaw=0.05, arms="spike", tail=1.05, legs=1.05, marks="stripes")),
    "Corythosaurus": (biped, dict(hip=4.2, w=1.05, body=1.0, neck=1.45, neck_rise=1.1, head=0.85, snout=0.95, bill=True, teeth=False,
                                  jaw=0.1, arms="normal", tail=1.05, legs=1.0, feats=("helmet",), marks="spots")),
    "Ouranosaurus": (biped, dict(hip=4.1, w=1.0, body=1.05, neck=1.35, neck_rise=1.0, head=0.85, snout=1.0, bill=True, teeth=False,
                                 jaw=0.1, arms="normal", tail=1.05, legs=1.0, feats=("sail",), sail_h=1.6, marks=None)),
    # Ice Age
    "Cryolophosaurus": (biped, dict(hip=3.9, w=0.95, body=1.0, neck=1.2, neck_rise=0.85, head=1.0, snout=1.15, jaw=0.55,
                                    arms="normal", tail=1.15, legs=0.95, feats=("fan_crest",), marks="stripes")),
    "Therizinosaurus": (biped, dict(hip=4.4, w=1.2, body=0.95, chest=1.15, neck=2.0, neck_rise=1.25, head=0.8, snout=0.8, teeth=False, beak=True,
                                    jaw=0.05, arms="scythe", tail=0.85, legs=1.05, feats=("feathers",), marks=None)),
    "Brachiosaurus": (quad, dict(kind="sauro", style="up", hip=4.6, w=1.4, body=1.05, front=1.35, tail=0.9, head=1.0, feats=("nasal",), marks="spots")),
    # Redwood
    "Allosaurus": (biped, dict(hip=3.9, w=0.95, body=1.0, neck=1.15, neck_rise=0.8, head=1.0, snout=1.25, jaw=0.6, arms="normal",
                               tail=1.15, legs=0.95, feats=("brow_horns", "snout_ridge"), marks="stripes")),
    "Styracosaurus": (quad, dict(kind="cera", hip=3.5, w=1.5, body=1.0, tail=0.85, head=1.15, horns="styraco", frill=1.0, feats=("frill_spikes",))),
    "Diplodocus": (quad, dict(kind="sauro", style="long", hip=4.0, w=1.3, body=1.0, front=0.95, tail=1.5, head=0.9, marks="stripes")),
    # Crystal Caves
    "Microraptor": (biped, dict(hip=3.4, w=0.65, body=0.85, neck=1.3, neck_rise=0.9, head=0.9, snout=1.1, jaw=0.4, arms="wings",
                                tail=1.4, tail_rise=0.6, legs=0.7, feats=("head_tuft", "tail_fan", "feathers"), marks="stripes")),
    "Kentrosaurus": (quad, dict(kind="stego", hip=3.3, w=1.3, body=1.0, tail=1.15, head=0.8, plates=9, feats=("kentro",))),
    "Amargasaurus": (quad, dict(kind="sauro", style="long", hip=3.8, w=1.25, body=0.95, front=1.0, tail=1.2, head=0.95, feats=("neck_spines",))),
    # Volcano
    "Carnotaurus": (biped, dict(hip=3.9, w=0.95, body=1.0, neck=1.05, neck_rise=0.8, head=1.05, snout=0.75, head_h=1.15, jaw=0.6,
                                arms="tiny", tail=1.15, legs=1.0, feats=("bull_horns",), marks="spots")),
    "Giganotosaurus": (biped, dict(hip=4.0, w=1.05, body=1.1, neck=1.05, neck_rise=0.75, head=1.1, snout=1.25, head_h=0.9, jaw=0.6,
                                   arms="normal", tail=1.2, legs=1.05, feats=("back_spikes", "brow_horns"), marks="stripes")),
    "TRex": (biped, dict(feats=(), marks="stripes")),
    # Sky Islands
    "Pteranodon": (pterosaur, dict(span=1.0, neck=0.9, crest=1.1)),
    "Archaeopteryx": (biped, dict(hip=3.4, w=0.7, body=0.85, neck=1.2, neck_rise=0.9, head=0.9, snout=0.8, jaw=0.25, arms="wings",
                                  tail=1.35, tail_rise=0.3, legs=0.7, feats=("tail_fan", "feathers", "head_tuft"), marks=None)),
    "Quetzalcoatlus": (pterosaur, dict(span=1.3, neck=2.0, crest=0.6)),
}

# Strong, game-readable colour schemes (Body, Belly, Accent). Each area's trio contrasts.
PAL = {
    "Compy": ("F7D44A", "FFF6D0", "E0722A"), "Velociraptor": ("8E5BD9", "F1E6FF", "2E1A4D"), "Parasaurolophus": ("3FB8B0", "EAF7EE", "E8542F"),
    "Dilophosaurus": ("A9C93E", "F5F1C4", "E64A8B"), "Baryonyx": ("4E8F6A", "E8E3C4", "214A32"), "Spinosaurus": ("3F7FA0", "DDEBE3", "F0A030"),
    "Pachycephalosaurus": ("B87A48", "F2DCBF", "5C3A22"), "Ankylosaurus": ("8A6E4A", "E8D9B5", "3E2E1E"), "Triceratops": ("5E8FD0", "E6EEF8", "F5C542"),
    "Protoceratops": ("E0A060", "F9E8CE", "E8542F"), "Gallimimus": ("F0C24E", "FFF6D8", "C0611C"), "Stegosaurus": ("7FB04E", "EDF3D2", "E8633A"),
    "Iguanodon": ("5AA6D2", "E8F5FB", "F2D65E"), "Corythosaurus": ("F2826A", "FFEADF", "2FBFB2"), "Ouranosaurus": ("2EBBA6", "E2FAF5", "FF6FB0"),
    "Cryolophosaurus": ("E8F0F8", "FFFFFF", "2F86E0"), "Therizinosaurus": ("D9A45F", "FFF0D9", "8C4F2B"), "Brachiosaurus": ("5EB4E0", "EEF8FC", "2D6A8C"),
    "Allosaurus": ("B0562C", "F4DCC6", "3B2414"), "Styracosaurus": ("6E9A3A", "EAF1D4", "D94A2B"), "Diplodocus": ("E3A35C", "FCEED6", "7B4FA8"),
    "Microraptor": ("3A3F80", "BCC6FF", "45E0FF"), "Kentrosaurus": ("7A5CC9", "E8E0FF", "FF5ED1"), "Amargasaurus": ("44AAA2", "DDF5F2", "C27BFF"),
    "Carnotaurus": ("C2402C", "F4CCAA", "2A1A16"), "Giganotosaurus": ("6E5C50", "E4CCB0", "FF6A1A"), "TRex": ("C97A36", "F8E7BF", "5A3216"),
    "Pteranodon": ("F2A65A", "FFF2E2", "D94F70"), "Archaeopteryx": ("3FA0E0", "F4FAFF", "F5C542"), "Quetzalcoatlus": ("EAE4D2", "FFFFFF", "E0503A"),
}


def _eyes(shapes, cell):
    """Bigger eyes (reads on a phone) with a white shine block on each pupil: the single biggest
    jump in charm for blocky animals."""
    out = []
    for s in shapes:
        if s.kind == "box" and s.region in ("EyeWhite", "Pupil") and s.group == "Head" and s.mirror:
            c, h = V(s.args[0]), V(s.args[1])
            k = 1.35
            h = V((max(h.x, cell * 0.6), h.y * k, h.z * k))
            s = S("box", s.region, tuple(c + V((h.x * 0.15, 0, 0))), tuple(h), mirror=True, group="Head")
            out.append(s)
            if s.region == "Pupil":
                sh = V((max(cell * 0.6, h.x * 0.8), max(cell * 0.55, h.y * 0.42), max(cell * 0.55, h.z * 0.42)))
                sc = c + V((h.x * 0.6, -h.y * 0.45, h.z * 0.5))
                out.append(S("box", "Shine", tuple(sc), tuple(sh), mirror=True, group="Head"))
        else:
            out.append(s)
    return out


def build_species(name, cell=0.2):
    fn, params = R[name]
    shapes, joints = fn(**params)
    shapes = _eyes(shapes, cell)
    SPECIES_SCULPT[name] = lambda: shapes
    SPECIES_JOINTS[name] = joints
    return sculpt(name, cell=cell)


# ======================================================================= chibi prototype
def chibi_trex(**k):
    """Category-style T-Rex: built from boxes, chunky blocks, toy proportions (head ~40% of height,
    short body, stubby legs, short tail), huge eyes, big toothy grin."""
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    sh = []
    # body: one chunky box leaning forward, belly panel
    sh += [S("box", B, (0, 0.4, 3.2), (1.5, 1.9, 1.4), 0.35),
           S("box", "Belly", (0, -1.0, 2.9), (1.2, 0.6, 1.05), 0.25, paint=True)]
    # neck block
    sh.append(S("box", B, (0, -1.4, 4.3), (1.2, 0.8, 1.0), 0.3))
    # head: big box, snout box, brow
    A = (0, -2.6, 5.8)
    sh += [S("box", B, A, (1.55, 1.5, 1.35), 0.35, group=G),
           S("box", B, (0, -4.3, 5.55), (1.3, 0.9, 0.95), 0.3, group=G),
           S("box", "Accent", (0, -2.5, 7.15), (1.35, 1.3, 0.22), 0.1, group=G),           # dark brow cap
           S("box", "Accent", (0.85, -5.0, 6.1), (0.2, 0.2, 0.15), mirror=True, group=G)]  # nostrils
    # huge eyes with shine
    sh += [S("box", "EyeWhite", (1.5, -3.1, 6.15), (0.2, 0.6, 0.6), mirror=True, group=G),
           S("box", "Pupil", (1.62, -3.3, 6.05), (0.18, 0.35, 0.42), mirror=True, group=G),
           S("box", "Shine", (1.7, -3.45, 6.3), (0.16, 0.16, 0.16), mirror=True, group=G),
           S("box", "Accent", (1.5, -3.0, 6.85), (0.22, 0.75, 0.14), mirror=True, group=G)]   # angry brow
    # open mouth: dark inside + white teeth row on upper jaw
    sh.append(S("box", "Mouth", (0, -4.0, 4.55), (1.1, 1.1, 0.25), 0.1, group=G))
    for i in range(4):
        y = -3.3 - i * 0.55
        sh.append(S("box", "EyeWhite", (0.95, y, 4.45), (0.18, 0.18, 0.3), mirror=True, group=G))
    # lower jaw, hinged open
    sh += [S("box", B, (0, -3.9, 3.6), (1.25, 1.25, 0.4), 0.15, group=J),            # jaw dropped wide open
           S("box", "Belly", (0, -3.9, 3.35), (1.05, 1.05, 0.2), paint=True, group=J),
           S("box", "Mouth", (0, -3.7, 3.95), (0.85, 0.85, 0.25), group=J),
           S("box", "Mouth", (0, -3.6, 4.3), (0.9, 0.8, 0.3), group=G)]                 # dark mouth gap               # tongue
    for i in range(3):
        y = -3.5 - i * 0.6
        sh.append(S("box", "EyeWhite", (0.85, y, 4.1), (0.18, 0.18, 0.25), mirror=True, group=J))
    # tiny arms
    sh += [S("box", B, (1.45, -1.4, 3.0), (0.3, 0.35, 0.55), 0.1, mirror=True),
           S("box", "Accent", (1.45, -1.75, 2.55), (0.2, 0.15, 0.15), mirror=True)]
    # stubby legs + big feet with claws
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        x = sx * 1.05
        sh += [S("box", leg, (x, 0.6, 2.3), (0.75, 0.95, 1.1), 0.25),
               S("box", leg, (x, 0.4, 0.8), (0.6, 0.6, 0.8), 0.15),
               S("box", leg, (x, 0.05, 0.25), (0.75, 0.95, 0.25), 0.1)]
        for cx in (-0.45, 0.0, 0.45):
            sh.append(S("box", "Accent", (x + cx, -0.95, 0.2), (0.14, 0.14, 0.2)))
    # short chunky tail in 3 stepped boxes, with spikes
    sh += [S("box", B, (0, 2.9, 3.45), (1.1, 1.0, 0.9), 0.25, group=T),
           S("box", B, (0, 4.7, 3.4), (0.8, 1.0, 0.65), 0.2, group=T),
           S("box", B, (0, 6.4, 3.3), (0.5, 0.8, 0.42), 0.12, group=T),
           S("box", B, (0, 7.7, 3.2), (0.28, 0.6, 0.25), 0.06, group=T)]
    for y, z in ((-0.6, 4.75), (0.6, 4.75), (1.8, 4.65), (2.9, 4.4), (4.4, 4.05)):
        sh.append(S("box", "Accent", (0, y, z), (0.22, 0.3, 0.3), group=T if y > 2.2 else ""))
    # back stripes (paint)
    for y in (-0.4, 0.8, 2.0):
        sh.append(S("box", "Accent", (0, y, 4.4), (1.7, 0.22, 0.8), paint=True))
    return sh, {"Head": (0, -1.6, 4.6), "Jaw": (0, -3.0, 4.3), "Tail": (0, 2.2, 3.4)}


R["TRexChibi"] = (chibi_trex, {})
# Secret Mythic dinos: bold two-tone palettes with a contrasting glow accent.
PAL.update({"Dracorex": ("2ED47A", "F0FFF4", "FFD23F"), "Concavenator": ("1FA3A3", "E6FFF9", "FF4FA3"),
            "Kosmoceratops": ("3A5BFF", "E8EEFF", "FFC531"), "Deinocheirus": ("D9364A", "FFE6E0", "FFD23F"),
            "Tsintaosaurus": ("F2E8FF", "FFFFFF", "FF6FD8"), "Yutyrannus": ("E6F2FF", "FFFFFF", "2FB8FF"),
            "Mamenchisaurus": ("8E4AD8", "F2E6FF", "FFB13B"), "Regaliceratops": ("C27BFF", "F4EAFF", "3FE0FF"),
            "Ceratosaurus": ("2E2638", "6A5A78", "FF6A1A"), "Hatzegopteryx": ("FFC531", "FFF4CC", "7A3EFF")})
PAL["TRexChibi"] = PAL["TRex"]


def chibi_trike(**k):
    """Category-style Triceratops: chunky box body, big head with a wide frill and three horns,
    huge eyes, short pillar legs, short tail."""
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    sh = [S("box", B, (0, 0.6, 2.7), (1.7, 2.1, 1.3), 0.4),
          S("box", "Belly", (0, 0.4, 1.55), (1.4, 1.8, 0.25), paint=True)]
    for name, x, y in (("LegFL", -1.1, -0.8), ("LegFR", 1.1, -0.8), ("LegBL", -1.1, 2.0), ("LegBR", 1.1, 2.0)):
        sh += [S("box", name, (x, y, 0.85), (0.55, 0.6, 0.85), 0.15)]
        for cx in (-0.3, 0.0, 0.3):
            sh.append(S("box", "Belly", (x + cx, y - 0.65, 0.15), (0.12, 0.08, 0.15)))
    A = (0, -2.2, 3.4)
    sh += [S("box", B, A, (1.4, 1.35, 1.2), 0.35, group=G),
           S("box", B, (0, -3.8, 3.0), (1.0, 0.7, 0.85), 0.3, group=G),
           S("box", "Accent", (0, -4.6, 2.85), (0.55, 0.35, 0.5), 0.15, group=G),          # beak
           S("box", "Accent", (0, -0.9, 4.4), (2.4, 0.3, 1.9), 0.4, group=G),              # frill
           S("box", "Belly", (0, -1.05, 4.4), (1.8, 0.2, 1.4), 0.3, paint=True, group=G)]
    for i in range(7):                                                                       # frill rim studs
        a = math.radians(-90 + i * 30)
        sh.append(S("box", "Body", (math.sin(a) * 2.45, -0.9, 4.4 + math.cos(a) * 1.95), (0.32, 0.32, 0.32), group=G))
    for sx in (-1, 1):                                                                       # brow horns
        sh.append(S("cap", "EyeWhite", (sx * 0.7, -2.9, 4.4), (sx * 0.85, -4.4, 5.6), 0.32, 0.12, group=G))
    sh.append(S("cap", "EyeWhite", (0, -4.0, 3.75), (0, -4.25, 4.75), 0.3, 0.12, group=G))   # nose horn
    sh += [S("box", "EyeWhite", (1.36, -2.7, 3.55), (0.2, 0.55, 0.55), mirror=True, group=G),
           S("box", "Pupil", (1.48, -2.88, 3.45), (0.18, 0.32, 0.38), mirror=True, group=G),
           S("box", "Shine", (1.56, -3.02, 3.68), (0.15, 0.15, 0.15), mirror=True, group=G)]
    sh.append(S("box", B, (0, -3.4, 2.1), (0.9, 0.9, 0.3), 0.12, group=J))
    sh += [S("box", B, (0, 3.2, 2.9), (0.9, 0.8, 0.75), 0.25, group=T),
           S("box", B, (0, 4.3, 2.6), (0.5, 0.6, 0.45), 0.15, group=T)]
    for y in (-0.6, 0.6, 1.8):
        sh.append(S("box", "Accent", (0, y, 3.95), (1.8, 0.25, 0.4), paint=True))
    return sh, {"Head": (0, -1.2, 3.2), "Jaw": (0, -2.8, 2.5), "Tail": (0, 2.6, 2.9)}


R["TrikeChibi"] = (chibi_trike, {})
PAL["TrikeChibi"] = PAL["Triceratops"]
