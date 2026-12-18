"""Still 4 (31,5 s): roadside motel in the desert at night, neon sign, one lit window."""
import math
import random
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bpy  # noqa: E402
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
w, h, smp = (int(args[1]), int(args[2]), int(args[3])) if len(args) > 3 else (540, 960, 48)
lib.reset(samples=smp, res=(w, h))
random.seed(7)
sc = bpy.context.scene
sc.view_settings.exposure = 0.3

# night sky with faint stars and a moonlit horizon glow
w_ = lib.plain_world((0.004, 0.007, 0.02), 1.0)
nt = w_.node_tree
stars = nt.nodes.new("ShaderNodeTexVoronoi")
stars.inputs["Scale"].default_value = 350
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
ramp.color_ramp.elements[1].position = 0.05
ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
grad = nt.nodes.new("ShaderNodeTexGradient")
coords = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(coords.outputs["Generated"], sep.inputs[0])
horizon = nt.nodes.new("ShaderNodeMapRange")
horizon.inputs["From Min"].default_value = 0.0
horizon.inputs["From Max"].default_value = 0.25
horizon.inputs["To Min"].default_value = 1.0
horizon.inputs["To Max"].default_value = 0.0
nt.links.new(sep.outputs["Z"], horizon.inputs["Value"])
add = nt.nodes.new("ShaderNodeMix")
add.data_type = "RGBA"
add.blend_type = "ADD"
add.inputs["Factor"].default_value = 1.0
nt.links.new(stars.outputs["Distance"], ramp.inputs["Fac"])
glow = nt.nodes.new("ShaderNodeMix")
glow.data_type = "RGBA"
glow.inputs["A"].default_value = (0.004, 0.007, 0.02, 1)
glow.inputs["B"].default_value = (0.05, 0.06, 0.12, 1)
nt.links.new(horizon.outputs["Result"], glow.inputs["Factor"])
nt.links.new(glow.outputs["Result"], add.inputs["A"])
nt.links.new(ramp.outputs["Color"], add.inputs["B"])
nt.links.new(add.outputs["Result"], nt.nodes["Background"].inputs["Color"])

# desert ground
lib.obj_add("plane", "ground", (0, 0, 0), (60, 60, 1), smooth=False,
            material=lib.noise_mat("sand", (0.08, 0.06, 0.04), (0.2, 0.15, 0.1), scale=6, bump=0.4))
asphalt = lib.noise_mat("asphalt", (0.02, 0.02, 0.022), (0.06, 0.06, 0.065), scale=40, bump=0.2)
lib.obj_add("plane", "parking", (0, 4, 0.005), (9, 4, 1), smooth=False, material=asphalt)

# motel: long single-storey block with doors and windows
wall = lib.noise_mat("stucco", (0.35, 0.3, 0.24), (0.5, 0.44, 0.36), scale=30, bump=0.15)
roof = lib.mat("roofm", (0.12, 0.08, 0.06), rough=0.7)
lib.obj_add("cube", "block", (0, 9, 1.4), (8, 1.6, 1.4), material=wall, smooth=False)
lib.obj_add("cube", "roof", (0, 8.6, 2.9), (8.4, 2.2, 0.12), material=roof, smooth=False)
door = lib.mat("doorm", (0.18, 0.1, 0.06), rough=0.5)
dark_win = lib.mat("darkwin", (0.01, 0.01, 0.015), rough=0.1)
lit_win = lib.mat("litwin", (1, 0.7, 0.4), emission=(1.0, 0.62, 0.3), strength=6)
for i in range(7):
    x = -6.6 + i * 2.2
    lib.obj_add("cube", f"door{i}", (x, 7.38, 1.0), (0.42, 0.03, 1.0), material=door, smooth=False)
    lib.obj_add("cube", f"win{i}", (x + 0.95, 7.38, 1.4), (0.38, 0.03, 0.42),
                material=lit_win if i == 4 else dark_win, smooth=False)
# warm spill from the lit window onto the ground
lib.area((-6.6 + 4 * 2.2 + 0.95, 7.0, 1.4), (-6.6 + 4 * 2.2 + 0.95, 5.0, 0.0), energy=90, size=0.8,
         color=(1.0, 0.6, 0.3))

# neon sign on a pole
pole = lib.mat("pole", (0.05, 0.05, 0.05), rough=0.4, metallic=0.8)
lib.obj_add("cylinder", "pole", (-0.6, 3.0, 2.5), (0.08, 0.08, 2.5), material=pole, vertices=16)
board = lib.mat("board", (0.02, 0.03, 0.05), rough=0.4)
lib.obj_add("cube", "board", (-0.6, 3.0, 5.5), (1.6, 0.12, 0.55), material=board, smooth=False)
neon = lib.mat("neon", (1, 0.2, 0.3), emission=(1.0, 0.12, 0.25), strength=30)
bpy.ops.object.text_add(location=(-0.6, 2.86, 5.5), rotation=(math.radians(90), 0, 0))
txt = bpy.context.object
txt.data.body = "MOTEL"
txt.data.align_x = "CENTER"
txt.data.align_y = "CENTER"
txt.data.size = 0.72
txt.data.extrude = 0.02
txt.data.bevel_depth = 0.01
txt.data.materials.append(neon)
tube = lib.mat("tube", (0.3, 0.8, 1.0), emission=(0.25, 0.8, 1.0), strength=20)
lib.obj_add("cube", "tubeTop", (-0.6, 2.86, 6.08), (1.5, 0.015, 0.015), material=tube, smooth=False)
lib.obj_add("cube", "tubeBot", (-0.6, 2.86, 4.92), (1.5, 0.015, 0.015), material=tube, smooth=False)
lib.area((-0.6, 1.8, 5.4), (0.5, 0.0, 0.0), energy=120, size=2.5, color=(1.0, 0.25, 0.35))

# cactus silhouettes and distant mesa
cact = lib.mat("cactus", (0.02, 0.04, 0.02), rough=0.8)
for i, (x, y, s) in enumerate(((6.5, 12, 1.0), (-9, 15, 1.3), (11, 20, 1.5))):
    lib.obj_add("cylinder", f"c{i}", (x, y, 1.4 * s), (0.18 * s, 0.18 * s, 1.4 * s), material=cact, vertices=12)
    lib.obj_add("cylinder", f"ca{i}", (x + 0.4 * s, y, 1.6 * s), (0.12 * s, 0.12 * s, 0.5 * s), material=cact, vertices=12)
mesa = lib.mat("mesa", (0.015, 0.012, 0.02), rough=0.9)
lib.obj_add("cube", "mesa", (-4, 60, 4), (25, 3, 4), rot=(0, 0, math.radians(4)), material=mesa, smooth=False)

# faint moonlight
lib.sun(energy=0.08, color=(0.6, 0.7, 1.0), from_pos=(8.0, -4.0, 6.0), angle=1.0)

# camera: low, slight push toward the lit window, sign upper left
lib.camera((2.6, -4.2, 0.9), (1.0, 7.0, 3.2), lens=22, fstop=8.0)
lib.render(out)
