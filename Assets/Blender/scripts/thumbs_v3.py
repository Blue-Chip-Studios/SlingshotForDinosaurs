"""
SlingshotForDinosaurs: store thumbnails v3, showing the real game art (toy stud dinos, studded canyon).

Category format (top throw-and-catch / collect simulators):
  - ONE huge hero subject filling a third of the frame, close to camera
  - 1-2 Roblox avatars reacting (cheering / shocked) in the foreground
  - studded checker ground and terraced studded cliffs, bright blue sky
  - big chunky 3D logo or one bold callout (2-4 words), never paragraphs
  - saturated colour, strong rim light, sparkles on the rare stuff
Uses thumbs_v2 (sky, lights, avatars, logo, callouts) + voxel_preview (toy dinos, stud materials).
"""

import math
import os
import random

import bpy
from mathutils import Matrix, Vector

exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_preview.py").read())
exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/critters.py").read())

OUT3 = r"C:/Users/santa/SlingshotForDinosaurs/Assets/Exports/Thumbnails/v3"


def stud_box(sc, name, lo, hi, hexc, checker=None, tile=1.0):
    m = world_stud_material("TH3_%s_%s" % (hexc, checker or ""), srgb(hexc), srgb(checker) if checker else None,
                            tile=tile, checker=(tile * 4 if checker else 0.0))
    return box(sc, name, lo, hi, m)


def canyon(sc, floor=("5ED43C", "4CC232"), dirt="B8783F", grass="5ED43C", half=26, far=260, tile=1.2):
    """Checker-stud floor with stepped terraced cliffs on both sides, receding into the distance."""
    g = stud_box(sc, "Floor", (-200, -80, -2), (200, far + 100, 0), floor[0], floor[1], tile=tile)
    g.visible_diffuse = False
    random.seed(4)
    for side in (-1, 1):
        y = -20
        while y < far:
            seg = random.uniform(14, 22)
            for k, (off, wid, hk) in enumerate(((0, 8, 0.35), (7, 9, 0.6), (15, 12, 0.9), (26, 30, 1.25))):
                h = (10 + y * 0.05) * hk * random.uniform(0.85, 1.15) + 4
                x0 = side * (half + off)
                x1 = side * (half + off + wid)
                lo, hi = (min(x0, x1), y, 0), (max(x0, x1), y + seg, h)
                stud_box(sc, "Cliff", lo, hi, dirt, tile=tile)
                stud_box(sc, "Ledge", (lo[0] - 0.4, y, h), (hi[0] + 0.4, y + seg, h + 1.0), grass, tile=tile)
                if random.random() < 0.6:      # grass drip hanging on the canyon-facing edge
                    dz = random.choice((1.2, 2.4))
                    yd = y + random.uniform(2, seg - 3)
                    xa, xb = (x0 - 0.6, x0) if side > 0 else (x0, x0 + 0.6)
                    stud_box(sc, "Drip", (xa, yd, h - dz), (xb, yd + 1.2, h), grass, tile=tile)
            y += seg


def toy(sc, name, loc, rot_z=0.0, height=6.0, mutation=None, tag="", jaw=0.0):
    """Places a built toy dino (VX_<name>) at a given height (studs) with optional mutation look.
    jaw: degrees to open the mouth (a roar), pivoting the Jaw parts on the model's Joint_Jaw marker."""
    if bpy.data.collections.get("VX_" + name) is None:
        win = bpy.context.window.scene
        bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
        build_toy(name)
        bpy.context.window.scene = win
    pal = PAL.get(name)
    emit, metal = 0.0, 0.0
    if mutation == "Cosmic":
        pal, emit = ("4A1E9E", "FF5EDB", "3FE0FF"), 0.3
    elif mutation == "Golden":
        pal, metal = ("FFC531", "FFE48A", "C98A12"), 0.6
    elif mutation == "Frost":
        pal = ("8FE3FF", "F2FBFF", "3FA9FF")
    elif mutation == "Magma":
        pal, emit = ("2A1E1C", "5A2A1A", "FF5A1A"), 0.0
    elif mutation == "Shadow":     # undiscovered: a dark silhouette (eyes stay white), no sparkles
        pal = ("23233A", "2E2E48", "1A1A2C")
    objs, size = place_voxel(sc, name, (0, 0, 0), rot_z=0, colours=pal, emit=emit, metal=metal)
    if mutation == "Magma":
        for d in objs:
            if d.name.split(".")[0].startswith("Accent"):
                d.data.materials.clear()
                d.data.materials.append(stud_material("TH3_Magma", srgb("FF5A1A"), emit=6))
    if jaw:
        jm = [o for o in bpy.data.collections["VX_" + name].objects if o.name.startswith("Joint_Jaw")]
        if jm:
            vs = jm[0].data.vertices
            piv = sum((v.co for v in vs), Vector()) / len(vs)
            R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(jaw), 4, "X") @ Matrix.Translation(-piv)
            for d in objs:
                if "_Jaw" in d.name:
                    d.matrix_world = R @ d.matrix_world
    k = height / max(size.z, 0.1)
    M = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rot_z), 4, "Z") @ Matrix.Scale(k, 4)
    for d in objs:
        d.matrix_world = M @ d.matrix_world
    if mutation and mutation != "Shadow":
        glow ={"Cosmic": (0.8, 0.5, 1.0), "Golden": (1.0, 0.85, 0.35), "Frost": (0.6, 0.9, 1.0), "Magma": (1.0, 0.5, 0.15)}[mutation]
        # A few crisp sparkles around (not over) the dino: too many blew the frame out to white.
        sparkles(sc, Vector(loc) + Vector((0, height * 0.2, height * 0.6)), (height * 0.8, height * 0.3, height * 0.55), int(5 + height * 0.5), glow,
                 (0.03 * height, 0.07 * height), seed=hash(name + tag) % 997)
        pl = bpy.data.lights.new("Aura" + tag, "POINT")
        pl.energy = 35 * height * height
        pl.color = glow
        pl.shadow_soft_size = height * 0.4
        po = link(sc, bpy.data.objects.new("Aura" + tag, pl))
        po.location = Vector(loc) + Vector((0, -height * 0.6, height * 0.6))
    return objs


def blue_sky(sc):
    sky(sc, top="2F7CF0", mid="6FBEFF", horizon="D9F2FF", strength=1.25)
    # puffy clouds: flattened white ellipsoids far away
    m = mat("TH3_Cloud", (1, 1, 1), rough=0.9, emit=0.4)
    random.seed(9)
    for i in range(10):
        x, y, z = random.uniform(-160, 160), random.uniform(260, 340), random.uniform(55, 95)
        for j in range(4):
            ell(sc, "Cloud", random.uniform(9, 16), m, scale=(1.6, 1, 0.55),
                mw=Matrix.Translation((x + random.uniform(-14, 14), y, z + random.uniform(-3, 3))), seg=14)


def sun_and_rim(sc, focus, rim=1.0):
    s = bpy.data.lights.new("Sun", "SUN")
    s.energy = 3.6
    s.angle = 0.15
    s.color = (1.0, 0.96, 0.9)
    so = link(sc, bpy.data.objects.new("Sun", s))
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    f = Vector(focus)
    light(sc, "RimL", "AREA", f + Vector((-14, 16, 10)), f, 7000 * rim, (1.0, 0.85, 0.6), 10)
    light(sc, "RimR", "AREA", f + Vector((16, 14, 8)), f, 6000 * rim, (0.6, 0.85, 1.0), 10)
    light(sc, "Fill", "AREA", f + Vector((0, -18, 6)), f, 1800, (1, 1, 1), 14)


def scene3(name, w=1920, h=1080, samples=96):
    sc = new_scene(name, w, h, samples)
    blue_sky(sc)
    return sc


# ------------------------------------------------------------------------------ shots

def t_icon(out):
    """Icon: a huge roaring toy T-Rex head-on with a cheering avatar, no text (reads at 150px)."""
    sc = scene3("T3_Icon", 1024, 1024, 128)
    canyon(sc)
    toy(sc, "TRex", (1.8, 5, 0), rot_z=-62, height=11, tag="I")
    avatar(sc, "A", (-4.6, -3.2, 0), rot_z=22, shirt="FF4FA3", pants="2B2F4A", hair="1E1A24", hat="cap", pose="cheer")
    sparkles(sc, (0, 4, 10), (9, 5, 6), 14, seed=3)
    sun_and_rim(sc, (0, 3, 5))
    camera(sc, (-1.5, -13.5, 4.5), (0.4, 3, 6.0), lens=24, focus=(-3.4, -2.5, 4.5), fstop=8)
    return render(sc, os.path.join(out, "GameIcon.png"))


def t_launch(out):
    """Avatar firing the giant slingshot, bait streaking down the studded canyon at a T-Rex."""
    sc = scene3("T3_Launch")
    canyon(sc)
    slingshot(sc, (-7.5, 2, 0), rot_z=10, scale=1.3)
    avatar(sc, "A", (-10.5, -3.5, 0), rot_z=-30, shirt="2EC4F0", pants="223355", hair="1E1A24", hat="cap", pose="cheer")
    avatar(sc, "B", (-3.5, -6.5, 0), rot_z=10, shirt="FF4FA3", pants="2B2F4A", hair="F2C26B", girl=True, pose="point")
    toy(sc, "TRex", (8.5, 16, 0), rot_z=-58, height=12, tag="L")
    toy(sc, "Triceratops", (-14, 40, 0), rot_z=30, height=6, tag="L2")
    toy(sc, "Brachiosaurus", (16, 70, 0), rot_z=-60, height=13, tag="L3")
    bait_streak(sc, (-7, 4, 10), (1.5, 34, 15))
    sun_and_rim(sc, (0, 6, 5))
    cam = camera(sc, (0.5, -22, 5.5), (1.5, 12, 8.5), lens=26, focus=(-3.5, -6.5, 4), fstop=6)
    logo(sc, cam, u=0.0, v=0.68, size=1.0)
    return render(sc, os.path.join(out, "Thumb1_Launch.png"))


def t_cosmic(out):
    """A giant glowing Cosmic T-Rex fills the frame; avatars shocked; '1 IN 1,000!'."""
    sc = scene3("T3_Cosmic")
    sky(sc, top="1E0B5A", mid="7A2BE2", horizon="FF7AC0", strength=1.0)
    canyon(sc, floor=("4FB83A", "43A830"))
    toy(sc, "TRex", (4.5, 8, 0), rot_z=-58, height=15, mutation="Cosmic", tag="C")
    avatar(sc, "A", (-8.0, -3, 0), rot_z=22, shirt="FFC531", pants="2B2F4A", hair="3A2A1A", pose="fists", mouth="wow")
    avatar(sc, "B", (-2.8, -6.5, 0), rot_z=6, shirt="7CFF4F", pants="2B2F4A", hair="F2C26B", girl=True, pose="cheer")
    sun_and_rim(sc, (0, 4, 6), rim=1.4)
    cam = camera(sc, (0, -24, 6), (0.5, 8, 10), lens=27, focus=(-2.8, -6.5, 4), fstop=7)
    callout(sc, cam, "COSMIC", -0.52, 0.62, size=1.15, face=("F0E0FF", "B266FF"), rim_hex="1E0640", tilt=-6)
    callout(sc, cam, "1 IN 1,000!", -0.5, 0.36, size=0.75, face=("FFFFFF", "FFE38A"), rim_hex="3D0A6B", tilt=-6)
    return render(sc, os.path.join(out, "Thumb2_Cosmic.png"))


def t_collect(out):
    """'CATCH 30 DINOS!': a crowd of the toy dinos around a cheering avatar."""
    sc = scene3("T3_Collect")
    canyon(sc)
    crowd = [("Triceratops", -11, 9, 60, 7), ("Stegosaurus", -4, 13, 55, 7.5), ("Spinosaurus", 5, 13, -55, 9.5),
             ("Brachiosaurus", 13, 18, -60, 13), ("Ankylosaurus", -15, 2, 60, 4.5), ("Parasaurolophus", 11, 5, -60, 7),
             ("Velociraptor", -7, 1, 55, 5), ("Compy", 6.5, -1.5, -55, 3.6), ("Pteranodon", -6, 7, 15, 3.0),
             ("Carnotaurus", 0.5, 6, 50, 7.5)]
    for i, (n, x, y, r, h) in enumerate(crowd):
        z = 9 if n == "Pteranodon" else 0
        toy(sc, n, (x, y, z), rot_z=r, height=h, tag="K%d" % i)
    avatar(sc, "A", (-1.5, -5, 0), rot_z=0, shirt="FF8A1F", pants="1E1E28", hair="5A3A22", pose="cheer", hat="explorer")
    sun_and_rim(sc, (0, 5, 5))
    cam = camera(sc, (0, -22, 6), (0, 8, 6.5), lens=28, focus=(-1.5, -5, 4), fstop=7)
    callout(sc, cam, "CATCH 30 DINOS!", 0.0, 0.7, size=0.95, face=("FFFFFF", "FFE98A"), rim_hex="5A2A00", tilt=0)
    return render(sc, os.path.join(out, "Thumb3_Collect.png"))


def t_mutations(out):
    """Rare mutation line-up glowing in their colours, shocked avatar, 'RARE MUTATIONS!'."""
    sc = scene3("T3_Mut")
    sky(sc, top="1E0B4F", mid="8A2BE2", horizon="FF6FA5", strength=0.95)
    canyon(sc, floor=("4FB83A", "43A830"))
    line = (("Spinosaurus", "Golden", -13, 9), ("Triceratops", "Frost", -6, 6.5), ("TRex", "Cosmic", 0.5, 10.5),
            ("Stegosaurus", "Magma", 7, 7), ("Velociraptor", "Golden", 13, 5.5))
    for i, (n, m, x, h) in enumerate(line):
        toy(sc, n, (x, 9 if n == "TRex" else 7, 0), rot_z=(55 if x <= 0 else -55), height=h, mutation=m, tag="M%d" % i)
    avatar(sc, "A", (-7.5, -6.5, 0), rot_z=22, shirt="2EC4F0", pants="223355", hair="F2C26B", girl=True, pose="fists", mouth="wow")
    avatar(sc, "B", (7.5, -6.5, 0), rot_z=-22, shirt="FF4FA3", pants="2B2F4A", hair="5A3A22", pose="cheer")
    sun_and_rim(sc, (0, 5, 5), rim=1.3)
    cam = camera(sc, (0, -23, 6), (0, 7, 6.8), lens=27, focus=(0, -6.5, 4), fstop=7)
    callout(sc, cam, "RARE MUTATIONS!", 0.0, 0.72, size=0.9, face=("FFFFFF", "FFE98A"), rim_hex="3D0A6B", tilt=0)
    return render(sc, os.path.join(out, "Thumb4_Mutations.png"))


def t_pets(out):
    """Avatars with baby toy dino pets trotting beside them, 'DINO PETS!'."""
    sc = scene3("T3_Pets")
    canyon(sc)
    avatar(sc, "A", (-5, 1, 0), rot_z=12, shirt="FF8A1F", pants="1E1E28", hair="5A3A22", pose="wave")
    avatar(sc, "B", (1.5, 2.5, 0), rot_z=-4, shirt="C86BFF", pants="2B2F4A", hair="8A4A2A", girl=True, pose="cheer")
    avatar(sc, "C", (7.5, 1, 0), rot_z=-16, shirt="2EC4F0", pants="223355", hair="1E1A24", hat="cap", pose="wave")
    for i, (n, x, y, r, h, m) in enumerate((("Triceratops", -7.5, -2.5, 60, 2.5, None), ("Compy", -2.0, -3.5, 55, 2.1, None),
                                            ("Stegosaurus", 3.8, -3.5, -55, 2.6, None), ("TRex", 9.0, -2.5, -60, 2.8, "Golden"))):
        toy(sc, n, (x, y, 0), rot_z=r, height=h, mutation=m, tag="P%d" % i)
    sun_and_rim(sc, (0, -2, 3))
    cam = camera(sc, (0, -20, 4.5), (0, 1, 4.6), lens=30, focus=(0, -5, 2.5), fstop=6)
    callout(sc, cam, "DINO PETS!", 0.0, 0.7, size=1.0, face=("FFFFFF", "FFD1F2"), rim_hex="7A1050", tilt=0)
    return render(sc, os.path.join(out, "Thumb5_Pets.png"))


SHOTS3 = [t_icon, t_launch, t_cosmic, t_collect, t_mutations, t_pets]


def queue3(shots=None, out=OUT3):
    os.makedirs(out, exist_ok=True)
    q = list(shots or SHOTS3)
    done = os.path.join(out, "_done.txt")
    if os.path.exists(done):
        os.remove(done)
    for f in os.listdir(out):
        if f.startswith("_error"):
            os.remove(os.path.join(out, f))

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
