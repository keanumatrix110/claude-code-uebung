"""Still 1 (0,0 s): Mike walks across the farmyard in morning light. Usage: python mike_s01_hof.py -- out.png [w h samples]"""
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
random.seed(3)

# ground: packed dirt with straw
ground = lib.obj_add("plane", "ground", (0, 0, 0), (12, 12, 1), smooth=False,
                     material=lib.noise_mat("dirt", (0.09, 0.06, 0.035), (0.3, 0.21, 0.12), scale=18, bump=0.8))
straw = lib.mat("straw", (0.55, 0.38, 0.14), rough=0.6, sss=0.1)
cam_xy = (0.95, -1.2)
n = 0
while n < 220:
    x, y = random.uniform(-2.5, 2.5), random.uniform(-1.5, 3.5)
    if (x - cam_xy[0]) ** 2 + (y - cam_xy[1]) ** 2 < 0.6 ** 2:
        continue
    ln = random.uniform(0.04, 0.12)
    lib.obj_add("cylinder", f"straw{n}", (x, y, 0.003), (0.0015, 0.0015, ln / 2),
                rot=(math.radians(90), 0, random.uniform(0, 6.28)), material=straw, vertices=6)
    n += 1

# hero: Mike, headless, mid-stride, facing camera-left
lib.chicken("mike", loc=(0, 0, 0), rot_z=math.radians(222), head=False, fluff_count=3000, plumage=(0.95, 0.93, 0.88), melanin=0.02)

# background hens with heads, out of focus
for i, (x, y, r) in enumerate(((-1.6, 1.4, 40), (-0.9, 2.3, 160), (0.6, 2.8, 250))):
    lib.chicken(f"hen{i}", loc=(x, y, 0), rot_z=math.radians(r), head=True,
                plumage=(0.55, 0.32, 0.15) if i % 2 else (0.9, 0.86, 0.78), fluff=False)

# wooden fence
wood = lib.wood_mat("fence")
for i in range(9):
    x = -4 + i * 1.0
    lib.obj_add("cube", f"post{i}", (x, 3.6, 0.55), (0.06, 0.06, 0.55), rot=(0, 0, random.uniform(-.05, .05)),
                material=wood, smooth=False)
for z in (0.45, 0.85):
    lib.obj_add("cube", f"rail{z}", (0, 3.55, z), (4.2, 0.03, 0.06), material=wood, smooth=False)

# barn far behind
red = lib.noise_mat("barnred", (0.28, 0.04, 0.03), (0.45, 0.09, 0.05), scale=3, bump=0.2)
barn = lib.obj_add("cube", "barn", (-5.5, 14, 2.2), (3.2, 2.5, 2.2), material=red, smooth=False)
barn.scale = (3.2, 2.5, 2.2)
roof = lib.obj_add("cylinder", "roof", (-5.5, 14, 4.4), (1.9, 1.9, 2.6), rot=(0, math.radians(90), 0),
                   material=lib.mat("roof", (0.12, 0.12, 0.13), rough=0.5), smooth=False, vertices=3)
lib.obj_add("cube", "door", (-5.5, 11.45, 1.2), (1.0, 0.05, 1.2), material=lib.wood_mat("door"), smooth=False)
# distant trees as soft blobs
for i in range(7):
    lib.obj_add("uv_sphere", f"tree{i}", (random.uniform(1, 9), random.uniform(10, 16), random.uniform(1.8, 3)),
                (random.uniform(1.2, 2), random.uniform(1.2, 2), random.uniform(1.5, 2.5)),
                material=lib.mat(f"leaf{i}", (0.08, 0.16 + i * 0.01, 0.05), rough=0.9))

# light: low warm morning sun from behind-right gives rim light, sky fills
lib.sky(strength=0.3, sun_elev=7, sun_rot=346)
lib.sun(energy=4.0, color=(1.0, 0.68, 0.4), from_pos=(-2.0, 8.0, 0.9))
lib.area((1.2, -1.0, 0.8), (0, 0, 0.3), energy=25, size=1.5, color=(1.0, 0.9, 0.8))

# camera at chicken eye height, slight low angle
lib.camera((0.95, -1.2, 0.16), (0.0, 0.0, 0.21), lens=50, fstop=2.0)
bpy.context.scene.cycles.blur_glossy = 1.0
lib.render(out)
