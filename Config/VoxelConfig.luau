--!strict
--[[
    VoxelConfig
    -----------
    The stud-voxel art direction (Assets/Blender/scripts/voxel_sculpt.py). A species listed in
    Species uses its voxel model (AssetConfig.Dinos) with these colours; every block face draws one
    stud from the tiling StudTexture (MeshPart.TextureID; mostly transparent, so the part Color
    shows through and only the bevel shadow, stud rim and highlight are drawn on top).

    Regions: Body / Belly / Accent (stripes, horns, claws, plates) / EyeWhite (eyes and teeth) /
    Pupil / Mouth (gums and tongue). Legs take the Body colour.
]]

local function c(h: string): Color3
    return Color3.fromHex(h)
end

return {
    StudTexture = "rbxassetid://77219640746493",

    Species = {
        TRex = { Body = c("C97A36"), Belly = c("F8E7BF"), Accent = c("5A3216"), Mouth = c("D63A55") },
    } :: { [string]: { [string]: Color3 } },
}
