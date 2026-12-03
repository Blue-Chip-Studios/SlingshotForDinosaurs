"""
SlingshotForDinosaurs: toy-style stud-voxel dinos (the category look).

Every dino is built from flat boxes (voxel_sculpt.S) in toy proportions:
  - head ~40% of the height, short chunky body, stubby legs, short-to-medium tail
  - huge eyes (white, pupil, shine block) with a brow line
  - each species' signature feature exaggerated so it reads from the rim and in an Index card
Blocks are big (cell TOY_CELL), so the shapes read as clean planes with one stud per block.
Same rig regions as before (Body / Belly / Accent / EyeWhite / Pupil / Shine / Mouth,
Head / Jaw / Tail groups, LegL/LegR or LegFL/FR/BL/BR) so the game code needs no changes.
Faces -Y, feet on z = 0.
"""

import math

TOY_CELL = 0.34
B, G, J, T = "Body", "Head", "Jaw", "Tail"


def bx(region, c, h, r=0.0, group="", mirror=False, paint=False):
    # Never thinner than one block: a feature thinner than a voxel can miss every voxel centre and
    # silently vanish (claws, teeth, crests did).
    m = TOY_CELL * 0.55
    h = tuple(max(v, m) for v in h)
    return S("box", region, tuple(c), h, r, group=group, mirror=mirror, paint=paint)


def add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def cells(region, ix, iy, iz, group="", mirror=True):
    """A box covering exact grid cells (inclusive index ranges). The sculpt grid is world-aligned
    (voxel centres at (k + 0.5) * cell), so faces built this way land on whole blocks: no half-covered
    eyes that quantise into odd shapes."""
    C = TOY_CELL
    c = tuple((a + b + 1) * 0.5 * C for a, b in (ix, iy, iz))
    h = tuple((b - a + 1) * 0.5 * C - 0.03 for a, b in (ix, iy, iz))
    return S("box", region, c, h, 0.0, group=group, mirror=mirror)


def eyes(sh, c, size=1.0, angry=True, x_out=None):
    """Block-art eyes flush on both sides of the head. c = (x of the head side, y, z) of the right eye.

    2x2 blocks: front column black (the dino looks forward), back column white, so it reads as an eye
    at any size. Hunters get a dark brow that sticks out one block and slants down over the front of
    the eye (determined, not dopey); friendly species get one lash block over the back.
    The old eye was a big white panel with a pupil + shine that quantised into an L: the 'derp' look."""
    C = TOY_CELL
    x, y, z = c
    ix = int(math.floor(x / C - 0.5))          # outermost block layer of the head side
    iy = int(math.floor(y / C))                # back column of the eye
    iz = int(math.floor(z / C))                # lower row of the eye
    big = size >= 1.15
    top = iz + (2 if big else 1)
    sh += [cells("EyeWhite", (ix, ix), (iy, iy), (iz, top), G),
           cells("Pupil", (ix, ix), (iy - 1, iy - 1), (iz, top), G)]
    if angry:
        sh += [cells("Accent", (ix, ix + 1), (iy - 1, iy + 1), (top + 1, top + 1), G),
               cells("Accent", (ix + 1, ix + 1), (iy - 2, iy - 1), (top, top), G)]
    else:
        sh.append(cells("Accent", (ix, ix + 1), (iy, iy), (top + 1, top + 1), G))


def marks(sh, kind, body_c, body_h, group=""):
    cx, cy, cz = body_c
    hx, hy, hz = body_h
    if kind == "stripes":
        for k in (-0.55, 0.0, 0.55):
            sh.append(bx("Accent", (0, cy + k * hy * 1.1, cz + hz * 0.65), (hx + 0.3, 0.24, hz * 0.55), paint=True, group=group))
    elif kind == "spots":
        for (sx, ky, kz) in ((1, -0.4, 0.3), (-1, 0.1, 0.45), (1, 0.55, 0.1), (-1, -0.65, -0.05), (1, 0.0, 0.7), (-1, 0.6, 0.6)):
            sh.append(bx("Accent", (sx * hx, cy + ky * hy, cz + kz * hz), (0.4, 0.4, 0.4), paint=True, group=group))
    elif kind == "saddle":
        sh.append(bx("Accent", (0, cy, cz + hz * 0.75), (hx + 0.3, hy * 0.7, hz * 0.4), paint=True, group=group))


# ============================================================================ two-legged plan

def _restance(sh, joints, hip):
    """Raise or lower everything above the legs by whole blocks and stretch the legs to match, so a
    species can stand tall (raptors, Carnotaurus) or low (Spinosaurus) without re-placing every part.
    Shifts are whole blocks so the grid-snapped eyes and teeth stay on the grid."""
    if abs(hip - 1.0) < 1e-3:
        return sh, joints
    dz = round((hip - 1.0) * 2.9 / TOY_CELL) * TOY_CELL
    k = (2.9 + dz) / 2.9

    def zc(s):
        a = s.args
        return (a[0][2] + a[1][2]) / 2 if s.kind == "cap" else a[0][2]

    out = []
    for s in sh:
        a = list(s.args)
        leg = s.region.startswith("Leg") or zc(s) < 1.0
        if s.kind == "cap":
            a[0] = (a[0][0], a[0][1], a[0][2] * k if leg else a[0][2] + dz)
            a[1] = (a[1][0], a[1][1], a[1][2] * k if leg else a[1][2] + dz)
        else:
            c = a[0]
            a[0] = (c[0], c[1], c[2] * k if leg else c[2] + dz)
            if leg:
                h = a[1]
                a[1] = (h[0], h[1], h[2] * k)
        n = S(s.kind, s.region, *a, group=s.group, mirror=s.mirror, paint=s.paint)
        out.append(n)
    joints = {kk: (v[0], v[1], v[2] + dz) for kk, v in joints.items()}
    return out, joints


def toy_biped(head=1.0, snout=1.0, hunter=True, mouth="teeth", body=1.0, w=1.0, neck=0.0, tail=1.0,
              arms="tiny", legs=1.0, feats=(), mk="stripes", tail_up=0.0, hip=1.0, chest=1.0):
    """hip: leg length (1 = default stance; raptors ~1.3, Spinosaurus ~0.8). chest: body depth."""
    sh, joints = _toy_biped(head, snout, hunter, mouth, body, w, neck, tail, arms, legs, feats, mk, tail_up, chest)
    return _restance(sh, joints, hip)


def _toy_biped(head, snout, hunter, mouth, body, w, neck, tail, arms, legs, feats, mk, tail_up, chest):
    """mouth: teeth | bill | beak | smile. neck: extra neck height (long-necked herbivores)."""
    sh = []
    feats = set(feats)
    H = head
    bh = (1.5 * w, 1.9 * body, 1.4 * chest)
    bc = (0, 0.4, 3.2)
    sh += [bx(B, bc, bh, 0.35)]
    # neck (rises for the long-necked species)
    nb = (0, -1.4 * body, 4.3)
    sh.append(bx(B, nb, (1.15 * w, 0.8, 1.0 + 0.5 * neck), 0.3))
    if neck > 0:
        sh.append(bx(B, (0, -1.9 * body, 5.4 + neck * 1.1), (0.85, 0.75, 0.9 + neck * 0.9), 0.25))
    A = (0, -2.5 * body - 0.2 * neck, 5.8 + neck * 2.0)        # head centre
    # Hunters get a narrower, longer skull: a head as wide as it is long read as a cube with a face.
    hw, hl, hh = (1.25 if hunter else 1.55) * H, 1.5 * H, 1.35 * H
    sh.append(bx(B, A, (hw, hl, hh), 0.35, group=G))
    f = hw / (1.55 * H)                                        # snout and jaw narrow with the skull
    sy = A[1] - hl - 0.85 * snout * H                          # snout centre y
    snz = A[2] - 0.25 * H
    if mouth == "bill":
        sh += [bx(B, (0, sy, snz), (1.15 * H, 0.9 * snout * H, 0.85 * H), 0.3, group=G),
               bx("Belly", (0, sy - 0.75 * snout * H, snz - 0.35 * H), (1.35 * H, 0.55 * H, 0.42 * H), 0.2, group=G)]   # duck bill
    elif mouth == "beak":
        sh += [bx(B, (0, sy + 0.2 * H, snz), (1.05 * H, 0.75 * snout * H, 0.85 * H), 0.3, group=G),
               bx("Accent", (0, sy - 0.65 * snout * H, snz - 0.2 * H), (0.6 * H, 0.45 * snout * H, 0.5 * H), 0.12, group=G)]
    else:
        sh.append(bx(B, (0, sy, snz), (1.3 * f * H, 0.9 * snout * H, 0.95 * H), 0.3, group=G))
        sh.append(bx("Accent", (0.75 * f * H, sy - 0.7 * snout * H, snz + 0.55 * H), (0.18, 0.18, 0.15), mirror=True, group=G))   # nostrils
    eyes(sh, (hw, A[1] - 0.45 * H, A[2] + 0.3 * H), size=H, angry=hunter)
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.4 * H, A[2] - hh * 0.9), "Tail": (0, bc[1] + bh[1], bc[2])}
    # mouth + jaw
    jy = sy + 0.15
    if mouth == "teeth":
        sh.append(bx("Mouth", (0, jy, A[2] - 1.5 * H), (1.0 * f * H, 1.05 * snout * H, 0.3 * H), group=G))
        # Upper teeth only: single white blocks hanging into the dark mouth, one block apart, along the
        # side of the snout and across the front. Two touching rows read as a checkerboard.
        C = TOY_CELL
        mz = int(math.floor((A[2] - 1.5 * H) / C))          # mouth row
        y_front = A[1] - hl - 1.7 * snout * H
        ixs = int(math.floor(1.0 * f * H / C - 0.5))
        iy = int(math.floor((A[1] - 0.2 * H) / C))
        while iy * C > y_front + 0.2:
            sh.append(cells("EyeWhite", (ixs, ixs), (iy, iy), (mz, mz), G))
            iy -= 2
        sh.append(cells("EyeWhite", (1, 1), (iy + 1, iy + 1), (mz, mz), G))   # front fangs
        sh += [bx(B, (0, jy, A[2] - 2.2 * H), (1.2 * f * H, 1.15 * snout * H, 0.38 * H), 0.15, group=J),
               bx("Belly", (0, jy, A[2] - 2.45 * H), (1.0 * f * H, 1.0 * snout * H, 0.2), paint=True, group=J),
               bx("Mouth", (0, jy + 0.2, A[2] - 1.85 * H), (0.8 * f * H, 0.8 * snout * H, 0.22), group=J)]
    else:
        # closed friendly mouth: a jaw plate and a smile line
        sh.append(bx(B, (0, sy + 0.1, snz - 0.95 * H), (1.05 * H, 0.95 * snout * H, 0.3 * H), 0.12, group=J))
        sh.append(bx("Mouth", (0, sy - 0.2, snz - 0.62 * H), (0.95 * H, 0.75 * snout * H, 0.08), group=G))
    # ---- head features
    top = A[2] + hh
    if "tube" in feats:            # Parasaurolophus: long tube sweeping back
        for i in range(5):
            sh.append(bx("Accent", (0, A[1] + 0.6 + i * 0.75, top + 0.5 + i * 0.32), (0.42, 0.45, 0.4), 0.1, group=G))
    if "helmet" in feats:          # Corythosaurus: tall half-disc crest
        for i in range(4):
            sh.append(bx("Accent", (0, A[1] - 0.6 + i * 0.5, top + 0.4 + 0.45 * (1.5 - abs(i - 1.5))), (0.32, 0.3, 0.5 + 0.45 * (1.5 - abs(i - 1.5))), group=G))
    if "dome" in feats:            # Pachycephalosaurus: big domed skull with knobs
        # A rounded bony dome that grows out of the skull (an ellipsoid, so the blocks step down in a
        # curve), ringed by dark knobs. The old flat pale box on top read as a chef's hat.
        sh.append(S("ell", "Belly", (0, A[1] + 0.15, top - 0.15), (hw * 1.02, hl * 0.98, 1.25), group=G))
        for sx in (-1, 1):
            for ky in (-0.75, -0.25, 0.25, 0.75):
                sh.append(bx("Accent", (sx * hw * 1.02, A[1] + 0.15 + ky * hl, top - 0.35), (0.2, 0.2, 0.2), group=G))
        for ky in (-1.0, 1.05):
            sh.append(bx("Accent", (0, A[1] + 0.15 + ky * hl, top - 0.3), (0.2, 0.2, 0.2), group=G))
    if "double_crest" in feats:    # Dilophosaurus
        for sx in (-0.5, 0.5):
            sh.append(bx("Accent", (sx * H, A[1] - 0.5, top + 0.75), (0.14, 1.2 * H, 0.7), 0.06, group=G))
    if "frill" in feats:           # Dilophosaurus neck frill
        sh.append(bx("Accent", (0, A[1] + hl + 0.2, A[2] - 0.2), (2.4 * H, 0.18, 1.7 * H), 0.3, group=G))
        sh.append(bx("Belly", (0, A[1] + hl + 0.1, A[2] - 0.2), (1.8 * H, 0.15, 1.2 * H), 0.2, paint=True, group=G))
    if "fan_crest" in feats:       # Cryolophosaurus
        for i, x in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
            h = 0.9 - abs(x) * 0.5
            sh.append(bx("Accent", (x * H, A[1] - 0.6, top + 0.2 + h), (0.18, 0.26, h), group=G))
    if "brow_horns" in feats:      # Allosaurus / Giganotosaurus
        # two pale horns angled out over the eyes (a dark block read as a hat)
        sh.append(S("cap", "EyeWhite", (1.0 * H, A[1] - 0.45, top - 0.1), (1.55 * H, A[1] - 0.6, top + 0.9), 0.36, 0.12, mirror=True, group=G))
    if "bull_horns" in feats:      # Carnotaurus
        sh.append(S("cap", "EyeWhite", (0.9 * H, A[1] - 0.2, top - 0.1), (2.4 * H, A[1] - 0.1, top + 1.6), 0.5, 0.18, mirror=True, group=G))   # big white bull horns
    if "tuft" in feats:            # raptors / birds: feather crest
        for i, (x, h) in enumerate(((-0.35, 0.8), (0.0, 1.15), (0.35, 0.8))):
            sh.append(bx("Accent", (x, A[1] + 0.6 + i * 0.1, top + h * 0.6), (0.2, 0.35, h * 0.6), group=G))
    if "snout_ridge" in feats:
        sh.append(bx("Accent", (0, sy + 0.2, snz + 0.95 * H + 0.15), (0.3, 0.85 * snout * H, 0.2), group=G))
    if "nose_horn" in feats:       # Ceratosaurus: a tall blade horn on the snout
        sh.append(S("cap", "EyeWhite", (0, sy + 0.1, snz + 0.9 * H), (0, sy - 0.25, snz + 2.2 * H), 0.38 * H, 0.1 * H, group=G))
    if "unicorn" in feats:         # Tsintaosaurus: one long crest pointing up and forward from the brow
        for i in range(5):
            sh.append(bx("Accent", (0, A[1] - 0.3 - i * 0.32, top + 0.35 + i * 0.6), (0.3, 0.32, 0.38), 0.08, group=G))
        sh.append(bx("Belly", (0, A[1] - 1.9, top + 3.3), (0.42, 0.42, 0.42), 0.1, group=G))   # bulb at the tip
    # ---- arms
    ax, ay, az = 1.45 * w, -1.3 * body, 3.0
    if arms == "tiny":
        sh += [bx(B, (ax, ay, az), (0.3, 0.35, 0.5), 0.1, mirror=True),
               bx("Accent", (ax, ay - 0.35, az - 0.45), (0.2, 0.15, 0.15), mirror=True)]
    elif arms in ("normal", "long", "thumb", "spike", "scythe"):
        L = {"normal": 1.0, "long": 1.5, "thumb": 1.15, "spike": 1.1, "scythe": 1.4}[arms]
        sh += [bx(B, (ax, ay - 0.2, az - 0.1), (0.38, 0.45, 0.6), 0.12, mirror=True),
               bx(B, (ax + 0.05, ay - 0.6 * L, az - 0.7 * L), (0.32, 0.55 * L, 0.32), 0.1, mirror=True)]
        hy, hz = ay - 1.1 * L, az - 0.75 * L
        if arms == "scythe":     # Therizinosaurus: three huge claws
            for dz in (-0.3, 0.0, 0.3):
                sh.append(bx("EyeWhite", (ax + 0.15, hy - 1.0, hz + dz * 1.4 + 0.3), (0.18, 1.1, 0.18), mirror=True))
        elif arms == "thumb":    # Baryonyx hook claw
            sh.append(bx("EyeWhite", (ax + 0.05, hy - 0.45, hz + 0.1), (0.14, 0.45, 0.14), mirror=True))
        elif arms == "spike":    # Iguanodon thumb spike
            sh.append(bx("EyeWhite", (ax + 0.05, hy, hz + 0.5), (0.15, 0.15, 0.45), mirror=True))
        else:
            sh.append(bx("Accent", (ax + 0.05, hy - 0.2, hz), (0.22, 0.18, 0.18), mirror=True))
    elif arms == "wings":        # feathered wings folded at the sides
        sh += [bx(B, (ax, ay + 0.4, az + 0.1), (0.35, 1.1, 0.55), 0.12, mirror=True),
               bx("Accent", (ax + 0.05, ay + 1.1, az - 0.35), (0.3, 1.0, 0.45), 0.1, mirror=True)]
    # ---- legs
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        x = sx * 1.05 * w
        sh += [bx(leg, (x, 0.6, 2.3), (0.78 * legs, 0.95, 1.1), 0.25),
               bx(leg, (x, 0.4, 0.8), (0.6 * legs, 0.6, 0.8), 0.15),
               bx(leg, (x, 0.05, 0.25), (0.78 * legs, 0.95, 0.25), 0.1)]
        for cx in (-0.45, 0.0, 0.45):
            sh.append(bx("Accent", (x + cx * legs, -0.95, 0.2), (0.14, 0.14, 0.2)))
        if "sickle" in feats:
            sh.append(bx("EyeWhite", (x - sx * 0.55, -0.55, 0.65), (0.13, 0.15, 0.4)))
    # ---- tail
    ty0 = bc[1] + bh[1]
    # Short chunky toy tail: three fat segments tapering fast (long thin tails read as sticks).
    segs = [(1.15, 0.85, 1.0), (0.85, 0.75, 0.75), (0.55, 0.6, 0.5)]
    y = ty0 + 0.3
    for i, (sx_, sy_, sz_) in enumerate(segs):
        sy_ *= tail
        y += sy_
        sh.append(bx(B, (0, y, 3.45 - 0.08 * i + tail_up * 0.35 * i), (sx_ * w, sy_, sz_), 0.25 if i < 2 else 0.1, group=T))
        y += sy_ - 0.1
    tail_tip = (0, y, 3.2 + tail_up * 1.05)
    if "tail_fan" in feats:
        for x in (-0.55, 0.0, 0.55):
            sh.append(bx("Accent", add(tail_tip, (x, 0.5, 0.05)), (0.22, 0.7, 0.1), group=T))
    # ---- back features
    if "sail" in feats:
        # A tall arched sail over the whole back (its signature, so it must dominate the silhouette).
        hgt = 6.5 if mouth == "teeth" else 4.0
        # spans the whole back and onto the tail base (scaled with body length), with spine rays
        nSpan = bh[1] * 1.05 + 1.2
        for k in range(11):
            ky = -bh[1] * 0.85 + k * nSpan / 10
            h = hgt * (0.45 + 0.55 * math.sin(math.pi * k / 10))
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] - 0.1 + h * 0.5), (0.3, nSpan / 20 + 0.06, h * 0.5)))
        sh.append(bx("Belly", (0, bc[1] - bh[1] * 0.85 + nSpan * 0.5, bc[2] + bh[2] + hgt * 0.3), (0.32, nSpan * 0.42, hgt * 0.16), paint=True))
    if "hump" in feats:            # Concavenator / Deinocheirus: a tall stepped hump over the hips
        for k, (ky, h) in enumerate(((0.2, 0.9), (0.9, 1.8), (1.5, 1.3), (2.0, 0.6))):
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] - 0.1 + h * 0.5), (0.45, 0.36, h * 0.5), 0.1))
    if "spikes" in feats:
        for ky in (-1.3, -0.4, 0.5, 1.4):
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] + 0.3), (0.22, 0.3, 0.35)))
        for i in range(3):
            sh.append(bx("Accent", (0, ty0 + 1.0 + i * 1.6 * tail, 4.2 - 0.25 * i), (0.2, 0.28, 0.3), group=T))
    if "feathers" in feats:
        sh.append(bx("Accent", (0, bc[1] - 0.6, bc[2] + bh[2] + 0.1), (bh[0] * 0.8, bh[1] * 0.7, 0.3), 0.15))
    # belly + markings
    sh.append(bx("Belly", (0, bc[1] - 1.1, bc[2] - 0.35), (bh[0] - 0.25, 0.7, bh[2] - 0.2), 0.2, paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


# ============================================================================ four-legged plan

def toy_quad(kind="cera", head=1.0, body=1.0, w=1.0, tail=1.0, neck="up", horns="tri", frill=1.0, plates=6,
             feats=(), mk=None, legs=1.0):
    sh = []
    feats = set(feats)
    H = head
    bc = (0, 0.6, 2.7 if kind != "sauro" else 3.4)
    bh = (1.7 * w, 2.1 * body, 1.3 if kind != "sauro" else 1.45)
    sh.append(bx(B, bc, bh, 0.4))
    lz = bc[2] - bh[2]
    for name, sx, ky in (("LegFL", -1, -0.6), ("LegFR", 1, -0.6), ("LegBL", -1, 0.65), ("LegBR", 1, 0.65)):
        x, y = sx * 1.15 * w, bc[1] + ky * bh[1] * 1.15
        h = (lz + 0.2) / 2
        sh.append(bx(name, (x, y, h), (0.58 * legs, 0.62 * legs, h), 0.15))
        for cx in (-0.3, 0.0, 0.3):
            sh.append(bx("Belly", (x + cx, y - 0.68 * legs, 0.15), (0.12, 0.08, 0.15)))
    ty0 = bc[1] + bh[1]
    if kind == "sauro":
        # neck: a column of boxes rising forward to a small head
        if neck == "up":   # Brachiosaurus: tall and upright
            pts = [(0, bc[1] - bh[1] - 0.2, bc[2] + 1.2), (0, bc[1] - bh[1] - 0.6, bc[2] + 2.9), (0, bc[1] - bh[1] - 0.9, bc[2] + 4.6)]
        else:              # Diplodocus / Amargasaurus: long and forward
            pts = [(0, bc[1] - bh[1] - 0.4, bc[2] + 0.7), (0, bc[1] - bh[1] - 1.8, bc[2] + 1.5), (0, bc[1] - bh[1] - 3.2, bc[2] + 2.2)]
        for i, p in enumerate(pts):
            sh.append(bx(B, p, (1.15 - 0.1 * i, 1.0, 1.05), 0.3))
            sh.append(bx("Belly", add(p, (0, -0.7, -0.2)), (0.85 - 0.08 * i, 0.4, 0.8), paint=True))
        A = add(pts[-1], (0, -1.2 * H, 1.0 * H))
        sh += [bx(B, A, (1.1 * H, 1.15 * H, 0.95 * H), 0.3, group=G),
               bx(B, add(A, (0, -1.35 * H, -0.25 * H)), (0.85 * H, 0.55 * H, 0.65 * H), 0.25, group=G),
               bx(B, add(A, (0, -1.25 * H, -0.95 * H)), (0.8 * H, 0.6 * H, 0.22 * H), 0.1, group=J),
               bx("Mouth", add(A, (0, -1.5 * H, -0.68 * H)), (0.75 * H, 0.4 * H, 0.07), group=G)]
        eyes(sh, (1.1 * H, A[1] - 0.3 * H, A[2] + 0.2 * H), size=0.8 * H, angry=False)
        if "nasal" in feats:
            sh.append(bx("Accent", add(A, (0, -0.2 * H, 1.15 * H)), (0.65 * H, 0.8 * H, 0.45 * H), 0.2, group=G))
        if "neck_spines" in feats:
            for p in pts:
                sh.append(bx("Accent", add(p, (0.5, 0.2, 2.0)), (0.2, 0.25, 1.1), mirror=True))
        nb = pts[0]
        tail_len = 1.4 * tail
    else:
        nb = (0, bc[1] - bh[1] - 0.1, bc[2] + 0.2)
        sh.append(bx(B, nb, (1.15 * w, 0.6, 0.95), 0.3))
        A = (0, nb[1] - 1.6 * H, bc[2] + 0.75 * H)
        if kind == "cera":
            sh += [bx(B, A, (1.4 * H, 1.35 * H, 1.2 * H), 0.35, group=G),
                   bx(B, (0, A[1] - 1.6 * H, A[2] - 0.4 * H), (1.0 * H, 0.7 * H, 0.85 * H), 0.3, group=G),
                   bx("Accent", (0, A[1] - 2.4 * H, A[2] - 0.55 * H), (0.55 * H, 0.35 * H, 0.5 * H), 0.15, group=G)]   # beak
            fw, fh = 2.4 * H * frill, 1.9 * H * frill
            sh += [bx("Accent", (0, A[1] + 1.3 * H, A[2] + 1.0 * H), (fw, 0.3, fh), 0.4, group=G),
                   bx("Belly", (0, A[1] + 1.15 * H, A[2] + 1.0 * H), (fw * 0.75, 0.2, fh * 0.72), 0.3, paint=True, group=G)]
            for i in range(7):
                a = math.radians(-90 + i * 30)
                p = (math.sin(a) * fw * 1.02, A[1] + 1.3 * H, A[2] + 1.0 * H + math.cos(a) * fh * 1.02)
                if "frill_spikes" in feats and 1 <= i <= 5:
                    q = (math.sin(a) * fw * 1.7, A[1] + 1.6 * H, A[2] + 1.0 * H + math.cos(a) * fh * 1.7)
                    sh.append(S("cap", "EyeWhite", p, q, 0.32 * H, 0.12 * H, group=G))
                else:
                    sh.append(bx("Body", p, (0.32 * H, 0.32, 0.32 * H), group=G))
            if horns == "tri":
                for sx in (-1, 1):
                    sh.append(S("cap", "EyeWhite", (sx * 0.7 * H, A[1] - 0.6 * H, A[2] + 1.0 * H), (sx * 0.9 * H, A[1] - 2.3 * H, A[2] + 2.3 * H), 0.34 * H, 0.12 * H, group=G))
            if horns in ("tri", "styraco"):
                L = 2.0 if horns == "styraco" else 1.1
                sh.append(S("cap", "EyeWhite", (0, A[1] - 1.8 * H, A[2] + 0.35 * H), (0, A[1] - 2.1 * H, A[2] + (0.35 + L) * H), 0.32 * H, 0.12 * H, group=G))
            eyes(sh, (1.36 * H, A[1] - 0.4 * H, A[2] + 0.2 * H), size=H, angry=False)
            sh.append(bx(B, (0, A[1] - 1.2 * H, A[2] - 1.25 * H), (0.9 * H, 0.9 * H, 0.3), 0.12, group=J))
        else:
            sh += [bx(B, A, (1.15 * H, 1.15 * H, 0.95 * H), 0.3, group=G),
                   bx(B, (0, A[1] - 1.35 * H, A[2] - 0.25 * H), (0.85 * H, 0.55 * H, 0.65 * H), 0.25, group=G),
                   bx("Accent", (0, A[1] - 1.9 * H, A[2] - 0.35 * H), (0.6 * H, 0.2, 0.4 * H), 0.1, group=G),
                   bx(B, (0, A[1] - 1.15 * H, A[2] - 0.95 * H), (0.8 * H, 0.75 * H, 0.22), 0.1, group=J),
                   bx("Mouth", (0, A[1] - 1.55 * H, A[2] - 0.68 * H), (0.75 * H, 0.4 * H, 0.07), group=G)]
            eyes(sh, (1.15 * H, A[1] - 0.3 * H, A[2] + 0.15 * H), size=0.85 * H, angry=False)
            if kind == "ankylo":
                sh.append(bx("Accent", (1.1 * H, A[1] + 0.6 * H, A[2] + 0.8 * H), (0.3, 0.3, 0.35), mirror=True, group=G))
        tail_len = 1.0 * tail
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.8 * H, A[2] - 0.8 * H), "Tail": (0, ty0, bc[2])}
    # tail
    segs = [(1.05, 0.85, 0.9), (0.75, 0.8, 0.65), (0.48, 0.65, 0.45), (0.28, 0.5, 0.3)]
    y = ty0 + 0.3
    for i, (sx_, sy_, sz_) in enumerate(segs):
        sy_ *= tail_len
        y += sy_
        sh.append(bx(B, (0, y, bc[2] - 0.1 - 0.25 * i), (sx_ * w, sy_, sz_), 0.2, group=T))
        y += sy_ - 0.1
    tip = (0, y, bc[2] - 0.9)
    # armour
    if kind == "stego":
        for i in range(plates):
            t = i / (plates - 1)
            yy = bc[1] - bh[1] * 0.85 + t * (bh[1] * 1.7 + 1.2)
            h = (1.3 + 1.1 * math.sin(math.pi * min(1, t * 1.25)))   # tall plates: the Stegosaurus signature
            side = 0.32 if i % 2 else -0.32
            gr = T if yy > ty0 else ""
            zb = bc[2] + bh[2] - (0.5 if yy > ty0 else 0) * (yy - ty0) * 0.5
            if "kentro" in feats and t > 0.55:
                sh.append(bx("EyeWhite", (side * 2, yy, zb + 0.6), (0.14, 0.14, 0.75), group=gr))
            else:
                sh.append(bx("Accent", (side, yy, zb + h * 0.6), (0.22, 0.45 + 0.12 * h, h * 0.6), 0.1, group=gr))
        for sx in (-1, 1):
            for dy in (-0.5, 0.3):
                sh.append(S("cap", "EyeWhite", add(tip, (0, dy, 0.1)), add(tip, (sx * 1.4, dy + 0.1, 0.95)), 0.25, 0.08, group=T))
        if "kentro" in feats:
            for sx in (-1, 1):
                sh.append(S("cap", "EyeWhite", (sx * bh[0], bc[1] + 0.8, bc[2]), (sx * (bh[0] + 1.3), bc[1] + 1.1, bc[2] + 0.5), 0.25, 0.08))
    if kind == "ankylo":
        # Pale armour shell studded with dark osteoderm knobs. As one big Accent slab the
        # whole shell glowed for Magma; now only the knobs and tail club do (lava between the plates).
        sh.append(bx("Belly", (0, bc[1], bc[2] + 0.6), (bh[0] + 0.15, bh[1] + 0.1, bh[2] - 0.1), 0.45))
        for ky in (-0.66, 0.0, 0.66):
            for kx in (-0.55, 0.0, 0.55):
                sh.append(bx("Accent", (kx * bh[0], bc[1] + ky * bh[1], bc[2] + bh[2] + 0.55), (0.22, 0.22, 0.18)))
        for ky in (-0.7, -0.2, 0.3, 0.8):
            sh.append(bx("EyeWhite", (bh[0] + 0.4, bc[1] + ky * bh[1], bc[2] + 0.2), (0.4, 0.18, 0.18), mirror=True))
        sh.append(bx("Accent", add(tip, (0, 0.5, 0.2)), (0.85, 0.65, 0.55), 0.3, group=T))                 # tail club
    sh.append(bx("Belly", (0, bc[1], bc[2] - bh[2] + 0.15), (bh[0] - 0.2, bh[1] - 0.2, 0.25), paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


# ============================================================================ signature quadrupeds

def toy_trike(head=1.0, frill=1.0, horn=1.0, nose=1.0, body=1.0, mk="stripes", style="tri"):
    """Horned dinos. Barrel body, big head held low, a wide frill tilted up and back with a scalloped
    rim, a hooked beak, short tail. style picks the horns / frill signature:
      tri      long brow horns forward-up, short nose horn (Triceratops)
      styraco  one huge nose horn, tiny brows, long spikes fanning from the frill (Styracosaurus)
      proto    no horns, a cheek bump, a smaller rounder frill (Protoceratops)
      kosmo    brow horns sweeping sideways, a row of hooked spikes curling down over the frill (Kosmoceratops)
      regali   short nose horn, small brows, a crown of broad pentagon plates round the frill (Regaliceratops)
    (The generic quad hid the horns and stood the frill up as a flat board.)"""
    sh = []
    H = head
    bc = (0, 0.9, 2.8)
    bh = (1.85 * body, 2.2 * body, 1.45 * body)
    sh += [bx(B, bc, bh, 0.55),
           bx(B, (0, bc[1] - 1.6, bc[2] + 0.15), (1.6 * body, 0.9, 1.35 * body), 0.45)]        # shoulders
    lz = bc[2] - bh[2]
    for name, sx, ky, k in (("LegFL", -1, -0.6, 0.95), ("LegFR", 1, -0.6, 0.95), ("LegBL", -1, 0.62, 1.0), ("LegBR", 1, 0.62, 1.0)):
        x, y = sx * 1.3 * body, bc[1] + ky * bh[1] * 1.1
        h = (lz + 0.35) / 2 * k
        sh.append(bx(name, (x, y, h), (0.68, 0.72, h), 0.15))
        for cx in (-0.32, 0.0, 0.32):
            sh.append(bx("Belly", (x + cx, y - 0.78, 0.15), (0.13, 0.09, 0.15)))
    # head: low and forward of the shoulders
    nb = (0, bc[1] - bh[1] - 0.3, bc[2] + 0.1)
    A = (0, nb[1] - 1.3 * H, bc[2] - 0.15)
    sh += [bx(B, nb, (1.25, 0.7, 1.05), 0.35),
           bx(B, A, (1.35 * H, 1.25 * H, 1.1 * H), 0.4, group=G),                                  # skull
           bx(B, (0, A[1] - 1.45 * H, A[2] - 0.35 * H), (0.95 * H, 0.75 * H, 0.8 * H), 0.35, group=G),   # snout
           bx("Accent", (0, A[1] - 2.25 * H, A[2] - 0.55 * H), (0.5 * H, 0.32 * H, 0.55 * H), 0.15, group=G),   # beak
           bx(B, (0, A[1] - 1.15 * H, A[2] - 1.15 * H), (0.85 * H, 0.85 * H, 0.3), 0.12, group=J)]
    # frill: tilted up and back, pale centre, dark scalloped rim with bumps
    fw, fh = 2.35 * H * frill, 1.85 * H * frill
    fc = (0, A[1] + 1.45 * H, A[2] + 1.55 * H)
    sh += [bx("Belly", (0, fc[1] - 0.05, fc[2]), (fw * 0.78, 0.24, fh * 0.74), 0.4, group=G),
           bx("Accent", fc, (fw, 0.34, fh), 0.5, group=G)]
    for i in range(9):
        a = math.radians(-80 + i * 20)
        p = (math.sin(a) * fw * 1.03, fc[1] + 0.1, fc[2] + math.cos(a) * fh * 1.03)
        if style == "styraco" and 1 <= i <= 7:
            # long spikes fanning out from the frill edge
            q = (math.sin(a) * fw * 1.75, fc[1] + 0.55, fc[2] + math.cos(a) * fh * 1.75)
            sh.append(S("cap", "EyeWhite", p, q, 0.36 * H, 0.2 * H, group=G))
        elif style == "regali" and 1 <= i <= 7:
            # broad flat plates: a crown
            q = (math.sin(a) * fw * 1.28, fc[1] + 0.15, fc[2] + math.cos(a) * fh * 1.28)
            sh.append(bx("EyeWhite" if i % 2 else "Belly", q, (0.62 * H, 0.24, 0.62 * H), 0.25, group=G))
        elif style == "kosmo" and 2 <= i <= 6:
            # hooked spikes along the top, curling forward and down over the frill
            q = (p[0] * 1.08, fc[1] - 0.35, p[2] + 0.55 * H)
            r = (p[0] * 1.05, fc[1] - 0.75, p[2] + 0.15 * H)
            sh += [S("cap", "EyeWhite", p, q, 0.24 * H, 0.2 * H, group=G), S("cap", "EyeWhite", q, r, 0.2 * H, 0.18 * H, group=G)]
        else:
            sh.append(bx("EyeWhite" if i % 2 == 0 else "Accent", p, (0.3, 0.3, 0.3), group=G))
    # horns
    L = 2.4 * horn
    if style in ("tri", "kosmo"):
        side = 1.6 if style == "kosmo" else 0.95       # kosmo horns sweep out sideways
        up = 0.35 if style == "kosmo" else 0.6
        for sx in (-1, 1):
            sh.append(S("cap", "EyeWhite", (sx * 0.72 * H, A[1] - 0.45 * H, A[2] + 0.95 * H),
                        (sx * side * H, A[1] - 0.6 * H - L * 0.75, A[2] + 0.95 * H + L * up), 0.52 * H, 0.24 * H, group=G))
    elif style in ("styraco", "regali"):
        for sx in (-1, 1):   # small brow bumps
            sh.append(bx("EyeWhite", (sx * 0.85 * H, A[1] - 0.5 * H, A[2] + 1.05 * H), (0.22 * H, 0.22 * H, 0.22 * H), group=G))
    if style == "proto":
        for sx in (-1, 1):   # cheek bumps
            sh.append(bx("Accent", (sx * 1.38 * H, A[1] - 0.2 * H, A[2] - 0.55 * H), (0.22, 0.3 * H, 0.28 * H), group=G))
    elif style == "styraco":
        nose = 2.3 * nose     # one big nose horn
    if style != "proto":
        sh.append(S("cap", "EyeWhite", (0, A[1] - 1.75 * H, A[2] + 0.35 * H), (0, A[1] - 2.05 * H, A[2] + (0.35 + 0.85 * nose) * H), 0.42 * H, 0.22 * H, group=G))
    eyes(sh, (1.35 * H, A[1] - 0.15 * H, A[2] + 0.15 * H), size=H, angry=False)
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.7 * H, A[2] - 0.9 * H), "Tail": (0, bc[1] + bh[1], bc[2])}
    # short thick tail, angled down
    y = bc[1] + bh[1] + 0.3
    for i, (sx_, sy_, sz_) in enumerate([(1.0, 0.75, 0.85), (0.7, 0.7, 0.6), (0.4, 0.55, 0.35)]):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] - 0.2 - 0.35 * i), (sx_, sy_, sz_), 0.2, group=T))
        y += sy_ - 0.1
    sh.append(bx("Belly", (0, bc[1] - 0.2, bc[2] - bh[2] + 0.15), (bh[0] - 0.25, bh[1] - 0.2, 0.28), paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def toy_stego(head=0.8, plates=1.0, body=1.0, spikes=True, mk=None, kentro=False):
    """Stegosaurus: an arched back peaking over the hips, a small head held low, front legs shorter
    than the back legs, two alternating rows of separate kite-shaped plates (gaps between them, so it
    never reads as a sail), and a four-spike thagomizer swinging out from the tail tip."""
    sh = []
    H = head
    bc = (0, 0.9, 3.0)
    bh = (1.6 * body, 2.4 * body, 1.35 * body)
    sh += [bx(B, bc, bh, 0.55),
           bx(B, (0, bc[1] + 0.8, bc[2] + 0.7), (1.45 * body, 1.4, 0.9), 0.5)]                    # hip hump
    lz = bc[2] - bh[2]
    for name, sx, ky, k in (("LegFL", -1, -0.62, 0.78), ("LegFR", 1, -0.62, 0.78), ("LegBL", -1, 0.55, 1.0), ("LegBR", 1, 0.55, 1.0)):
        x, y = sx * 1.15 * body, bc[1] + ky * bh[1] * 1.1
        h = (lz + 0.35) / 2 * (1.0 if k == 1.0 else 1.0)
        sh.append(bx(name, (x, y, h), (0.55 if k < 1 else 0.68, 0.62, h), 0.15))
        for cx in (-0.28, 0.0, 0.28):
            sh.append(bx("Belly", (x + cx, y - 0.68, 0.15), (0.12, 0.08, 0.15)))
    # neck sloping down to a small low head
    nb = (0, bc[1] - bh[1] - 0.2, bc[2] - 0.2)
    A = (0, nb[1] - 1.5 * H, bc[2] - 0.85)
    sh += [bx(B, nb, (1.0, 0.75, 0.85), 0.3),
           bx(B, (0, nb[1] - 0.8, nb[2] - 0.35), (0.85, 0.6, 0.7), 0.3),
           bx(B, A, (0.95 * H, 1.15 * H, 0.85 * H), 0.3, group=G),
           bx(B, (0, A[1] - 1.25 * H, A[2] - 0.2 * H), (0.7 * H, 0.55 * H, 0.6 * H), 0.25, group=G),
           bx("Accent", (0, A[1] - 1.8 * H, A[2] - 0.3 * H), (0.45 * H, 0.2, 0.35 * H), 0.1, group=G),
           bx(B, (0, A[1] - 1.05 * H, A[2] - 0.85 * H), (0.7 * H, 0.7 * H, 0.2), 0.1, group=J),
           bx("Mouth", (0, A[1] - 1.45 * H, A[2] - 0.62 * H), (0.6 * H, 0.35 * H, 0.06), group=G)]
    eyes(sh, (0.95 * H, A[1] - 0.25 * H, A[2] + 0.15 * H), size=0.9 * H, angry=False)
    ty0 = bc[1] + bh[1]
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.6 * H, A[2] - 0.6 * H), "Tail": (0, ty0, bc[2] + 0.2)}
    # tail rising slightly then level
    y = ty0 + 0.2
    tz = bc[2] + 0.35
    for i, (sx_, sy_, sz_) in enumerate([(1.0, 0.85, 0.8), (0.72, 0.85, 0.6), (0.48, 0.75, 0.42), (0.3, 0.6, 0.3)]):
        y += sy_
        sh.append(bx(B, (0, y, tz - 0.15 * i), (sx_, sy_, sz_), 0.2, group=T))
        y += sy_ - 0.1
    tip = (0, y, tz - 0.5)
    # plates along the arch: kite shapes (stacked boxes narrowing to a point), alternating sides
    n = 7
    for i in range(n):
        t = i / (n - 1)
        yy = bc[1] - bh[1] * 0.95 + t * (bh[1] * 2.0 + 2.6)
        arch = math.sin(math.pi * min(1.0, 0.15 + t * 0.95))
        zb = bc[2] + bh[2] * 0.75 + 0.75 * arch - max(0.0, yy - ty0) * 0.12
        size = (0.6 + 0.85 * arch) * plates
        side = 0.3 if i % 2 else -0.3
        gr = T if yy > ty0 else ""
        if kentro and t > 0.55:
            sh.append(S("cap", "EyeWhite", (side, yy, zb), (side * 3.2, yy + 0.2, zb + 1.4 * size), 0.32, 0.18, group=gr))
            continue
        for k, (wk, hk) in enumerate(((0.55, 0.0), (0.8, 0.45), (0.6, 0.95), (0.3, 1.35))):
            sh.append(bx("Accent", (side, yy, zb + hk * size), (0.16, wk * size * 0.8, 0.3 * size), 0.0, group=gr))
    if spikes:
        for sx in (-1, 1):
            for dy in (-0.35, 0.35):
                sh.append(S("cap", "EyeWhite", add(tip, (0, dy, 0.1)), add(tip, (sx * 1.55, dy + 0.35, 0.85)), 0.32, 0.2, group=T))
    sh.append(bx("Belly", (0, bc[1] - 0.2, bc[2] - bh[2] + 0.15), (bh[0] - 0.25, bh[1] - 0.2, 0.25), paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def toy_ankylo(head=0.95, body=1.0, mk=None):
    """Ankylosaurus: wide, low tank. A domed armour shell hanging past the legs with rows of studded
    osteoderms, side spikes, a small horned head and a long tail ending in a big bony club. Stubby
    legs mostly hidden under the shell."""
    sh = []
    H = head
    bc = (0, 0.9, 2.2)
    bh = (2.1 * body, 2.4 * body, 1.05 * body)
    lz = bc[2] - bh[2]
    for name, sx, ky in (("LegFL", -1, -0.55), ("LegFR", 1, -0.55), ("LegBL", -1, 0.55), ("LegBR", 1, 0.55)):
        x, y = sx * 1.35 * body, bc[1] + ky * bh[1]
        h = (lz + 0.35) / 2
        sh.append(bx(name, (x, y, h), (0.6, 0.62, h), 0.15))
        for cx in (-0.28, 0.0, 0.28):
            sh.append(bx("Belly", (x + cx, y - 0.68, 0.15), (0.12, 0.08, 0.15)))
    # shell: a wide dome (ellipsoid) over a flat body slab, shell rim overhanging the legs
    sh += [S("ell", "Belly", (0, bc[1], bc[2] + 0.35), (bh[0] + 0.25, bh[1] + 0.15, bh[2] + 0.55)),
           bx(B, bc, (bh[0] - 0.2, bh[1], bh[2]), 0.4)]
    # osteoderm rows on the dome (dark studs) and big side spikes
    for ky in (-0.7, -0.25, 0.2, 0.65):
        for kx in (-0.75, -0.25, 0.25, 0.75):
            z = bc[2] + 0.35 + (bh[2] + 0.55) * math.sqrt(max(0.0, 1 - kx * kx * 0.9 - ky * ky * 0.9)) + 0.05
            sh.append(bx("Accent", (kx * bh[0], bc[1] + ky * bh[1], z), (0.24, 0.24, 0.2)))
    for ky in (-0.75, -0.25, 0.25, 0.75):
        sh.append(S("cap", "EyeWhite", (bh[0] + 0.1, bc[1] + ky * bh[1], bc[2] + 0.1), (bh[0] + 0.85, bc[1] + ky * bh[1] + 0.2, bc[2] + 0.15), 0.3, 0.17, mirror=True))
    # head: small, wide, low, with corner horns
    nb = (0, bc[1] - bh[1] - 0.2, bc[2] - 0.15)
    A = (0, nb[1] - 1.1 * H, bc[2] - 0.25)
    sh += [bx(B, nb, (1.05, 0.55, 0.75), 0.3),
           bx(B, A, (1.2 * H, 1.0 * H, 0.85 * H), 0.3, group=G),
           bx(B, (0, A[1] - 1.1 * H, A[2] - 0.2 * H), (0.85 * H, 0.45 * H, 0.6 * H), 0.25, group=G),
           bx("Accent", (0, A[1] - 1.55 * H, A[2] - 0.3 * H), (0.55 * H, 0.18, 0.35 * H), 0.1, group=G),
           bx(B, (0, A[1] - 0.95 * H, A[2] - 0.8 * H), (0.75 * H, 0.65 * H, 0.2), 0.1, group=J),
           bx("Mouth", (0, A[1] - 1.35 * H, A[2] - 0.6 * H), (0.65 * H, 0.35 * H, 0.06), group=G)]
    for sx in (-1, 1):
        sh.append(S("cap", "EyeWhite", (sx * 1.0 * H, A[1] + 0.5 * H, A[2] + 0.55 * H), (sx * 1.55 * H, A[1] + 0.85 * H, A[2] + 0.75 * H), 0.26, 0.17, group=G))
    eyes(sh, (1.2 * H, A[1] - 0.25 * H, A[2] + 0.1 * H), size=0.85 * H, angry=False)
    ty0 = bc[1] + bh[1]
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.6 * H, A[2] - 0.6 * H), "Tail": (0, ty0, bc[2])}
    # long stiff tail and a big two-lobed club
    y = ty0 + 0.2
    for i, (sx_, sy_, sz_) in enumerate([(0.85, 0.8, 0.6), (0.6, 0.8, 0.45), (0.42, 0.8, 0.35), (0.32, 0.7, 0.3)]):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] - 0.1 - 0.1 * i), (sx_, sy_, sz_), 0.15, group=T))
        y += sy_ - 0.1
    for sx in (-1, 1):
        sh.append(S("ell", "Accent", (sx * 0.5, y + 0.45, bc[2] - 0.45), (0.65, 0.7, 0.55), group=T))
    sh.append(bx("Belly", (0, bc[1], bc[2] - bh[2] + 0.15), (bh[0] - 0.4, bh[1] - 0.3, 0.22), paint=True))
    return sh, joints


def toy_sauro(neck="up", head=1.0, body=1.0, legs=1.0, tail=1.0, feats=(), mk=None):
    """Long-necked sauropods. A big deep body on tall pillar legs, a long neck and a small head.
      up    Brachiosaurus / Mamenchisaurus: front legs longer than the back (shoulders high), neck
            rising almost straight up, short tail
      long  Diplodocus / Amargasaurus: level back, neck reaching forward and up at ~35 degrees,
            a very long whip tail
    (The generic quad gave them short legs and short necks, so they read as small lizards.)"""
    sh = []
    feats = set(feats)
    H = head
    bc = (0, 1.2, 4.2 * legs)
    bh = (1.85 * body, 2.6 * body, 1.6 * body)
    front, back = (1.25, 1.0) if neck == "up" else (1.0, 1.0)
    sh += [bx(B, bc, bh, 0.6),
           bx(B, (0, bc[1] - bh[1] * 0.65, bc[2] + (0.55 if neck == "up" else 0.15)), (bh[0] * 0.92, 1.2, bh[2] * 0.95), 0.55)]  # chest
    for name, sx, ky, k in (("LegFL", -1, -0.62, front), ("LegFR", 1, -0.62, front), ("LegBL", -1, 0.62, back), ("LegBR", 1, 0.62, back)):
        x, y = sx * 1.25 * body, bc[1] + ky * bh[1]
        top = bc[2] - bh[2] * 0.5 + (0.6 if k > 1 else 0.0)
        h = top / 2
        sh.append(bx(name, (x, y, h), (0.72, 0.76, h), 0.15))
        for cx in (-0.3, 0.0, 0.3):
            sh.append(bx("Belly", (x + cx, y - 0.82, 0.15), (0.13, 0.09, 0.15)))
    # neck: a chain of shrinking blocks from the chest to the head
    base = (0, bc[1] - bh[1] - 0.3, bc[2] + (0.9 if neck == "up" else 0.4))
    if neck == "up":
        steps = [(0, -0.35, 1.15), (0, -0.35, 1.15), (0, -0.3, 1.1), (0, -0.25, 1.05), (0, -0.2, 1.0)]
    else:
        steps = [(0, -0.95, 0.6), (0, -0.95, 0.6), (0, -0.95, 0.55), (0, -0.9, 0.5), (0, -0.85, 0.45)]
    p = base
    pts = []
    for i, d in enumerate(steps):
        p = add(p, d)
        r = 1.0 - 0.09 * i
        sh.append(bx(B, p, (0.78 * r, 0.7 * r, 0.75 * r), 0.3))
        sh.append(bx("Belly", add(p, (0, -0.5 * r, -0.12)), (0.6 * r, 0.28, 0.6 * r), paint=True))
        pts.append(p)
    A = add(p, (0, -0.85 * H, 0.45 * H))
    sh += [bx(B, A, (0.85 * H, 0.95 * H, 0.75 * H), 0.3, group=G),
           bx(B, add(A, (0, -1.05 * H, -0.2 * H)), (0.65 * H, 0.45 * H, 0.5 * H), 0.25, group=G),
           bx(B, add(A, (0, -0.95 * H, -0.75 * H)), (0.6 * H, 0.5 * H, 0.18 * H), 0.1, group=J),
           bx("Mouth", add(A, (0, -1.25 * H, -0.55 * H)), (0.55 * H, 0.32 * H, 0.06), group=G)]
    eyes(sh, (0.85 * H, A[1] - 0.2 * H, A[2] + 0.15 * H), size=0.8 * H, angry=False)
    if "nasal" in feats:   # Brachiosaurus: tall nasal crest over the eyes
        sh.append(bx("Accent", add(A, (0, -0.25 * H, 0.95 * H)), (0.55 * H, 0.65 * H, 0.4 * H), 0.2, group=G))
    if "neck_spines" in feats:   # Amargasaurus: twin rows of tall spines along the neck
        for q in pts:
            sh.append(S("cap", "Accent", add(q, (0.3, 0, 0.5)), add(q, (0.45, 0.35, 2.1)), 0.24, 0.17, mirror=True))
    if "neck_bands" in feats:    # Mamenchisaurus: bright bands up the very long neck
        for q in pts[::2]:
            sh.append(bx("Accent", q, (0.8, 0.3, 0.8), paint=True))
    ty0 = bc[1] + bh[1]
    joints = {"Head": base, "Jaw": add(A, (0, -0.6 * H, -0.55 * H)), "Tail": (0, ty0, bc[2])}
    # tail
    n = 4 if neck == "up" else 7
    y = ty0 + 0.2
    z = bc[2] + 0.1
    for i in range(n):
        f = 1 - i / (n + 1)
        sy_ = 0.85 * tail
        y += sy_
        z -= 0.35 if neck == "up" else (0.18 if i < 3 else 0.02)
        sh.append(bx(B, (0, y, z), (0.95 * f, sy_, 0.85 * f), 0.15, group=T))
        y += sy_ - 0.1
    sh.append(bx("Belly", (0, bc[1], bc[2] - bh[2] + 0.2), (bh[0] - 0.3, bh[1] - 0.3, 0.3), paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def _toothy_jaw(sh, A, H, hw, hl, snout, f):
    """Open toothy mouth under a skull at A: dark mouth slab, upper teeth one block apart, lower jaw (J)."""
    C = TOY_CELL
    sy = A[1] - hl - 0.85 * snout * H
    jy = sy + 0.15
    sh.append(bx("Mouth", (0, jy, A[2] - 1.35 * H), (1.0 * f * H, 1.05 * snout * H, 0.3 * H), group=G))
    mz = int(math.floor((A[2] - 1.35 * H) / C))
    y_front = A[1] - hl - 1.7 * snout * H
    ixs = int(math.floor(1.0 * f * H / C - 0.5))
    iy = int(math.floor((A[1] - 0.2 * H) / C))
    while iy * C > y_front + 0.2:
        sh.append(cells("EyeWhite", (ixs, ixs), (iy, iy), (mz, mz), G))
        iy -= 2
    sh.append(cells("EyeWhite", (1, 1), (iy + 1, iy + 1), (mz, mz), G))
    sh += [bx(B, (0, jy + 0.1, A[2] - 2.0 * H), (1.15 * f * H, 1.1 * snout * H, 0.4 * H), 0.15, group=J),
           bx("Belly", (0, jy + 0.1, A[2] - 2.25 * H), (0.95 * f * H, 0.95 * snout * H, 0.2), paint=True, group=J),
           bx("Mouth", (0, jy + 0.3, A[2] - 1.65 * H), (0.8 * f * H, 0.8 * snout * H, 0.22), group=J)]
    return sy


REX_KINDS = {
    # skull width, skull depth, snout length, arms, signature features
    "trex":   dict(skull=1.4, deep=1.2, snout=1.05, arms="tiny", feats=("knobs",)),
    "giga":   dict(skull=1.15, deep=1.0, snout=1.35, arms="short", feats=("brow_horns", "snout_ridge", "back_spikes")),
    "yuty":   dict(skull=1.15, deep=1.0, snout=1.35, arms="short", feats=("tuft", "mane")),
    "allo":   dict(skull=1.1, deep=1.0, snout=1.3, arms="short", feats=("brow_horns", "snout_ridge")),
    "carno":  dict(skull=1.15, deep=1.05, snout=0.8, arms="tiny", feats=("bull_horns",)),
    "cerato": dict(skull=1.1, deep=1.0, snout=1.3, arms="short", feats=("nose_horn", "brow_horns", "back_spikes")),
    "dilo":   dict(skull=1.0, deep=0.95, snout=1.15, arms="short", feats=("double_crest", "frill")),
    "cryo":   dict(skull=1.1, deep=1.0, snout=1.15, arms="short", feats=("fan_crest",)),
    "bary":   dict(skull=0.95, deep=0.85, snout=1.9, arms="thumb", feats=("snout_ridge",)),
    "concav": dict(skull=1.05, deep=1.0, snout=1.3, arms="short", feats=("hump", "tuft")),
}


def toy_rex(kind="trex", head=1.0, body=1.0, w=1.0, mk="stripes"):
    """Meat-eaters on two legs: level back (not standing up like a kangaroo), a big head pushed forward
    on a thick neck, heavy thighs, a long tail balancing the head. kind picks a preset (REX_KINDS):
      trex    very deep, wide skull, tiny two-finger arms, brow knobs
      giga    longer, narrower skull, brow horns, a ridge of back spikes
      yuty    T-rex-like body with a fluffy feather mane
      allo    brow horns and a ridge along the snout
      carno   short deep head with two big bull horns, tiny arms
      cerato  a tall blade horn on the nose, brow horns, back spikes
      dilo    twin crests on top of the head and a neck frill
      cryo    a crest across the head like a fan
      bary    a long, low crocodile snout and big thumb claws
      concav  a tall pointed hump over the hips and a feather tuft"""
    P = REX_KINDS[kind]
    feats = set(P["feats"])
    sh = []
    H = head
    bc = (0, 0.7, 4.3)
    bh = (1.45 * w, 2.1 * body, 1.3)
    sh += [bx(B, bc, bh, 0.5),
           bx(B, (0, bc[1] - 1.6 * body, bc[2] - 0.15), (1.35 * w, 1.1, 1.4), 0.45)]           # deep chest
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        x = sx * 1.2 * w
        sh += [bx(leg, (x, 0.9, 3.3), (0.72 * w, 1.15, 1.15), 0.35),
               bx(leg, (x, 1.1, 1.4), (0.52 * w, 0.52, 1.3), 0.15),
               bx(leg, (x, 0.55, 0.22), (0.72 * w, 1.05, 0.22), 0.1)]
        for cx in (-0.42, 0.0, 0.42):
            sh.append(bx("EyeWhite", (x + cx * w, -0.6, 0.2), (0.15, 0.15, 0.2)))
    nb = (0, bc[1] - 2.5 * body, bc[2] + 0.55)
    sh.append(bx(B, nb, (1.15 * w, 0.85, 1.1), 0.35))
    A = (0, nb[1] - 1.55 * H, nb[2] + 0.75 - (0.35 if kind == "bary" else 0.0))
    hw, hl, hh = P["skull"] * H, 1.4 * H, 1.2 * P["deep"] * H
    snout = P["snout"]
    f = hw / (1.55 * H)
    sh.append(bx(B, A, (hw, hl, hh), 0.35, group=G))
    sy = A[1] - hl - 0.85 * snout * H
    snz = A[2] - 0.2 * H
    sh.append(bx(B, (0, sy, snz), (1.25 * f * H, 0.9 * snout * H, 0.95 * H * (0.8 if kind == "bary" else 1.0)), 0.3, group=G))
    sh.append(bx("Accent", (0.75 * f * H, sy - 0.7 * snout * H, snz + 0.6 * H), (0.18, 0.18, 0.15), mirror=True, group=G))
    _toothy_jaw(sh, A, H, hw, hl, snout, f)
    eyes(sh, (hw, A[1] - 0.35 * H, A[2] + 0.35 * H), size=H, angry=True)
    top = A[2] + hh
    if "knobs" in feats:
        for sx in (-1, 1):
            sh.append(bx("Accent", (sx * hw * 0.8, A[1] - 0.1 * H, top + 0.1), (0.32, 0.4, 0.25), group=G))
    if "brow_horns" in feats:
        sh.append(S("cap", "EyeWhite", (0.85 * hw, A[1] - 0.45, top - 0.1), (1.15 * hw, A[1] - 0.7, top + 0.85), 0.36, 0.22, mirror=True, group=G))
    if "snout_ridge" in feats:
        sh.append(bx("Accent", (0, sy + 0.1, snz + 0.95 * H * (0.8 if kind == "bary" else 1.0) + 0.15), (0.32, 0.85 * snout * H, 0.2), group=G))
    if "bull_horns" in feats:   # Carnotaurus: thick horns out sideways and up from above the eyes
        sh.append(S("cap", "EyeWhite", (0.7 * hw, A[1] - 0.1, top - 0.15), (1.9 * hw, A[1] + 0.1, top + 1.3), 0.5, 0.26, mirror=True, group=G))
    if "nose_horn" in feats:    # Ceratosaurus: a tall blade on the nose
        sh.append(S("cap", "EyeWhite", (0, sy + 0.1, snz + 0.85 * H), (0, sy - 0.25, snz + 2.6 * H), 0.55 * H, 0.26 * H, group=G))
    if "double_crest" in feats:  # Dilophosaurus: two tall thin crests along the top of the head
        for sx in (-1, 1):
            for k, (dy, hz) in enumerate(((-1.0, 0.45), (-0.25, 0.85), (0.45, 0.6))):
                sh.append(bx("Accent", (sx * 0.4 * H, A[1] + dy * H, top + hz * 0.5 + 0.05), (0.2, 0.42 * H, hz * 0.5 + 0.1), group=G))
    if "frill" in feats:        # Dilophosaurus neck frill: a wide flap behind the head
        sh += [bx("Accent", (0, A[1] + hl + 0.25, A[2] - 0.1), (2.3 * H, 0.2, 1.6 * H), 0.35, group=G),
               bx("Belly", (0, A[1] + hl + 0.12, A[2] - 0.1), (1.7 * H, 0.15, 1.15 * H), 0.25, group=G, paint=True)]
    if "fan_crest" in feats:    # Cryolophosaurus: a crest across the head, tallest in the middle
        for x in (-0.9, -0.45, 0.0, 0.45, 0.9):
            h = 1.05 - abs(x) * 0.55
            sh.append(bx("Accent", (x * H, A[1] - 0.55, top + h * 0.5), (0.22, 0.3, h * 0.5 + 0.05), group=G))
    if "tuft" in feats:
        for i, (x, h) in enumerate(((-0.4, 0.7), (0.0, 1.0), (0.4, 0.7))):
            sh.append(bx("Accent", (x, A[1] + 0.5 + i * 0.1, top + h * 0.55), (0.22, 0.4, h * 0.55), group=G))
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.4 * H, A[2] - hh * 0.9), "Tail": (0, bc[1] + bh[1], bc[2])}
    # arms
    ax, ay, az = 1.4 * w, bc[1] - 1.9 * body, 3.6
    if P["arms"] == "tiny":
        sh += [bx(B, (ax, ay, az), (0.28, 0.32, 0.45), 0.1, mirror=True),
               bx("EyeWhite", (ax, ay - 0.35, az - 0.45), (0.15, 0.15, 0.15), mirror=True)]
    else:
        L = 1.25 if P["arms"] == "thumb" else 1.0
        sh += [bx(B, (ax, ay, az), (0.32, 0.4, 0.55), 0.1, mirror=True),
               bx(B, (ax + 0.05, ay - 0.55 * L, az - 0.55 * L), (0.28, 0.45 * L, 0.28), 0.1, mirror=True)]
        if P["arms"] == "thumb":   # Baryonyx: a big hooked thumb claw
            hand = (ax + 0.05, ay - 1.1 * L, az - 0.6 * L)
            sh.append(S("cap", "EyeWhite", hand, add(hand, (0.05, -0.9, -0.55)), 0.28, 0.2, mirror=True))
        else:
            sh.append(bx("EyeWhite", (ax + 0.05, ay - 1.05, az - 0.6), (0.15, 0.2, 0.15), mirror=True))
    # long tail, level with the back
    ty0 = bc[1] + bh[1]
    y = ty0 + 0.2
    for i, (sx_, sy_, sz_) in enumerate([(1.15, 0.9, 1.05), (0.9, 0.9, 0.82), (0.68, 0.85, 0.62), (0.48, 0.8, 0.45), (0.3, 0.65, 0.3)]):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] + 0.15 - 0.05 * i), (sx_ * w, sy_, sz_), 0.25 if i < 3 else 0.1, group=T))
        y += sy_ - 0.1
    if "back_spikes" in feats:
        for ky in (-1.6, -0.7, 0.2, 1.1, 2.0):
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] + 0.3), (0.24, 0.32, 0.38)))
        for i in range(3):
            sh.append(bx("Accent", (0, ty0 + 1.2 + i * 1.6, bc[2] + 1.05 - 0.2 * i), (0.22, 0.3, 0.3), group=T))
    if "hump" in feats:         # Concavenator: a tall pointed hump just in front of the tail
        for k, (ky, h) in enumerate(((0.6, 0.9), (1.2, 1.9), (1.8, 2.6), (2.3, 1.3))):
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] - 0.1 + h * 0.5), (0.4, 0.32, h * 0.5), 0.05))
    if "mane" in feats:         # shaggy feather mane over neck, back and tail tip
        sh += [bx("Accent", (0, bc[1] - 0.8, bc[2] + bh[2] + 0.15), (bh[0] * 0.85, bh[1] * 0.9, 0.35), 0.15),
               bx("Accent", (0, nb[1], nb[2] + 1.0), (0.95 * w, 0.8, 0.35), 0.15)]
        for x in (-0.5, 0.0, 0.5):
            sh.append(bx("Accent", (x, y + 0.4, bc[2] - 0.05), (0.22, 0.75, 0.15), group=T))
    sh.append(bx("Belly", (0, bc[1] - 1.5, bc[2] - 0.55), (bh[0] - 0.2, 1.0, bh[2] - 0.15), 0.2, paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


RAPTOR_KINDS = {
    "compy":  dict(body=0.85, snout=0.85, skull=1.0, arms="claws", tail=1.0, beak=False, angry=False, feats=("tuft",)),
    "velo":   dict(body=1.0, snout=1.45, skull=0.85, arms="folded", tail=1.0, beak=False, angry=True, feats=("tuft", "sickle", "tail_fan")),
    "micro":  dict(body=0.9, snout=1.1, skull=0.9, arms="spread", tail=1.1, beak=False, angry=True, feats=("tuft", "sickle", "tail_fan", "leg_wings")),
    "archae": dict(body=0.85, snout=0.8, skull=0.95, arms="spread", tail=1.0, beak=True, angry=False, feats=("tuft", "tail_fringe")),
}


def toy_raptor(kind="velo", head=1.0, mk="stripes"):
    """Small feathered hunters: a slim level body on long thin legs, a long stiff tail, the head held
    forward on an S neck. kind (RAPTOR_KINDS):
      compy   tiny and friendly, short snout, little grabbing hands
      velo    long low snout, folded feathered arms, a raised sickle claw, a feather fan on the tail
      micro   four wings: half-open arm wings plus feathers on the legs, long tail fan
      archae  a bird: toothy beak, half-open wings, a feather fringe down both sides of the tail
    (The generic biped stood them upright with big square heads.)"""
    P = RAPTOR_KINDS[kind]
    feats = set(P["feats"])
    b = P["body"]
    H = head
    sh = []
    bc = (0, 0.5, 3.4)
    bh = (0.95 * b, 1.6 * b, 0.9 * b)
    sh += [bx(B, bc, bh, 0.4),
           bx(B, (0, bc[1] - 1.2 * b, bc[2] + 0.15), (0.85 * b, 0.75, 0.85 * b), 0.35)]           # chest
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        x = sx * 0.75 * b
        sh += [bx(leg, (x, 0.6, 2.6), (0.45, 0.7, 0.75), 0.2),
               bx(leg, (x, 0.85, 1.25), (0.26, 0.26, 1.25), 0.05),
               bx(leg, (x, 0.35, 0.15), (0.4, 0.7, 0.15), 0.05)]
        for cx in (-0.25, 0.25):
            sh.append(bx("Accent", (x + cx, -0.45, 0.15), (0.12, 0.12, 0.15)))
        if "sickle" in feats:    # the raised killing claw
            sh.append(S("cap", "EyeWhite", (x, 0.0, 0.35), (x, -0.3, 1.05), 0.24, 0.2))
        if "leg_wings" in feats:  # Microraptor's hind-wing feathers
            sh.append(bx("Accent", (x + sx * 0.45, 0.9, 2.2), (0.18, 0.95, 0.6), 0.05))
    # S neck and head held forward
    nb = (0, bc[1] - 1.75 * b, bc[2] + 0.55)
    sh.append(bx(B, nb, (0.55 * b, 0.5, 0.65), 0.2))
    A = (0, nb[1] - 0.95 * H, nb[2] + 0.75)
    hw, hl, hh = 0.75 * P["skull"] * H, 0.9 * H, 0.72 * H
    sh.append(bx(B, A, (hw, hl, hh), 0.25, group=G))
    sn = P["snout"]
    sy = A[1] - hl - 0.55 * sn * H
    snz = A[2] - 0.15 * H
    if P["beak"]:
        sh += [bx(B, (0, sy + 0.1, snz), (0.55 * H, 0.5 * sn * H, 0.45 * H), 0.2, group=G),
               bx("Accent", (0, sy - 0.5 * sn * H, snz - 0.1 * H), (0.35 * H, 0.35 * H, 0.3 * H), 0.1, group=G)]
    else:
        sh.append(bx(B, (0, sy, snz), (0.6 * H, 0.6 * sn * H, 0.5 * H), 0.2, group=G))
    # mouth: dark line, a few teeth, lower jaw
    sh += [bx("Mouth", (0, sy + 0.1, snz - 0.55 * H), (0.5 * H, 0.6 * sn * H, 0.1), group=G),
           bx(B, (0, sy + 0.2, snz - 0.8 * H), (0.5 * H, 0.6 * sn * H, 0.2), 0.08, group=J)]
    if not P["beak"] or kind == "archae":
        for k in range(2 if sn < 1.0 else 3):
            sh.append(bx("EyeWhite", (0.35 * H, sy - 0.35 * sn * H + k * 0.55, snz - 0.62 * H), (0.12, 0.12, 0.14), mirror=True, group=G))
    eyes(sh, (hw, A[1] - 0.15 * H, A[2] + 0.12 * H), size=0.9 * H, angry=P["angry"])
    top = A[2] + hh
    if "tuft" in feats:
        for i, (x, h) in enumerate(((-0.3, 0.55), (0.0, 0.85), (0.3, 0.55))):
            sh.append(bx("Accent", (x, A[1] + 0.45 + i * 0.12, top + h * 0.5), (0.18, 0.35, h * 0.5), group=G))
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.3 * H, snz - 0.7 * H), "Tail": (0, bc[1] + bh[1], bc[2])}
    # arms
    ax, ay, az = 0.9 * b, bc[1] - 1.3 * b, bc[2] - 0.05
    if P["arms"] == "claws":
        sh += [bx(B, (ax, ay - 0.2, az - 0.25), (0.2, 0.25, 0.45), 0.05, mirror=True),
               bx("Accent", (ax, ay - 0.45, az - 0.75), (0.14, 0.18, 0.14), mirror=True)]
    elif P["arms"] == "folded":   # feathered arms folded against the body
        sh += [bx(B, (ax, ay, az), (0.22, 0.45, 0.4), 0.05, mirror=True),
               bx("Accent", (ax + 0.15, ay + 0.55, az - 0.2), (0.18, 0.85, 0.4), 0.05, mirror=True),
               bx("EyeWhite", (ax, ay - 0.5, az - 0.3), (0.13, 0.15, 0.13), mirror=True)]
    else:                         # half-open wings, stepped feather tips
        sh.append(bx(B, (ax + 0.3, ay, az + 0.2), (0.4, 0.3, 0.2), 0.05, mirror=True))
        for k in range(4):
            sh.append(bx("Accent", (ax + 0.6 + k * 0.45, ay + 0.35 + k * 0.12, az + 0.25 + k * 0.12), (0.3, 0.75 - k * 0.12, 0.16), mirror=True))
    # long stiff tail
    ty0 = bc[1] + bh[1]
    y = ty0 + 0.1
    segs = [(0.72, 0.8, 0.66), (0.58, 0.75, 0.54), (0.45, 0.7, 0.42), (0.34, 0.65, 0.32)]
    for i, (sx_, sy_, sz_) in enumerate(segs):
        sy_ *= P["tail"]
        y += sy_
        z = bc[2] + 0.15 + 0.12 * i
        sh.append(bx(B, (0, y, z), (sx_ * b, sy_, sz_), 0.12, group=T))
        if "tail_fringe" in feats:   # Archaeopteryx: feathers down both sides of the tail
            sh.append(bx("Accent", (sx_ * b + 0.3, y, z), (0.3, sy_, 0.14), mirror=True, group=T))
        y += sy_ - 0.1
    if "tail_fan" in feats:
        for x in (-0.5, 0.0, 0.5):
            sh.append(bx("Accent", (x, y + 0.55, bc[2] + 0.6), (0.2, 0.75, 0.14), group=T))
    sh.append(bx("Belly", (0, bc[1] - 0.9, bc[2] - 0.45), (bh[0] - 0.15, 0.85, bh[2] - 0.2), 0.15, paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def toy_dome(kind="pachy", head=1.0, mk="stripes"):
    """Dome-headed plant-eaters on two legs, back level. A big skull with a bony dome and a beak.
      pachy    a huge round dome ringed by knobs at the back and sides
      dracorex a flat 'dragon' head: no dome, a crown of spikes sweeping back and knobs on the snout"""
    sh = []
    H = head
    bc = (0, 0.6, 3.6)
    bh = (1.3, 1.8, 1.15)
    sh += [bx(B, bc, bh, 0.45),
           bx(B, (0, bc[1] - 1.3, bc[2] + 0.2), (1.15, 0.9, 1.1), 0.4)]
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        x = sx * 1.0
        sh += [bx(leg, (x, 0.75, 2.6), (0.6, 0.9, 0.9), 0.25),
               bx(leg, (x, 0.95, 1.1), (0.42, 0.42, 1.1), 0.1),
               bx(leg, (x, 0.5, 0.18), (0.55, 0.85, 0.18), 0.08)]
        for cx in (-0.3, 0.0, 0.3):
            sh.append(bx("Accent", (x + cx, -0.4, 0.16), (0.12, 0.12, 0.16)))
    nb = (0, bc[1] - 2.0, bc[2] + 0.75)
    sh.append(bx(B, nb, (0.85, 0.65, 0.85), 0.3))
    A = (0, nb[1] - 1.15 * H, nb[2] + 0.85)
    hw, hl, hh = 1.0 * H, 1.05 * H, 0.85 * H
    sh += [bx(B, A, (hw, hl, hh), 0.35, group=G),
           bx(B, (0, A[1] - 1.25 * H, A[2] - 0.25 * H), (0.7 * H, 0.5 * H, 0.55 * H), 0.25, group=G),
           bx("Accent", (0, A[1] - 1.75 * H, A[2] - 0.35 * H), (0.45 * H, 0.25 * H, 0.38 * H), 0.1, group=G),
           bx(B, (0, A[1] - 1.05 * H, A[2] - 0.85 * H), (0.62 * H, 0.65 * H, 0.18), 0.08, group=J),
           bx("Mouth", (0, A[1] - 1.4 * H, A[2] - 0.66 * H), (0.58 * H, 0.35 * H, 0.06), group=G)]
    eyes(sh, (hw, A[1] - 0.35 * H, A[2] + 0.05 * H), size=H, angry=(kind == "dracorex"))
    top = A[2] + hh
    if kind == "pachy":
        sh.append(S("ell", "Belly", (0, A[1] + 0.2 * H, top - 0.2), (hw * 1.05, hl * 1.05, 1.45 * H), group=G))
        for sx in (-1, 1):
            for ky in (-0.5, 0.0, 0.5, 0.95):
                sh.append(bx("Accent", (sx * hw * 1.05, A[1] + 0.2 * H + ky * hl, top - 0.35), (0.22, 0.22, 0.22), group=G))
        for kx in (-0.5, 0.0, 0.5):
            sh.append(bx("Accent", (kx * hw, A[1] + 0.2 * H + hl * 1.05, top - 0.3), (0.22, 0.22, 0.22), group=G))
    else:
        sh.append(S("ell", "Belly", (0, A[1] + 0.1 * H, top - 0.1), (hw * 0.9, hl * 0.95, 0.6 * H), group=G))
        for sx in (-1, 1):
            for k, (dy, dz, L) in enumerate(((0.2, 0.55, 1.3), (0.7, 0.3, 1.5), (1.1, -0.05, 1.2))):
                p = (sx * hw * 0.8, A[1] + dy * H, top - 0.2 + dz * H * 0.3)
                sh.append(S("cap", "EyeWhite", p, (p[0] + sx * 0.45 * L, p[1] + 0.8 * L, p[2] + 0.55 * L), 0.28, 0.2, group=G))
        for ky in (-1.05, -1.45):
            sh.append(S("cap", "Accent", (0, A[1] + ky * H, A[2] + 0.2 * H), (0, A[1] + ky * H - 0.1, A[2] + 0.75 * H), 0.24, 0.2, group=G))
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.6 * H, A[2] - 0.7 * H), "Tail": (0, bc[1] + bh[1], bc[2])}
    ax, ay, az = 1.2, bc[1] - 1.6, bc[2] - 0.1
    sh += [bx(B, (ax, ay, az), (0.26, 0.32, 0.5), 0.08, mirror=True),
           bx("Accent", (ax, ay - 0.3, az - 0.55), (0.16, 0.16, 0.16), mirror=True)]
    ty0 = bc[1] + bh[1]
    y = ty0 + 0.15
    for i, (sx_, sy_, sz_) in enumerate([(0.95, 0.85, 0.85), (0.72, 0.85, 0.65), (0.5, 0.8, 0.46), (0.32, 0.7, 0.3)]):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] + 0.1 - 0.05 * i), (sx_, sy_, sz_), 0.2, group=T))
        if kind == "dracorex" and i < 3:
            sh.append(bx("Accent", (0, y, bc[2] + 0.1 + sz_ + 0.15), (0.2, 0.3, 0.25), group=T))
        y += sy_ - 0.1
    if kind == "dracorex":
        for ky in (-1.2, -0.4, 0.4, 1.2):
            sh.append(bx("Accent", (0, bc[1] + ky, bc[2] + bh[2] + 0.25), (0.22, 0.3, 0.32)))
    sh.append(bx("Belly", (0, bc[1] - 1.0, bc[2] - 0.45), (bh[0] - 0.2, 0.95, bh[2] - 0.2), 0.15, paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def toy_hadro(crest="tube", head=1.0, body=1.0, mk=None):
    """Duck-bills and Iguanodon on all fours: high hips, shorter front legs, a long level tail, the neck
    curving up to a head held high. Each crest is one solid shape so it survives the blocks:
      tube     Parasaurolophus: a long thick tube sweeping back from the skull
      helmet   Corythosaurus: a tall rounded helmet on top
      unicorn  Tsintaosaurus: a long horn pointing up and forward, with a bulb on the end
      thumb    Iguanodon: no crest, a beak instead of a bill, big thumb spikes on the front feet
    (The generic biped stood them upright like a kangaroo, with thin stair-step crests.)"""
    sh = []
    H = head
    bc = (0, 0.9, 3.5)
    bh = (1.55 * body, 2.3 * body, 1.3 * body)
    sh += [bx(B, bc, bh, 0.55),
           bx(B, (0, bc[1] + 0.9, bc[2] + 0.35), (1.45 * body, 1.3, 1.05), 0.5),                  # hips
           bx(B, (0, bc[1] - 1.8 * body, bc[2] - 0.3), (1.3 * body, 1.0, 1.1), 0.45)]            # shoulders
    lz = bc[2] - bh[2]
    for name, sx in (("LegBL", -1), ("LegBR", 1)):
        x, y = sx * 1.2 * body, bc[1] + 1.0
        sh += [bx(name, (x, y - 0.1, lz + 0.35), (0.62, 1.0, 0.95), 0.3),
               bx(name, (x, y, lz / 2), (0.5, 0.55, lz / 2), 0.15)]
        for cx in (-0.3, 0.0, 0.3):
            sh.append(bx("Belly", (x + cx, y - 0.62, 0.15), (0.12, 0.08, 0.15)))
    for name, sx in (("LegFL", -1), ("LegFR", 1)):
        x, y = sx * 1.0 * body, bc[1] - 2.1 * body
        top = bc[2] - 1.0
        sh.append(bx(name, (x, y, top / 2), (0.42, 0.45, top / 2), 0.12))
        if crest == "thumb":   # Iguanodon thumb spike, pointing up and in
            sh.append(S("cap", "EyeWhite", (x, y - 0.4, 0.9), (x * 0.8, y - 0.75, 1.9), 0.28, 0.2))
        else:
            sh.append(bx("Belly", (x, y - 0.45, 0.15), (0.3, 0.08, 0.15)))
    # neck rising to the head
    nb = (0, bc[1] - 2.7 * body, bc[2] + 0.2)
    sh += [bx(B, nb, (1.0, 0.75, 0.95), 0.35),
           bx(B, (0, nb[1] - 0.55, nb[2] + 0.8), (0.85, 0.65, 0.85), 0.3)]
    A = (0, nb[1] - 1.35 * H, nb[2] + 1.75)
    hw, hl, hh = 1.05 * H, 1.15 * H, 0.95 * H
    sh.append(bx(B, A, (hw, hl, hh), 0.35, group=G))
    if crest == "thumb":   # Iguanodon: horse-like head with a beak
        sh += [bx(B, (0, A[1] - 1.4 * H, A[2] - 0.3 * H), (0.8 * H, 0.75 * H, 0.65 * H), 0.3, group=G),
               bx("Accent", (0, A[1] - 2.15 * H, A[2] - 0.45 * H), (0.55 * H, 0.3 * H, 0.45 * H), 0.12, group=G)]
    else:                  # flat, wide duck bill
        sh += [bx(B, (0, A[1] - 1.35 * H, A[2] - 0.3 * H), (0.85 * H, 0.75 * H, 0.6 * H), 0.3, group=G),
               bx("Belly", (0, A[1] - 2.05 * H, A[2] - 0.55 * H), (1.05 * H, 0.5 * H, 0.38 * H), 0.2, group=G)]
    sh += [bx(B, (0, A[1] - 1.1 * H, A[2] - 0.95 * H), (0.75 * H, 0.8 * H, 0.22), 0.1, group=J),
           bx("Mouth", (0, A[1] - 1.5 * H, A[2] - 0.72 * H), (0.7 * H, 0.45 * H, 0.06), group=G)]
    eyes(sh, (hw, A[1] - 0.3 * H, A[2] + 0.15 * H), size=H, angry=False)
    top = A[2] + hh
    if crest == "tube":
        sh += [S("cap", "Accent", (0, A[1] + 0.2 * H, top - 0.2), (0, A[1] + 3.3 * H, top + 1.5 * H), 0.66 * H, 0.52 * H, group=G),
               S("cap", "Belly", (0, A[1] + 0.6 * H, top + 0.15), (0, A[1] + 3.0 * H, top + 1.45 * H), 0.22, 0.2, group=G, paint=True)]
    elif crest == "helmet":
        sh += [S("ell", "Accent", (0, A[1] - 0.05 * H, top + 0.35 * H), (0.42 * H, 1.2 * H, 1.25 * H), group=G),
               S("ell", "Belly", (0, A[1] - 0.05 * H, top + 0.35 * H), (0.5 * H, 0.55 * H, 0.75 * H), group=G, paint=True)]
    elif crest == "unicorn":
        tip = (0, A[1] - 1.2 * H, top + 2.7 * H)
        sh += [S("cap", "Accent", (0, A[1] - 0.1 * H, top - 0.2), tip, 0.4 * H, 0.3 * H, group=G),
               S("ell", "Belly", add(tip, (0, -0.15, 0.25)), (0.55 * H, 0.6 * H, 0.5 * H), group=G)]
    joints = {"Head": nb, "Jaw": (0, A[1] - 0.6 * H, A[2] - 0.8 * H), "Tail": (0, bc[1] + bh[1], bc[2] + 0.2)}
    ty0 = bc[1] + bh[1]
    y = ty0 + 0.2
    for i, (sx_, sy_, sz_) in enumerate([(1.05, 0.9, 0.95), (0.8, 0.9, 0.75), (0.58, 0.85, 0.55), (0.38, 0.75, 0.38)]):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] + 0.35 - 0.12 * i), (sx_, sy_, sz_), 0.2, group=T))
        y += sy_ - 0.1
    sh.append(bx("Belly", (0, bc[1] - 0.4, bc[2] - bh[2] + 0.15), (bh[0] - 0.25, bh[1] - 0.1, 0.25), paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


def toy_ornitho(kind="galli", head=1.0, mk=None):
    """Bird-like dinos on two long legs with a long neck and a small head.
      galli  Gallimimus: an ostrich: slim level body, long S neck, long legs, a long tail
      theri  Therizinosaurus: a pot belly held upright, long neck, fluffy feathers and three huge
             scythe claws on each long arm
      deino  Deinocheirus: a big body with a tall sail-hump, a long neck ending in a duck bill and long
             clawed arms
    (The generic biped gave them a short neck and stubby legs, so they read as small bipeds.)"""
    sh = []
    H = head
    if kind == "galli":
        bc, bh, leg = (0, 0.4, 4.3), (0.95, 1.7, 0.95), 1.0
    elif kind == "theri":
        bc, bh, leg = (0, 0.4, 3.7), (1.6, 1.6, 1.7), 0.75
    else:
        bc, bh, leg = (0, 0.5, 4.6), (1.45, 2.1, 1.35), 0.95
    if kind == "theri":   # pot belly, chest higher than the hips
        sh += [S("ell", B, bc, (bh[0], bh[1], bh[2])),
               bx(B, (0, bc[1] - 1.0, bc[2] + 1.3), (1.15, 0.95, 1.1), 0.45)]
    else:
        sh.append(bx(B, bc, bh, 0.45))
    lz = bc[2] - bh[2] * (0.55 if kind == "theri" else 0.7)
    for sx, name in ((-1, "LegL"), (1, "LegR")):
        x = sx * (bh[0] * 0.7)
        sh += [bx(name, (x, bc[1] + 0.35, lz + 0.35), (0.5 * leg + 0.1, 0.75, 0.8), 0.25),
               bx(name, (x, bc[1] + 0.55, lz / 2), (0.32 * leg + 0.05, 0.32, lz / 2), 0.1),
               bx(name, (x, bc[1] + 0.1, 0.18), (0.45, 0.8, 0.18), 0.08)]
        for cx in (-0.3, 0.0, 0.3):
            sh.append(bx("Accent", (x + cx, bc[1] - 0.75, 0.16), (0.12, 0.12, 0.16)))
    # neck: a chain of blocks up and forward
    if kind == "theri":
        p, step, n, r0 = (0, bc[1] - 1.45, bc[2] + 2.0), (0, -0.3, 0.6), 4, 0.6
    elif kind == "galli":
        p, step, n, r0 = (0, bc[1] - 1.55, bc[2] + 0.4), (0, -0.32, 0.7), 5, 0.45
    else:
        p, step, n, r0 = (0, bc[1] - 2.0, bc[2] + 0.6), (0, -0.45, 0.65), 4, 0.6
    nb = p
    for i in range(n):
        r = r0 * (1 - 0.06 * i)
        sh.append(bx(B, p, (r, r + 0.05, 0.45), 0.15))
        p = add(p, step)
    A = add(p, (0, -0.55 * H, 0.35))
    hw = (0.62 if kind == "galli" else 0.72) * H
    sh.append(bx(B, A, (hw, 0.75 * H, 0.62 * H), 0.25, group=G))
    if kind == "deino":   # long duck bill
        sh += [bx(B, add(A, (0, -1.05 * H, -0.15 * H)), (0.55 * H, 0.65 * H, 0.42 * H), 0.2, group=G),
               bx("Belly", add(A, (0, -1.75 * H, -0.3 * H)), (0.8 * H, 0.45 * H, 0.3 * H), 0.15, group=G)]
    else:                 # small pointed beak
        sh.append(bx("Accent", add(A, (0, -1.0 * H, -0.15 * H)), (0.4 * H, 0.45 * H, 0.32 * H), 0.1, group=G))
    sh += [bx(B, add(A, (0, -0.65 * H, -0.62 * H)), (0.5 * H, 0.55 * H, 0.18), 0.08, group=J),
           bx("Mouth", add(A, (0, -0.85 * H, -0.42 * H)), (0.45 * H, 0.35 * H, 0.06), group=G)]
    eyes(sh, (hw, A[1] - 0.1 * H, A[2] + 0.05 * H), size=0.85 * H, angry=False)
    joints = {"Head": nb, "Jaw": add(A, (0, -0.4 * H, -0.5 * H)), "Tail": (0, bc[1] + bh[1], bc[2])}
    # arms
    sx0, sy0, sz0 = bh[0] * 0.85, bc[1] - bh[1] * 0.55, bc[2] + (0.9 if kind == "theri" else 0.1)
    if kind == "galli":
        sh += [bx(B, (sx0, sy0 - 0.2, sz0 - 0.3), (0.22, 0.25, 0.55), 0.05, mirror=True),
               bx("Accent", (sx0, sy0 - 0.45, sz0 - 0.85), (0.15, 0.2, 0.15), mirror=True)]
    else:
        L = 1.3 if kind == "theri" else 1.0
        hand = (sx0 + 0.2, sy0 - 1.2 * L, sz0 - 1.0 * L)
        sh.append(S("cap", B, (sx0, sy0, sz0), hand, 0.42, 0.32, mirror=True))
        dirs = ((0.0, -2.3, -1.2), (0.45, -2.0, -1.8), (-0.1, -2.5, -0.5)) if kind == "theri" else ((0.0, -1.2, -0.9), (0.35, -1.0, -1.3))
        for d in dirs:
            sh.append(S("cap", "EyeWhite", hand, add(hand, tuple(v * L for v in d)), 0.27, 0.2, mirror=True))
    # tail
    ty0 = bc[1] + bh[1]
    y = ty0 + 0.1
    segs = [(0.75, 0.85, 0.7), (0.55, 0.85, 0.5), (0.38, 0.8, 0.36), (0.25, 0.7, 0.25)]
    if kind == "theri":
        segs = segs[:3]
    for i, (sx_, sy_, sz_) in enumerate(segs):
        y += sy_
        sh.append(bx(B, (0, y, bc[2] + 0.1 - (0.35 if kind == "theri" else 0.05) * i), (sx_ * bh[0] / 0.95 * 0.9, sy_, sz_), 0.15, group=T))
        y += sy_ - 0.1
    if kind == "galli":   # tail plume
        sh.append(bx("Accent", (0, y + 0.3, bc[2] - 0.1), (0.35, 0.6, 0.3), 0.1, group=T))
    if kind == "theri":   # fluffy feather coat on the back, a ruff round the neck, plumes on the arms
        sh += [bx("Accent", (0, bc[1] + 0.2, bc[2] + bh[2] - 0.05), (bh[0] * 0.85, bh[1] * 0.85, 0.35), 0.15),
               bx("Accent", (0, nb[1] + 0.1, nb[2] - 0.1), (0.85, 0.65, 0.45), 0.2),
               bx("Accent", (sx0 + 0.25, sy0 - 0.4, sz0 - 0.2), (0.2, 0.6, 0.5), 0.1, mirror=True)]
    if kind == "deino":   # tall sail-hump peaking over the hips
        for k in range(7):
            t = k / 6
            h = 0.6 + 2.0 * math.sin(math.pi * (0.1 + 0.85 * t))
            sh.append(bx("Accent", (0, bc[1] - bh[1] * 0.75 + t * bh[1] * 1.6, bc[2] + bh[2] - 0.1 + h * 0.5), (0.3, 0.3, h * 0.5)))
        sh.append(bx("Belly", (0, bc[1] + 0.05, bc[2] + bh[2] + 0.6), (0.32, bh[1] * 0.65, 0.35), paint=True))
    sh.append(bx("Belly", (0, bc[1] - 0.3, bc[2] - bh[2] * 0.6), (bh[0] * 0.75, bh[1] * 0.7, 0.3), 0.15, paint=True))
    marks(sh, mk, bc, bh)
    return sh, joints


# ============================================================================ flyers

def toy_ptero(span=1.0, crest=1.0, neck=0.0, beak=1.0):
    sh = []
    bc = (0, 0.3, 2.6)
    bh = (1.1, 1.3, 1.05)
    sh.append(bx(B, bc, bh, 0.3))
    nb = (0, -1.1, 3.3 + neck * 0.6)
    sh.append(bx(B, nb, (0.6, 0.5, 0.6 + neck * 0.8), 0.15))
    A = (0, -1.9, 4.2 + neck * 1.6)
    sh += [bx(B, A, (1.05, 1.0, 0.95), 0.3, group=G),
           bx("Accent", (0, A[1] - 2.0 * beak, A[2] - 0.2), (0.45, 1.25 * beak, 0.32), 0.1, group=G),            # long beak
           bx("Accent", (0, A[1] + 1.2 * crest, A[2] + 0.75 * crest + 0.3), (0.2, 1.1 * crest, 0.45), 0.1, group=G),  # crest
           bx("Accent", (0, A[1] - 1.9 * beak, A[2] - 0.55), (0.38, 1.1 * beak, 0.12), group=J)]
    eyes(sh, (1.05, A[1] - 0.25, A[2] + 0.15), size=0.85, angry=False)
    for sx in (-1, 1):
        # Broad stepped membrane: deep at the body, tapering to a pointed tip (reads as a wing, not a stick).
        # Wings raised in a shallow V (read from the front and side, not edge-on): overlapping slabs with
        # small rises so the edge steps gently, and one dark leading edge along the front.
        for i in range(8):
            x = 1.3 + i * 0.6
            d = 1.55 - i * 0.17
            z = 3.05 + i * 0.5
            sh.append(bx(B, (sx * x * span, 0.25 - i * 0.06, z), (0.5 * span, d, 0.2)))
            sh.append(bx("Accent", (sx * x * span, 0.25 - i * 0.06 - d + 0.2, z + 0.1), (0.5 * span, 0.32, 0.3)))
        sh.append(bx("Belly", (sx * 2.4 * span, 0.6, 3.75), (1.2 * span, 0.45, 0.22), paint=True))
    for sx, leg in ((-1, "LegL"), (1, "LegR")):
        sh += [bx(leg, (sx * 0.5, 0.5, 1.0), (0.25, 0.25, 0.75), 0.05),
               bx(leg, (sx * 0.5, 0.25, 0.15), (0.32, 0.45, 0.15), 0.05)]
    sh.append(bx(B, (0, 1.8, 2.5), (0.35, 0.4, 0.3), 0.1, group=T))
    sh.append(bx("Belly", (0, -0.2, 2.0), (0.85, 0.9, 0.5), 0.2, paint=True))
    return sh, {"Head": nb, "Jaw": (0, A[1] - 0.6, A[2] - 0.4), "Tail": (0, 1.5, 2.5)}


# ============================================================================ roster
TOY_R = {
    "Compy": (toy_raptor, dict(kind="compy", head=1.05, mk="stripes")),
    "Velociraptor": (toy_raptor, dict(kind="velo", head=1.0, mk="stripes")),
    "Parasaurolophus": (toy_hadro, dict(crest="tube", head=1.0, body=1.0, mk="saddle")),
    "Dilophosaurus": (toy_rex, dict(kind="dilo", head=0.95, body=0.9, w=0.85, mk="spots")),
    "Baryonyx": (toy_rex, dict(kind="bary", head=0.95, body=1.1, w=0.95, mk="spots")),
    "Spinosaurus": (toy_biped, dict(head=1.0, snout=1.8, hunter=True, body=1.4, w=1.0, tail=1.45, hip=0.8, chest=1.15, arms="normal", feats=("sail",), mk=None)),
    "Pachycephalosaurus": (toy_dome, dict(kind="pachy", head=1.0, mk="stripes")),
    "Ankylosaurus": (toy_ankylo, dict(head=0.95, body=1.0)),
    "Triceratops": (toy_trike, dict(head=1.1, frill=1.0, horn=1.0, body=1.0, mk=None)),
    "Protoceratops": (toy_trike, dict(style="proto", head=1.15, frill=0.8, body=0.82, mk="spots")),
    "Gallimimus": (toy_ornitho, dict(kind="galli", head=1.0, mk="stripes")),
    "Stegosaurus": (toy_stego, dict(head=0.8, plates=1.0, body=1.0)),
    "Iguanodon": (toy_hadro, dict(crest="thumb", head=1.0, body=1.05, mk="stripes")),
    "Corythosaurus": (toy_hadro, dict(crest="helmet", head=1.0, body=1.0, mk="spots")),
    "Ouranosaurus": (toy_biped, dict(head=0.95, snout=1.0, hunter=False, mouth="bill", body=1.05, w=1.0, neck=0.3, tail=1.0, arms="normal", feats=("sail",), mk=None)),
    "Cryolophosaurus": (toy_rex, dict(kind="cryo", head=1.0, body=0.95, w=0.9, mk="stripes")),
    "Therizinosaurus": (toy_ornitho, dict(kind="theri", head=1.0)),
    "Brachiosaurus": (toy_sauro, dict(neck="up", head=1.15, body=1.0, legs=1.0, feats=("nasal",), mk="spots")),
    "Allosaurus": (toy_rex, dict(kind="allo", head=1.0, body=1.0, w=1.0, mk="stripes")),
    "Styracosaurus": (toy_trike, dict(style="styraco", head=1.05, frill=0.9, body=0.95, mk=None)),
    "Diplodocus": (toy_sauro, dict(neck="long", head=1.1, body=1.0, legs=0.95, tail=1.0, mk="stripes")),
    "Microraptor": (toy_raptor, dict(kind="micro", head=1.0, mk="stripes")),
    "Kentrosaurus": (toy_stego, dict(head=0.8, plates=0.85, body=0.9, kentro=True)),
    "Amargasaurus": (toy_sauro, dict(neck="long", head=1.05, body=0.9, legs=0.85, tail=0.9, feats=("neck_spines",))),
    "Carnotaurus": (toy_rex, dict(kind="carno", head=1.05, body=0.95, w=0.85, mk="spots")),
    "Giganotosaurus": (toy_rex, dict(kind="giga", head=1.05, body=1.1, w=1.1, mk="stripes")),
    "TRex": (toy_rex, dict(kind="trex", head=1.05, body=1.0, w=1.15, mk="stripes")),
    "Pteranodon": (toy_ptero, dict(span=1.0, crest=1.2, neck=0.0, beak=1.0)),
    "Archaeopteryx": (toy_raptor, dict(kind="archae", head=1.0, mk=None)),
    "Quetzalcoatlus": (toy_ptero, dict(span=1.35, crest=0.7, neck=1.3, beak=1.3)),
    # ---- secret Mythic dinos, one per area (rare catch, sparkle aura in game)
    "Dracorex": (toy_dome, dict(kind="dracorex", head=1.05, mk="stripes")),
    "Concavenator": (toy_rex, dict(kind="concav", head=0.95, body=0.95, w=0.85, mk="spots")),
    "Kosmoceratops": (toy_trike, dict(style="kosmo", head=1.1, frill=1.05, horn=0.8, body=1.0, mk="stripes")),
    "Deinocheirus": (toy_ornitho, dict(kind="deino", head=1.0)),
    "Tsintaosaurus": (toy_hadro, dict(crest="unicorn", head=1.0, body=1.0, mk="spots")),
    "Yutyrannus": (toy_rex, dict(kind="yuty", head=1.0, body=1.0, w=1.05, mk=None)),
    "Mamenchisaurus": (toy_sauro, dict(neck="up", head=1.0, body=0.95, legs=1.0, feats=("neck_bands",), mk="stripes")),
    "Regaliceratops": (toy_trike, dict(style="regali", head=1.1, frill=1.1, nose=0.8, body=1.0, mk="spots")),
    "Ceratosaurus": (toy_rex, dict(kind="cerato", head=1.0, body=1.0, w=0.95, mk="stripes")),
    "Hatzegopteryx": (toy_ptero, dict(span=1.6, crest=1.5, neck=0.5, beak=1.45)),
}
MYTHICS = ("Dracorex", "Concavenator", "Kosmoceratops", "Deinocheirus", "Tsintaosaurus", "Yutyrannus", "Mamenchisaurus", "Regaliceratops",
           "Ceratosaurus", "Hatzegopteryx")


def build_toy(name, cell=TOY_CELL):
    fn, params = TOY_R[name]
    shapes, joints = fn(**params)
    SPECIES_SCULPT[name] = lambda: shapes
    SPECIES_JOINTS[name] = joints
    return sculpt(name, cell=cell)
