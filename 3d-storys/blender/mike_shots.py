"""All shots for video 01 (Mike the headless chicken).
Usage: python mike_shots.py -- <shot_id> <out.png> <w> <h> <samples>
Shots that need an x-ray circle render two passes (<out>_n.png and <out>_x.png); compositing happens in edit/."""
import math
import random
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT, W, H, SMP = args[0], args[1], int(args[2]), int(args[3]), int(args[4])
PASS = args[5] if len(args) > 5 else "n"
random.seed(11)
R = math.radians
MIKE = dict(head=False, plumage=(0.95, 0.93, 0.88), melanin=0.02)


def setup():
    lib.reset(samples=SMP, res=(W, H))


# ---------- environments ----------
def env_farm(sun_from=(-2.0, 8.0, 0.9), sky_rot=346, sun_elev=7, sky_strength=0.3, sun_energy=4.0,
             straw=150, cam_xy=(0, -5), barn=True, fence=True, area_at=None):
    lib.obj_add("plane", "ground", (0, 0, 0), (25, 25, 1), smooth=False,
                material=lib.noise_mat("dirt", (0.09, 0.06, 0.035), (0.3, 0.21, 0.12), scale=18, bump=0.8))
    sm = lib.mat("straw", (0.55, 0.38, 0.14), rough=0.6, sss=0.1)
    n = 0
    while n < straw:
        x, y = random.uniform(-2.5, 2.5), random.uniform(-1.5, 3.5)
        if (x - cam_xy[0]) ** 2 + (y - cam_xy[1]) ** 2 < 0.5 ** 2:
            continue
        ln = random.uniform(0.04, 0.12)
        lib.obj_add("cylinder", f"straw{n}", (x, y, 0.003), (0.0015, 0.0015, ln / 2),
                    rot=(R(90), 0, random.uniform(0, 6.28)), material=sm, vertices=6)
        n += 1
    if fence:
        wood = lib.wood_mat("fence")
        for i in range(12):
            lib.obj_add("cube", f"post{i}", (-6 + i * 1.0, 3.6, 0.55), (0.06, 0.06, 0.55),
                        rot=(0, 0, random.uniform(-.05, .05)), material=wood, smooth=False)
        for z in (0.45, 0.85):
            lib.obj_add("cube", f"rail{z}", (0, 3.55, z), (6.2, 0.03, 0.06), material=wood, smooth=False)
    if barn:
        red = lib.noise_mat("barnred", (0.28, 0.04, 0.03), (0.45, 0.09, 0.05), scale=3, bump=0.2)
        lib.obj_add("cube", "barn", (-5.5, 14, 2.2), (3.2, 2.5, 2.2), material=red, smooth=False)
        lib.obj_add("cylinder", "roof", (-5.5, 14, 4.4), (1.9, 1.9, 2.6), rot=(0, R(90), 0),
                    material=lib.mat("roof", (0.12, 0.12, 0.13), rough=0.5), smooth=False, vertices=3)
    for i in range(7):
        lib.obj_add("uv_sphere", f"tree{i}", (random.uniform(1, 9), random.uniform(10, 16), random.uniform(1.8, 3)),
                    (random.uniform(1.2, 2), random.uniform(1.2, 2), random.uniform(1.5, 2.5)),
                    material=lib.mat(f"leaf{i}", (0.08, 0.16 + i * 0.01, 0.05), rough=0.9))
    lib.sky(strength=sky_strength, sun_elev=sun_elev, sun_rot=sky_rot)
    lib.sun(energy=sun_energy, color=(1.0, 0.68, 0.4), from_pos=sun_from)
    if area_at:
        lib.area(area_at[0], area_at[1], energy=25, size=1.5, color=(1.0, 0.9, 0.8))


def hens(spots, pecking=False):
    for i, (x, y, r) in enumerate(spots):
        root = lib.chicken(f"hen{i}", loc=(x, y, 0), rot_z=R(r), head=True,
                           plumage=(0.55, 0.32, 0.15) if i % 2 else (0.9, 0.86, 0.78), fluff=False)
        if pecking:
            root.rotation_euler = (0, R(28), R(r))


def grains(center=(0, 0), n=80, spread=0.5):
    gm = lib.mat("grain", (0.85, 0.65, 0.15), rough=0.4)
    for i in range(n):
        lib.obj_add("uv_sphere", f"grain{i}", (center[0] + random.gauss(0, spread), center[1] + random.gauss(0, spread), 0.004),
                    (0.005, 0.004, 0.004), material=gm, segments=8, ring_count=6)


def interior(wall_color=((0.32, 0.22, 0.13), (0.45, 0.32, 0.2)), window=True, sun_from=(3, -2, 3)):
    lib.obj_add("plane", "floor", (0, 0, 0), (6, 6, 1), smooth=False, material=lib.wood_mat("floor"))
    wall = lib.wood_mat("wall", *wall_color)
    lib.obj_add("cube", "wallback", (0, 2.0, 1.5), (4, 0.05, 1.5), material=wall, smooth=False)
    lib.plain_world((0.35, 0.3, 0.25), 0.3)
    if window:
        lib.area((1.5, 1.5, 2.0), (0, 0, 0.8), energy=200, size=1.2, color=(1.0, 0.82, 0.6))
    lib.area((-1.5, -1.5, 2.0), (0, 0, 0.8), energy=60, size=2.0, color=(0.85, 0.9, 1.0))


def crate(loc=(0, 0, 0), label=True):
    wood = lib.wood_mat("crate", (0.3, 0.2, 0.1), (0.5, 0.36, 0.2))
    x, y, z = loc
    for i in range(3):  # front planks
        lib.obj_add("cube", f"cf{i}", (x, y - 0.25, z + 0.07 + i * 0.13), (0.35, 0.012, 0.055), material=wood, smooth=False)
        lib.obj_add("cube", f"cb{i}", (x, y + 0.25, z + 0.07 + i * 0.13), (0.35, 0.012, 0.055), material=wood, smooth=False)
        lib.obj_add("cube", f"cl{i}", (x - 0.35, y, z + 0.07 + i * 0.13), (0.012, 0.25, 0.055), material=wood, smooth=False)
        lib.obj_add("cube", f"cr{i}", (x + 0.35, y, z + 0.07 + i * 0.13), (0.012, 0.25, 0.055), material=wood, smooth=False)
    lib.obj_add("cube", "cbottom", (x, y, z + 0.01), (0.35, 0.25, 0.01), material=wood, smooth=False)
    if label:
        chalk = lib.mat("chalk", (0.92, 0.92, 0.88), rough=0.95)
        lib.text("MIKE", (x, y - 0.265, z + 0.2), (R(90), 0, 0), 0.16, chalk, extrude=0.001)


def pipette(tip, direction=(0.2, 0, 1), length=0.14):
    d = Vector(direction).normalized()
    tip = Vector(tip)
    top = tip + d * length
    glass = lib.glass_mat("pipglass")
    lib.capsule("pipette", tip + d * 0.004, top, 0.0045, glass)
    bulb = lib.mat("bulb", (0.55, 0.06, 0.04), rough=0.35, sss=0.2)
    lib.obj_add("uv_sphere", "bulb", top + d * 0.025, (0.012, 0.012, 0.03), material=bulb)
    b = bpy.context.object
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = d.to_track_quat("Z", "Y")
    milk = lib.mat("milk", (0.95, 0.95, 0.92), rough=0.2, sss=0.6)
    lib.capsule("milkin", tip + d * 0.006, tip + d * 0.05, 0.0032, milk)
    return milk


def neck_axis():
    neck = bpy.data.objects["mike_neck"]
    bpy.context.view_layer.update()
    M = neck.matrix_world
    zext = max(v.co.z for v in neck.data.vertices)
    return lambda zl: M @ Vector((0, 0, zl * zext))


def xray_neck(extra=None):
    """Same set-up as the x-ray still: ghost Mike, spine, glowing brain stem, red cut."""
    lib.chicken("mike", fluff=False, **MIKE)
    along = neck_axis()
    lib.xrayify("mike", lib.ghost_mat())
    lib.plain_world((0.005, 0.01, 0.03), 1.0)
    bone = lib.mat("bone", (0.85, 0.9, 1.0), rough=0.4, emission=(0.75, 0.85, 1.0), strength=1.5)
    axis = (along(1) - along(-1)).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()
    for i in range(9):
        lib.obj_add("cylinder", f"vert{i}", along(0.55 - i * 0.32), (0.012, 0.012, 0.006), rot=rot, material=bone, vertices=16)
    lib.obj_add("cylinder", "cord", along(-0.9), (0.006, 0.006, 0.09), rot=rot,
                material=lib.glow_mat("cord", (1.0, 0.75, 0.25), 6), vertices=12)
    lib.obj_add("uv_sphere", "stem", along(0.78), (0.013, 0.013, 0.022), rot=rot,
                material=lib.glow_mat("stem", (1.0, 0.85, 0.4), extra.get("stem", 25) if extra else 25))
    lib.obj_add("cylinder", "cutline", along(1.02), (0.058, 0.058, 0.0015), rot=rot,
                material=lib.glow_mat("cut", (1.0, 0.08, 0.04), 30), vertices=48)
    # oesophagus channel in front of the spine
    eso_mat = lib.ghost_mat("eso", (0.9, 0.95, 1.0), 0.2)
    off = Vector((0.018, 0, 0))
    lib.obj_add("cylinder", "eso", along(0.0) + off, (0.007, 0.007, 0.075), rot=rot, material=eso_mat, vertices=16)
    return along, rot, off


def neck_camera(along, dist=0.75, zl=0.4, lens=70):
    t = along(zl)
    lib.camera((t.x + 0.05, t.y - dist, t.z + 0.02), tuple(t), lens=lens, fstop=5.6)


# ---------- shots ----------
def s01_hof():
    env_farm(cam_xy=(0.95, -1.2), area_at=((1.2, -1.0, 0.8), (0, 0, 0.3)))
    lib.chicken("mike", rot_z=R(222), fluff_count=3000, **MIKE)
    hens(((-1.6, 1.4, 40), (-0.9, 2.3, 160), (0.6, 2.8, 250)))
    lib.camera((0.95, -1.2, 0.16), (0.0, 0.0, 0.21), lens=50, fstop=2.0)


def s02_kalender():
    env_farm(cam_xy=(0.2, -1.6), sun_from=(-3.0, 8.0, 1.5))
    lib.chicken("mike", rot_z=R(180), fluff_count=2500, **MIKE)
    paper = lib.mat("paper", (0.9, 0.88, 0.82), rough=0.8)
    red = lib.mat("calred", (0.6, 0.05, 0.04), rough=0.6)
    for i in range(12):
        x, y, z = random.uniform(-0.6, 0.9), random.uniform(0.1, 1.2), random.uniform(0.25, 0.9)
        rot = (random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), random.uniform(0, 6.28))
        lib.obj_add("cube", f"page{i}", (x, y, z), (0.09, 0.12, 0.001), rot=rot, material=paper, smooth=False)
        p = bpy.context.object
        lib.obj_add("cube", f"pagehead{i}", (0, 0.1, 0.002), (0.09, 0.022, 0.001), material=red, smooth=False)
        bpy.context.object.parent = p
    lib.camera((0.35, -1.7, 0.25), (0.05, 0.4, 0.35), lens=40, fstop=2.8, focus=1.75)


def s03_halsende():
    lib.chicken("mike", rot_z=0, fluff_count=3500, **MIKE)
    along = neck_axis()
    t = along(1.0)
    lib.sky(strength=0.5, sun_elev=10, sun_rot=0)
    lib.sun(energy=3.5, color=(1.0, 0.7, 0.45), from_pos=(0.5, 8.0, 1.5))
    lib.obj_add("plane", "ground", (0, 0, 0), (20, 20, 1), smooth=False,
                material=lib.noise_mat("dirt", (0.09, 0.06, 0.035), (0.3, 0.21, 0.12), scale=18, bump=0.8))
    lib.area((0.4, -0.5, 0.6), tuple(t), energy=8, size=0.6, color=(1.0, 0.9, 0.8))
    lib.camera((t.x + 0.25, t.y - 0.7, t.z - 0.12), (t.x - 0.03, t.y, t.z - 0.05), lens=85, fstop=2.8)


def s04_luftbild():
    fields = bpy.data.materials.new("fields")
    fields.use_nodes = True
    nt = fields.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 0.6
    wave.inputs["Distortion"].default_value = 1.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.12, 0.16, 0.05, 1)
    ramp.color_ramp.elements[1].color = (0.35, 0.27, 0.14, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    lib.obj_add("plane", "land", (0, 0, 0), (400, 400, 1), smooth=False, material=fields)
    rock = lib.noise_mat("redrock", (0.35, 0.1, 0.04), (0.6, 0.25, 0.1), scale=2, bump=1.0)
    for i in range(9):
        x = -120 + i * 30 + random.uniform(-8, 8)
        lib.obj_add("cube", f"mesa{i}", (x, 220 + random.uniform(-20, 20), 9), (random.uniform(20, 35), 14, random.uniform(7, 14)),
                    rot=(0, 0, random.uniform(-0.15, 0.15)), material=rock, smooth=False)
        bpy.context.object.modifiers.new("b", "BEVEL").width = 3.0
    white = lib.mat("house", (0.85, 0.83, 0.78), rough=0.7)
    red = lib.mat("barnred2", (0.45, 0.08, 0.05), rough=0.7)
    lib.obj_add("cube", "house", (0, 0, 2.5), (5, 4, 2.5), material=white, smooth=False)
    lib.obj_add("cylinder", "hroof", (0, 0, 5.8), (3.2, 3.2, 5.3), rot=(0, R(90), R(90)), material=lib.mat("hr", (0.15, 0.13, 0.12)), vertices=3, smooth=False)
    lib.obj_add("cube", "barn", (14, 6, 4), (6, 5, 4), material=red, smooth=False)
    lib.obj_add("cube", "yard", (6, -6, 0.05), (14, 9, 0.05), material=lib.mat("yard", (0.3, 0.22, 0.14), rough=0.9), smooth=False)
    for i in range(10):
        lib.obj_add("uv_sphere", f"tr{i}", (random.uniform(-40, 40), random.uniform(5, 60), 2), (2, 2, 2.5),
                    material=lib.mat(f"t{i}", (0.06, 0.12, 0.04)))
    lib.sky(strength=0.6, sun_elev=12, sun_rot=346)
    lib.sun(energy=3.5, color=(1.0, 0.75, 0.5), from_pos=(-20.0, 100.0, 25.0))
    lib.camera((14, -55, 26), (4, 40, 0), lens=28, fstop=16)


def s05_farmhaus():
    env_farm(cam_xy=(0, -5), straw=60, fence=False, barn=False, sun_from=(-4.0, 6.0, 1.5))
    white = lib.wood_mat("siding", (0.7, 0.68, 0.62), (0.85, 0.83, 0.78))
    lib.obj_add("cube", "house", (-1.5, 6, 1.6), (3, 2, 1.6), material=white, smooth=False)
    lib.obj_add("cylinder", "hroof", (-1.5, 6, 3.8), (2.3, 2.3, 3.3), rot=(0, R(90), 0), material=lib.mat("hr", (0.15, 0.13, 0.12)), vertices=3, smooth=False)
    for i in range(3):
        lib.obj_add("cube", f"hw{i}", (-3.2 + i * 1.6, 3.98, 1.7), (0.35, 0.02, 0.45), material=lib.mat(f"hwm{i}", (0.05, 0.06, 0.08), rough=0.1), smooth=False)
    # 1940s pickup
    paint = lib.mat("truck", (0.12, 0.22, 0.16), rough=0.35, metallic=0.3)
    chrome = lib.mat("chrome", (0.8, 0.8, 0.8), rough=0.15, metallic=1.0)
    tire = lib.mat("tire", (0.02, 0.02, 0.02), rough=0.8)
    tx, ty = 1.2, 2.0
    lib.obj_add("cube", "cab", (tx, ty, 1.15), (0.6, 0.75, 0.45), material=paint, smooth=False)
    bpy.context.object.modifiers.new("b", "BEVEL").width = 0.12
    lib.obj_add("cube", "hood", (tx + 1.1, ty, 0.85), (0.6, 0.55, 0.25), material=paint, smooth=False)
    bpy.context.object.modifiers.new("b", "BEVEL").width = 0.12
    lib.obj_add("cube", "bed", (tx - 1.3, ty, 0.75), (0.75, 0.75, 0.2), material=paint, smooth=False)
    lib.obj_add("cube", "grill", (tx + 1.72, ty, 0.82), (0.03, 0.4, 0.22), material=chrome, smooth=False)
    for sy in (1, -1):
        lib.obj_add("uv_sphere", f"fender{sy}", (tx + 1.0, ty + 0.62 * sy, 0.55), (0.45, 0.22, 0.35), material=paint)
        lib.obj_add("uv_sphere", f"lamp{sy}", (tx + 1.55, ty + 0.55 * sy, 0.9), (0.09, 0.09, 0.09), material=chrome)
        for wx in (tx + 1.0, tx - 1.3):
            lib.obj_add("cylinder", f"tire{sy}{wx}", (wx, ty + 0.68 * sy, 0.38), (0.38, 0.38, 0.13), rot=(R(90), 0, 0), material=tire, vertices=32)
    lib.obj_add("cube", "win", (tx + 0.62, ty, 1.35), (0.01, 0.6, 0.2), material=lib.mat("tw", (0.03, 0.04, 0.05), rough=0.05), smooth=False)
    lib.camera((5.5, -3.2, 0.9), (0.6, 3.2, 1.3), lens=28, fstop=8)


def s06_wandkalender():
    interior()
    paper = lib.mat("paper", (0.88, 0.85, 0.76), rough=0.85)
    ink = lib.mat("ink", (0.08, 0.06, 0.05), rough=0.9)
    red = lib.mat("redink", (0.55, 0.05, 0.04), rough=0.8)
    lib.obj_add("cube", "cal", (0, 1.94, 1.5), (0.32, 0.005, 0.45), material=paper, smooth=False)
    lib.text("SEPTEMBER", (0, 1.93, 1.82), (R(90), 0, 0), 0.075, red, extrude=0.0005)
    lib.text("1945", (0, 1.93, 1.68), (R(90), 0, 0), 0.15, ink, extrude=0.0005)
    for r in range(5):
        for c in range(7):
            lib.text(str(r * 7 + c + 1) if r * 7 + c < 30 else "", (-0.24 + c * 0.08, 1.93, 1.5 - r * 0.075), (R(90), 0, 0), 0.035, ink, extrude=0.0003)
    lib.obj_add("cylinder", "nail", (0, 1.95, 1.97), (0.006, 0.006, 0.02), rot=(R(90), 0, 0), material=lib.mat("nail", (0.3, 0.3, 0.3), metallic=1.0))
    lib.camera((0.25, 0.7, 1.45), (0.0, 1.94, 1.6), lens=50, fstop=2.8)


def s07_kochtopf():
    interior()
    iron = lib.mat("iron", (0.03, 0.03, 0.03), rough=0.5, metallic=0.7)
    lib.obj_add("cube", "stove", (0, 1.4, 0.45), (0.6, 0.4, 0.45), material=iron, smooth=False)
    pot = lib.mat("pot", (0.55, 0.55, 0.57), rough=0.25, metallic=1.0)
    lib.obj_add("cylinder", "pot", (0.1, 1.35, 1.05), (0.2, 0.2, 0.16), material=pot, vertices=48)
    lib.obj_add("cylinder", "lid", (0.1, 1.35, 1.22), (0.21, 0.21, 0.012), material=pot, vertices=48)
    lib.obj_add("uv_sphere", "knob", (0.1, 1.35, 1.25), (0.025, 0.025, 0.02), material=iron)
    steam = lib.mat("steam", (1, 1, 1), rough=1.0, alpha=0.12)
    for i in range(0):
        lib.obj_add("uv_sphere", f"steam{i}", (0.1 + random.uniform(-0.08, 0.08), 1.35, 1.32 + i * 0.07),
                    (0.06 + i * 0.012, 0.05, 0.05), material=steam)
    table = lib.wood_mat("table", (0.25, 0.15, 0.08), (0.4, 0.26, 0.14))
    lib.obj_add("cube", "table", (-0.8, 0.6, 0.75), (0.5, 0.4, 0.03), material=table, smooth=False)
    plate = lib.mat("plate", (0.9, 0.9, 0.88), rough=0.2)
    for i, (x, y) in enumerate(((-1.0, 0.45), (-0.6, 0.45), (-0.8, 0.8))):
        lib.obj_add("cylinder", f"plate{i}", (x, y, 0.79), (0.1, 0.1, 0.008), material=plate, vertices=32)
    lib.area((0.1, 1.0, 1.8), (0.1, 1.35, 1.1), energy=40, size=0.5, color=(1.0, 0.85, 0.65))
    lib.camera((0.5, 0.35, 1.25), (0.1, 1.35, 1.1), lens=40, fstop=2.8)


def s08_axt():
    exec(open(__file__.rsplit("/", 1)[0] + "/mike_s02_axt_body.py").read(), globals())


def s09_schatten():
    env_farm(cam_xy=(5, 5), straw=40, fence=False, barn=False, sun_from=(-3.0, 1.0, 4.0), sun_energy=6.0)
    lib.obj_add("cylinder", "stump", (0, 0, 0.22), (0.3, 0.3, 0.22),
                material=lib.noise_mat("bark", (0.08, 0.05, 0.03), (0.2, 0.13, 0.07), scale=25, bump=1.0), vertices=48)
    rings = bpy.data.materials.new("rings")
    rings.use_nodes = True
    nt = rings.node_tree
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 6
    wave.inputs["Distortion"].default_value = 2
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.35, 0.22, 0.1, 1)
    ramp.color_ramp.elements[1].color = (0.6, 0.45, 0.28, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    lib.obj_add("cylinder", "top", (0, 0, 0.441), (0.29, 0.29, 0.002), material=rings, vertices=48)
    dark = lib.mat("dark", (0.02, 0.02, 0.02))
    # axe out of frame, only its shadow falls on the block
    lib.capsule("handle", (-1.3, 0.55, 1.6), (-0.6, 0.25, 1.2), 0.02, dark)
    lib.obj_add("cube", "blade", (-0.53, 0.18, 1.15), (0.07, 0.015, 0.14), rot=(0, R(60), 0), material=dark, smooth=False)
    fm = lib.mat("feather", (0.95, 0.93, 0.88), rough=0.7, sss=0.2)
    lib.obj_add("uv_sphere", "feather", (0.15, -0.12, 0.445), (0.06, 0.015, 0.002), rot=(0, 0, R(30)), material=fm)
    lib.camera((0.05, -0.15, 1.45), (0.0, 0.0, 0.44), lens=40, fstop=5.6)


def s10_federn():
    lib.plain_world((0.6, 0.4, 0.25), 0.6)
    lib.obj_add("plane", "ground", (0, 0, 0), (20, 20, 1), smooth=False,
                material=lib.noise_mat("dirt", (0.09, 0.06, 0.035), (0.3, 0.21, 0.12), scale=18, bump=0.8))
    lib.obj_add("cylinder", "stump", (0, 1.2, 0.22), (0.3, 0.3, 0.22),
                material=lib.noise_mat("bark", (0.08, 0.05, 0.03), (0.2, 0.13, 0.07), scale=25, bump=1.0), vertices=48)
    fm = lib.mat("feather", (0.97, 0.95, 0.9), rough=0.6, sss=0.35)
    shaft = lib.mat("shaft", (0.9, 0.85, 0.7), rough=0.4)
    for i in range(40):
        x, y, z = random.gauss(0, 0.25), random.uniform(-0.3, 1.0), random.uniform(0.2, 1.1)
        rot = (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 6.28))
        s = random.uniform(0.6, 1.2)
        lib.obj_add("uv_sphere", f"f{i}", (x, y, z), (0.05 * s, 0.014 * s, 0.002), rot=rot, material=fm, segments=16, ring_count=8)
        f = bpy.context.object
        lib.obj_add("cylinder", f"fs{i}", (0, 0, 0), (0.06, 0.06, 1.2), rot=(0, R(90), 0), material=shaft, vertices=6)
        bpy.context.object.parent = f
    lib.sun(energy=4.0, color=(1.0, 0.65, 0.4), from_pos=(0.0, 10.0, 2.0))
    lib.area((0.8, -1.5, 1.0), (0, 0.3, 0.6), energy=40, size=1.5, color=(1.0, 0.85, 0.7))
    lib.camera((0.1, -1.6, 0.6), (0.0, 0.3, 0.65), lens=50, fstop=2.0, focus=1.8)


def s11_steht_auf():
    env_farm(cam_xy=(0.5, -1.0), sun_from=(-1.0, 9.0, 1.2))
    lib.chicken("mike", rot_z=R(200), fluff_count=3000, **MIKE)
    lib.obj_add("cylinder", "stump", (-0.3, 1.6, 0.22), (0.3, 0.3, 0.22),
                material=lib.noise_mat("bark", (0.08, 0.05, 0.03), (0.2, 0.13, 0.07), scale=25, bump=1.0), vertices=48)
    dark = lib.mat("dark", (0.04, 0.035, 0.03), rough=0.9)
    lib.person("farmer", (-1.1, 2.4, 0), dark, rot_z=R(110), walk=0.18)
    lib.camera((0.55, -1.0, 0.14), (0.0, 0.2, 0.25), lens=45, fstop=2.0, focus=1.05)


def s12_krallen():
    env_farm(cam_xy=(0.3, -0.45), straw=200, sun_from=(-2.0, 8.0, 0.9))
    lib.chicken("mike", rot_z=R(170), fluff_count=2500, **MIKE)
    for i in range(6):
        lib.obj_add("uv_sphere", f"print{i}", (-0.25 - i * 0.12, 0.08 * (-1) ** i, 0.0),
                    (0.03, 0.025, 0.004), material=lib.mat(f"pr{i}", (0.06, 0.04, 0.025)))
    lib.camera((0.3, -0.45, 0.04), (0.0, 0.03, 0.05), lens=60, fstop=2.0)


def s13_axt_boden():
    """The farmer has dropped the axe; only his long shadow reaches into the frame."""
    env_farm(cam_xy=(0.5, -0.6), straw=120, sun_from=(0.6, -7.0, 1.6), sky_rot=180, sun_energy=4.5)
    steel = lib.mat("steel", (0.35, 0.35, 0.37), rough=0.3, metallic=1.0)
    handle = lib.wood_mat("handle", (0.3, 0.18, 0.08), (0.5, 0.32, 0.16))
    lib.capsule("handle", (-0.35, 0.25, 0.02), (0.3, 0.1, 0.02), 0.018, handle)
    lib.obj_add("cube", "blade", (0.35, 0.09, 0.03), (0.06, 0.12, 0.012), rot=(0, 0, R(-12)), material=steel, smooth=False)
    fm = lib.mat("feather", (0.95, 0.93, 0.88), rough=0.7, sss=0.2)
    for i in range(5):
        lib.obj_add("uv_sphere", f"fe{i}", (random.uniform(-0.4, 0.4), random.uniform(0.0, 0.6), 0.004),
                    (0.04, 0.012, 0.002), rot=(0, 0, random.uniform(0, 6.28)), material=fm)
    shadow_caster = lib.mat("sc", (0.05, 0.05, 0.05))
    lib.person("farmer", (0.0, -1.6, 0), shadow_caster, rot_z=R(90))
    lib.camera((0.5, -0.6, 0.35), (0.0, 0.35, 0.0), lens=30, fstop=4.0)


def s14_sonnenaufgang():
    lib.obj_add("plane", "ground", (0, 0, 0), (60, 60, 1), smooth=False, material=lib.mat("g", (0.04, 0.03, 0.02), rough=0.9))
    dark = lib.mat("barndark", (0.03, 0.015, 0.012), rough=0.8)
    lib.obj_add("cube", "barn", (0, 12, 2.2), (3.2, 2.5, 2.2), material=dark, smooth=False)
    lib.obj_add("cylinder", "roof", (0, 12, 4.4), (1.9, 1.9, 3.4), rot=(R(90), 0, R(90)), material=dark, smooth=False, vertices=3)
    for i in range(10):
        lib.obj_add("cube", f"post{i}", (-6 + i * 1.3, 6, 0.6), (0.05, 0.05, 0.6), material=dark, smooth=False)
    lib.obj_add("cube", "rail", (0, 6, 0.9), (7, 0.03, 0.04), material=dark, smooth=False)
    lib.sky(strength=1.0, sun_elev=1.5, sun_rot=8)
    lib.camera_only_sky(1.0, 0.05)
    lib.sun(energy=3.0, color=(1.0, 0.55, 0.3), from_pos=(1.5, 30.0, 1.0))
    lib.camera((-1.5, -6, 1.0), (0.5, 12, 3.4), lens=35, fstop=8)


def s15_huehner_picken():
    env_farm(cam_xy=(0.6, -0.9), straw=60, sun_from=(-2.0, 8.0, 2.5), sun_elev=15)
    grains((0, 0.1), n=120, spread=0.35)
    hens(((-0.15, 0.05, 30), (0.25, 0.35, 200), (-0.35, 0.55, 120)), pecking=True)
    lib.camera((0.6, -0.9, 0.18), (0.0, 0.25, 0.15), lens=45, fstop=2.8)


def s16_mike_pickt():
    env_farm(cam_xy=(0.6, -0.9), straw=60, sun_from=(-2.0, 8.0, 2.5), sun_elev=15)
    grains((0, 0.1), n=120, spread=0.35)
    hens(((-0.45, 0.4, 30), (0.45, 0.55, 200)), pecking=True)
    m = lib.chicken("mike", rot_z=R(200), fluff_count=3000, **MIKE)
    m.rotation_euler = (0, R(24), R(200))
    lib.camera((0.5, -0.75, 0.2), (0.0, 0.05, 0.22), lens=55, fstop=2.0)


def s17_kiste():
    interior(window=True)
    crate((0, 0.8, 0))
    hay = lib.mat("hay", (0.6, 0.45, 0.18), rough=0.8)
    for i in range(80):
        lib.obj_add("cylinder", f"hay{i}", (random.uniform(-0.3, 0.3), 0.8 + random.uniform(-0.2, 0.2), 0.3 + random.uniform(0, 0.05)),
                    (0.002, 0.002, random.uniform(0.04, 0.08)), rot=(R(90), 0, random.uniform(0, 6.28)), material=hay, vertices=5)
    m = lib.chicken("mike", loc=(0, 0.85, 0.08), rot_z=R(200), fluff_count=2500, **MIKE)
    lib.camera((0.35, -0.6, 0.45), (0.0, 0.8, 0.3), lens=45, fstop=3.2)


def s18_milch_pipette():
    interior()
    table = lib.wood_mat("table", (0.25, 0.15, 0.08), (0.4, 0.26, 0.14))
    lib.obj_add("cube", "table", (0, 0.6, 0.72), (0.6, 0.5, 0.03), material=table, smooth=False)
    lib.obj_add("cylinder", "glass", (0, 0.6, 0.83), (0.045, 0.045, 0.08), material=lib.glass_mat("g"), vertices=48)
    lib.obj_add("cylinder", "milk", (0, 0.6, 0.8), (0.042, 0.042, 0.05), material=lib.mat("milk", (0.95, 0.95, 0.92), rough=0.2, sss=0.7), vertices=48)
    pipette((0.0, 0.6, 0.78), direction=(0.35, 0.0, 1.0), length=0.16)
    lib.camera((0.3, 0.1, 0.92), (0.0, 0.6, 0.85), lens=60, fstop=2.8)


def s19_tropfen():
    lib.plain_world((0.3, 0.25, 0.2), 0.4)
    lib.obj_add("plane", "bg", (0, 0.6, 0), (2, 2, 1), rot=(R(90), 0, 0), material=lib.wood_mat("bgw", (0.2, 0.12, 0.06), (0.32, 0.2, 0.1)), smooth=False)
    milk = pipette((0.0, 0.0, 0.2), direction=(0.15, 0.0, 1.0), length=0.16)
    lib.obj_add("uv_sphere", "drop", (0.0, 0.0, 0.192), (0.0055, 0.0055, 0.0065), material=milk)
    lib.area((0.3, -0.3, 0.4), (0, 0, 0.2), energy=6, size=0.4, color=(1.0, 0.92, 0.8))
    lib.area((-0.3, 0.2, 0.3), (0, 0, 0.2), energy=4, size=0.4, color=(0.8, 0.9, 1.0))
    lib.camera((0.03, -0.16, 0.205), (0.0, 0.0, 0.205), lens=100, fstop=2.8)


def s20_pipette_hals():
    env_farm(cam_xy=(0.4, -0.6), straw=60, sun_from=(-1.0, 8.0, 2.5), sun_elev=12)
    lib.chicken("mike", rot_z=0, fluff_count=3500, **MIKE)
    t = neck_axis()(1.0)
    pipette((t.x + 0.01, t.y, t.z + 0.05), direction=(0.25, -0.1, 1.0), length=0.16)
    lib.camera((t.x + 0.2, t.y - 0.5, t.z + 0.02), (t.x, t.y, t.z + 0.04), lens=70, fstop=2.8)


def s21_roentgen_tropfen():
    if PASS == "n":
        return s23_roentgen_schnitt()
    along, rot, off = xray_neck()
    lib.obj_add("uv_sphere", "drop", along(0.35) + off, (0.008, 0.008, 0.011), material=lib.glow_mat("dropg", (1.0, 1.0, 0.95), 12))
    neck_camera(along)


def s22_labor():
    interior(wall_color=((0.3, 0.32, 0.3), (0.42, 0.44, 0.4)), sun_from=(2, -2, 3))
    table = lib.mat("labtable", (0.06, 0.07, 0.06), rough=0.4)
    lib.obj_add("cube", "table", (0, 0.6, 0.72), (0.9, 0.5, 0.03), material=table, smooth=False)
    metal = lib.mat("scope", (0.05, 0.05, 0.05), rough=0.3, metallic=0.8)
    brass = lib.mat("brass", (0.7, 0.5, 0.2), rough=0.3, metallic=1.0)
    lib.obj_add("cube", "base", (-0.5, 0.8, 0.77), (0.08, 0.1, 0.02), material=metal, smooth=False)
    lib.capsule("arm", (-0.52, 0.85, 0.78), (-0.5, 0.82, 1.0), 0.02, metal)
    lib.capsule("tube", (-0.47, 0.75, 0.92), (-0.5, 0.72, 1.12), 0.018, brass)
    paper = lib.mat("paper", (0.88, 0.86, 0.8), rough=0.9)
    for i in range(4):
        lib.obj_add("cube", f"pap{i}", (0.4 + i * 0.03, 0.5 - i * 0.04, 0.752 + i * 0.001), (0.1, 0.14, 0.0005), rot=(0, 0, R(random.uniform(-15, 15))), material=paper, smooth=False)
    for i in range(3):
        lib.obj_add("cylinder", f"jar{i}", (-0.75 + i * 0.12, 1.0, 0.83), (0.04, 0.04, 0.08), material=lib.glass_mat(f"j{i}", (0.8, 0.95, 0.9)), vertices=32)
    lib.chicken("mike", loc=(0.0, 0.6, 0.75), rot_z=R(200), fluff_count=2500, **MIKE)
    lib.obj_add("cube", "shelf", (0, 1.9, 1.4), (1.5, 0.1, 0.02), material=lib.wood_mat("shelf"), smooth=False)
    for i in range(10):
        lib.obj_add("cube", f"book{i}", (-1.2 + i * 0.25, 1.9, 1.52), (0.04, 0.09, 0.11), material=lib.mat(f"bk{i}", (random.uniform(0.1, 0.4), 0.08, 0.06)), smooth=False)
    lib.camera((0.55, -0.35, 0.95), (0.0, 0.65, 0.95), lens=35, fstop=3.2)


def s23_roentgen_schnitt():
    if PASS == "n":
        lib.chicken("mike", rot_z=0.0, fluff_count=3000, **MIKE)
        along = neck_axis()
        lib.sky(strength=0.35, sun_elev=20, sun_rot=300)
        lib.obj_add("plane", "table", (0, 0, 0), (3, 3, 1), smooth=False,
                    material=lib.wood_mat("labtable", (0.2, 0.12, 0.06), (0.35, 0.22, 0.12)))
        lib.area((0.6, -0.6, 1.0), (0.1, 0, 0.4), energy=60, size=1.0, color=(1.0, 0.95, 0.88))
        lib.area((-0.6, 0.5, 0.8), (0.1, 0, 0.4), energy=30, size=1.0, color=(0.8, 0.9, 1.0))
        neck_camera(along)
        return
    along, rot, off = xray_neck()
    neck_camera(along)


def s24_roentgen_hirnstamm():
    along, rot, off = xray_neck(extra={"stem": 45})
    neck_camera(along, dist=0.38, zl=0.75, lens=70)


def body_xray(pose_z=0.0):
    lib.chicken("mike", rot_z=pose_z, fluff=False, **MIKE)
    along = neck_axis()
    lib.xrayify("mike", lib.ghost_mat())
    lib.plain_world((0.005, 0.01, 0.03), 1.0)
    stem = along(0.78)
    lib.obj_add("uv_sphere", "stem", stem, (0.014, 0.014, 0.02), material=lib.glow_mat("stem", (1.0, 0.85, 0.4), 30))
    heart = Vector((0.07, 0, 0.27))
    lungL = Vector((0.0, 0.05, 0.3))
    lungR = Vector((0.0, -0.05, 0.3))
    if pose_z:
        rz = bpy.data.objects["mike"].matrix_world
        heart, lungL, lungR = rz @ heart, rz @ lungL, rz @ lungR
    lib.obj_add("uv_sphere", "heart", heart, (0.03, 0.025, 0.035), material=lib.glow_mat("heartg", (1.0, 0.15, 0.15), 8))
    for n, p in (("lungL", lungL), ("lungR", lungR)):
        lib.obj_add("uv_sphere", n, p, (0.05, 0.02, 0.04), material=lib.glow_mat(n + "g", (1.0, 0.5, 0.6), 2.5))
    imp = lib.glow_mat("impulse", (1.0, 0.85, 0.4), 15)
    return stem, heart, lungL, lungR, imp


def s25_impulse():
    stem, heart, lungL, lungR, imp = body_xray()
    for i, tgt in enumerate((heart, lungL, lungR)):
        mid = (stem + tgt) / 2 + Vector((0.03, 0, 0.02))
        lib.capsule(f"path{i}a", stem, mid, 0.003, imp)
        lib.capsule(f"path{i}b", mid, tgt, 0.003, imp)
        lib.obj_add("uv_sphere", f"pulse{i}", stem.lerp(tgt, 0.6), (0.009, 0.009, 0.009), material=lib.glow_mat(f"p{i}", (1, 1, 0.9), 30))
    lib.camera((0.15, -0.75, 0.32), (0.06, 0, 0.32), lens=60, fstop=8)


def s26_mike_laeuft_roentgen():
    stem, heart, lungL, lungR, imp = body_xray()
    for sy in (1, -1):
        foot = Vector((0.01, 0.06 * sy, 0.02))
        knee = Vector((0.0, 0.06 * sy, 0.17))
        lib.capsule(f"legpath{sy}a", stem, knee, 0.003, imp)
        lib.capsule(f"legpath{sy}b", knee, foot, 0.003, imp)
    for i, tgt in enumerate((heart, lungL, lungR)):
        lib.capsule(f"path{i}", stem, tgt, 0.0025, imp)
    lib.obj_add("plane", "floor", (0, 0, 0), (3, 3, 1), smooth=False, material=lib.ghost_mat("floorg", (0.2, 0.4, 0.8), 0.9))
    lib.camera((0.6, -0.95, 0.25), (0.0, 0.0, 0.25), lens=45, fstop=8)


def s27_zelt():
    stripes = bpy.data.materials.new("tent")
    stripes.use_nodes = True
    nt = stripes.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 6
    wave.wave_profile = "SAW"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.5, 0.05, 0.04, 1)
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (0.85, 0.8, 0.7, 1)
    nt.links.new(coord.outputs["Generated"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    lib.obj_add("cylinder", "tentwall", (0, 2, 2.0), (4, 4, 2.0), material=stripes, vertices=64, smooth=True)
    bpy.context.object.data.flip_normals() if False else None
    lib.obj_add("plane", "floor", (0, 0, 0), (6, 6, 1), smooth=False, material=lib.mat("saw", (0.2, 0.14, 0.08), rough=0.9))
    ped = lib.wood_mat("ped", (0.3, 0.05, 0.04), (0.45, 0.1, 0.06))
    lib.obj_add("cylinder", "pedestal", (0, 0.5, 0.35), (0.35, 0.35, 0.35), material=ped, vertices=48)
    lib.obj_add("cylinder", "pedtop", (0, 0.5, 0.71), (0.38, 0.38, 0.015), material=lib.mat("gold", (0.8, 0.6, 0.2), rough=0.3, metallic=1.0), vertices=48)
    lib.chicken("mike", loc=(0, 0.5, 0.72), rot_z=R(210), fluff_count=3000, **MIKE)
    curtain = lib.mat("curtain", (0.35, 0.03, 0.05), rough=0.7, sss=0.1)
    for sx in (-1, 1):
        lib.obj_add("cube", f"curt{sx}", (0.9 * sx, 0.2, 1.5), (0.45, 0.05, 1.5), material=curtain, smooth=False)
        bpy.context.object.modifiers.new("w", "WAVE").height = 0.06
    dark = lib.mat("crowd", (0.01, 0.01, 0.012), rough=0.9)
    for i in range(6):
        lib.obj_add("uv_sphere", f"head{i}", (-1.0 + i * 0.4, -1.1, 0.55 + random.uniform(-0.05, 0.05)), (0.11, 0.11, 0.13), material=dark)
        lib.obj_add("uv_sphere", f"sh{i}", (-1.0 + i * 0.4, -1.1, 0.3), (0.22, 0.14, 0.18), material=dark)
    lib.plain_world((0.01, 0.008, 0.008), 1.0)
    bpy.ops.object.light_add(type="SPOT", location=(0.4, -0.2, 3.0))
    sp = bpy.context.object
    sp.data.energy = 900
    sp.data.spot_size = R(25)
    sp.data.spot_blend = 0.3
    sp.data.color = (1.0, 0.92, 0.8)
    lib.look_at(sp, (0, 0.5, 0.9))
    lib.area((0, 1.5, 2.5), (0, 2.5, 1.5), energy=40, size=3, color=(1.0, 0.5, 0.3))
    lib.camera((0.3, -1.9, 1.1), (0.0, 0.5, 0.95), lens=40, fstop=2.8)


def s28_karte():
    paper = lib.noise_mat("mappaper", (0.72, 0.64, 0.48), (0.85, 0.79, 0.64), scale=4, bump=0.1)
    lib.obj_add("plane", "map", (0, 0, 0), (1.2, 0.8, 1), smooth=False, material=paper)
    # simplified outline of the contiguous USA (lon/lat, scaled), not to exact scale
    pts = [(-124.7, 48.4), (-123.0, 46.2), (-124.2, 42.0), (-120.4, 34.5), (-117.1, 32.5), (-114.7, 32.7), (-111.1, 31.3),
           (-108.2, 31.3), (-106.5, 31.8), (-103.0, 29.0), (-99.5, 26.5), (-97.4, 25.9), (-97.4, 27.8), (-94.0, 29.7),
           (-89.6, 29.3), (-88.0, 30.7), (-85.0, 29.7), (-82.7, 27.5), (-81.2, 25.2), (-80.0, 26.8), (-81.4, 30.7),
           (-75.5, 35.2), (-76.0, 37.0), (-74.0, 40.5), (-70.0, 41.6), (-70.6, 43.1), (-67.0, 44.8), (-69.2, 47.4),
           (-71.5, 45.0), (-75.0, 45.0), (-79.0, 43.3), (-83.0, 42.0), (-82.4, 45.3), (-84.5, 46.5), (-89.6, 48.0),
           (-95.2, 49.0), (-123.3, 49.0)]

    def mp(lon, lat):
        return ((lon + 96) * 0.022, (lat - 38) * 0.028)
    import bmesh
    me = bpy.data.meshes.new("usa")
    bm = bmesh.new()
    vs = [bm.verts.new((*mp(*p), 0.002)) for p in pts]
    bm.faces.new(vs)
    bm.to_mesh(me)
    usa = bpy.data.objects.new("usa", me)
    bpy.context.collection.objects.link(usa)
    usa.data.materials.append(lib.mat("land", (0.55, 0.45, 0.3), rough=0.9))
    sol = usa.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.002
    route = [(-108.6, 39.2), (-111.9, 40.8), (-112.1, 33.4), (-118.2, 33.8)]  # Fruita, Salt Lake City, Phoenix, Long Beach
    red = lib.mat("route", (0.7, 0.04, 0.03), rough=0.5)
    pin = lib.mat("pin", (0.75, 0.05, 0.04), rough=0.3)
    prev = None
    for lon, lat in route:
        x, y = mp(lon, lat)
        lib.capsule(f"pin{lon}", (x, y, 0.004), (x, y, 0.04), 0.002, lib.mat("pinmetal", (0.6, 0.6, 0.6), metallic=1.0))
        lib.obj_add("uv_sphere", f"pinh{lon}", (x, y, 0.045), (0.009, 0.009, 0.009), material=pin)
        if prev:
            lib.capsule(f"leg{lon}", (prev[0], prev[1], 0.006), (x, y, 0.006), 0.0025, red)
        prev = (x, y)
    lib.plain_world((0.3, 0.27, 0.22), 0.5)
    lib.area((0.4, -0.6, 1.2), (-0.2, 0.0, 0), energy=60, size=1.0, color=(1.0, 0.88, 0.7))
    lib.camera((-0.12, -0.75, 0.75), (-0.32, 0.05, 0.0), lens=50, fstop=5.6)


def s29_motel():
    exec(open(__file__.rsplit("/", 1)[0] + "/mike_s04_motel_body.py").read(), globals())


def s30_roentgen_block():
    if PASS == "n":
        return s23_roentgen_schnitt()
    along, rot, off = xray_neck(extra={"stem": 6})
    lib.obj_add("uv_sphere", "block", along(0.1) + off, (0.012, 0.012, 0.018), material=lib.glow_mat("blockg", (1.0, 0.08, 0.05), 20))
    neck_camera(along)


def s31_leere_kiste():
    lib.obj_add("plane", "floor", (0, 0, 0), (6, 6, 1), smooth=False, material=lib.wood_mat("floor", (0.12, 0.08, 0.05), (0.2, 0.14, 0.09)))
    lib.obj_add("cube", "wallback", (0, 2.0, 1.5), (4, 0.05, 1.5), material=lib.noise_mat("stucco", (0.2, 0.18, 0.15), (0.3, 0.27, 0.22), scale=30, bump=0.15), smooth=False)
    lib.plain_world((0.01, 0.015, 0.03), 1.0)
    crate((0, 0.8, 0))
    lib.area((1.2, 0.5, 1.8), (0, 0.8, 0.2), energy=25, size=0.6, color=(0.5, 0.6, 1.0))
    lib.area((-0.4, -0.6, 0.6), (0, 0.8, 0.2), energy=3, size=0.5, color=(1.0, 0.7, 0.45))
    lib.camera((0.35, -0.6, 0.45), (0.0, 0.8, 0.25), lens=45, fstop=3.2)


def s32_ortsschild():
    lib.obj_add("plane", "ground", (0, 0, 0), (60, 60, 1), smooth=False, material=lib.noise_mat("grass", (0.1, 0.16, 0.05), (0.22, 0.3, 0.1), scale=20, bump=0.3))
    lib.obj_add("plane", "road", (3, 0, 0.005), (1.8, 60, 1), smooth=False, material=lib.noise_mat("asphalt", (0.04, 0.04, 0.045), (0.1, 0.1, 0.11), scale=40, bump=0.2))
    green = lib.mat("signgreen", (0.02, 0.18, 0.08), rough=0.4)
    white = lib.mat("signwhite", (0.95, 0.95, 0.95), rough=0.3)
    pole = lib.mat("pole", (0.4, 0.4, 0.42), rough=0.3, metallic=1.0)
    for sx in (-0.55, 0.55):
        lib.obj_add("cylinder", f"pole{sx}", (sx, 0, 1.0), (0.03, 0.03, 1.0), material=pole, vertices=16)
    lib.obj_add("cube", "sign", (0, -0.03, 1.7), (0.8, 0.02, 0.32), material=green, smooth=False)
    lib.obj_add("cube", "border", (0, -0.025, 1.7), (0.82, 0.018, 0.34), material=white, smooth=False)
    lib.text("FRUITA", (0, -0.055, 1.72), (R(90), 0, 0), 0.26, white, extrude=0.002)
    tents = (lib.mat("tw", (0.9, 0.88, 0.85), rough=0.6), lib.mat("tr", (0.7, 0.1, 0.08), rough=0.6))
    for i in range(6):
        x = -3 + i * 1.6
        lib.obj_add("cube", f"tent{i}", (x, 12, 1.0), (0.7, 0.7, 1.0), material=tents[i % 2], smooth=False)
        lib.obj_add("cone", f"tentr{i}", (x, 12, 2.4), (1.0, 1.0, 0.5), material=tents[(i + 1) % 2], vertices=4)
    lib.sky(strength=0.6, sun_elev=35, sun_rot=300)
    lib.sun(energy=4.0, color=(1.0, 0.92, 0.8), from_pos=(-6.0, -4.0, 8.0))
    lib.camera((1.6, -4.0, 1.3), (0.0, 0.0, 1.65), lens=35, fstop=4.0)


def banner_and_street(cam, target, lens):
    lib.obj_add("plane", "street", (0, 0, 0), (40, 40, 1), smooth=False, material=lib.noise_mat("asphalt", (0.05, 0.05, 0.055), (0.12, 0.12, 0.13), scale=40, bump=0.2))
    brick = lib.noise_mat("brick", (0.3, 0.12, 0.07), (0.45, 0.2, 0.12), scale=12, bump=0.4)
    for sx in (-1, 1):
        for i in range(5):
            lib.obj_add("cube", f"bld{sx}{i}", (4.5 * sx, 3 + i * 5, 3 + (i % 2)), (1.5, 2.4, 3 + (i % 2)), material=brick, smooth=False)
    pole = lib.mat("pole", (0.2, 0.2, 0.2), metallic=1.0, rough=0.3)
    for sx in (-1, 1):
        lib.obj_add("cylinder", f"bpole{sx}", (2.6 * sx, 6, 2.5), (0.05, 0.05, 2.5), material=pole, vertices=16)
    cloth = lib.mat("banner", (0.95, 0.92, 0.82), rough=0.8)
    lib.obj_add("cube", "banner", (0, 6, 4.0), (2.4, 0.02, 0.7), material=cloth, smooth=False)
    ink = lib.mat("ink", (0.08, 0.04, 0.03), rough=0.8)
    red = lib.mat("bred", (0.65, 0.06, 0.04), rough=0.7)
    # own headless-chicken silhouette on the banner
    y = 5.975
    lib.obj_add("uv_sphere", "sil_body", (-1.2, y, 4.0), (0.42, 0.01, 0.3), material=ink)
    lib.obj_add("cylinder", "sil_neck", (-0.85, y, 4.33), (0.09, 0.01, 0.13), rot=(0, R(25), 0), material=ink, vertices=16)
    lib.obj_add("uv_sphere", "sil_tail", (-1.62, y, 4.28), (0.08, 0.01, 0.22), rot=(0, R(-25), 0), material=ink)
    for lx in (-1.25, -1.1):
        lib.obj_add("cube", f"sil_leg{lx}", (lx, y, 3.6), (0.02, 0.01, 0.12), material=ink, smooth=False)
    lib.text("MIKE", (0.55, y - 0.01, 4.12), (R(90), 0, 0), 0.62, red, extrude=0.003)
    lib.text("FESTIVAL", (0.55, y - 0.01, 3.62), (R(90), 0, 0), 0.3, ink, extrude=0.003)
    bulb = lib.glow_mat("bulb", (1.0, 0.8, 0.4), 12)
    for i in range(40):
        t = i / 39
        x = -2.6 + 5.2 * t
        lib.obj_add("uv_sphere", f"bulb{i}", (x, 6.3, 4.9 - 0.5 * math.sin(math.pi * t)), (0.03, 0.03, 0.04), material=bulb)
    colors = [(0.6, 0.1, 0.1), (0.1, 0.25, 0.5), (0.8, 0.6, 0.1), (0.15, 0.4, 0.2), (0.5, 0.3, 0.5)]
    for i in range(14):
        lib.person(f"p{i}", (random.uniform(-2.4, 2.4), random.uniform(7, 14), 0), lib.mat(f"pc{i}", colors[i % 5], rough=0.8),
                   height=random.uniform(1.55, 1.9), rot_z=random.uniform(0, 6.28), walk=random.uniform(0, 0.2))
    lib.sky(strength=0.5, sun_elev=12, sun_rot=350)
    lib.sun(energy=3.5, color=(1.0, 0.75, 0.5), from_pos=(-3.0, 20.0, 5.0))
    lib.area((0, 2.0, 3.0), (0, 6, 4), energy=300, size=3, color=(1.0, 0.9, 0.8))
    lib.camera(cam, target, lens=lens, fstop=4.0)


def s33_festival():
    banner_and_street((1.2, -3.0, 1.6), (0.0, 7.0, 3.0), 26)


def s34_banner():
    banner_and_street((0.2, 2.0, 1.2), (-0.5, 6.0, 3.9), 32)


setup()
globals()[SHOT]()
lib.render(OUT)
