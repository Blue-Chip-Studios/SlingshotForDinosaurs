"""
SlingshotForDinosaurs: store thumbnails v5.

Same six compositions as v4 (thumbs_v4.py), re-rendered with the rebuilt dinos (DECISIONS #116-#120:
level-backed T-Rex and theropods, four-legged duck-bills, new Triceratops / Stegosaurus / sauropods),
so the store page and ads match what players see in game. Every species is rebuilt first so no stale
VX_ collection from an older session is used.
"""

import os

exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/thumbs_v4.py").read())

OUT5 = r"C:/Users/santa/SlingshotForDinosaurs/Assets/Exports/Thumbnails/v5"
USED5 = ["TRex", "Triceratops", "Brachiosaurus", "Spinosaurus", "Velociraptor", "Stegosaurus", "Carnotaurus", "Compy"]


# The rebuilt T-Rex is level-backed and about 2.3x as long as it is tall (the old one stood upright),
# so the shots that feature it are re-framed: v4 framing cut its head off and let it cover players.

def t5_icon(out):
    """Icon: the roaring T-Rex in three-quarter view, head top-left, one shocked player in front right."""
    sc = scene3("T5_Icon", 1024, 1024, 128)
    canyon(sc)
    toy(sc, "TRex", (2.2, 6.0, 0), rot_z=-52, height=11.5, tag="I")   # the mouth is already open; jaw= detached the new jaw
    avatar2(sc, "A", (3.4, -5.2, 0), rot_z=-20, pose="shock", face="wow", outfit="hoodie", shirt="FF4FA3",
            accent="FFFFFF", hair="swoop", hair_col="2A1E18", hat="backcap", hat_col="2EC4F0")
    sun_and_rim(sc, (0, 3, 5))
    camera(sc, (-1.2, -13.5, 3.8), (0.2, 3, 7.2), lens=22, focus=(3.4, -5.2, 4.5), fstop=8)
    return render(sc, os.path.join(out, "GameIcon.png"))


def t5_cosmic(out):
    sc = scene3("T5_Cosmic")
    sky(sc, top="1E0B5A", mid="7A2BE2", horizon="FF7AC0", strength=1.0)
    canyon(sc, floor=("4FB83A", "43A830"))
    toy(sc, "TRex", (9.5, 11, 0), rot_z=-45, height=12.0, mutation="Cosmic", tag="C")
    avatar2(sc, "A", (-9.0, -4.0, 0), rot_z=30, pose="shock", face="wow", outfit="jacket", shirt="1E2A44",
            accent="FFD23F", hair="spiky", hair_col="1A1A22", skin="brown", headphones=True)
    avatar2(sc, "B", (-4.2, -6.5, 0), rot_z=22, pose="point_r", face="open", outfit="hoodie", shirt="7CFF4F",
            accent="1E1E28", hair="long", hair_col="F2C26B")
    sun_and_rim(sc, (2, 5, 6), rim=1.4)
    cam = camera(sc, (0, -24, 6), (1.0, 8, 9.0), lens=27, focus=(-4.2, -6.5, 4), fstop=7)
    callout(sc, cam, "COSMIC", -0.5, 0.68, size=1.1, face=("F0E0FF", "B266FF"), rim_hex="1E0640", tilt=-6)
    callout(sc, cam, "1 IN 1,000!", -0.5, 0.45, size=0.72, face=("FFFFFF", "FFE38A"), rim_hex="3D0A6B", tilt=-6)
    return render(sc, os.path.join(out, "Thumb2_Cosmic.png"))


def t5_mutations(out):
    sc = scene3("T5_Mut")
    sky(sc, top="1E0B4F", mid="8A2BE2", horizon="FF6FA5", strength=0.95)
    canyon(sc, floor=("4FB83A", "43A830"))
    toy(sc, "Spinosaurus", (-11.0, 5, 0), rot_z=45, height=7, mutation="Golden", tag="M0")
    toy(sc, "TRex", (2.5, 17, 0), rot_z=-40, height=8.2, mutation="Cosmic", tag="M1")
    toy(sc, "Triceratops", (11.0, 5, 0), rot_z=-40, height=6.5, mutation="Frost", tag="M2")
    avatar2(sc, "A", (-10.5, -8.5, 0), rot_z=26, pose="shock", face="wow", outfit="hoodie", shirt="2EC4F0",
            accent="FFFFFF", hair="long", hair_col="F2C26B")
    avatar2(sc, "B", (10.5, -8.5, 0), rot_z=-26, pose="cheer", face="open", outfit="tee", shirt="FF4FA3",
            accent="FFFFFF", hair="swoop", hair_col="5A3A22", hat="backcap", hat_col="FFC531", skin="tan")
    sun_and_rim(sc, (0, 5, 5), rim=1.3)
    cam = camera(sc, (0, -25, 6), (0, 7, 6.8), lens=24, focus=(0, 0, 4), fstop=9)
    callout(sc, cam, "RARE MUTATIONS!", 0.0, 0.74, size=0.9, face=("FFFFFF", "FFE98A"), rim_hex="3D0A6B", tilt=0)
    label(sc, cam, "GOLDEN", -0.5, -0.44, ("FFF4B0", "FFB800"), "5A3A00")
    label(sc, cam, "COSMIC", 0.0, -0.2, ("F4E4FF", "C07CFF"), "2A0B5A")
    label(sc, cam, "FROST", 0.5, -0.44, ("F0FCFF", "7CD8FF"), "0B3A5A")
    return render(sc, os.path.join(out, "Thumb4_Mutations.png"))


def t5_pets(out):
    sc = scene3("T5_Pets")
    canyon(sc)
    avatar2(sc, "A", (-6, 1, 0), rot_z=14, pose="wave", face="grin", outfit="tee", shirt="FF8A1F", accent="FFFFFF",
            hair="swoop", hair_col="5A3A22")
    avatar2(sc, "B", (0.5, 2.5, 0), rot_z=-2, pose="cheer", face="open", outfit="hoodie", shirt="C86BFF",
            accent="FFFFFF", hair="long", hair_col="8A4A2A", skin="brown")
    avatar2(sc, "C", (7, 1, 0), rot_z=-14, pose="point_l", face="open", outfit="jacket", shirt="2EC4F0",
            accent="FFFFFF", hair="spiky", hair_col="1E1A24", hat="cap", hat_col="FF3B5C")
    for i, (n, x, y, r, h, m) in enumerate((("Triceratops", -7.6, -2.6, 50, 3.1, None), ("Compy", -2.6, -3.5, 50, 3.0, None),
                                            ("Stegosaurus", 3.0, -3.5, -50, 3.2, None), ("TRex", 6.3, -5.4, -62, 2.1, "Golden"))):
        toy(sc, n, (x, y, 0), rot_z=r, height=h, mutation=m, tag="P%d" % i)
    sun_and_rim(sc, (0, -2, 3))
    cam = camera(sc, (0, -20, 4.5), (0, 1, 4.6), lens=30, focus=(0, -3, 2.5), fstop=7)
    callout(sc, cam, "DINO PETS!", 0.0, 0.72, size=1.0, face=("FFFFFF", "FFD1F2"), rim_hex="7A1050", tilt=0)
    return render(sc, os.path.join(out, "Thumb5_Pets.png"))


SHOTS5 = [t5_icon, t4_launch, t5_cosmic, t4_collect, t5_mutations, t5_pets]


def rebuild5():
    win = bpy.context.window.scene
    bpy.context.window.scene = bpy.data.scenes[ASSET_SCENE]
    for n in USED5:
        build_toy(n)
    bpy.context.window.scene = win


def queue5(shots=None):
    rebuild5()
    queue3(shots or SHOTS5, out=OUT5)
