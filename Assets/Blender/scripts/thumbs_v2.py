"""
SlingshotForDinosaurs: store thumbnails + game icon, v2 (Blender 5.x, Cycles).

Style, from the team's references (the "DOHA RP" set) and top Roblox simulator thumbnails:
  - a big glossy 3D logo across the top (gradient face, thick dark rim, white specular pop)
  - 2-3 cheering Roblox avatars up front with big open-mouth smiles, glossy plastic
  - cute plush animals with big shiny eyes (the game's own plush dinos and critters)
  - saturated pink/orange sunset sky, warm key + hot rim lights, glow and sparkles
  - soft depth of field so the subject pops; one bold callout per image

Builds each shot in its own scene ("TH_<name>") from copies of the plush models, so the asset
scene is never touched. Usage (Blender MCP):
    exec(open(r"<repo>/Assets/Blender/scripts/thumbs_v2.py").read())
    queue_all(out_dir)      # renders on a timer queue (keeps the MCP connection alive)
"""

import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

SCRIPTS = r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts"
if "Builder" not in dir():
    exec(open(os.path.join(SCRIPTS, "dino_v2.py")).read())
if "build_plush" not in dir():
    exec(open(os.path.join(SCRIPTS, "plush.py")).read())
if "build_critter" not in dir():
    exec(open(os.path.join(SCRIPTS, "critters.py")).read())
if "build_prop" not in dir():
    exec(open(os.path.join(SCRIPTS, "world_props.py")).read())

FONT = r"C:\Windows\Fonts\ariblk.ttf"
ASSET_SCENE = "Scene"


# ---------------------------------------------------------------- materials

def srgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(name, rgb, rough=0.35, metal=0.0, emit=0.0, coat=0.0, sheen=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    if b is None:
        nt.nodes.clear()
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], o.inputs["Surface"])
    col = rgb if len(rgb) == 3 else rgb[:3]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    return m


def gradient_mat(name, top, bottom, rough=0.22, emit=0.25):
    """Vertical gradient (object-space Z) for logo faces: bright top, rich bottom."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    nt.links.new(ramp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- scene

def new_scene(name, w=1920, h=1080, samples=96):
    old = bpy.data.scenes.get(name)
    if old:
        for o in list(old.objects):
            if o.users_scene == (old,) or len(o.users_scene) <= 1:
                bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.scenes.remove(old)
    sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.get_devices()
        if any(d.type != "CPU" for d in prefs.devices):
            sc.cycles.device = "GPU"
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = False
    # Standard + contrast look: the saturated, punchy colour of top Roblox thumbnails (AgX reads flat here).
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = -0.35
    return sc


def sky(sc, top="5B2BB8", mid="FF5FA8", horizon="FFB347", strength=1.0, stars=False):
    """Sunset gradient world: deep purple overhead -> hot pink -> warm orange at the horizon."""
    w = bpy.data.worlds.new(sc.name + "_Sky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*srgb(horizon), 1)
    cr.elements[1].position = 0.55
    cr.elements[1].color = (*srgb(top), 1)
    e = cr.elements.new(0.16)
    e.color = (*srgb(mid), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    sc.world = w
    return w


def link(sc, o):
    sc.collection.objects.link(o)
    return o


def light(sc, name, kind, loc, target, energy, colour, size=4.0):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = colour
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    link(sc, o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def standard_lights(sc, focus, warm=1.0, rim=1.0):
    f = Vector(focus)
    light(sc, "Key", "AREA", f + Vector((-9, -14, 12)), f, 5200 * warm, (1.0, 0.86, 0.72), 9)
    light(sc, "Fill", "AREA", f + Vector((12, -10, 4)), f, 1500, (0.75, 0.85, 1.0), 10)
    light(sc, "RimPink", "AREA", f + Vector((10, 14, 9)), f, 5500 * rim, (1.0, 0.35, 0.7), 6)
    light(sc, "RimGold", "AREA", f + Vector((-12, 12, 7)), f, 4200 * rim, (1.0, 0.7, 0.3), 6)


def camera(sc, loc, target, lens=32, focus=None, fstop=4.0):
    c = bpy.data.cameras.new(sc.name + "_Cam")
    o = bpy.data.objects.new(sc.name + "_Cam", c)
    link(sc, o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.lens = lens
    if focus is not None:
        c.dof.use_dof = True
        c.dof.focus_distance = (Vector(focus) - Vector(loc)).length
        c.dof.aperture_fstop = fstop
    sc.camera = o
    return o


def cam_point(cam, sc, u, v, d):
    """Camera-local point at screen position (u, v) in [-1, 1] (x right, y up), d units ahead."""
    fov = cam.data.angle
    aspect = sc.render.resolution_x / sc.render.resolution_y
    hw = d * math.tan(fov / 2) if aspect >= 1 else d * math.tan(fov / 2) * aspect
    hh = hw / aspect
    return Vector((u * hw, v * hh, -d))


# ---------------------------------------------------------------- mesh helpers

def rbox(sc, name, size, m, bevel=0.12, mw=Matrix()):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = link(sc, bpy.data.objects.new(name, me))
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = bevel
    bv.segments = 4
    bv.limit_method = "NONE"
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o.matrix_world = mw
    return o


def ell(sc, name, r, m, scale=(1, 1, 1), mw=Matrix(), seg=32):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = link(sc, bpy.data.objects.new(name, me))
    o.matrix_world = mw
    return o


def half_disc(sc, name, rx, rz, depth, m, mw):
    """A 'D' shaped slab (flat top, round bottom), facing -Y: the open happy mouth."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = 24
    front, back = [], []
    for i in range(n + 1):
        a = math.pi + math.pi * i / n          # pi..2pi: the lower half
        x, z = math.cos(a) * rx, math.sin(a) * rz
        front.append(bm.verts.new((x, -depth / 2, z)))
        back.append(bm.verts.new((x, depth / 2, z)))
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for i in range(n):
        bm.faces.new((front[i], front[i + 1], back[i + 1], back[i]))
    bm.faces.new((front[n], front[0], back[0], back[n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = link(sc, bpy.data.objects.new(name, me))
    o.matrix_world = mw
    return o


def star(sc, name, loc, size, colour, emit=12):
    """Four-point sparkle: two flattened crossed diamonds, emissive."""
    m = mat("TH_Spark_%s" % "".join("%02x" % int(c * 255) for c in colour), colour, emit=emit)
    for k, s in enumerate(((1, 0.12), (0.12, 1))):
        ell(sc, "%s_%d" % (name, k), size, m, scale=(s[0], 0.05, s[1]), mw=Matrix.Translation(loc), seg=8)


def sparkles(sc, centre, spread, n, colour=(1.0, 0.85, 0.4), size=(0.15, 0.45), seed=1):
    random.seed(seed)
    for i in range(n):
        p = Vector(centre) + Vector((random.uniform(-1, 1) * spread[0], random.uniform(-1, 1) * spread[1], random.uniform(-1, 1) * spread[2]))
        star(sc, "Spark%d_%d" % (seed, i), p, random.uniform(*size), colour)


def bokeh(sc, centre, spread, n, seed=5):
    """Out-of-focus glowing orbs in the background (the 'city lights' of the references)."""
    random.seed(seed)
    cols = [(1.0, 0.75, 0.35), (1.0, 0.45, 0.75), (0.5, 0.85, 1.0)]
    for i in range(n):
        p = Vector(centre) + Vector((random.uniform(-1, 1) * spread[0], random.uniform(-1, 1) * spread[1], random.uniform(-1, 1) * spread[2]))
        ell(sc, "Bokeh%d" % i, random.uniform(0.3, 0.9), mat("TH_Bokeh%d" % (i % 3), cols[i % 3], emit=6), mw=Matrix.Translation(p), seg=12)


# ---------------------------------------------------------------- avatars

SKIN = "FFD27A"


def avatar(sc, name, loc, rot_z=0.0, shirt="2EC4F0", pants="2B2F4A", hair=None, hat=None, glasses=False,
           pose="cheer", mouth="open", scale=1.0, girl=False):
    """Glossy blocky Roblox avatar with a big cartoon face. Poses: cheer, wave, point, pull, fists."""
    base = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
    skin = mat("TH_Skin", srgb(SKIN), rough=0.32, coat=0.4)
    m_shirt = mat("TH_Shirt_" + shirt, srgb(shirt), rough=0.45, sheen=0.3)
    m_pants = mat("TH_Pants_" + pants, srgb(pants), rough=0.5)
    m_shoe = mat("TH_Shoe", srgb("FFFFFF"), rough=0.35)
    ink = mat("TH_Ink", srgb("15101E"), rough=0.12, coat=0.8)
    white = mat("TH_White", (1, 1, 1), rough=0.2, emit=0.3)
    mouth_m = mat("TH_Mouth", srgb("5A0E1E"), rough=0.4)
    tongue = mat("TH_Tongue", srgb("FF6F8E"), rough=0.4)
    parts = []

    def put(o):
        o.matrix_world = base @ o.matrix_world
        parts.append(o)
        return o

    # legs + shoes
    for sx in (-0.5, 0.5):
        put(rbox(sc, name + "Leg", (0.96, 1.0, 1.9), m_pants, 0.12, Matrix.Translation((sx, 0, 1.05))))
        put(rbox(sc, name + "Shoe", (1.0, 1.15, 0.3), m_shoe, 0.12, Matrix.Translation((sx, -0.05, 0.15))))
    put(rbox(sc, name + "Torso", (2.0, 1.0, 2.0), m_shirt, 0.16, Matrix.Translation((0, 0, 3.0))))
    if girl:   # flared top
        put(rbox(sc, name + "Skirt", (2.15, 1.15, 0.7), m_shirt, 0.2, Matrix.Translation((0, 0, 2.15))))

    # arms: rotate about the shoulder
    poses = {
        "cheer": ((0, 150, 0), (0, -150, 0)),
        "wave": ((0, 25, 0), (0, -160, -15)),
        "point": ((0, 20, 0), (95, 0, -20)),
        "pull": ((80, 0, 20), (75, 0, -15)),
        "fists": ((0, 160, -20), (0, -110, 30)),
        "hug": ((70, 0, 35), (70, 0, -35)),
    }
    for side, rot in zip((-1, 1), poses.get(pose, poses["cheer"])):
        sh = Vector((side * 1.5, 0, 3.85))
        r = (Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
             @ Matrix.Rotation(math.radians(rot[0]), 4, "X"))
        arm = rbox(sc, name + "Arm", (0.95, 0.95, 2.0), m_shirt, 0.14, Matrix.Translation(sh) @ r @ Matrix.Translation((0, 0, -0.85)))
        put(arm)
        put(rbox(sc, name + "Hand", (0.9, 0.9, 0.5), skin, 0.18, Matrix.Translation(sh) @ r @ Matrix.Translation((0, 0, -1.95))))

    # head + face (front is -Y)
    H = Vector((0, 0, 4.75))
    put(rbox(sc, name + "Head", (1.45, 1.35, 1.35), skin, 0.38, Matrix.Translation(H)))
    fy = H.y - 0.69
    for sx in (-0.3, 0.3):
        put(ell(sc, name + "Eye", 0.13, ink, scale=(1, 0.3, 1.35), mw=Matrix.Translation((sx, fy, H.z + 0.18))))
        put(ell(sc, name + "Shine", 0.045, white, mw=Matrix.Translation((sx + 0.04, fy - 0.04, H.z + 0.28))))
        put(rbox(sc, name + "Brow", (0.3, 0.06, 0.07), ink, 0.03,
                 Matrix.Translation((sx, fy, H.z + 0.48)) @ Matrix.Rotation(math.radians(-12 if sx < 0 else 12), 4, "Y")))
    if mouth == "open":
        put(half_disc(sc, name + "Mouth", 0.36, 0.3, 0.06, mouth_m, Matrix.Translation((0, fy, H.z - 0.12))))
        put(half_disc(sc, name + "Tongue", 0.2, 0.13, 0.07, tongue, Matrix.Translation((0, fy - 0.01, H.z - 0.3))))
        put(rbox(sc, name + "Teeth", (0.6, 0.05, 0.07), white, 0.02, Matrix.Translation((0, fy - 0.01, H.z - 0.14))))
    else:   # "wow": round shocked mouth
        put(ell(sc, name + "Mouth", 0.17, mouth_m, scale=(1, 0.25, 1.25), mw=Matrix.Translation((0, fy, H.z - 0.25))))
    put(ell(sc, name + "Blush", 0.12, mat("TH_Blush", srgb("FF8FB0"), rough=0.5), scale=(1.3, 0.2, 0.8),
            mw=Matrix.Translation((-0.52, fy + 0.02, H.z - 0.08))))
    put(ell(sc, name + "Blush", 0.12, mat("TH_Blush", srgb("FF8FB0"), rough=0.5), scale=(1.3, 0.2, 0.8),
            mw=Matrix.Translation((0.52, fy + 0.02, H.z - 0.08))))
    if glasses:
        m_gl = mat("TH_Glasses", srgb("101018"), rough=0.05, metal=0.3, coat=1.0)
        for sx in (-0.3, 0.3):
            put(rbox(sc, name + "Lens", (0.48, 0.08, 0.3), m_gl, 0.1, Matrix.Translation((sx, fy - 0.06, H.z + 0.2))))
        put(rbox(sc, name + "Bridge", (0.25, 0.06, 0.06), m_gl, 0.02, Matrix.Translation((0, fy - 0.06, H.z + 0.26))))

    if hair and hat:
        hair_only_sides = True
    else:
        hair_only_sides = False
    if hair:
        m_hair = mat("TH_Hair_" + hair, srgb(hair), rough=0.35, coat=0.3)
        if girl:
            put(rbox(sc, name + "HairTop", (1.6, 1.5, 0.55), m_hair, 0.25, Matrix.Translation((0, 0.05, H.z + 0.62))))
            put(rbox(sc, name + "HairBack", (1.65, 0.6, 2.1), m_hair, 0.28, Matrix.Translation((0, 0.55, H.z - 0.45))))
            for sx in (-0.82, 0.82):
                put(rbox(sc, name + "HairSide", (0.3, 0.8, 1.7), m_hair, 0.14, Matrix.Translation((sx, 0.2, H.z - 0.35))))
            put(rbox(sc, name + "Fringe", (1.5, 0.3, 0.35), m_hair, 0.14,
                     Matrix.Translation((0.15, -0.62, H.z + 0.5)) @ Matrix.Rotation(math.radians(-10), 4, "Y")))
        else:
            if hair_only_sides:   # under a hat: just sideburns and the back
                put(rbox(sc, name + "HairBack", (1.55, 0.4, 0.9), m_hair, 0.15, Matrix.Translation((0, 0.55, H.z + 0.2))))
            else:
                put(rbox(sc, name + "HairTop", (1.6, 1.5, 0.5), m_hair, 0.22, Matrix.Translation((0, 0.05, H.z + 0.64))))
            for k, (x, y, rz) in enumerate(((-0.45, -0.55, 25), (0.0, -0.6, -10), (0.45, -0.5, -30), (0.0, 0.3, 0))):
                if hair_only_sides:
                    break
                put(rbox(sc, name + "Spike", (0.6, 0.5, 0.55), m_hair, 0.18,
                         Matrix.Translation((x, y, H.z + 0.78)) @ Matrix.Rotation(math.radians(rz), 4, "Y") @ Matrix.Rotation(math.radians(20), 4, "X")))
    if hat == "cap":
        m_cap = mat("TH_Cap", srgb("FF3B5C"), rough=0.4)
        put(ell(sc, name + "Cap", 0.8, m_cap, scale=(1.0, 0.95, 0.55), mw=Matrix.Translation((0, 0.02, H.z + 0.62))))
        put(rbox(sc, name + "Brim", (1.25, 0.8, 0.1), m_cap, 0.05, Matrix.Translation((0, -0.8, H.z + 0.55))))
    elif hat == "explorer":
        m_hat = mat("TH_Explorer", srgb("D9B26A"), rough=0.6)
        put(ell(sc, name + "HatBrim", 1.15, m_hat, scale=(1, 1, 0.1), mw=Matrix.Translation((0, 0, H.z + 0.6))))
        put(ell(sc, name + "HatTop", 0.75, m_hat, scale=(1, 1, 0.7), mw=Matrix.Translation((0, 0, H.z + 0.75))))
        put(rbox(sc, name + "HatBand", (1.5, 1.5, 0.15), mat("TH_HatBand", srgb("7A4A2A")), 0.07, Matrix.Translation((0, 0, H.z + 0.72))))
    return parts


# ---------------------------------------------------------------- plush animals

def ensure_built(name, critter=False):
    """Builds the plush model in the asset scene once (collection named after it)."""
    coll = bpy.data.collections.get(name)
    if coll and sum(1 for o in coll.objects if o.type == "MESH" and o.data.name.startswith(name + "_")) > 3:
        return coll
    win_scene = bpy.context.window.scene
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    if critter:
        build_critter(name)
    else:
        build_plush(name)
    bpy.context.window.scene = win_scene
    return bpy.data.collections[name]


# Thumbnails are seen tiny: richer, brighter colours than the in-game pastels.
THUMB_COLOURS = {
    "TRex": ("5BD14B", "FFF1C9", "FF8A2A"), "Triceratops": ("4FA8FF", "EAF4FF", "FFC531"),
    "Stegosaurus": ("8BD45A", "F2FAD0", "FF6A3D"), "Compy": ("7CFF6A", "EFFFD8", "2FB344"),
    "Spinosaurus": ("3FC1C9", "E6FBF5", "FFB13B"), "Velociraptor": ("FF9F3A", "FFF0D6", "B5531A"),
    "Brachiosaurus": ("6FC8FF", "F0FAFF", "2D8CC9"), "Pteranodon": ("FFB25A", "FFF4E3", "FF5E8A"),
    "Mammoth": ("B98256", "F2DEC4", "6A4229"),
}

MUTATIONS = {
    "Golden": dict(body=("FFC531", 0.9, 0.18), belly=("FFE58A", 0.7, 0.22), accent=("FF9F1C", 0.8, 0.2)),
    "Frost": dict(body=("8FE3FF", 0.0, 0.12), belly=("E6FAFF", 0.0, 0.15), accent=("3FA9FF", 0.0, 0.1), emit=0.35),
    "Magma": dict(body=("3A1E18", 0.0, 0.35), belly=("FF7A1A", 0.0, 0.3), accent=("FF4A12", 0.0, 0.3), emit=2.5),
    "Toxic": dict(body=("7CFF4F", 0.0, 0.3), belly=("D8FF7A", 0.0, 0.3), accent=("28C76F", 0.0, 0.25), emit=0.6),
    "Cosmic": dict(body=("6B2BFF", 0.2, 0.15), belly=("FF5EDB", 0.1, 0.2), accent=("3FE0FF", 0.1, 0.2), emit=1.8),
}


def animal(sc, name, loc, rot_z=0.0, scale=1.0, critter=False, mutation=None, jaw=0.0, head=0.0, saturate=True, tag=""):
    """Copies a plush model into the shot. jaw / head: open the mouth / tip the head up (radians)."""
    src = ensure_built(name, critter)
    objs = []
    def reg(o):
        # Region from the mesh name ("TRex_Body_Head"): object names get Blender suffixes across builds.
        return o.data.name.split(".")[0][len(name) + 1:] if o.type == "MESH" and o.data.name.startswith(name + "_") else ""

    for o in src.objects:
        r = reg(o)
        if not r or r.startswith("Joint"):
            continue
        d = o.copy()
        d.data = o.data.copy()
        d.name = "%s%s_%s" % (name, tag, r)
        for mm in list(d.modifiers):
            d.modifiers.remove(mm)
        link(sc, d)
        objs.append(d)
    joints = {reg(o)[6:]: o.matrix_world.translation.copy() for o in src.objects if reg(o).startswith("Joint_")}
    def group(o):
        n = o.name.split("_")
        return n[-1] if len(n) > 2 else ""

    # An open mouth needs an inside: dark mouth + pink tongue tucked behind the jaw hinge (rides with the head).
    if jaw and "Jaw" in joints:
        j = joints["Jaw"]
        objs.append(ell(sc, "%s%s_Mouth_Head" % (name, tag), 1.0, mat("TH_MouthIn", srgb("4A0F1E"), rough=0.5),
                        scale=(0.42, 0.55, 0.2), mw=Matrix.Translation(j + Vector((0, -0.42, 0.02)))))
        objs.append(ell(sc, "%s%s_Tongue_Jaw" % (name, tag), 1.0, mat("TH_TongueIn", srgb("FF6F8E"), rough=0.45),
                        scale=(0.26, 0.4, 0.1), mw=Matrix.Translation(j + Vector((0, -0.45, -0.1)))))
    # Pose the split pieces: jaw opens about its joint, then head + jaw tip up about the neck.
    if jaw and "Jaw" in joints:
        j = joints["Jaw"]
        R = Matrix.Translation(j) @ Matrix.Rotation(jaw, 4, "X") @ Matrix.Translation(-j)
        for o in objs:
            if group(o) == "Jaw":
                o.matrix_world = R @ o.matrix_world
    if head and "Head" in joints:
        j = joints["Head"]
        R = Matrix.Translation(j) @ Matrix.Rotation(-head, 4, "X") @ Matrix.Translation(-j)
        for o in objs:
            if group(o) in ("Head", "Jaw"):
                o.matrix_world = R @ o.matrix_world

    # Colours: richer than the pastel game palette (thumbnails are viewed tiny), or a mutation look.
    spec = (SPECIES.get(name) or CRITTERS.get(name) or {})
    mut = MUTATIONS.get(mutation) if mutation else None
    for o in objs:
        region = o.name.split("_")[1] if "_" in o.name else "Body"
        region = region.rstrip("0123456789")
        base = "Body" if region.startswith("Leg") else region
        if base in ("Mouth", "Tongue"):
            continue
        if base in ("Pupil",):
            o.data.materials.clear()
            o.data.materials.append(mat("TH_Pupil", srgb("120E18"), rough=0.05, coat=1.0))
            continue
        if base in ("EyeWhite",):
            o.data.materials.clear()
            o.data.materials.append(mat("TH_EyeWhite", srgb("FFF8EE"), rough=0.15, emit=0.25))
            continue
        if base == "Blush":
            o.data.materials.clear()
            o.data.materials.append(mat("TH_Blush", srgb("FF8FB0"), rough=0.5))
            continue
        if base.startswith("Wing"):
            o.data.materials.clear()
            o.data.materials.append(mat("TH_Wing", srgb("DDF6FF"), rough=0.1, alpha=0.5, emit=0.2))
            continue
        key = {"Body": "body", "Belly": "belly", "Accent": "accent"}.get(base, "body")
        o.data.materials.clear()
        if mut:
            hexc, metal, rough = mut[key]
            o.data.materials.append(mat("TH_%s_%s" % (mutation, key), srgb(hexc), rough=rough, metal=metal, coat=0.5,
                                        emit=mut.get("emit", 0.0) * (1.6 if key != "body" else 0.6)))
        else:
            tc = THUMB_COLOURS.get(name)
            hexc = tc[("body", "belly", "accent").index(key)] if tc else spec.get(key, "B0B0B0")
            col = _hex(hexc) if tc else _hex(_pastel(hexc, 0.06))
            col = tuple(c ** 2.2 for c in col)
            o.data.materials.append(mat("TH_%s_%s" % (name, key), col, rough=0.75, sheen=0.9))
    # Normalise to feet on z=0, centred, then place.
    mn = Vector((min((o.matrix_world @ Vector(c)).x for o in objs for c in o.bound_box),
                 min((o.matrix_world @ Vector(c)).y for o in objs for c in o.bound_box),
                 min((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)))
    mx = Vector((max((o.matrix_world @ Vector(c)).x for o in objs for c in o.bound_box),
                 max((o.matrix_world @ Vector(c)).y for o in objs for c in o.bound_box), 0))
    centre = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4) @ Matrix.Translation(-centre)
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    if mutation in ("Cosmic", "Golden", "Magma", "Frost", "Toxic"):
        glow = {"Cosmic": (0.75, 0.45, 1.0), "Golden": (1.0, 0.82, 0.3), "Magma": (1.0, 0.5, 0.15),
                "Frost": (0.6, 0.9, 1.0), "Toxic": (0.6, 1.0, 0.35)}[mutation]
        h = (scale * 4.2)
        sparkles(sc, Vector(loc) + Vector((0, 0, h * 0.55)), (h * 0.55, h * 0.4, h * 0.5), int(14 + 6 * scale), glow, (0.08 * scale, 0.22 * scale), seed=hash(tag + name) % 997)
        pl = bpy.data.lights.new("Aura" + tag, "POINT")
        pl.energy = 900 * scale * scale
        pl.color = glow
        pl.shadow_soft_size = 2 * scale
        po = link(sc, bpy.data.objects.new("Aura" + tag, pl))
        po.location = Vector(loc) + Vector((0, -2.5 * scale, h * 0.5))
    return objs


# ---------------------------------------------------------------- environment

def ground(sc, colour="58C93C", size=600, y=150, rough=0.92):
    me = bpy.data.meshes.new("Ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    bm.to_mesh(me)
    bm.free()
    o = link(sc, bpy.data.objects.new("Ground", me))
    o.location = (0, y, 0)
    me.materials.append(mat("TH_Ground_" + colour, srgb(colour), rough=rough, coat=0.0, sheen=0.4))
    return o


def cliffs(sc, near=14, far=320, width0=20, width1=70, colours=("D9793A", "B5552E", "F2A65A"), seed=3, height=(12, 40), top="5DB83A"):
    """Stylised canyon walls: stacked chunky rocks receding to the horizon, grass on top."""
    # Solid mesa columns standing on the ground (striped strata, a grassy cap), packed edge to edge
    # so the wall reads as one continuous cliff rather than floating boulders.
    random.seed(seed)
    mats = [mat("TH_Rock_%s" % c, srgb(c), rough=0.75) for c in colours]
    m_top = mat("TH_RockTop_" + top, srgb(top), rough=0.7, sheen=0.3)
    for side in (-1, 1):
        y = near
        while y < far:
            t = (y - near) / (far - near)
            depth = random.uniform(10, 16) * (1 + 1.2 * t)
            wide = random.uniform(10, 16) * (1 + t)
            x = side * (width0 + (width1 - width0) * t + wide / 2)
            h = random.uniform(*height) * (0.8 + 0.7 * t)
            z = 0.0
            k = 0
            while z < h - 0.1:                      # strata: stacked slabs, each slightly offset
                band = min(h - z, random.uniform(3.5, 6.5) * (1 + 0.5 * t))
                rbox(sc, "Rock", (wide * random.uniform(0.92, 1.05), depth * random.uniform(0.95, 1.08), band), mats[k % len(mats)],
                     bevel=min(1.2, band * 0.25), mw=Matrix.Translation((x + side * random.uniform(-0.8, 0.8), y, z + band / 2))
                     @ Matrix.Rotation(math.radians(random.uniform(-3, 3)), 4, "Z"))
                z += band
                k += random.randrange(1, 3)
            rbox(sc, "RockTop", (wide * 1.04, depth * 1.04, 1.2 * (1 + t)), m_top, bevel=0.5, mw=Matrix.Translation((x, y, h + 0.4)))
            y += depth * 0.92


def volcano(sc, loc=(15, 330, 0), scale=1.0):
    m_rock = mat("TH_VolcRock", srgb("4A2A2A"), rough=0.8)
    m_lava = mat("TH_Lava", srgb("FF6A1A"), emit=12)
    me = bpy.data.meshes.new("Volcano")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=70 * scale, radius2=14 * scale, depth=90 * scale)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = link(sc, bpy.data.objects.new("Volcano", me))
    o.location = Vector(loc) + Vector((0, 0, 45 * scale))
    me.materials.append(m_rock)
    for k in range(5):                                # glowing lava rivers down the slope
        a = math.radians(-60 + k * 30)
        top = Vector(loc) + Vector((math.sin(a) * 14 * scale, -math.cos(a) * 14 * scale, 90 * scale))
        bot = Vector(loc) + Vector((math.sin(a) * 55 * scale, -math.cos(a) * 55 * scale, 10 * scale))
        mid = (top + bot) / 2
        d = bot - top
        ell(sc, "Lava", 1.0, m_lava, scale=(2.2 * scale, 2.2 * scale, d.length / 2),
            mw=Matrix.Translation(mid) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), seg=10)
    ell(sc, "Crater", 13 * scale, m_lava, scale=(1, 1, 0.25), mw=Matrix.Translation(Vector(loc) + Vector((0, 0, 90 * scale))), seg=16)
    pl = bpy.data.lights.new("VolcGlow", "POINT")
    pl.energy = 4e6 * scale
    pl.color = (1.0, 0.45, 0.15)
    po = link(sc, bpy.data.objects.new("VolcGlow", pl))
    po.location = Vector(loc) + Vector((0, -20, 100 * scale))


def trees(sc, positions, leaf="2FB344", leaf2="7CD34A", seed=9):
    random.seed(seed)
    m_trunk = mat("TH_Trunk", srgb("8B5A2B"), rough=0.7)
    m_leaf = [mat("TH_Leaf_" + leaf, srgb(leaf), rough=0.6, sheen=0.3), mat("TH_Leaf_" + leaf2, srgb(leaf2), rough=0.6, sheen=0.3)]
    for (x, y, s) in positions:
        rbox(sc, "Trunk", (0.8 * s, 0.8 * s, 6 * s), m_trunk, 0.2 * s, Matrix.Translation((x, y, 3 * s)))
        for k in range(4):
            ell(sc, "Leaf", random.uniform(2.2, 3.0) * s, m_leaf[k % 2], scale=(1, 1, 0.8),
                mw=Matrix.Translation((x + random.uniform(-1.6, 1.6) * s, y + random.uniform(-1.6, 1.6) * s, (6.2 + random.uniform(0, 1.6)) * s)), seg=10)


def slingshot(sc, loc, rot_z=0.0, scale=1.0, pulled=0.0):
    """The game's launch slingshot (world_props.py), recoloured for the thumbnail."""
    win = bpy.context.window.scene
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    objs = build_prop("LaunchSlingshot")
    bpy.context.window.scene = win
    cols = {"Wood": ("B5773C", 0.55), "Leather": ("7A4A2A", 0.6), "Pouch": ("8A5530", 0.6), "Band": ("FF2E55", 0.3),
            "Stone": ("FFF6E6", 0.35), "Rock": ("9C8A7A", 0.7), "RockDark": ("4A3F3A", 0.7), "Leaves": ("5DC93E", 0.6)}
    out = []
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
    for role, o in objs.items():
        if role.startswith("Tip") or role == "PouchMark":
            continue
        d = o.copy()
        d.data = o.data.copy()
        link(sc, d)
        hexc, rough = cols.get(role, ("FFFFFF", 0.5))
        d.data.materials.clear()
        d.data.materials.append(mat("TH_Sling_" + role, srgb(hexc), rough=rough, coat=0.3, sheen=0.2 if role == "Wood" else 0))
        d.matrix_world = M @ d.matrix_world
        out.append(d)
    return out


def geyser(sc, loc, height=14, radius=1.4):
    m = mat("TH_Geyser", srgb("7FE8FF"), rough=0.05, emit=2.5, alpha=0.75)
    ell(sc, "Geyser", 1.0, m, scale=(radius, radius, height / 2), mw=Matrix.Translation(Vector(loc) + Vector((0, 0, height / 2))), seg=16)
    ell(sc, "GeyserTop", radius * 2.2, m, scale=(1, 1, 0.6), mw=Matrix.Translation(Vector(loc) + Vector((0, 0, height))), seg=14)


def bait_streak(sc, start, end, colour="FFD23F"):
    """The launched bait: a glowing ball with a fiery comet trail."""
    s, e = Vector(start), Vector(end)
    ell(sc, "Bait", 1.1, mat("TH_Bait", srgb(colour), emit=8), mw=Matrix.Translation(e), seg=20)
    d = e - s
    for k, (r, a, em) in enumerate(((0.9, 0.55, 6), (0.5, 0.8, 10))):
        me = bpy.data.meshes.new("Trail%d" % k)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=0.02, radius2=r, depth=d.length * 0.8)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat("TH_Trail%d" % k, srgb("FF9A2A" if k == 0 else "FFE36A"), emit=em, alpha=a))
        o = link(sc, bpy.data.objects.new("Trail%d" % k, me))
        o.matrix_world = Matrix.Translation(e - d * 0.42) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------- logo + callouts

def _text(sc, body, size, m, parent, loc, rot=(0, 0, 0), extrude=0.12, offset=0.0, align="CENTER", bevel=0.025, spacing=1.0):
    font = bpy.data.fonts.load(FONT, check_existing=True)
    cu = bpy.data.curves.new("T_" + body, "FONT")
    cu.body = body
    cu.font = font
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude * size
    # Outline rims grow with bevel (smooth) rather than curve offset (which spikes at sharp corners).
    cu.bevel_depth = (bevel + offset) * size
    cu.bevel_resolution = 3
    cu.space_character = spacing
    o = link(sc, bpy.data.objects.new("T_" + body, cu))
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    cu.materials.append(m)
    return o


def logo(sc, cam, u=0.0, v=0.66, size=1.0, d=None, tilt=-3):
    """SLINGSHOT / FOR DINOSAURS: golden gradient face, thick plum rim, white glint; green second line."""
    # Sit exactly at the focus distance so depth of field never blurs it (sizes are given for d=10).
    d = cam.data.dof.focus_distance if (d is None and cam.data.dof.use_dof) else (d or 10.0)
    size *= d / 10.0
    root = link(sc, bpy.data.objects.new("LogoRoot", None))
    root.parent = cam
    root.location = cam_point(cam, sc, u, v, d)
    root.rotation_euler = (0, 0, math.radians(tilt))
    rim = mat("TH_LogoRim", srgb("2A0B3D"), rough=0.5)
    rim2 = mat("TH_LogoRim2", srgb("FFFFFF"), rough=0.3, emit=0.4)
    gold = gradient_mat("TH_LogoGold", srgb("FFE45A"), srgb("FF8C00"), emit=0.45)
    green = gradient_mat("TH_LogoGreen", srgb("D6FF7A"), srgb("1FBF4A"), emit=0.45)
    s = 1.05 * size
    # back to front: dark thick rim, white inner rim, gradient face
    _text(sc, "SLINGSHOT", s, rim, root, (0.04 * s, -0.06 * s, -0.14 * s), extrude=0.12, offset=0.085)
    _text(sc, "SLINGSHOT", s, rim2, root, (0, 0, -0.05 * s), extrude=0.08, offset=0.035)
    _text(sc, "SLINGSHOT", s, gold, root, (0, 0, 0), extrude=0.1)
    s2 = 0.56 * size
    y2 = -0.78 * size
    _text(sc, "FOR DINOSAURS", s2, rim, root, (0.03 * s2, y2 - 0.06 * s2, -0.14 * s2), extrude=0.12, offset=0.1, spacing=1.08)
    _text(sc, "FOR DINOSAURS", s2, rim2, root, (0, y2, -0.05 * s2), extrude=0.08, offset=0.045, spacing=1.08)
    _text(sc, "FOR DINOSAURS", s2, green, root, (0, y2, 0), extrude=0.1, spacing=1.08)
    return root


def callout(sc, cam, text, u, v, size=0.6, d=None, tilt=6, face=("FFFFFF", "FFD1F2"), rim_hex="5A0F8A"):
    d = cam.data.dof.focus_distance if (d is None and cam.data.dof.use_dof) else (d or 10.0)
    size *= d / 10.0
    root = link(sc, bpy.data.objects.new("Callout_" + text, None))
    root.parent = cam
    root.location = cam_point(cam, sc, u, v, d)
    root.rotation_euler = (0, 0, math.radians(tilt))
    rim = mat("TH_CallRim_" + rim_hex, srgb(rim_hex), rough=0.5)
    fm = gradient_mat("TH_Call_%s%s" % face, srgb(face[0]), srgb(face[1]), emit=1.0)
    # Thin rim (a thick bevel spikes out of sharp inner corners like the middle of an M) plus a
    # separate offset drop shadow for the chunky sticker look.
    _text(sc, text, size, rim, root, (0.07 * size, -0.09 * size, -0.2 * size), extrude=0.1, offset=0.02, spacing=1.05)
    _text(sc, text, size, rim, root, (0, 0, -0.06 * size), extrude=0.1, offset=0.035, spacing=1.05)
    _text(sc, text, size, fm, root, (0, 0, 0), extrude=0.1, spacing=1.05)
    return root


def render(sc, path):
    sc.render.filepath = path
    bpy.context.window.scene = sc
    bpy.ops.render.render(write_still=True)
    return path


# ---------------------------------------------------------------- shots

def shot_launch(out):
    """Avatars at the giant slingshot on the rim, bait streaking down the canyon at a roaring T-Rex."""
    sc = new_scene("TH_Launch")
    sky(sc)
    ground(sc, "62CF3F")
    cliffs(sc)
    volcano(sc)
    trees(sc, [(-17, 8, 1.2), (19, 14, 1.4), (-24, 30, 1.6), (26, 40, 1.7)])
    slingshot(sc, (-6.5, 2, 0), rot_z=8, scale=1.25)
    avatar(sc, "A", (-9.5, -3.5, 0), rot_z=-25, shirt="FF4FA3", pants="2B2F4A", hair="5A3A22", pose="cheer", glasses=True)
    avatar(sc, "B", (-3.4, -6.5, 0), rot_z=10, shirt="2EC4F0", pants="223355", hair="1E1A24", hat="cap", pose="point")
    animal(sc, "TRex", (10.5, 12, 0), rot_z=-30, scale=4.0, tag="L")
    bait_streak(sc, (-6, 3, 9.5), (-1.5, 40, 17))
    sparkles(sc, (6, 25, 10), (10, 8, 8), 18, seed=21)
    bokeh(sc, (0, 120, 25), (60, 20, 15), 18)
    standard_lights(sc, (0, 4, 4))
    cam = camera(sc, (0.5, -22, 5.5), (1.5, 12, 8.5), lens=26, focus=(-3.4, -6.5, 4), fstop=5.6)
    logo(sc, cam, u=-0.12, v=0.7, size=0.95)
    return render(sc, os.path.join(out, "Thumb1_Launch.png"))


def shot_cosmic(out):
    """A giant glowing Cosmic T-Rex fills the frame; shocked, cheering avatars; '1 IN 1,000!' callout."""
    sc = new_scene("TH_Cosmic")
    sky(sc, top="2A0F6B", mid="B83CFF", horizon="FF6FB5", strength=1.1)
    ground(sc, "4FB83A")
    cliffs(sc, colours=("A0522D", "7A3B24", "D07A4A"))
    animal(sc, "TRex", (4.5, 9, 0), rot_z=-22, scale=4.6, mutation="Cosmic", tag="C")
    avatar(sc, "A", (-8.5, -2.5, 0), rot_z=20, shirt="FFC531", pants="2B2F4A", hair="3A2A1A", pose="fists", mouth="wow")
    avatar(sc, "B", (-3.0, -6.0, 0), rot_z=8, shirt="7CFF4F", pants="2B2F4A", hair="F2C26B", girl=True, pose="cheer")
    sparkles(sc, (0, 4, 10), (16, 6, 9), 40, colour=(1.0, 0.85, 0.4), seed=31)
    bokeh(sc, (0, 90, 30), (60, 20, 15), 22, seed=8)
    standard_lights(sc, (0, 3, 5), rim=1.3)
    cam = camera(sc, (0, -24, 6), (0.5, 8, 10), lens=27, focus=(-3, -6, 4), fstop=6.3)
    logo(sc, cam, u=-0.48, v=0.72, size=0.78, tilt=-4)
    callout(sc, cam, "1 IN 1,000!", 0.5, -0.62, size=0.75, face=("FFFFFF", "FFB8F5"), rim_hex="3D0A6B", tilt=7)
    callout(sc, cam, "COSMIC", 0.52, -0.3, size=0.95, face=("E9D7FF", "B266FF"), rim_hex="1E0640", tilt=7)
    return render(sc, os.path.join(out, "Thumb2_Cosmic.png"))


def shot_pets(out):
    """Three avatars with their baby plush dino pets at sunset: the cosy 'pets' shot from the references."""
    sc = new_scene("TH_Pets")
    sky(sc, top="5B2BB8", mid="FF5FA8", horizon="FFC06B")
    ground(sc, "6ED24A")
    cliffs(sc, near=30, width0=40, width1=90)
    trees(sc, [(-22, 20, 1.5), (24, 24, 1.6), (-34, 46, 1.9), (36, 50, 2.0)])
    avatar(sc, "A", (-5.5, 0.5, 0), rot_z=15, shirt="FF8A1F", pants="1E1E28", hair="5A3A22", pose="wave")
    avatar(sc, "B", (0.3, 2.5, 0), rot_z=0, shirt="FFFFFF", pants="EDEDED", hair="2A1E14", hat="explorer", pose="cheer")
    avatar(sc, "C", (6.0, 0.5, 0), rot_z=-15, shirt="C86BFF", pants="2B2F4A", hair="8A4A2A", girl=True, pose="wave", glasses=True)
    animal(sc, "Triceratops", (-6.8, -6.0, 0), rot_z=25, scale=0.85, tag="P1")
    animal(sc, "Compy", (-2.4, -7.6, 0), rot_z=12, scale=0.75, tag="P2")
    animal(sc, "Stegosaurus", (2.6, -7.4, 0), rot_z=-12, scale=0.82, tag="P3")
    animal(sc, "TRex", (7.0, -5.8, 0), rot_z=-25, scale=0.85, mutation="Golden", tag="P4")
    animal(sc, "Pteranodon", (8.6, 1.5, 4.6), rot_z=-20, scale=0.6, mutation="Cosmic", tag="P5")
    bokeh(sc, (0, 80, 18), (60, 15, 10), 20, seed=12)
    standard_lights(sc, (0, -2, 3))
    cam = camera(sc, (0, -21, 4.2), (0, 2, 5.2), lens=30, focus=(0, -4, 2), fstop=5.0)
    logo(sc, cam, u=0.0, v=0.72, size=0.95)
    callout(sc, cam, "PETS!", 0.66, 0.1, size=0.9, face=("FFFFFF", "FFE38A"), rim_hex="8A2A00", tilt=10)
    return render(sc, os.path.join(out, "Thumb3_Pets.png"))


def shot_iceage(out):
    """The woolly mammoth herd marching through the Ice Age under a pink sunset, avatars riding the fun."""
    sc = new_scene("TH_IceAge")
    sky(sc, top="3A2B9E", mid="FF7AC8", horizon="FFD0A0")
    ground(sc, "F2F8FF", rough=0.4)
    cliffs(sc, colours=("BFE8FF", "8FD0F2", "E6F7FF"), top="FFFFFF")
    for i, (x, y, s) in enumerate(((7, 9, 1.75), (-1.5, 22, 1.5), (15, 28, 1.45), (5, 40, 1.3))):
        animal(sc, "Mammoth", (x, y, 0), rot_z=-35, scale=s, critter=True, tag="M%d" % i)
    animal(sc, "Brachiosaurus", (-18, 48, 0), rot_z=-60, scale=3.2, mutation="Frost", tag="IB")
    avatar(sc, "A", (-7.5, -3.0, 0), rot_z=20, shirt="3FA9FF", pants="1E2A44", hair="F2C26B", girl=True, pose="cheer")
    avatar(sc, "B", (-2.2, -6.0, 0), rot_z=5, shirt="FF3B5C", pants="2B2F4A", hair="2A1E14", hat="cap", pose="point")
    sparkles(sc, (0, 20, 12), (30, 20, 10), 30, colour=(0.8, 0.95, 1.0), size=(0.1, 0.3), seed=41)
    standard_lights(sc, (0, 6, 4))
    cam = camera(sc, (-1, -22, 5), (2, 12, 7.5), lens=27, focus=(-2.2, -6, 4), fstop=5.6)
    logo(sc, cam, u=0.0, v=0.7, size=1.0)
    callout(sc, cam, "10 AREAS!", 0.55, -0.6, size=0.8, face=("FFFFFF", "BDEBFF"), rim_hex="0A2A6B", tilt=-6)
    return render(sc, os.path.join(out, "Thumb4_IceAge.png"))


def shot_mutations(out):
    """Line-up of mutated dinos, each glowing in its colour, with avatars cheering in front."""
    sc = new_scene("TH_Mutations")
    sky(sc, top="1E0B4F", mid="8A2BE2", horizon="FF6FA5", strength=0.9)
    ground(sc, "3FA84A")
    cliffs(sc, colours=("6B3FA0", "4A2A7A", "8E5AC8"), top="3FA84A")
    line = (("Spinosaurus", "Golden"), ("Triceratops", "Frost"), ("TRex", "Cosmic"), ("Stegosaurus", "Magma"), ("Velociraptor", "Toxic"))
    xs = (-15, -7.5, 0, 7.5, 15)
    for (sp, mu), x in zip(line, xs):
        big = sp == "TRex"
        animal(sc, sp, (x, 10 if big else 8, 0), rot_z=-x * 1.4, scale=2.4 if big else 1.75, mutation=mu,
               tag="X" + mu)
    avatar(sc, "A", (-8.6, -8.5, 0), rot_z=25, shirt="FF4FA3", pants="2B2F4A", hair="5A3A22", pose="cheer")
    avatar(sc, "B", (8.6, -8.5, 0), rot_z=-25, shirt="2EC4F0", pants="223355", hair="F2C26B", girl=True, pose="fists", mouth="wow")
    bokeh(sc, (0, 90, 30), (60, 20, 15), 24, seed=17)
    standard_lights(sc, (0, 4, 4), rim=1.2)
    cam = camera(sc, (0, -21, 5.5), (0, 8, 7.2), lens=26, focus=(0, -4.5, 4), fstop=6.3)
    logo(sc, cam, u=0.0, v=0.72, size=0.98)
    callout(sc, cam, "RARE MUTATIONS!", 0.0, -0.8, size=0.62, face=("FFFFFF", "FFE98A"), rim_hex="3D0A6B", tilt=0)
    return render(sc, os.path.join(out, "Thumb5_Mutations.png"))


def shot_icon(out):
    """Square icon: a roaring T-Rex head and an excited avatar with the slingshot, logo-free (reads at 150px)."""
    sc = new_scene("TH_Icon", 1024, 1024, samples=128)
    sky(sc, top="4A1FA8", mid="FF4FA3", horizon="FFB347", strength=1.1)
    ground(sc, "62CF3F")
    cliffs(sc, near=26)
    volcano(sc, loc=(6, 260, 0), scale=0.9)
    animal(sc, "TRex", (2.6, 4, 0), rot_z=-16, scale=3.0, tag="I")
    slingshot(sc, (-5.6, 1.5, 0), rot_z=15, scale=0.95)
    avatar(sc, "A", (-1.9, -3.6, 0), rot_z=16, shirt="2EC4F0", pants="223355", hair="1E1A24", hat="cap", pose="cheer", mouth="open")
    sparkles(sc, (0, 3, 9), (8, 4, 6), 16, seed=51)
    standard_lights(sc, (0, 1, 5), rim=1.2)
    camera(sc, (-0.6, -11.8, 5.4), (0.4, 3, 6.5), lens=26, focus=(-1.9, -3.6, 4.6), fstop=6.3)
    return render(sc, os.path.join(out, "GameIcon.png"))


SHOTS = [shot_icon, shot_launch, shot_cosmic, shot_pets, shot_iceage, shot_mutations]


def queue_all(out, shots=None):
    """Renders the shots one per timer tick, so Blender (and the MCP link) stay responsive."""
    os.makedirs(out, exist_ok=True)
    q = list(shots or SHOTS)
    done = os.path.join(out, "_done.txt")
    if os.path.exists(done):
        os.remove(done)

    def step():
        if not q:
            open(done, "w").write("done")
            return None
        fn = q.pop(0)
        try:
            fn(out)
        except Exception:
            import traceback
            open(os.path.join(out, "_error_%s.txt" % fn.__name__), "w").write(traceback.format_exc())
        return 0.2

    bpy.app.timers.register(step, first_interval=0.2)
