"""
SlingshotForDinosaurs: hand-sculpted voxel dinos (Blender 5.x).

Each dino is a list of signed-distance shapes (tapered capsules, ellipsoids, boxes) evaluated on a
voxel grid. Shapes carry a region (Body / Belly / Accent / EyeWhite / Pupil / Mouth ...) and a group
(Head / Jaw / Tail, for the game's animation). "paint" shapes only recolour voxels that already
exist (bellies, stripes, spots). Output: one mesh object per region+group with per-voxel-face quads
and 0..1 UVs, exactly like voxel_kit.voxelize, so the same stud texture and game code apply.

    exec(open(r"<repo>/Assets/Blender/scripts/voxel_sculpt.py").read())
    sculpt("TRex")    # -> collection "VX_TRex"
"""

import math
import os

import bmesh
import bpy
from mathutils import Vector

V = Vector


def _cap(p, a, b, ra, rb):
    """Tapered capsule distance (approximate, fine at voxel scale)."""
    pa, ba = p - a, b - a
    L = ba.length_squared
    h = 0.0 if L == 0 else max(0.0, min(1.0, pa.dot(ba) / L))
    return (pa - ba * h).length - (ra + (rb - ra) * h)


def _ell(p, c, r):
    q = V(((p.x - c.x) / r[0], (p.y - c.y) / r[1], (p.z - c.z) / r[2]))
    k = q.length
    return (k - 1.0) * min(r)


def _box(p, c, h, rnd=0.0):
    q = V((abs(p.x - c.x) - h[0] + rnd, abs(p.y - c.y) - h[1] + rnd, abs(p.z - c.z) - h[2] + rnd))
    out = V((max(q.x, 0), max(q.y, 0), max(q.z, 0))).length
    return out + min(max(q.x, max(q.y, q.z)), 0.0) - rnd


class S:
    """A shape: kind cap / ell / box, region, group, mirror (x -> both sides), paint (recolour only)."""
    def __init__(self, kind, region, *args, group="", mirror=False, paint=False, cut=False):
        self.kind, self.region, self.args, self.group = kind, region, args, group
        self.mirror, self.paint, self.cut = mirror, paint, cut

    def d(self, p):
        if self.mirror:
            p = V((abs(p.x), p.y, p.z))
        a = self.args
        if self.kind == "cap":
            return _cap(p, V(a[0]), V(a[1]), a[2], a[3])
        if self.kind == "ell":
            return _ell(p, V(a[0]), a[1])
        if self.kind == "box":
            return _box(p, V(a[0]), a[1], a[2] if len(a) > 2 else 0.0)
        raise ValueError(self.kind)

    def bounds(self):
        a = self.args
        if self.kind == "cap":
            r = max(a[2], a[3])
            lo = V((min(a[0][i], a[1][i]) - r for i in range(3)))
            hi = V((max(a[0][i], a[1][i]) + r for i in range(3)))
        elif self.kind == "ell":
            lo = V(a[0]) - V(a[1])
            hi = V(a[0]) + V(a[1])
        else:
            lo = V(a[0]) - V(a[1])
            hi = V(a[0]) + V(a[1])
        if self.mirror:
            m = max(abs(lo.x), abs(hi.x))
            lo.x, hi.x = -m, m
        return lo, hi


# ---------------------------------------------------------------- species

def trex():
    """T-Rex with real anatomy, read from the side: a long boxy skull with a deep jaw opened wide,
    two rows of teeth, horizontal body with the hips as the high point, huge thighs on backward-
    bending legs, big three-toed feet, tiny two-clawed arms and a long tail balancing the head.
    Faces -Y. About 14 units nose to tail, hips ~3.9 up."""
    sh = []
    B, G, J, T = "Body", "Head", "Jaw", "Tail"
    # ---- body: horizontal, deepest at the chest, highest at the hips
    sh += [S("ell", B, (0, 0.4, 3.75), (1.3, 2.4, 1.3)),
           S("ell", B, (0, -1.4, 3.35), (1.2, 1.4, 1.35)),                     # deep chest
           S("ell", B, (0, 1.6, 3.95), (1.15, 1.3, 1.1)),                      # hips
           S("cap", B, (0, -2.1, 3.7), (0, -3.0, 4.45), 1.05, 0.92)]           # thick S-neck up to the head
    # ---- head (Head group): long boxy skull, wider at the back (cheeks), snout tapering
    sh += [S("box", B, (0, -3.65, 4.85), (1.0, 0.7, 0.72), 0.3, group=G),      # back of the skull / cheeks
           S("box", B, (0, -4.75, 4.75), (0.82, 0.85, 0.58), 0.25, group=G),   # mid skull
           S("box", B, (0, -5.85, 4.6), (0.66, 0.5, 0.45), 0.22, group=G),     # snout
           S("box", B, (0, -4.9, 4.27), (0.74, 1.4, 0.16), 0.08, group=G),     # straight upper lip line
           S("box", "Accent", (0, -4.6, 5.38), (0.55, 1.3, 0.12), 0.06, group=G),        # dark stripe down the nose
           S("box", "Accent", (0.72, -3.95, 5.5), (0.22, 0.4, 0.14), 0.06, mirror=True, group=G),   # brow horns
           S("box", "Accent", (0.42, -6.05, 4.85), (0.08, 0.1, 0.08), mirror=True, group=G)]        # nostrils
    sh += [S("box", "EyeWhite", (0.97, -4.0, 5.08), (0.08, 0.2, 0.16), mirror=True, group=G),
           S("box", "Pupil", (1.02, -4.06, 5.05), (0.06, 0.09, 0.12), mirror=True, group=G),
           S("box", "Accent", (0.97, -4.0, 5.32), (0.1, 0.3, 0.07), mirror=True, group=G)]          # angry brow line
    sh += [S("box", "Mouth", (0, -4.75, 4.0), (0.6, 1.25, 0.22), 0.1, group=G)]                     # gums / roof of the mouth
    for i in range(7):                                                                              # upper teeth
        y = -3.85 - i * 0.33
        sh.append(S("cap", "EyeWhite", (0.62 - i * 0.03, y, 4.15), (0.6 - i * 0.03, y, 3.66), 0.14, 0.04, mirror=True, group=G))
    # ---- lower jaw (Jaw group): deep, hinged ~24 deg open
    sh += [S("cap", B, (0, -3.55, 3.85), (0, -5.6, 2.55), 0.62, 0.42, group=J),
           S("cap", "Mouth", (0, -3.7, 4.1), (0, -5.3, 2.98), 0.42, 0.3, group=J)]                   # tongue
    for i in range(6):                                                                              # lower teeth
        y = -4.0 - i * 0.3
        z = 3.92 - i * 0.2
        sh.append(S("cap", "EyeWhite", (0.5 - i * 0.02, y, z), (0.49 - i * 0.02, y - 0.03, z + 0.42), 0.13, 0.035, mirror=True, group=J))
    # ---- tiny arms with two claws
    sh += [S("cap", B, (0.9, -1.9, 3.1), (1.05, -2.45, 2.75), 0.24, 0.18, mirror=True),
           S("cap", B, (1.05, -2.45, 2.75), (1.05, -2.75, 2.85), 0.18, 0.14, mirror=True)]
    for cz in (2.75, 2.95):
        sh.append(S("cap", "Accent", (1.05, -2.85, cz), (1.05, -3.05, cz - 0.1), 0.07, 0.03, mirror=True))
    # ---- legs: big thigh, shin angled back, metatarsus forward to a three-toed foot; mid-stride
    for sx, dy in ((-1, -0.75), (1, 0.75)):
        leg = "LegL" if sx < 0 else "LegR"
        x = sx * 1.05
        sh += [S("ell", leg, (x, 0.9 + dy * 0.35, 3.15), (0.72, 1.15, 1.3)),                          # thigh
               S("cap", leg, (x, 0.3 + dy * 0.6, 2.2), (x, 1.15 + dy, 1.0), 0.6, 0.4),                # shin, angled back
               S("cap", leg, (x, 1.15 + dy, 1.0), (x, 0.75 + dy, 0.3), 0.36, 0.32),                  # metatarsus
               S("box", leg, (x, 0.2 + dy, 0.2), (0.48, 0.6, 0.2), 0.1)]                              # foot
        for cx in (-0.3, 0.0, 0.3):                                                                    # toes + claws
            sh.append(S("box", leg, (x + cx, -0.35 + dy, 0.17), (0.12, 0.25, 0.17), 0.05))
            sh.append(S("cap", "Accent", (x + cx, -0.6 + dy, 0.2), (x + cx, -0.82 + dy, 0.08), 0.1, 0.04))
    # ---- tail (Tail group): long, thick at the hips, held level
    sh += [S("cap", B, (0, 2.5, 3.95), (0, 5.0, 4.05), 1.05, 0.72, group=T),
           S("cap", B, (0, 5.0, 4.05), (0, 7.5, 3.85), 0.72, 0.38, group=T),
           S("cap", B, (0, 7.5, 3.85), (0, 9.2, 3.5), 0.38, 0.12, group=T)]
    # ---- paint: cream throat and belly under everything, dark tiger stripes over the back
    sh += [S("ell", "Belly", (0, -1.0, 2.55), (1.4, 2.9, 1.0), paint=True),
           S("ell", "Belly", (0, -2.6, 3.35), (1.1, 0.9, 0.62), paint=True),
           S("cap", "Belly", (0, 2.6, 3.0), (0, 8.0, 3.3), 0.62, 0.18, paint=True, group=T),
           S("cap", "Belly", (0, -3.6, 3.15), (0, -5.6, 2.15), 0.5, 0.32, paint=True, group=J)]
    for y in (-1.8, -0.8, 0.2, 1.2, 2.3, 3.4, 4.5, 5.6, 6.7, 7.7):
        g = T if y > 2.4 else ""
        sh.append(S("box", "Accent", (0, y, 5.4), (1.8, 0.2, 1.1), paint=True, group=g))
    return sh


SPECIES_SCULPT = {"TRex": trex}
# Animation pivots (Head turns, Jaw opens, Tail sways) in sculpt space.
SPECIES_JOINTS = {"TRex": {"Head": (0, -3.1, 4.45), "Jaw": (0, -3.55, 3.95), "Tail": (0, 2.4, 3.95)}}
# Colours (sRGB hex) for the voxel look: bright, saturated, high contrast.
VX_PALETTE = {
    "TRex": {"Body": "C97A36", "Belly": "F8E7BF", "Accent": "5A3216", "EyeWhite": "FFFFFF", "Pupil": "1A1220", "Mouth": "D63A55"},
}


def sculpt(name, cell=0.15, scene=None):
    shapes = SPECIES_SCULPT[name]()
    solids = [s for s in shapes if not s.paint]
    paints = [s for s in shapes if s.paint]
    lo = V((1e9, 1e9, 1e9))
    hi = V((-1e9, -1e9, -1e9))
    for s in solids:
        a, b = s.bounds()
        lo = V((min(lo[i], a[i]) for i in range(3)))
        hi = V((max(hi[i], b[i]) for i in range(3)))
    origin = V((math.floor(lo.x / cell) * cell, math.floor(lo.y / cell) * cell, 0.0))
    n = [int(math.ceil((hi[i] - origin[i]) / cell)) + 1 for i in range(3)]
    # Solids in order of priority: small features first so they win shared voxels.
    rank = {"Shine": -1, "Pupil": 0, "EyeWhite": 1, "Mouth": 2, "Accent": 3, "Belly": 4, "Body": 9}
    rank.update(globals().get("SCULPT_RANK", {}))   # items: thin parts (bands, bones, bug) before big masses
    solids.sort(key=lambda s: rank.get(s.region, 9))
    grid = {}
    for s in solids:
        a, b = s.bounds()
        i0 = [max(0, int((a[k] - origin[k]) / cell) - 1) for k in range(3)]
        i1 = [min(n[k] - 1, int((b[k] - origin[k]) / cell) + 1) for k in range(3)]
        for ix in range(i0[0], i1[0] + 1):
            for iy in range(i0[1], i1[1] + 1):
                for iz in range(i0[2], i1[2] + 1):
                    key = (ix, iy, iz)
                    if key in grid:
                        continue
                    p = origin + V(((ix + 0.5) * cell, (iy + 0.5) * cell, (iz + 0.5) * cell))
                    if s.d(p) <= 0:
                        grid[key] = (s.region, s.group)
    # Paint: only surface-visible colour matters, recolour Body voxels inside paint shapes.
    for key, (r, g) in list(grid.items()):
        if r != "Body":
            continue
        p = origin + V(((key[0] + 0.5) * cell, (key[1] + 0.5) * cell, (key[2] + 0.5) * cell))
        for s in paints:
            if s.d(p) <= 0:
                grid[key] = (s.region, g)
                break
    return _build_mesh(name, grid, origin, cell, scene, SPECIES_JOINTS.get(name))


def _build_mesh(name, grid, origin, cell, scene=None, joints=None):
    """Greedy-meshed voxel surface: coplanar same-region faces merge into rectangles whose UVs span
    w x h tiles, so the tiling stud texture still draws one stud per block at a fraction of the
    triangles (a dino ends up ~2-4k tris instead of ~20k)."""
    dirs = [((1, 0, 0), 0), ((-1, 0, 0), 0), ((0, 1, 0), 1), ((0, -1, 0), 1), ((0, 0, 1), 2), ((0, 0, -1), 2)]
    by = {}
    for key, (r, g) in grid.items():
        by.setdefault(r + ("_" + g if g and not r.startswith("Leg") else ""), []).append(key)
    sc = scene or bpy.context.scene
    cname = "VX_" + name
    coll = bpy.data.collections.get(cname)
    if coll:
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        coll = bpy.data.collections.new(cname)
        sc.collection.children.link(coll)
    def part(rg):
        # the rigid piece a voxel moves with in game: Head / Jaw / Tail group, a leg, or the body
        r, g = rg
        return g or (r if r.startswith("Leg") else "")

    out = {}
    for reg, keys in by.items():
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        for d, axis in dirs:
            a0, a1 = [k for k in range(3) if k != axis]
            slices = {}
            for key in keys:
                nb = (key[0] + d[0], key[1] + d[1], key[2] + d[2])
                # Cull a face only against a voxel of the same moving part. Faces between parts stay,
                # so an opening jaw, turning head or swinging leg shows a closed surface, not a hole.
                if nb in grid and part(grid[nb]) == part(grid[key]):
                    continue
                slices.setdefault(key[axis], set()).add((key[a0], key[a1]))
            for s, mask in slices.items():
                done = set()
                for (u, v) in sorted(mask, key=lambda t: (t[1], t[0])):
                    if (u, v) in done:
                        continue
                    w = 1
                    while (u + w, v) in mask and (u + w, v) not in done:
                        w += 1
                    h = 1
                    while all((u + k, v + h) in mask and (u + k, v + h) not in done for k in range(w)):
                        h += 1
                    for i in range(w):
                        for j in range(h):
                            done.add((u + i, v + j))
                    pts = []
                    for (pu, pv) in ((0, 0), (w, 0), (w, h), (0, h)):
                        q = [0.0, 0.0, 0.0]
                        q[axis] = s + (1 if d[axis] > 0 else 0)
                        q[a0], q[a1] = u + pu, v + pv
                        pts.append(origin + V(q) * cell)
                    uvs = [(0, 0), (w, 0), (w, h), (0, h)]
                    if (d[axis] > 0) == (axis == 1):
                        pts.reverse()
                        uvs.reverse()
                    f = bm.faces.new([bm.verts.new(p) for p in pts])
                    for loop, t in zip(f.loops, uvs):
                        loop[uv].uv = t
        me = bpy.data.meshes.new("%s_%s" % (name, reg))
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(reg, me)
        coll.objects.link(o)
        out[reg] = o
    for j, p in (joints or {}).items():
        me = bpy.data.meshes.new("%s_Joint_%s" % (name, j))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.04)
        for v in bm.verts:
            v.co += V(p)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("Joint_" + j, me)
        coll.objects.link(o)
        out["Joint_" + j] = o
    return out


def export_vx(name, out_dir):
    """FBX of VX_<name> with objects named by region (the game colours and animates by name)."""
    coll = bpy.data.collections["VX_" + name]
    os.makedirs(out_dir, exist_ok=True)
    for o in coll.objects:
        want = o.data.name[len(name) + 1:]
        other = bpy.data.objects.get(want)
        if other and other != o:
            other.name = want + "_tmp"
        o.name = want
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll.objects:
        o.select_set(True)
    path = os.path.join(out_dir, "VX_%s.fbx" % name)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE",
                             add_leaf_bones=False, bake_anim=False)
    return path


def make_stud_texture(path, size=128):
    """Tiling stud tile for MeshPart.TextureID: mostly transparent so the part Color shows through;
    dark alpha for the bevelled block edge and the stud's lower rim, white alpha for the stud top."""
    import numpy as np
    ys, xs = np.mgrid[0:size, 0:size]
    u = (xs + 0.5) / size - 0.5
    v = 0.5 - (ys + 0.5) / size
    r = np.sqrt(u * u + v * v)
    edge = np.clip((np.maximum(abs(u), abs(v)) - 0.4) / 0.1, 0, 1)
    stud = np.clip((0.27 - r) / 0.02, 0, 1)
    rim = np.clip(1 - abs(r - 0.27) / 0.035, 0, 1) * (v < 0.05)       # shadow under the stud (light from above)
    shine = np.clip(1 - np.hypot(u + 0.07, v - 0.08) / 0.12, 0, 1) * stud
    # Strong enough to read on a phone from the rim (Overlay over a flat part colour).
    ring = np.clip(1 - abs(r - 0.27) / 0.045, 0, 1)
    # Darkening only (plus a tiny highlight): at a distance the texture blurs to its average, and a
    # white highlight in that average washed every model out to grey-white.
    dark = np.clip(edge * 0.42 + rim * 0.45 + ring * 0.18, 0, 0.5)   # subtle: averages to ~10% darker far away
    light = shine * 0.18
    a = np.clip(dark + light, 0, 1)
    # Fully transparent pixels must be BLACK: Roblox mipmaps average colour without weighting by
    # alpha, so white "invisible" pixels turned every distant model hazy white.
    rgb = np.where((light[..., None] > dark[..., None]) & (light[..., None] > 0.04), 1.0, 0.0) * np.ones((size, size, 3))
    img = bpy.data.images.new("StudTile", size, size, alpha=True)
    px = np.dstack([rgb, a]).astype(np.float32)[::-1]
    img.pixels[:] = px.ravel()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def make_checker_texture(path, size=512, squares=2, studs=4, dark=0.86):
    """Opaque white checker (squares x squares, each studs x studs) with stud shading, for Roblox
    Texture objects on floors and cliffs; tinted per area with Texture.Color3."""
    import numpy as np
    n = squares * studs
    px = size // n
    ys, xs = np.mgrid[0:size, 0:size]
    cx, cy = xs // (size // squares), ys // (size // squares)
    base = np.where((cx + cy) % 2 == 0, 1.0, dark)
    u = ((xs % px) + 0.5) / px - 0.5
    v = 0.5 - ((ys % px) + 0.5) / px
    r = np.sqrt(u * u + v * v)
    edge = np.clip((np.maximum(abs(u), abs(v)) - 0.42) / 0.08, 0, 1)
    stud = np.clip((0.28 - r) / 0.025, 0, 1)
    rim = np.clip(1 - abs(r - 0.28) / 0.04, 0, 1) * (v < 0.05)
    shine = np.clip(1 - np.hypot(u + 0.07, v - 0.08) / 0.12, 0, 1) * stud
    val = base * (1 - edge * 0.18 - rim * 0.22) + shine * 0.12 + stud * 0.03
    val = np.clip(val, 0, 1)
    img = bpy.data.images.new("CheckerStud", size, size, alpha=False)
    pxs = np.dstack([val, val, val, np.ones_like(val)]).astype(np.float32)[::-1]
    img.pixels[:] = pxs.ravel()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    return path


def voxelize_prop(name, out_dir, blocks=22, min_cell=0.12, builder=None):
    """World prop (world_props.py) -> greedy-meshed voxel FBX with the same role names, so the game's
    ColourProp tints it as before; blocks = voxels along the prop's longest side."""
    win = bpy.context.window.scene
    objs = (builder or build_prop)(name)
    pts = [o.matrix_world @ V(c) for o in objs.values() for c in o.bound_box if not o.name.startswith("Joint")]
    span = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
    cell = max(min_cell, span / blocks)
    regions, jts = _src_regions(name)
    dg = bpy.context.evaluated_depsgraph_get()
    from mathutils.bvhtree import BVHTree
    trees = {}
    lo = V((1e9, 1e9, 1e9))
    hi = V((-1e9, -1e9, -1e9))
    for r, o in regions.items():
        me = o.evaluated_get(dg).to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(o.matrix_world)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        trees[r] = (BVHTree.FromBMesh(bm), [v.co.copy() for v in bm.verts])
        bm.free()
        o.evaluated_get(dg).to_mesh_clear()
        for v in trees[r][1]:
            lo = V((min(lo[i], v[i]) for i in range(3)))
            hi = V((max(hi[i], v[i]) for i in range(3)))
    origin = V((math.floor(lo.x / cell) * cell, math.floor(lo.y / cell) * cell, math.floor(lo.z / cell) * cell))
    grid = {}
    # thin parts first (leaves, glow, bands), then the big masses
    order = sorted(regions, key=lambda r: len(trees[r][1]))
    for r in order:
        tree, vs = trees[r]
        b0 = V((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        b1 = V((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        i0 = [int((b0[k] - origin[k]) / cell) - 1 for k in range(3)]
        i1 = [int((b1[k] - origin[k]) / cell) + 1 for k in range(3)]
        for ix in range(i0[0], i1[0] + 1):
            for iy in range(i0[1], i1[1] + 1):
                for iz in range(max(0, i0[2]) if origin.z >= 0 else i0[2], i1[2] + 1):
                    key = (ix, iy, iz)
                    if key in grid:
                        continue
                    p = origin + V(((ix + 0.5) * cell, (iy + 0.5) * cell, (iz + 0.5) * cell))
                    loc, nrm, _, dist = tree.find_nearest(p)
                    if loc is None:
                        continue
                    if (p - loc).dot(nrm) < 0 or dist < cell * 0.35:
                        grid[key] = (r, "")
    _build_mesh(name, grid, origin, cell, joints={k[6:]: tuple(v) for k, v in jts.items()})
    return export_vx(name, out_dir), cell
