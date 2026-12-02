"""
SlingshotForDinosaurs: Roblox-style avatars for store art (replaces thumbs_v2.avatar).

Jointed like the R15 rig, so poses read like real players' emotes: shoulders, elbows, hips and knees.
  - torso 2 x 1 x 2, arms and legs 1 wide, rounded classic head (a bevelled cylinder)
  - outfits: tee with a chest print, hoodie (hood, pocket, strings), open jacket, explorer vest
  - hair: swoop, spiky, long, ponytail; hats: cap, backwards cap, explorer; headphones, backpack
  - faces: glossy eyes with highlights, thick brows, expressive mouths (grin, open, wow, smirk)
Faces -Y, feet on z = 0, about 5.9 units tall. Needs thumbs_v2 (mat, srgb, rbox, ell, half_disc, link).
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

SKINS = {"light": "FFD9B5", "tan": "E8B48A", "brown": "B57B52", "dark": "7A4E33", "classic": "F5CD30"}


def _rot(fwd=0.0, side=0.0, twist=0.0, s=1):
    """Limb rotation: fwd swings the limb forward (towards -Y), side swings it away from the body."""
    return (Matrix.Rotation(math.radians(twist * s), 4, "Z") @ Matrix.Rotation(math.radians(-side * s), 4, "Y")
            @ Matrix.Rotation(math.radians(-fwd), 4, "X"))


def round_cyl(sc, name, r, h, m, mw, bevel=0.24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=40, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = link(sc, bpy.data.objects.new(name, me))
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = bevel
    bv.segments = 6
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(40)
    o.matrix_world = mw
    return o


POSES = {
    # (right arm: fwd, side, elbow), (left arm), (right leg: fwd, side, knee), (left leg), torso lean, head (yaw, pitch)
    # Arms are (fwd, side, elbow forward, elbow up). "Up" bends the forearm in the body plane towards the
    # arm's top side (towards the head for a raised arm; negative folds it in to the hip), so
    # raised forearms stay side-on to a front camera instead of poking out at it as giant fists.
    # Index 0 is the +X arm (screen right for a camera at -Y).
    "cheer": ((15, 155, 0, 25), (15, 155, 0, 25), (0, 6, 0), (0, 6, 0), 0, (0, 8)),
    "wave": ((5, 120, 0, 60), (0, 8, 10, 0), (0, 5, 0), (0, 5, 0), 0, (8, 4)),
    "point_r": ((22, 85, 0, 0), (-5, 38, 0, -105), (0, 10, 0), (-6, 6, 8), 0, (-28, 2)),
    "point_l": ((-5, 38, 0, -105), (22, 85, 0, 0), (-6, 6, 8), (0, 10, 0), 0, (28, 2)),
    "shock": ((25, 118, 0, 72), (25, 118, 0, 72), (0, 8, 0), (10, 6, 14), -5, (0, 10)),
    "fists": ((10, 165, 0, 10), (0, 62, 0, -100), (8, 8, 10), (-6, 6, 0), 0, (6, 8)),
    "idle": ((4, 6, 8, 0), (4, 6, 8, 0), (0, 4, 0), (0, 4, 0), 0, (0, 0)),
}


def avatar2(sc, name, loc, rot_z=0.0, scale=1.0, pose="cheer", face="open", skin="light",
            shirt="2EC4F0", pants="2B2F4A", shoes=("FFFFFF", "FF4F6D"), outfit="tee", accent="FFFFFF",
            hair="swoop", hair_col="2A1E18", hat=None, hat_col="FF3B5C", headphones=False, backpack=None):
    base = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
    P = POSES[pose]
    m_skin = mat("AV_Skin_" + skin, srgb(SKINS.get(skin, skin)), rough=0.38, coat=0.25)
    m_shirt = mat("AV_Shirt_" + shirt, srgb(shirt), rough=0.62, sheen=0.4)
    m_acc = mat("AV_Acc_" + accent, srgb(accent), rough=0.55, sheen=0.3)
    m_pants = mat("AV_Pants_" + pants, srgb(pants), rough=0.7, sheen=0.2)
    m_sole = mat("AV_Sole_" + shoes[0], srgb(shoes[0]), rough=0.4)
    m_shoe = mat("AV_Shoe_" + shoes[1], srgb(shoes[1]), rough=0.45, coat=0.3)
    m_hair = mat("AV_Hair_" + hair_col, srgb(hair_col), rough=0.4, coat=0.35)
    ink = mat("AV_Ink", srgb("1A1420"), rough=0.15, coat=0.9)
    white = mat("AV_White", (1, 1, 1), rough=0.2, emit=0.15)
    parts = []

    def put(o, M=Matrix()):
        o.matrix_world = base @ M @ o.matrix_world
        parts.append(o)
        return o

    lean = Matrix.Translation((0, 0, 2.0)) @ Matrix.Rotation(math.radians(-P[4]), 4, "X") @ Matrix.Translation((0, 0, -2.0))

    # ---------------------------------------------------------------- legs
    for s, (fwd, side, knee) in ((1, P[2]), (-1, P[3])):
        hip = Matrix.Translation((s * 0.5, 0, 2.0)) @ _rot(fwd, side, 0, s)
        put(rbox(sc, name + "ULeg", (0.98, 1.0, 1.05), m_pants, 0.1, Matrix.Translation((0, 0, -0.5))), hip)
        kn = hip @ Matrix.Translation((0, 0, -1.0)) @ Matrix.Rotation(math.radians(knee), 4, "X")
        put(rbox(sc, name + "LLeg", (0.95, 0.95, 0.75), m_pants, 0.1, Matrix.Translation((0, 0, -0.38))), kn)
        put(rbox(sc, name + "Shoe", (1.0, 1.22, 0.32), m_shoe, 0.12, Matrix.Translation((0, -0.1, -0.86))), kn)
        put(rbox(sc, name + "Sole", (1.04, 1.26, 0.13), m_sole, 0.05, Matrix.Translation((0, -0.1, -0.98))), kn)
        put(rbox(sc, name + "Lace", (0.5, 0.1, 0.1), m_sole, 0.03, Matrix.Translation((0, -0.66, -0.78))), kn)

    # ---------------------------------------------------------------- torso + outfit
    put(rbox(sc, name + "Torso", (2.0, 1.0, 2.0), m_shirt, 0.16, Matrix.Translation((0, 0, 3.0))), lean)
    put(rbox(sc, name + "Belt", (2.04, 1.04, 0.28), m_pants, 0.08, Matrix.Translation((0, 0, 2.14))), lean)
    fy = -0.52
    if outfit == "tee":            # two-tone sports tee: collar + a bold chest band
        put(rbox(sc, name + "Collar", (0.8, 0.06, 0.12), m_acc, 0.03, Matrix.Translation((0, fy, 3.9))), lean)
        put(rbox(sc, name + "Band", (2.04, 1.04, 0.36), m_acc, 0.1, Matrix.Translation((0, 0, 3.3))), lean)
    elif outfit == "hoodie":
        put(rbox(sc, name + "Hood", (1.7, 0.55, 0.55), m_shirt, 0.25, Matrix.Translation((0, 0.45, 4.05))), lean)
        put(rbox(sc, name + "Pocket", (1.3, 0.07, 0.5), m_acc, 0.08, Matrix.Translation((0, fy, 2.65))), lean)
        for sx in (-0.22, 0.22):
            put(rbox(sc, name + "String", (0.07, 0.07, 0.55), m_acc, 0.02, Matrix.Translation((sx, fy - 0.02, 3.6))), lean)
    elif outfit == "jacket":       # open jacket: inner shirt panel down the middle + collar flaps
        put(rbox(sc, name + "Inner", (0.75, 0.06, 1.9), m_acc, 0.05, Matrix.Translation((0, fy, 3.0))), lean)
        for sx in (-1, 1):
            put(rbox(sc, name + "Lapel", (0.32, 0.09, 0.6), m_shirt, 0.05,
                     Matrix.Translation((sx * 0.48, fy - 0.03, 3.7)) @ Matrix.Rotation(math.radians(sx * 18), 4, "Y")), lean)
        put(rbox(sc, name + "Zip", (0.06, 0.07, 1.8), mat("AV_Zip", srgb("D9D9E0"), rough=0.2, metal=0.8), 0.01,
                 Matrix.Translation((0.42, fy - 0.01, 3.0))), lean)
    elif outfit == "vest":         # explorer: khaki vest with chest pockets over the shirt
        m_v = mat("AV_Vest", srgb("C9A866"), rough=0.75)
        for sx in (-1, 1):
            put(rbox(sc, name + "Vest", (0.75, 1.08, 1.9), m_v, 0.12, Matrix.Translation((sx * 0.64, 0, 3.0))), lean)
            put(rbox(sc, name + "VPocket", (0.45, 0.08, 0.38), mat("AV_VestPocket", srgb("A88848"), rough=0.75), 0.06,
                     Matrix.Translation((sx * 0.62, -0.56, 3.35))), lean)
    if backpack:
        m_bp = mat("AV_Pack_" + backpack, srgb(backpack), rough=0.5, coat=0.2)
        put(rbox(sc, name + "Pack", (1.5, 0.7, 1.6), m_bp, 0.22, Matrix.Translation((0, 0.82, 3.0))), lean)
        put(rbox(sc, name + "PackPocket", (1.1, 0.25, 0.6), m_bp, 0.12, Matrix.Translation((0, 1.22, 2.6))), lean)
        for sx in (-0.55, 0.55):
            put(rbox(sc, name + "Strap", (0.22, 0.08, 1.7), m_bp, 0.04, Matrix.Translation((sx, -0.53, 3.1))), lean)

    # ---------------------------------------------------------------- arms
    sleeve_long = outfit in ("hoodie", "jacket")
    for s, (fwd, side, elbow, inward) in ((1, P[0]), (-1, P[1])):
        sh = lean @ Matrix.Translation((s * 1.5, 0, 3.72)) @ _rot(fwd, side, 0, s)
        put(rbox(sc, name + "UArm", (0.98, 0.98, 1.05), m_shirt, 0.12, Matrix.Translation((0, 0, -0.27))), sh)
        el = (sh @ Matrix.Translation((0, 0, -0.8)) @ Matrix.Rotation(math.radians(-elbow), 4, "X")
              @ Matrix.Rotation(math.radians(-inward * s), 4, "Y"))
        put(rbox(sc, name + "LArm", (0.94, 0.94, 0.8), m_shirt if sleeve_long else m_skin, 0.12, Matrix.Translation((0, 0, -0.4))), el)
        if sleeve_long:
            put(rbox(sc, name + "Cuff", (0.98, 0.98, 0.16), m_acc, 0.05, Matrix.Translation((0, 0, -0.76))), el)
        put(rbox(sc, name + "Hand", (0.9, 0.9, 0.42), m_skin, 0.2, Matrix.Translation((0, 0, -1.0))), el)

    # ---------------------------------------------------------------- head
    yaw, pitch = P[5]
    neck = lean @ Matrix.Translation((0, 0, 4.0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-pitch), 4, "X")
    R, Hh, Hz = 0.66, 1.22, 0.66
    put(round_cyl(sc, name + "Head", R, Hh, m_skin, Matrix.Translation((0, 0, Hz))), neck)

    def surf(x, z, d=0.0):
        y = -math.sqrt(max(R * R - x * x, 0.01)) - d
        return Matrix.Translation((x, y, Hz + z)) @ Matrix.Rotation(math.atan2(x, R), 4, "Z")

    # eyes: tall glossy ovals with two highlights; brows set the expression
    brow = {"open": (0.36, 10), "grin": (0.34, 6), "wow": (0.42, -14), "smirk": (0.34, 14), "determined": (0.3, 22)}[face]
    for sx in (-1, 1):
        x = sx * 0.25
        put(ell(sc, name + "Eye", 0.115, ink, scale=(1, 0.35, 1.45), mw=surf(x, 0.1, -0.01), seg=24), neck)
        put(ell(sc, name + "Shine", 0.04, white, mw=surf(x + 0.035, 0.18, 0.02), seg=12), neck)
        put(ell(sc, name + "Shine2", 0.02, white, mw=surf(x - 0.04, 0.03, 0.02), seg=10), neck)
        ang = brow[1] if face != "smirk" or sx > 0 else -4
        put(rbox(sc, name + "Brow", (0.26, 0.07, 0.075), ink, 0.035,
                 surf(x, brow[0], 0.0) @ Matrix.Rotation(math.radians(ang * -sx), 4, "Y")), neck)
    m_mouth = mat("AV_Mouth", srgb("4A0F1E"), rough=0.4)
    m_tongue = mat("AV_Tongue", srgb("FF6B86"), rough=0.4)
    if face in ("open", "determined"):
        w = 0.3 if face == "open" else 0.22
        put(half_disc(sc, name + "Mouth", w, 0.24 if face == "open" else 0.12, 0.05, m_mouth, surf(0, -0.2, 0.0)), neck)
        put(rbox(sc, name + "Teeth", (w * 1.7, 0.05, 0.06), white, 0.02, surf(0, -0.225, 0.01)), neck)
        if face == "open":
            put(half_disc(sc, name + "Tongue", 0.16, 0.1, 0.06, m_tongue, surf(0, -0.36, 0.005)), neck)
    elif face == "wow":
        put(ell(sc, name + "Mouth", 0.13, m_mouth, scale=(1, 0.3, 1.3), mw=surf(0, -0.3, 0.0), seg=20), neck)
    else:  # grin / smirk: a wide toothy grin (a shallow D with a full row of teeth), tilted for the smirk
        tilt = 8 if face == "smirk" else 0
        M = surf(0.03 if face == "smirk" else 0, -0.2, 0.0) @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        put(half_disc(sc, name + "Mouth", 0.27, 0.13, 0.05, m_mouth, M), neck)
        put(rbox(sc, name + "Teeth", (0.5, 0.05, 0.075), white, 0.02, M @ Matrix.Translation((0, -0.01, -0.04))), neck)

    # ---------------------------------------------------------------- hair + hats
    top = Hz + Hh / 2

    def hb(size, loc, bev=0.18, ry=0.0, rx=0.0, m=None):
        return put(rbox(sc, name + "Hair", size, m or m_hair, bev,
                        Matrix.Translation(loc) @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")), neck)

    capped = hat in ("cap", "backcap", "explorer")
    if hair == "swoop":
        if not capped:
            hb((1.45, 1.42, 0.42), (0, 0.04, top + 0.08), 0.2)
            hb((1.0, 0.55, 0.42), (0.18, -0.55, top + 0.1), 0.18, ry=-12, rx=-25)     # swept fringe
            hb((0.6, 0.5, 0.34), (-0.42, -0.5, top - 0.02), 0.15, ry=18, rx=-20)
        hb((1.42, 0.5, 0.95), (0, 0.5, Hz + 0.15), 0.2)
        for sx in (-1, 1):
            hb((0.18, 0.6, 0.55), (sx * 0.65, 0.05, Hz + 0.28), 0.07)
    elif hair == "spiky":
        if not capped:
            hb((1.42, 1.4, 0.36), (0, 0.03, top + 0.04), 0.16)
            for k, (x, y, rz, ry) in enumerate(((-0.4, -0.45, 20, 25), (0.05, -0.55, 0, -5), (0.45, -0.4, -20, -30),
                                                (-0.25, 0.25, 15, 20), (0.3, 0.3, -15, -20))):
                hb((0.5, 0.5, 0.6), (x, y, top + 0.32), 0.16, ry=ry, rx=-rz)
        hb((1.4, 0.45, 0.85), (0, 0.5, Hz + 0.1), 0.18)
    elif hair in ("long", "ponytail"):
        if not capped:
            hb((1.48, 1.45, 0.45), (0, 0.05, top + 0.08), 0.22)
            hb((1.35, 0.4, 0.42), (0.1, -0.6, top - 0.02), 0.18, ry=-8)               # bangs
        if hair == "long":
            hb((1.5, 0.55, 1.95), (0, 0.48, Hz - 0.35), 0.24)
            for sx in (-1, 1):
                hb((0.3, 0.7, 1.7), (sx * 0.72, 0.05, Hz - 0.3), 0.13)
        else:
            hb((1.4, 0.5, 0.9), (0, 0.48, Hz + 0.12), 0.2)
            put(rbox(sc, name + "Tie", (0.4, 0.3, 0.3), mat("AV_Tie", srgb(accent), rough=0.4), 0.1,
                     Matrix.Translation((0, 0.82, top - 0.1))), neck)
            hb((0.55, 0.55, 1.3), (0, 1.0, top - 0.75), 0.25, rx=25)
    m_hat = mat("AV_Hat_" + hat_col, srgb(hat_col), rough=0.45, coat=0.2)
    if hat in ("cap", "backcap"):
        put(ell(sc, name + "Cap", 0.72, m_hat, scale=(1.0, 1.0, 0.52), mw=Matrix.Translation((0, 0, top - 0.02))), neck)
        by = -0.82 if hat == "cap" else 0.82
        put(rbox(sc, name + "Brim", (1.15, 0.75, 0.09), m_hat, 0.06, Matrix.Translation((0, by, top - 0.05))), neck)
        put(rbox(sc, name + "CapBadge", (0.36, 0.06, 0.3), m_acc, 0.06, Matrix.Translation((0, -0.66, top + 0.15)) @ Matrix.Rotation(math.radians(-28), 4, "X")), neck)
    elif hat == "explorer":
        m_e = mat("AV_Explorer", srgb("D9B26A"), rough=0.65)
        put(ell(sc, name + "HatBrim", 1.12, m_e, scale=(1, 1, 0.09), mw=Matrix.Translation((0, 0, top - 0.02))), neck)
        put(ell(sc, name + "HatTop", 0.72, m_e, scale=(1, 1, 0.62), mw=Matrix.Translation((0, 0, top + 0.08))), neck)
        put(rbox(sc, name + "HatBand", (1.44, 1.44, 0.14), mat("AV_HatBand", srgb("6B3E22")), 0.07, Matrix.Translation((0, 0, top + 0.12))), neck)
    if headphones:
        m_hp = mat("AV_Phones", srgb("1E1E2A"), rough=0.3, coat=0.6)
        for sx in (-1, 1):
            put(round_cyl(sc, name + "Cup", 0.26, 0.2, m_hp, Matrix.Translation((sx * 0.72, 0, Hz + 0.05)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), bevel=0.06), neck)
        put(rbox(sc, name + "Band", (1.6, 0.18, 0.14), m_hp, 0.06, Matrix.Translation((0, 0, top + 0.12))), neck)
    return parts
