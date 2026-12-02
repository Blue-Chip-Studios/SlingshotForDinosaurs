"""
SlingshotForDinosaurs: store thumbnails v4.

Changes from v3 (user feedback: some were unclear, dinos looked silly, avatars weren't good enough):
  - avatars.py jointed R15-style players (rounded heads, real outfits, readable emotes)
  - toy dinos with grid-snapped eyes and brows, spaced teeth over a dark mouth (voxel_toys.eyes)
  - one clear idea per image: the subject is never cut off or covered by text or avatars,
    at most three hero dinos, avatars at the edges reacting towards the subject
"""

import os

exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/thumbs_v3.py").read())
exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/avatars.py").read())
exec(open(r"C:/Users/santa/SlingshotForDinosaurs/Assets/Blender/scripts/voxel_items.py").read())

OUT4 = r"C:/Users/santa/SlingshotForDinosaurs/Assets/Exports/Thumbnails/v4"


def label(sc, cam, text, u, v, face, rim, size=0.42):
    return callout(sc, cam, text, u, v, size=size, face=face, rim_hex=rim, tilt=0)


def t4_icon(out):
    """Icon: the roaring T-Rex head and shoulders filling the square, one shocked player in front."""
    sc = scene3("T4_Icon", 1024, 1024, 128)
    canyon(sc)
    toy(sc, "TRex", (2.4, 4.5, 0), rot_z=-42, height=12, tag="I", jaw=16)
    avatar2(sc, "A", (-4.2, -4.0, 0), rot_z=24, pose="shock", face="wow", outfit="hoodie", shirt="FF4FA3",
            accent="FFFFFF", hair="swoop", hair_col="2A1E18", hat="backcap", hat_col="2EC4F0")
    sun_and_rim(sc, (0, 3, 5))
    camera(sc, (-1.6, -13.5, 3.4), (0.6, 3, 6.6), lens=24, focus=(-3.6, -3.5, 4.5), fstop=8)
    return render(sc, os.path.join(out, "GameIcon.png"))


def t4_launch(out):
    """Logo; a player beside the giant slingshot points down the canyon; the glowing bait arcs onto a T-Rex."""
    sc = scene3("T4_Launch")
    canyon(sc)
    if bpy.data.collections.get("VX_LaunchSlingshot") is None:
        build_items(export=False)
    place_item(sc, "LaunchSlingshot", (-9.5, 3.0, 0), rot_z=18, scale=1.25)          # the block slingshot from the game
    avatar2(sc, "A", (-4.6, -4.5, 0), rot_z=-14, pose="point_r", face="open", outfit="tee", shirt="2EC4F0",
            accent="FFFFFF", hair="spiky", hair_col="1E1A24", skin="tan")
    avatar2(sc, "B", (-12.5, 1.0, 0), rot_z=24, pose="cheer", face="open", outfit="hoodie", shirt="FF4FA3",
            accent="FFFFFF", hair="ponytail", hair_col="F2C26B", hat=None)
    toy(sc, "TRex", (8.0, 14, 0), rot_z=-62, height=11, tag="L")
    toy(sc, "Triceratops", (-3, 42, 0), rot_z=40, height=6, tag="L2")
    toy(sc, "Brachiosaurus", (14, 70, 0), rot_z=-60, height=13, tag="L3")
    bait_streak(sc, (-9.0, 4, 7.5), (-0.5, 6, 10.5))
    # the real bait (a steak) riding the head of the streak instead of a plain glowing ball
    for o in [o for o in sc.objects if o.name.startswith("Bait") and o.type == "MESH"]:
        o.hide_render = True
    place_item(sc, "Bait_Steak", (-0.9, 5.7, 9.6), rot_z=-40, scale=1.8)
    sun_and_rim(sc, (0, 6, 5), rim=0.5)
    cam = camera(sc, (0.5, -22, 5.5), (1.0, 12, 8.5), lens=26, focus=(-4.6, -4.5, 4), fstop=6)
    logo(sc, cam, u=0.0, v=0.68, size=1.0)
    return render(sc, os.path.join(out, "Thumb1_Launch.png"))


def t4_cosmic(out):
    """The whole Cosmic T-Rex on the right, '1 IN 1,000!' on the left, two shocked players bottom left."""
    sc = scene3("T4_Cosmic")
    sky(sc, top="1E0B5A", mid="7A2BE2", horizon="FF7AC0", strength=1.0)
    canyon(sc, floor=("4FB83A", "43A830"))
    toy(sc, "TRex", (7.8, 9, 0), rot_z=-55, height=13.5, mutation="Cosmic", tag="C")
    avatar2(sc, "A", (-9.0, -4.0, 0), rot_z=30, pose="shock", face="wow", outfit="jacket", shirt="1E2A44",
            accent="FFD23F", hair="spiky", hair_col="1A1A22", skin="brown", headphones=True)
    avatar2(sc, "B", (-4.2, -6.5, 0), rot_z=22, pose="point_r", face="open", outfit="hoodie", shirt="7CFF4F",
            accent="1E1E28", hair="long", hair_col="F2C26B")
    sun_and_rim(sc, (2, 5, 6), rim=1.4)
    cam = camera(sc, (0, -24, 6), (1.0, 8, 9.5), lens=27, focus=(-4.2, -6.5, 4), fstop=7)
    callout(sc, cam, "COSMIC", -0.48, 0.66, size=1.1, face=("F0E0FF", "B266FF"), rim_hex="1E0640", tilt=-6)
    callout(sc, cam, "1 IN 1,000!", -0.46, 0.42, size=0.72, face=("FFFFFF", "FFE38A"), rim_hex="3D0A6B", tilt=-6)
    return render(sc, os.path.join(out, "Thumb2_Cosmic.png"))


RARITY = {"Common": "B8C0CC", "Uncommon": "5BE05B", "Rare": "3FA9FF", "Epic": "B266FF", "Legendary": "FFC531"}


def pedestal(sc, name, x, y, size, rarity, h=1.0):
    """A studded display block in the rarity colour with a glowing rim: the collection-game shelf."""
    col = RARITY[rarity]
    stud_box(sc, name, (x - size, y - size, 0), (x + size, y + size, h), col, tile=1.2)
    box(sc, name + "Rim", (x - size - 0.25, y - size - 0.25, 0), (x + size + 0.25, y + size + 0.25, 0.3),
        mat("TH4_Rim_" + col, srgb(col), emit=5))
    return h


def t4_collect(out):
    """'CATCH 30 DINOS!': dinos on rarity-coloured pedestals in an arc, the Legendary T-Rex raised in the
    middle, dark mystery silhouettes with '?' at both ends (more to find). v3/v4 piled a dozen dinos
    into one overlapping heap that read as noise at thumbnail size."""
    sc = scene3("T4_Collect")
    canyon(sc)
    # Every figure in a near side profile facing the centre, like a display shelf: the T-Rex facing the
    # camera foreshortened into a box head, and the silhouettes overlapping the front dinos looked like
    # one dino riding another.
    # Two clear rows with gaps: back row silhouette | Spinosaurus | T-Rex | Velociraptor | silhouette,
    # front row Triceratops and Stegosaurus either side of the player. Three-quarter poses (full profile
    # made the long bodies overlap their neighbours).
    line = [("Spinosaurus", "Epic", -12.5, 14.0, 50, 7.0), ("TRex", "Legendary", 0.0, 13.5, -35, 9.0),
            ("Velociraptor", "Rare", 12.5, 14.0, -50, 5.5), ("Triceratops", "Uncommon", -7.0, 1.5, 50, 4.6),
            ("Stegosaurus", "Uncommon", 7.0, 1.5, -50, 4.6)]
    for i, (n, r, x, y, rz, h) in enumerate(line):
        big = r == "Legendary"
        top = pedestal(sc, "Ped%d" % i, x, y, 3.4 if big else 2.7, r, h=1.8 if big else 1.0)
        toy(sc, n, (x, y, top), rot_z=rz, height=h, tag="K%d" % i)
    for i, (n, x, y, rz, h) in enumerate((("Brachiosaurus", -22.5, 13, 50, 9.5), ("Carnotaurus", 22.5, 13, -50, 6.5))):
        pedestal(sc, "PedS%d" % i, x, y, 2.7, "Common", h=1.0)
        toy(sc, n, (x, y, 1.0), rot_z=rz, height=h, tag="S%d" % i, mutation="Shadow")
    avatar2(sc, "A", (0.0, -8.0, 0), rot_z=0, pose="cheer", face="open", outfit="vest", shirt="FF8A1F",
            hair="swoop", hair_col="5A3A22", hat="explorer", backpack="2E9E4A")
    sun_and_rim(sc, (0, 6, 5), rim=0.5)
    cam = camera(sc, (0, -24, 12), (0, 6, 3.5), lens=25, focus=(0, 4, 3), fstop=10)
    callout(sc, cam, "CATCH 30 DINOS!", 0.0, 0.74, size=0.95, face=("FFFFFF", "FFE98A"), rim_hex="5A2A00", tilt=0)
    callout(sc, cam, "?", -0.93, 0.6, size=1.15, face=("FFFFFF", "D9E6FF"), rim_hex="1A1A2A", tilt=-8)
    callout(sc, cam, "?", 0.83, 0.5, size=1.2, face=("FFFFFF", "D9E6FF"), rim_hex="1A1A2A", tilt=8)
    return render(sc, os.path.join(out, "Thumb3_Collect.png"))


def t4_mutations(out):
    """Three mutations side by side, each named underneath, players reacting at the edges."""
    sc = scene3("T4_Mut")
    sky(sc, top="1E0B4F", mid="8A2BE2", horizon="FF6FA5", strength=0.95)
    canyon(sc, floor=("4FB83A", "43A830"))
    line = (("Spinosaurus", "Golden", -10.5, 7, 45), ("TRex", "Cosmic", 0.0, 9.5, -40), ("Triceratops", "Frost", 10.5, 7, -40))
    for i, (n, m, x, h, r) in enumerate(line):
        toy(sc, n, (x, 13 if n == "TRex" else 6, 0), rot_z=r, height=h * (1.12 if n == "TRex" else 1.0), mutation=m, tag="M%d" % i)
    avatar2(sc, "A", (-10.0, -8.5, 0), rot_z=26, pose="shock", face="wow", outfit="hoodie", shirt="2EC4F0",
            accent="FFFFFF", hair="long", hair_col="F2C26B")
    avatar2(sc, "B", (10.0, -8.5, 0), rot_z=-26, pose="cheer", face="open", outfit="tee", shirt="FF4FA3",
            accent="FFFFFF", hair="swoop", hair_col="5A3A22", hat="backcap", hat_col="FFC531", skin="tan")
    sun_and_rim(sc, (0, 5, 5), rim=1.3)
    cam = camera(sc, (0, -25, 6), (0, 7, 6.8), lens=24, focus=(0, 0, 4), fstop=9)
    callout(sc, cam, "RARE MUTATIONS!", 0.0, 0.74, size=0.9, face=("FFFFFF", "FFE98A"), rim_hex="3D0A6B", tilt=0)
    label(sc, cam, "GOLDEN", -0.46, -0.44, ("FFF4B0", "FFB800"), "5A3A00")
    label(sc, cam, "COSMIC", 0.0, -0.44, ("F4E4FF", "C07CFF"), "2A0B5A")
    label(sc, cam, "FROST", 0.46, -0.44, ("F0FCFF", "7CD8FF"), "0B3A5A")
    return render(sc, os.path.join(out, "Thumb4_Mutations.png"))


def t4_pets(out):
    """Players with baby dino pets trotting beside them, 'DINO PETS!'."""
    sc = scene3("T4_Pets")
    canyon(sc)
    avatar2(sc, "A", (-6, 1, 0), rot_z=14, pose="wave", face="grin", outfit="tee", shirt="FF8A1F", accent="FFFFFF",
            hair="swoop", hair_col="5A3A22")
    avatar2(sc, "B", (0.5, 2.5, 0), rot_z=-2, pose="cheer", face="open", outfit="hoodie", shirt="C86BFF",
            accent="FFFFFF", hair="long", hair_col="8A4A2A", skin="brown")
    avatar2(sc, "C", (7, 1, 0), rot_z=-14, pose="point_l", face="open", outfit="jacket", shirt="2EC4F0",
            accent="FFFFFF", hair="spiky", hair_col="1E1A24", hat="cap", hat_col="FF3B5C")
    for i, (n, x, y, r, h, m) in enumerate((("Triceratops", -8.4, -2.6, 50, 3.3, None), ("Compy", -2.6, -3.5, 50, 3.0, None),
                                            ("Stegosaurus", 3.6, -3.5, -50, 3.4, None), ("TRex", 8.6, -2.8, -50, 3.6, "Golden"))):
        toy(sc, n, (x, y, 0), rot_z=r, height=h, mutation=m, tag="P%d" % i)
    sun_and_rim(sc, (0, -2, 3))
    cam = camera(sc, (0, -20, 4.5), (0, 1, 4.6), lens=30, focus=(0, -3, 2.5), fstop=7)
    callout(sc, cam, "DINO PETS!", 0.0, 0.72, size=1.0, face=("FFFFFF", "FFD1F2"), rim_hex="7A1050", tilt=0)
    return render(sc, os.path.join(out, "Thumb5_Pets.png"))


SHOTS4 = [t4_icon, t4_launch, t4_cosmic, t4_collect, t4_mutations, t4_pets]


def queue4(shots=None):
    queue3(shots or SHOTS4, out=OUT4)
