"""
SlingshotForDinosaurs: "brick voxel" art kit (Blender 5.x).

The category look (popular Roblox throw-and-catch simulators): every surface is chunky blocks with
a soft bevel and a stud on each face, flat bright colours, checkered grass, studded dirt cliffs with
grass ledges. This kit converts our plush dinos into voxel dinos (they keep their cute proportions,
big heads and features) and builds the studded environment pieces.

Voxels: one global grid per model so every region lines up; each region keeps its own mesh object
(Body / Belly / Accent / EyeWhite / Pupil / Blush / Leg* and the _Head / _Jaw / _Tail split pieces),
so the game's colouring and animation keep working. Each visible voxel face is its own quad with
UVs 0..1, so one small tiling stud texture (TextureID in Roblox) gives every block its stud and edge.

    exec(open(r"<repo>/Assets/Blender/scripts/voxel_kit.py").read())
    voxelize("TRex", cell=0.16)          # -> collection "VX_TRex"
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SCRIPTS = r"C:\Users\santa\SlingshotForDinosaurs\Assets\Blender\scripts"

# Which region wins a voxel claimed by several (small features first so they survive).
PRIORITY = ["Pupil", "EyeWhite", "Blush", "Accent", "Belly", "Body", "Leg"]


def _region_rank(r):
    base = r.split("_")[0]
    for i, p in enumerate(PRIORITY):
        if base.startswith(p):
            return i
    return len(PRIORITY)


def _src_regions(name):
    coll = bpy.data.collections[name]
    out, joints = {}, {}
    for o in coll.objects:
        if o.type != "MESH" or not o.data.name.startswith(name + "_"):
            continue
        r = o.data.name.split(".")[0][len(name) + 1:]
        if r.startswith("Joint_"):
            joints[r] = o.matrix_world.translation.copy()
        else:
            out[r] = o
    return out, joints


def voxelize(name, cell=0.16, out_name=None, scene=None):
    """Voxel copy of a built plush model. Returns {region: object}."""
    regions, joints = _src_regions(name)
    dg = bpy.context.evaluated_depsgraph_get()
    trees, boxes = {}, {}
    for r, o in regions.items():
        me = o.evaluated_get(dg).to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(o.matrix_world)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        trees[r] = BVHTree.FromBMesh(bm)
        vs = [v.co.copy() for v in bm.verts]
        boxes[r] = (Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))),
                    Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))))
        bm.free()
        o.evaluated_get(dg).to_mesh_clear()
    lo = Vector((min(b[0].x for b in boxes.values()), min(b[0].y for b in boxes.values()), min(b[0].z for b in boxes.values())))
    hi = Vector((max(b[1].x for b in boxes.values()), max(b[1].y for b in boxes.values()), max(b[1].z for b in boxes.values())))
    # Snap the grid so the feet sit exactly on a layer boundary.
    origin = Vector((lo.x - cell, lo.y - cell, lo.z))
    n = [int(math.ceil((hi[i] - origin[i]) / cell)) + 2 for i in range(3)]
    grid = {}
    order = sorted(regions, key=_region_rank)
    for r in order:
        tree = trees[r]
        b0, b1 = boxes[r]
        i0 = [max(0, int((b0[k] - origin[k]) / cell) - 1) for k in range(3)]
        i1 = [min(n[k] - 1, int((b1[k] - origin[k]) / cell) + 1) for k in range(3)]
        base = r.split("_")[0]
        small = base in ("Pupil", "EyeWhite", "Blush")
        for ix in range(i0[0], i1[0] + 1):
            for iy in range(i0[1], i1[1] + 1):
                for iz in range(i0[2], i1[2] + 1):
                    key = (ix, iy, iz)
                    if key in grid:
                        continue
                    p = origin + Vector(((ix + 0.5) * cell, (iy + 0.5) * cell, (iz + 0.5) * cell))
                    loc, nrm, _, dist = tree.find_nearest(p)
                    if loc is None:
                        continue
                    inside = (p - loc).dot(nrm) < 0
                    # Thin features (horns, spikes, plates, eyes) would vanish at this resolution:
                    # keep a voxel whose centre is within ~half a cell of the surface.
                    if inside or dist < cell * (0.62 if small else 0.38):
                        grid[key] = r
    # Mesh: one object per region, only faces that border empty space.
    dirs = [((1, 0, 0), 0), ((-1, 0, 0), 0), ((0, 1, 0), 1), ((0, -1, 0), 1), ((0, 0, 1), 2), ((0, 0, -1), 2)]
    by_region = {}
    for key, r in grid.items():
        by_region.setdefault(r, []).append(key)
    sc = scene or bpy.context.scene
    cname = out_name or ("VX_" + name)
    old = bpy.data.collections.get(cname)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        coll = old
    else:
        coll = bpy.data.collections.new(cname)
        sc.collection.children.link(coll)
    out = {}
    for r, keys in by_region.items():
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        for (ix, iy, iz) in keys:
            c = origin + Vector((ix * cell, iy * cell, iz * cell))
            for d, axis in dirs:
                nb = (ix + d[0], iy + d[1], iz + d[2])
                if nb in grid:
                    continue
                # quad on that side of the cube
                a = [k for k in range(3) if k != axis]
                pts = []
                for (u, v) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0.0, 0.0, 0.0]
                    q[axis] = 1.0 if d[axis] > 0 else 0.0
                    q[a[0]], q[a[1]] = u, v
                    pts.append(c + Vector(q) * cell)
                # (u, v) winding gives +axis normals except on Y (a = x, z gives -Y): flip to face outwards
                if (d[axis] > 0) == (axis == 1):
                    pts.reverse()
                vs = [bm.verts.new(p) for p in pts]
                f = bm.faces.new(vs)
                for loop, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                    loop[uv].uv = (u, v)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=cell * 1e-3)
        me = bpy.data.meshes.new("%s_%s" % (name, r))
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(r, me)
        coll.objects.link(o)
        out[r] = o
    for j, p in joints.items():                       # keep the animation pivots
        me = bpy.data.meshes.new("%s_%s" % (name, j))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.04)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(j, me)
        o.location = p
        coll.objects.link(o)
        out[j] = o
    return out


def stud_material(name, rgb, emit=0.0, rough=0.35, metal=0.0):
    """Flat colour + per-voxel-face stud and soft edge, from the 0..1 face UVs (as the game texture)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    uvn = nt.nodes.new("ShaderNodeUVMap")
    frc = nt.nodes.new("ShaderNodeVectorMath")      # merged faces span several tiles: repeat per block
    frc.operation = "FRACTION"
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.0)
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    absn = nt.nodes.new("ShaderNodeVectorMath")
    absn.operation = "ABSOLUTE"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    # stud: raised disc (radius 0.27) with a rounded shoulder
    stud = nt.nodes.new("ShaderNodeMapRange")
    stud.interpolation_type = "SMOOTHSTEP"
    stud.inputs["From Min"].default_value = 0.29
    stud.inputs["From Max"].default_value = 0.23
    # edge: bevel band near the face border
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.interpolation_type = "SMOOTHSTEP"
    edge.inputs["From Min"].default_value = 0.40
    edge.inputs["From Max"].default_value = 0.5
    nt.links.new(uvn.outputs[0], frc.inputs[0])
    nt.links.new(frc.outputs[0], sub.inputs[0])
    nt.links.new(sub.outputs[0], ln.inputs[0])
    nt.links.new(sub.outputs[0], absn.inputs[0])
    nt.links.new(absn.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[0], mx.inputs[0])
    nt.links.new(sep.outputs[1], mx.inputs[1])
    nt.links.new(ln.outputs["Value"], stud.inputs["Value"])
    nt.links.new(mx.outputs[0], edge.inputs["Value"])
    # height = stud - edge (edge slopes down)  -> bump
    h = nt.nodes.new("ShaderNodeMath")
    h.operation = "SUBTRACT"
    nt.links.new(stud.outputs[0], h.inputs[0])
    nt.links.new(edge.outputs[0], h.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(h.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    # colour: slightly darker in the edge band, a touch lighter on the stud top
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[6].default_value = (*rgb, 1)
    col.inputs[7].default_value = (rgb[0] * 0.62, rgb[1] * 0.62, rgb[2] * 0.62, 1)
    nt.links.new(edge.outputs[0], col.inputs[0])
    col2 = nt.nodes.new("ShaderNodeMix")
    col2.data_type = "RGBA"
    col2.inputs[7].default_value = (min(1, rgb[0] * 1.18 + 0.03), min(1, rgb[1] * 1.18 + 0.03), min(1, rgb[2] * 1.18 + 0.03), 1)
    f = nt.nodes.new("ShaderNodeMath")
    f.operation = "MULTIPLY"
    f.inputs[1].default_value = 0.6
    nt.links.new(stud.outputs[0], f.inputs[0])
    nt.links.new(col.outputs[2], col2.inputs[6])
    nt.links.new(f.outputs[0], col2.inputs[0])
    nt.links.new(col2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = 0.25
    if emit:
        nt.links.new(col2.outputs[2], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def world_stud_material(name, rgb_a, rgb_b=None, tile=1.0, checker=0.0, rough=0.5):
    """Studs on a world-space grid (ground, cliffs): box-projected, optional big checker of two colours."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1.0 / tile
    nt.links.new(geo.outputs["Position"], sc.inputs[0])
    fr = nt.nodes.new("ShaderNodeVectorMath")
    fr.operation = "FRACTION"
    nt.links.new(sc.outputs[0], fr.inputs[0])
    sub = nt.nodes.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(fr.outputs[0], sub.inputs[0])
    # drop the component along the face normal (faces are axis aligned)
    an = nt.nodes.new("ShaderNodeVectorMath")
    an.operation = "ABSOLUTE"
    nt.links.new(geo.outputs["Normal"], an.inputs[0])
    inv = nt.nodes.new("ShaderNodeVectorMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = (1, 1, 1)
    nt.links.new(an.outputs[0], inv.inputs[1])
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "MULTIPLY"
    nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(inv.outputs[0], mul.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(mul.outputs[0], ln.inputs[0])
    stud = nt.nodes.new("ShaderNodeMapRange")
    stud.interpolation_type = "SMOOTHSTEP"
    stud.inputs["From Min"].default_value = 0.3
    stud.inputs["From Max"].default_value = 0.24
    nt.links.new(ln.outputs["Value"], stud.inputs["Value"])
    absm = nt.nodes.new("ShaderNodeVectorMath")
    absm.operation = "ABSOLUTE"
    nt.links.new(mul.outputs[0], absm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(absm.outputs[0], sep.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MAXIMUM"
    nt.links.new(sep.outputs[0], m1.inputs[0])
    nt.links.new(sep.outputs[1], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MAXIMUM"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(sep.outputs[2], m2.inputs[1])
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.interpolation_type = "SMOOTHSTEP"
    edge.inputs["From Min"].default_value = 0.44
    edge.inputs["From Max"].default_value = 0.5
    nt.links.new(m2.outputs[0], edge.inputs["Value"])
    h = nt.nodes.new("ShaderNodeMath")
    h.operation = "SUBTRACT"
    nt.links.new(stud.outputs[0], h.inputs[0])
    nt.links.new(edge.outputs[0], h.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.05 * tile
    nt.links.new(h.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs[6].default_value = (*rgb_a, 1)
    base.inputs[7].default_value = (*(rgb_b or rgb_a), 1)
    if checker:
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = 1.0
        cs = nt.nodes.new("ShaderNodeVectorMath")
        cs.operation = "SCALE"
        cs.inputs["Scale"].default_value = 1.0 / checker
        off = nt.nodes.new("ShaderNodeVectorMath")
        off.operation = "ADD"
        off.inputs[1].default_value = (0.001, 0.001, 0.001)
        nt.links.new(geo.outputs["Position"], off.inputs[0])
        nt.links.new(off.outputs[0], cs.inputs[0])
        nt.links.new(cs.outputs[0], ck.inputs["Vector"])
        nt.links.new(ck.outputs["Fac"], base.inputs[0])
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs[7].default_value = (0, 0, 0, 1)
    em = nt.nodes.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    em.inputs[1].default_value = 0.3
    nt.links.new(edge.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], col.inputs[0])
    nt.links.new(base.outputs[2], col.inputs[6])
    hi = nt.nodes.new("ShaderNodeMix")
    hi.data_type = "RGBA"
    hi.inputs[7].default_value = (1, 1, 1, 1)
    hm = nt.nodes.new("ShaderNodeMath")
    hm.operation = "MULTIPLY"
    hm.inputs[1].default_value = 0.1
    nt.links.new(stud.outputs[0], hm.inputs[0])
    nt.links.new(hm.outputs[0], hi.inputs[0])
    nt.links.new(col.outputs[2], hi.inputs[6])
    nt.links.new(hi.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def box(sc, name, lo, hi, m):
    """Axis-aligned box (lo..hi corners), flat shaded."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    c = (Vector(lo) + Vector(hi)) / 2
    s = Vector(hi) - Vector(lo)
    for v in bm.verts:
        v.co = c + Vector((v.co.x * s.x, v.co.y * s.y, v.co.z * s.z))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o
