"""Still 2 (6,6 s): farmer raises the axe at the chopping block, backlit silhouette, low angle."""
import math
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bpy  # noqa: E402
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
w, h, smp = (int(args[1]), int(args[2]), int(args[3])) if len(args) > 3 else (540, 960, 48)
lib.reset(samples=smp, res=(w, h))
bpy.context.scene.view_settings.exposure = -0.3

dark = lib.mat("cloth", (0.01, 0.008, 0.006), rough=0.9)


def limb(name, a, b, r):
    """Capsule between points a and b."""
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    d = b - a
    o = lib.obj_add("cylinder", name, mid, (r, r, d.length / 2), material=dark, vertices=16)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    for p in (a, b):
        lib.obj_add("uv_sphere", name + "_j", p, (r, r, r), material=dark)
    return o


# farmer in side profile facing +X, wide stance, arms raised high, axe far back over the head
X = 0.0
limb("legL", (X - 0.32, 0.1, 0.05), (X - 0.06, 0.08, 0.9), 0.085)
limb("legR", (X + 0.34, -0.1, 0.05), (X + 0.08, -0.08, 0.9), 0.085)
torso = lib.obj_add("cylinder", "torso", (X - 0.02, 0, 1.22), (0.15, 0.2, 0.33), rot=(0, math.radians(-6), 0),
                    material=dark, subsurf=2, vertices=32)
torso.modifiers["sub"].levels = 1
limb("neckp", (X - 0.04, 0, 1.5), (X - 0.02, 0, 1.6), 0.05)
lib.obj_add("uv_sphere", "head", (X + 0.0, 0, 1.69), (0.1, 0.095, 0.115), material=dark, subsurf=1)
lib.obj_add("uv_sphere", "nose", (X + 0.1, 0, 1.68), (0.025, 0.02, 0.03), material=dark)
lib.obj_add("cylinder", "brim", (X + 0.0, 0, 1.77), (0.2, 0.2, 0.007), material=dark, vertices=32)
lib.obj_add("cylinder", "crown", (X + 0.0, 0, 1.83), (0.1, 0.1, 0.065), material=dark, vertices=32)
hands = (X - 0.2, 0, 2.38)
for s, y, el in (("L", 0.16, (X + 0.08, 0.2, 2.02)), ("R", -0.16, (X + 0.05, -0.2, 2.0))):
    limb("upper" + s, (X - 0.05, y, 1.5), el, 0.06)
    limb("fore" + s, el, hands, 0.05)
# axe: handle goes back over the head, blade at the end
limb("handle", (X - 0.15, 0, 2.38), (X - 0.72, 0, 2.3), 0.02)
steel = lib.mat("steel", (0.01, 0.01, 0.012), rough=0.35, metallic=1.0)
blade = lib.obj_add("cube", "blade", (X - 0.76, 0, 2.4), (0.05, 0.012, 0.13), rot=(0, math.radians(-8), 0),
                    material=steel, smooth=False)

# chopping block in the foreground, with an old cut mark
stump = lib.obj_add("cylinder", "stump", (1.05, -2.0, 0.22), (0.26, 0.26, 0.22),
                    material=lib.noise_mat("bark", (0.04, 0.025, 0.015), (0.14, 0.09, 0.05), scale=25, bump=1.0), vertices=48)
lib.obj_add("cube", "cut", (1.05, -2.0, 0.44), (0.18, 0.006, 0.02), rot=(0, 0, math.radians(30)),
            material=lib.mat("cutdark", (0.03, 0.02, 0.01)), smooth=False)

# ground and distant fence line as silhouettes
lib.obj_add("plane", "ground", (0, 0, 0), (30, 30, 1), smooth=False,
            material=lib.noise_mat("dirt", (0.06, 0.04, 0.025), (0.2, 0.14, 0.08), scale=10, bump=0.6))
for i in range(14):
    lib.obj_add("cube", f"post{i}", (-6 + i * 1.1, 7, 0.6), (0.05, 0.05, 0.6), material=dark, smooth=False)
lib.obj_add("cube", "rail", (0, 7, 0.9), (8, 0.03, 0.04), material=dark, smooth=False)

# backlight: low sun right behind the farmer, bright warm sky
lib.sky(strength=1.0, sun_elev=2, sun_rot=357)
lib.camera_only_sky(1.0, 0.04)
lib.sun(energy=5.0, color=(1.0, 0.6, 0.3), from_pos=(-0.6, 12.0, 1.4), angle=1.0)
lib.area((1.2, -3.4, 0.5), (1.05, -2.0, 0.4), energy=8, size=1.0, color=(1.0, 0.8, 0.6))

# low angle from the ground, looking up past the block
lib.camera((1.3, -4.4, 0.35), (0.05, 0.0, 1.25), lens=38, fstop=4.0, focus=4.5)
lib.render(out)
