"""
SlingshotForDinosaurs: block-art items in the stud art direction (replaces the smooth world_props versions).

  - six baits (Berries, Fish, Steak, Golden Egg, Amber Mosquito, Meteor Meat): chunky, one bold
    silhouette and colour each, so they read mid-flight and on the shop stands at a glance
  - the giant launch slingshot (TipL / TipR / PouchMark markers kept for the band rig) and the
    hand slingshot shown on the shop stands (Wood recoloured per tier in game)
Built from voxel_sculpt.S shapes on the same greedy-meshed grid as the dinos: part names are role
names (VoxelConfig.ItemRoles / WorldBuilder PROP_ROLES colour them). Feet / bottom on z = 0.
"""

import math
import os

import bpy

exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_preview.py").read())

ITEM_OUT = r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/out/voxel_items"

# Preview colours (the game's are in VoxelConfig.ItemRoles; keep them in step).
ITEM_COLOURS = {
    "BerryRed": "E0233F", "BerryDark": "9C1030", "Shine": "FFFFFF", "Leaf": "3DCB3A", "Stem": "6B4423",
    "FishBlue": "2F8FE8", "FishBelly": "EAF7FF", "FishFin": "FF8A2A", "Eye": "FFFFFF", "Pupil": "141018",
    "Meat": "D8343C", "Fat": "FFD9C9", "Bone": "F6F1E4",
    "EggGold": "FFC531", "EggShine": "FFF3A6", "EggCrack": "A86E08",
    "Amber": "FF9A1A", "AmberDark": "D06A06", "Bug": "2A1E18", "BugWing": "F2F6FF",
    "Crust": "3A2A50", "MeteorGlow": "B05CFF",
    "Wood": "B5773C", "WoodDark": "8A5528", "Leather": "6E4022", "Band": "E8324E", "Pouch": "8A5530",
    "Stone": "F4F1EA", "Rock": "9C8A7A", "RockDark": "4A3F3A", "Leaves": "5DC93E",
}
GLOW = {"MeteorGlow", "Shine"}
# Sculpt priority: thin parts claim shared voxels before the big masses (bands, bug, eyes, stems).
SCULPT_RANK = {"Pupil": -2, "Eye": -1, "Bug": -1, "BugWing": -1, "Band": 0, "Stone": 1, "Leather": 2, "Stem": 2, "Leaf": 2,
               "FishFin": 3, "Bone": 3, "Pouch": 4, "WoodDark": 5, "Wood": 6, "Leaves": 7, "RockDark": 7, "Rock": 8}


def _sculpt_item(name, shapes, cell, markers=None, body_role=None):
    """Voxelises shapes into VX_<name> (role-named greedy meshes) and adds tiny marker cubes.
    The main mass is sculpted as "Body" (sculpt only paints over Body voxels) and renamed to body_role."""
    SPECIES_SCULPT[name] = lambda: shapes
    SPECIES_JOINTS.pop(name, None)
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    sculpt(name, cell=cell)
    coll = bpy.data.collections["VX_" + name]
    if body_role:
        for o in coll.objects:
            if o.data.name == name + "_Body":
                o.data.name = name + "_" + body_role
                o.name = body_role
    for m, p in (markers or {}).items():
        me = bpy.data.meshes.new("%s_%s" % (name, m))
        s = 0.04
        vs = [(p[0] + dx * s, p[1] + dy * s, p[2] + dz * s) for dx in (-1, 1) for dy in (-1, 1) for dz in (-1, 1)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new(m, me)
        coll.objects.link(o)
    return coll


# ------------------------------------------------------------------------------------------- baits

def bait_berries():
    sh = []
    for (x, y, z, r) in ((0.0, 0.0, 0.62, 0.55), (0.62, 0.15, 0.55, 0.5), (-0.6, 0.2, 0.55, 0.5), (0.1, -0.58, 0.52, 0.48),
                         (0.05, 0.5, 0.5, 0.46), (0.2, 0.05, 1.18, 0.5)):
        sh.append(S("ell", "Body", (x, y, z), (r, r, r)))
        sh.append(S("box", "Shine", (x - r * 0.45, y - r * 0.55, z + r * 0.4), (0.07, 0.07, 0.07)))
    sh.append(S("ell", "BerryDark", (0.0, 0.05, 0.25), (0.95, 0.85, 0.28), paint=True))
    sh += [S("cap", "Stem", (0.2, 0.05, 1.55), (0.3, 0.05, 1.95), 0.08, 0.06),
           S("box", "Leaf", (0.62, 0.05, 1.9), (0.38, 0.22, 0.07), 0.05),
           S("box", "Leaf", (-0.15, 0.05, 1.98), (0.32, 0.2, 0.07), 0.05)]
    return sh


def bait_fish():
    sh = [S("ell", "Body", (0, 0, 0.75), (1.15, 0.42, 0.62)),
          S("ell", "FishBelly", (-0.1, 0, 0.45), (0.95, 0.5, 0.35), paint=True),
          S("box", "FishFin", (1.22, 0, 0.75), (0.16, 0.12, 0.18), 0.03),                # tail stalk
          S("box", "FishFin", (1.42, 0, 0.98), (0.12, 0.12, 0.12), 0.0),                 # forked tail: a V
          S("box", "FishFin", (1.56, 0, 1.18), (0.12, 0.12, 0.14), 0.0),
          S("box", "FishFin", (1.42, 0, 0.52), (0.12, 0.12, 0.12), 0.0),
          S("box", "FishFin", (1.56, 0, 0.32), (0.12, 0.12, 0.14), 0.0),
          S("box", "FishFin", (0.1, 0, 1.38), (0.4, 0.08, 0.12), 0.03),                  # dorsal fin
          S("box", "FishFin", (0.0, 0.42, 0.55), (0.22, 0.12, 0.12), 0.03, mirror=False),
          S("box", "Eye", (-0.72, 0.36, 0.9), (0.14, 0.1, 0.14)),
          S("box", "Pupil", (-0.78, 0.43, 0.88), (0.08, 0.06, 0.09)),
          S("box", "Eye", (-0.72, -0.36, 0.9), (0.14, 0.1, 0.14)),
          S("box", "Pupil", (-0.78, -0.43, 0.88), (0.08, 0.06, 0.09))]
    return sh


def _drumstick(meat, fat, bone, glow=None):
    sh = [S("ell", "Body", (-0.35, 0, 0.75), (0.8, 0.72, 0.68)),
          S("ell", fat, (-0.35, 0, 0.75), (0.84, 0.76, 0.2), paint=True),
          S("cap", bone, (0.3, 0, 0.75), (1.25, 0, 0.75), 0.22, 0.2),
          S("ell", bone, (1.38, 0.2, 0.75), (0.24, 0.24, 0.24)),
          S("ell", bone, (1.38, -0.2, 0.75), (0.24, 0.24, 0.24))]
    if glow:
        for (y, z, w) in ((-0.5, 1.0, 0.3), (0.1, 1.25, 0.45), (0.5, 0.85, 0.25), (-0.2, 0.4, 0.35)):
            sh.append(S("box", glow, (-0.4, y, z), (0.9, 0.06, 0.06), paint=True))
            sh.append(S("box", glow, (-0.4 + w, y, z), (0.06, 0.8, 0.06), paint=True))
    return sh


def bait_steak():
    return _drumstick("Meat", "Fat", "Bone")


def bait_meteor():
    sh = _drumstick("Crust", "Crust", "Bone", glow="MeteorGlow")
    sh += [S("box", "MeteorGlow", (-0.9, 0.4, 1.55), (0.12, 0.12, 0.12)),                # glowing sparks
           S("box", "MeteorGlow", (-0.1, -0.5, 1.65), (0.09, 0.09, 0.09))]
    return sh


def bait_egg():
    # Shiny golden egg with white speckles and a sparkle highlight (a dark crack across the front read
    # as a frowning face).
    sh = [S("ell", "Body", (0, 0, 1.05), (0.78, 0.78, 1.05)),
          S("ell", "EggShine", (-0.32, -0.42, 1.5), (0.28, 0.32, 0.38), paint=True)]
    for (x, y, z) in ((0.45, -0.55, 0.8), (-0.55, -0.4, 0.55), (0.6, 0.35, 1.3), (-0.2, 0.7, 0.9), (0.15, -0.7, 0.35), (-0.6, 0.45, 1.5)):
        sh.append(S("box", "EggCrack", (x, y, z), (0.1, 0.1, 0.1), paint=True))
    return sh


def bait_amber():
    # An amber gem with a mosquito painted on its front as a pixel sprite on whole blocks (C = one
    # block). Thin 3D bug parts were narrower than a block and vanished, leaving an eye-like blob.
    C = 0.13
    sh = [S("ell", "Body", (0, 0, 0.95), (0.7, 0.55, 0.95)),
          S("ell", "AmberDark", (0.4, 0.3, 0.55), (0.55, 0.5, 0.55), paint=True),
          S("box", "Shine", (-0.4, -0.5, 1.55), (0.07, 0.06, 0.14))]

    def px(region, gx, gz):
        # paint the front-facing surface blocks at grid cell (gx, gz) around the gem centre
        # voxel centres sit at odd multiples of C/2 (x) and at (k + 0.5) * C (z): land on exactly one block
        sh.append(S("box", region, ((gx + 0.5) * C, -0.45, (7 + gz + 0.5) * C), (C * 0.45, 0.25, C * 0.45), paint=True))

    for gz in (-2, -1, 0, 1):          # body
        px("Bug", 0, gz)
    px("Bug", 0, 2)                    # head
    px("Bug", 0, 3)                    # needle
    for sx in (-1, 1):
        for (gx, gz) in ((1, 1), (2, 2), (3, 2), (2, 1)):      # wings up and out
            px("BugWing", sx * gx, gz)
        for (gx, gz) in ((1, -1), (2, -2), (1, 0)):            # legs
            px("Bug", sx * gx, gz)
    return sh


BAITS = {"Berries": (bait_berries, "BerryRed"), "Fish": (bait_fish, "FishBlue"), "Steak": (bait_steak, "Meat"),
         "GoldenEgg": (bait_egg, "EggGold"), "AmberMosquito": (bait_amber, "Amber"), "MeteorMeat": (bait_meteor, "Crust")}


# --------------------------------------------------------------------------------------- slingshot

def slingshot_shapes(k=1.0, base=True):
    """Chunky block slingshot: boulder base with crossed bones, a thick trunk with leather wraps,
    a wide fork with dino-tooth tips, fat red bands and a leather pouch. Proportions match the old
    model so the stand, camera and band rig line up."""
    def v(x, y, z):
        return (x * k, y * k, z * k)
    sh = []
    z0 = 0.0
    if base:
        sh += [S("ell", "Rock", v(0, 0, 0.25), (2.5 * k, 2.1 * k, 0.75 * k)),
               S("ell", "Leaves", v(-0.6, -0.5, 0.85), (1.3 * k, 1.0 * k, 0.3 * k)),
               S("ell", "RockDark", v(1.9, 1.1, 0.2), (0.45 * k, 0.45 * k, 0.35 * k)),
               S("ell", "RockDark", v(-2.1, 0.9, 0.2), (0.4 * k, 0.4 * k, 0.3 * k))]
        for ang in (25, -35):
            a = math.radians(ang)
            dx, dy = math.cos(a) * 1.2, math.sin(a) * 1.2
            sh.append(S("cap", "Stone", v(-dx, -dy + 0.95, 1.0), v(dx, dy + 0.95, 1.0), 0.15 * k, 0.15 * k))
            for s in (-1, 1):
                sh.append(S("ell", "Stone", v(s * dx, s * dy + 0.95, 1.0), (0.24 * k,) * 3))
        z0 = 0.8
    sh.append(S("cap", "Wood", v(0, 0, z0), v(0, 0, z0 + 3.7), 0.82 * k, 0.64 * k))
    for z in (1.5, 2.0, 2.5):
        sh.append(S("cap", "Leather", v(0, 0, z0 + z - 0.12), v(0, 0, z0 + z + 0.12), 0.92 * k, 0.92 * k))
    sh.append(S("cap", "WoodDark", v(0, 0, z0), v(0, 0, z0 + 0.5), 0.9 * k, 0.86 * k))   # root flare
    for side in (-1, 1):
        pts = [v(0, 0, z0 + 3.6), v(side * 0.9, 0, z0 + 4.4), v(side * 1.6, 0, z0 + 5.5), v(side * 1.85, 0, z0 + 6.7)]
        rad = [0.6, 0.5, 0.44, 0.42]
        for i in range(3):
            sh.append(S("cap", "Wood", pts[i], pts[i + 1], rad[i] * k, rad[i + 1] * k))
        sh.append(S("ell", "Wood", v(side * 1.88, 0, z0 + 6.85), (0.52 * k, 0.52 * k, 0.46 * k)))
        sh.append(S("cap", "Leather", v(side * 1.75, 0, z0 + 6.1), v(side * 1.82, 0, z0 + 6.4), 0.5 * k, 0.5 * k))
        sh.append(S("cap", "Stone", v(side * 1.95, 0, z0 + 7.2), v(side * 2.08, 0, z0 + 8.05), 0.3 * k, 0.08 * k))
        # band (hidden in game: the rig draws stretchy bands between TipL/TipR and the pouch)
        sh.append(S("cap", "Band", v(side * 1.75, 0.25, z0 + 6.55), v(side * 0.75, 0.95, z0 + 6.1), 0.24 * k, 0.22 * k))
    sh.append(S("ell", "Pouch", v(0, 1.1, z0 + 6.0), (0.62 * k, 0.34 * k, 0.5 * k)))
    marks = {"TipL": v(-1.75, 0.25, z0 + 6.55), "TipR": v(1.75, 0.25, z0 + 6.55), "PouchMark": v(0, 1.1, z0 + 6.0)}
    return sh, marks


# ------------------------------------------------------------------------------------------- build

def build_items(export=True):
    os.makedirs(ITEM_OUT, exist_ok=True)
    out = {}
    for bid, (fn, body) in BAITS.items():
        name = "Bait_" + bid
        _sculpt_item(name, fn(), 0.13, body_role=body)
        out[name] = export_vx(name, ITEM_OUT) if export else None
    sh, marks = slingshot_shapes(1.0, True)
    _sculpt_item("LaunchSlingshot", sh, 0.26, marks)
    out["LaunchSlingshot"] = export_vx("LaunchSlingshot", ITEM_OUT) if export else None
    sh, _ = slingshot_shapes(0.36, False)
    _sculpt_item("SlingshotItem", sh, 0.11)
    out["SlingshotItem"] = export_vx("SlingshotItem", ITEM_OUT) if export else None
    return out


def place_item(sc, name, loc, rot_z=0.0, scale=1.0, overrides=None):
    """Copies VX_<name> into a scene with stud materials in the role colours."""
    src = bpy.data.collections["VX_" + name]
    objs = []
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4)
    for o in src.objects:
        role = o.name.split(".")[0]
        role = role[len(name) + 1:] if role.startswith(name + "_") else role
        if role in ("TipL", "TipR", "PouchMark") or role.startswith("Joint"):
            continue
        d = o.copy()
        sc.collection.objects.link(d)
        hexc = (overrides or {}).get(role) or ITEM_COLOURS.get(role, "FF00FF")
        d.data.materials.clear()
        d.data.materials.append(stud_material("VXI_%s_%s" % (role, hexc), srgb(hexc), emit=3.0 if role in GLOW and role != "Shine" else 0.0))
        d.matrix_world = M @ d.matrix_world
        objs.append(d)
    return objs


def item_sheet(path):
    sc = new_scene("VXI_Sheet", 2000, 900, samples=48)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g = box(sc, "Ground", (-200, -60, -1), (200, 200, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    g.visible_diffuse = False
    for i, bid in enumerate(BAITS):
        place_item(sc, "Bait_" + bid, ((i - 2.5) * 3.4, 0, 0), rot_z=-30, scale=1.0)
    place_item(sc, "LaunchSlingshot", (13.5, 9, 0), rot_z=-20, scale=0.9)
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    camera(sc, (2.5, -22, 9), (2.5, 4, 3.6), lens=30)
    render(sc, path)
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    return path


# ------------------------------------------------------------------------------------------- icons

SLING_TIERS = {"Twig": "8B5A2B", "Bamboo": "9CCC65", "Bone": "EDE6C8", "TarRubber": "3A2F2A", "MammothTusk": "C9B9A8",
               "Obsidian": "263238", "Meteorite": "8E44FF", "Crystal": "3FB8F0", "Celestial": "FFC531"}   # = ShopConfig Color


def item_icon(name, path, overrides=None, size=512, view=(-0.75, -1.0, 0.55)):
    """Shop-card icon of a block item: three-quarter view, soft studio light, transparent background,
    framed to fill the card (same look as the dino portraits)."""
    from bpy_extras.object_utils import world_to_camera_view
    for s in list(bpy.data.scenes):
        if s.name.startswith("VXI_Icon"):
            bpy.data.scenes.remove(s)
    sc = new_scene("VXI_Icon", size, size, samples=48)
    sc.render.film_transparent = True
    w = bpy.data.worlds.new("VXI_IconWorld")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w
    objs = place_item(sc, name, (0, 0, 0), rot_z=0, scale=1.0, overrides=overrides)
    pts = [d.matrix_world @ Vector(c) for d in objs for c in d.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    span = (hi - lo).length
    sun = bpy.data.lights.new("Key", "SUN")
    sun.energy = 3.4
    sun.angle = 0.3
    so = link(sc, bpy.data.objects.new("Key", sun))
    so.rotation_euler = (0.9, 0.1, -0.9)
    d = Vector(view).normalized()
    cam = camera(sc, c + d * span * 0.4, c, lens=50)
    for _ in range(80):
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(sc, cam, p) for p in pts]
        if min(u.x for u in uv) > 0.06 and max(u.x for u in uv) < 0.94 and min(u.y for u in uv) > 0.06 and max(u.y for u in uv) < 0.94:
            break
        cam.location = c + (cam.location - c) * 1.04
    bpy.context.view_layer.update()
    uv = [world_to_camera_view(sc, cam, p) for p in pts]
    cx = (min(u.x for u in uv) + max(u.x for u in uv)) / 2 - 0.5
    cy = (min(u.y for u in uv) + max(u.y for u in uv)) / 2 - 0.5
    dist = (cam.location - c).length
    wv = 2 * dist * math.tan(cam.data.angle / 2)
    m = cam.matrix_world.to_3x3()
    cam.location += m.col[0] * cx * wv + m.col[1] * cy * wv
    sc.view_settings.view_transform = "Standard"
    render(sc, path)
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    return path


def render_item_icons(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for bid in BAITS:
        view = (-0.25, -1.0, 0.25) if bid == "AmberMosquito" else (-0.75, -1.0, 0.55)   # face-on so the bug reads
        out.append(item_icon("Bait_" + bid, os.path.join(out_dir, "Bait_%s.png" % bid), view=view))
    for tier, hexc in SLING_TIERS.items():
        dark = "%02X%02X%02X" % tuple(int(int(hexc[i:i + 2], 16) * 0.72) for i in (0, 2, 4))
        out.append(item_icon("SlingshotItem", os.path.join(out_dir, "Sling_%s.png" % tier), overrides={"Wood": hexc, "WoodDark": dark},
                             view=(-0.4, -1.0, 0.35)))
    return out
