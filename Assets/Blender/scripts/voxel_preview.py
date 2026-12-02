"""Quick look at voxel dinos: renders one or more VX_ collections side by side on studded grass."""
import os

import bpy
from mathutils import Matrix, Vector

exec(open(os.path.join(r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts", "thumbs_v2.py")).read())
exec(open(os.path.join(r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts", "voxel_kit.py")).read())
exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_sculpt.py").read())

VX_COLOURS = {"Shine": "FFFFFF", "EyeWhite": "FFFFFF", "Pupil": "141018", "Blush": "FF8FB0", "WingL": "DDF6FF", "WingR": "DDF6FF"}


def place_voxel(sc, name, loc, rot_z=0.0, scale=1.0, colours=None, emit=0.0, metal=0.0):
    src = bpy.data.collections["VX_" + name]
    tc = colours or THUMB_COLOURS.get(name) or (SPECIES.get(name) or CRITTERS.get(name)) or globals().get("PAL", {}).get(name)
    if isinstance(tc, dict):
        tc = (tc["body"], tc["belly"], tc["accent"])
    cols = dict(VX_COLOURS, Body=tc[0], Belly=tc[1], Accent=tc[2], Mouth="7A1C30")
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


exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_species.py").read())
for _n, (_b, _l, _a) in PAL.items():
    VX_PALETTE[_n] = {"Body": _b, "Belly": _l, "Accent": _a, "EyeWhite": "FFFFFF", "Pupil": "1A1220", "Mouth": "7A1C30"}


def lineup(names, path, cols=3, spacing=16.0, cam_dist=None):
    """Sculpts the species and renders them in a grid, each turned 3/4 to camera."""
    win = bpy.data.scenes[ASSET_SCENE]
    bpy.context.window.scene = win
    for n in names:
        build_species(n)
    sc = new_scene("VX_Lineup", 1800, 1000, samples=48)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g = box(sc, "Ground", (-200, -60, -1), (200, 200, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    g.visible_diffuse = False
    rows = (len(names) + cols - 1) // cols
    for i, n in enumerate(names):
        r, c = i // cols, i % cols
        x = (c - (cols - 1) / 2) * spacing
        y = r * spacing * 0.9
        objs, size = place_voxel(sc, n, (x, y, 0), rot_z=-40)
        # normalise: fit each into a ~10 unit box so the lineup is readable
        k = 10.0 / max(size.x, size.y, size.z)
        for d in objs:
            d.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-x, -y, 0)) @ d.matrix_world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    d = cam_dist or (22 + rows * 12)
    camera(sc, (0, -d, d * 0.55), (0, rows * spacing * 0.35, 4), lens=35)
    render(sc, path)
    bpy.context.window.scene = win
    return path


def sheet_existing(names, path, cols=5):
    """Lineup of already-sculpted VX_ collections (no rebuild), close camera."""
    sc = new_scene("VX_Sheet", 2000, 900, samples=40)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g = box(sc, "Ground", (-200, -60, -1), (200, 200, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    g.visible_diffuse = False
    sp = 13.0
    for i, n in enumerate(names):
        r, c = i // cols, i % cols
        x = (c - (cols - 1) / 2) * sp
        y = r * 12.0
        objs, size = place_voxel(sc, n, (x, y, 0), rot_z=-40)
        k = 9.0 / max(size.x, size.y, size.z * 1.2)
        for d in objs:
            d.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-x, -y, 0)) @ d.matrix_world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    camera(sc, (0, -40, 22), (0, 7, 2.5), lens=36)
    render(sc, path)
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    return path


def voxel_portrait(name, path, size=512):
    """Index / reveal-card portrait: the voxel dino 3/4 front, transparent background, soft studio light."""
    sc = new_scene("VX_Portrait", size, size, samples=48)
    sc.render.film_transparent = True
    w = bpy.data.worlds.new("VX_PortraitWorld")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = w
    objs, sz = place_voxel(sc, name, (0, 0, 0), rot_z=0)
    pts = [d.matrix_world @ Vector(c) for d in objs for c in d.bound_box if not d.name.startswith("Joint")]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    span = (hi - lo).length
    sun = bpy.data.lights.new("Key", "SUN")
    sun.energy = 3.2
    sun.angle = 0.3
    so = link(sc, bpy.data.objects.new("Key", sun))
    so.rotation_euler = (0.9, 0.1, -0.9)
    from bpy_extras.object_utils import world_to_camera_view
    floor = box(sc, "ShadowFloor", (lo.x - span, lo.y - span, -0.02), (hi.x + span, hi.y + span, 0.0), mat("VXP_Floor", (1, 1, 1)))
    floor.is_shadow_catcher = True
    # Three-quarter front view: the face, eyes and horns all read on the card (side-on hid the
    # Triceratops face behind its frill). Fitted to the real model.
    d = Vector((-0.55, -0.85, 0.75) if name in ("Pteranodon", "Quetzalcoatlus", "Hatzegopteryx") else (-0.85, -0.8, 0.36)).normalized()   # flyers from the front, above: shows the wingspan
    cam = camera(sc, c + d * span * 0.4, c, lens=50)
    from bpy_extras.object_utils import world_to_camera_view
    for _ in range(80):
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(u.x for u in uv), max(u.x for u in uv)
        y0, y1 = min(u.y for u in uv), max(u.y for u in uv)
        if x0 > 0.05 and x1 < 0.95 and y0 > 0.05 and y1 < 0.95:
            break
        cam.location = c + (cam.location - c) * 1.04
    # centre the framed box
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


exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_toys.py").read())


def toy_sheet(names, path, cols=5, cam=None, build=True):
    """Build toy dinos and render them in a grid at real relative sizes (normalised to a common height)."""
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    if build:
        for n in names:
            bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
            build_toy(n)
    sc = new_scene("VX_Sheet", 2000, 1000, samples=40)
    sky(sc, top="2F8CFF", mid="7CC4FF", horizon="D8F1FF", strength=1.3)
    g = box(sc, "Ground", (-200, -60, -1), (200, 200, 0), world_stud_material("VX_Grass", srgb("4CD13A"), srgb("3BBF2C"), tile=0.5, checker=2.0))
    g.visible_diffuse = False
    sp = 14.0
    rows = (len(names) + cols - 1) // cols
    for i, n in enumerate(names):
        r, c = i // cols, i % cols
        x = (c - (cols - 1) / 2) * sp
        y = r * 13.0
        objs, size = place_voxel(sc, n, (x, y, 0), rot_z=-38, colours=PAL.get(n))
        k = 9.0 / max(size.x, size.y, size.z * 1.4)
        for d in objs:
            d.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-x, -y, 0)) @ d.matrix_world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = 0.2
    so = link(sc, bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (0.85, 0.15, -0.7)
    c = cam or ((0, -34 - rows * 6, 18 + rows * 4), (0, rows * 5.5, 2.5), 34)
    camera(sc, c[0], c[1], lens=c[2])
    render(sc, path)
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    return path
