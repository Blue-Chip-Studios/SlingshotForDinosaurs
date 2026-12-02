"""Quick look at voxel dinos: renders one or more VX_ collections side by side on studded grass."""
import os

import bpy
from mathutils import Matrix, Vector

exec(open(os.path.join(r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts", "thumbs_v2.py")).read())
exec(open(os.path.join(r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts", "voxel_kit.py")).read())
exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_sculpt.py").read())

VX_COLOURS = {"EyeWhite": "FFFFFF", "Pupil": "141018", "Blush": "FF8FB0"}


def place_voxel(sc, name, loc, rot_z=0.0, scale=1.0, colours=None, emit=0.0, metal=0.0):
    src = bpy.data.collections["VX_" + name]
    tc = colours or THUMB_COLOURS.get(name) or (SPECIES.get(name) or CRITTERS.get(name))
    if isinstance(tc, dict):
        tc = (tc["body"], tc["belly"], tc["accent"])
    cols = dict(VX_COLOURS, Body=tc[0], Belly=tc[1], Accent=tc[2], Mouth="C2304A")
    cols.update(VX_PALETTE.get(name, {}) if not colours else {})
    objs = []
    for o in src.objects:
        if o.name.startswith("Joint"):
            continue
        d = o.copy()
        sc.collection.objects.link(d)
        base = o.name.split(".")[0].split("_")[0]
        base = "Body" if base.startswith("Leg") else base
        d.data.materials.clear()
        e = emit if base in ("Body", "Belly", "Accent") else 0.0
        d.data.materials.append(stud_material("VXM_%s_%s_%s" % (name, base, cols[base]), srgb(cols[base]), emit=e,
                                              metal=metal if base in ("Body", "Belly", "Accent") else 0.0,
                                              rough=0.25 if metal else 0.4))
        objs.append(d)
    pts = [d.matrix_world @ Vector(c) for d in objs for c in d.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(scale, 4) @ Matrix.Translation(-centre)
    for d in objs:
        d.matrix_world = M @ d.matrix_world
    return objs, (hi - lo) * scale


def preview(names, path, cell=0.16):
    win = bpy.data.scenes[ASSET_SCENE]
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    for n in names:
        if bpy.data.collections.get(n) is None:
            ensure_built(n, critter=n in CRITTERS)
        voxelize(n, cell=cell)
    bpy.context.window.scene = win
    sc = new_scene("VX_Preview", 1600, 900, samples=48)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g = box(sc, "Ground", (-60, -40, -1), (60, 80, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    x = -len(names) * 4.0 + 4.0
    for n in names:
        place_voxel(sc, n, (x, 0, 0), rot_z=-35, scale=1.0)
        x += 8.0
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    camera(sc, (0, -20, 6), (0, 0, 2.2), lens=32)
    render(sc, path)
    bpy.context.window.scene = win
    return path


def preview_sculpt(names, path, cam=None):
    win = bpy.data.scenes[ASSET_SCENE]
    bpy.context.window.scene = win
    for n in names:
        sculpt(n)
    sc = new_scene("VX_Preview", 1600, 900, samples=64)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g =     box(sc, "Ground", (-60, -40, -1), (60, 80, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    g.visible_diffuse = False   # no green bounce light on the dino (Roblox has none either)
    x = -len(names) * 5.0 + 5.0
    for n in names:
        place_voxel(sc, n, (x, 0, 0), rot_z=-35)
        x += 10.0
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    c = cam or ((-6, -15, 5.5), (0, 0, 3.0), 35)
    camera(sc, c[0], c[1], lens=c[2])
    render(sc, path)
    bpy.context.window.scene = win
    return path
