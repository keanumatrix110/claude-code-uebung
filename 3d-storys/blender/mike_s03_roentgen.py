"""Still 3 (23,9 s): X-ray circle on Mike's neck. The axe cut glows red, the surviving brain stem glows bright below it.
Usage: python mike_s03_roentgen.py -- out.png w h samples mode   (mode = normal | xray)
The final still is a composite: normal frame with a circular x-ray window (done with ffmpeg)."""
import math
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out, w, h, smp, mode = args[0], int(args[1]), int(args[2]), int(args[3]), args[4]
lib.reset(samples=smp, res=(w, h))
xray = mode == "xray"

lib.chicken("mike", loc=(0, 0, 0), rot_z=0.0, head=False, fluff_count=3000, plumage=(0.95, 0.93, 0.88),
            melanin=0.02, fluff=not xray)
neck = bpy.data.objects["mike_neck"]
bpy.context.view_layer.update()
M = neck.matrix_world
ZEXT = max(v.co.z for v in neck.data.vertices)  # 1.0 unless the scale was applied for the feathers


def along(zl):
    """World point on the neck axis; zl in -1..1 (bottom..top of the neck)."""
    return M @ Vector((0, 0, zl * ZEXT))


if xray:
    # ghost body: transparent with blue rim glow
    ghost = bpy.data.materials.new("ghost")
    ghost.use_nodes = True
    nt = ghost.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.6, 1.0, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("mike"):
            o.data.materials.clear()
            o.data.materials.append(ghost)
    lib.plain_world((0.005, 0.01, 0.03), 1.0)
    bone = lib.mat("bone", (0.85, 0.9, 1.0), rough=0.4, emission=(0.75, 0.85, 1.0), strength=1.5)
    cord = lib.mat("cord", (1, 0.8, 0.3), emission=(1.0, 0.75, 0.25), strength=6)
    stem = lib.mat("stem", (1, 0.9, 0.5), emission=(1.0, 0.85, 0.4), strength=25)
    cut = lib.mat("cut", (1, 0.1, 0.05), emission=(1.0, 0.08, 0.04), strength=30)
    axis = (along(1) - along(-1)).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()
    # vertebrae down the neck into the body
    for i in range(9):
        zl = 0.55 - i * 0.32
        lib.obj_add("cylinder", f"vert{i}", along(zl), (0.012, 0.012, 0.006), rot=rot, material=bone, vertices=16)
    lib.obj_add("cylinder", "cord", along(-0.9), (0.006, 0.006, 0.09), rot=rot, material=cord, vertices=12)
    # surviving brain stem: glowing bulb just under the cut
    lib.obj_add("uv_sphere", "stem", along(0.78), (0.013, 0.013, 0.022), rot=rot, material=stem)
    # the axe cut: thin glowing disc right at the top of the neck
    lib.obj_add("cylinder", "cutline", along(1.02), (0.058, 0.058, 0.0015), rot=rot, material=cut, vertices=48)
else:
    lib.sky(strength=0.35, sun_elev=20, sun_rot=300)
    lib.obj_add("plane", "table", (0, 0, 0), (3, 3, 1), smooth=False,
                material=lib.wood_mat("labtable", (0.2, 0.12, 0.06), (0.35, 0.22, 0.12)))
    lib.area((0.6, -0.6, 1.0), (0.1, 0, 0.4), energy=60, size=1.0, color=(1.0, 0.95, 0.88))
    lib.area((-0.6, 0.5, 0.8), (0.1, 0, 0.4), energy=30, size=1.0, color=(0.8, 0.9, 1.0))

target = along(0.4)
lib.camera((target.x + 0.05, target.y - 0.75, target.z + 0.02), tuple(target), lens=70, fstop=5.6)
lib.render(out)
