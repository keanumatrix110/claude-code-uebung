"""Shared Blender helpers for the 3D story videos (procedural, no external assets)."""
import math
import bpy
from mathutils import Vector


def reset(engine="CYCLES", samples=48, res=(540, 960)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    sc.view_settings.exposure = -0.8
    return sc


def mat(name, color, rough=0.6, sss=0.0, emission=None, strength=0.0, metallic=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Alpha"].default_value = alpha
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def noise_mat(name, c1, c2, scale=8.0, rough=0.8, bump=0.3, detail=8.0):
    """Two-colour noise material with bump, for dirt, wood, stone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = detail
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    nt.links.new(tex.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def feather_mat(name, color, scale=45.0):
    """Body plumage: scale-like feather pattern via Voronoi, slight colour variation."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Subsurface Weight"].default_value = 0.08
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = scale
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(c * 0.72 for c in color), 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    nt.links.new(vor.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood_mat(name, c1=(0.25, 0.14, 0.07), c2=(0.45, 0.28, 0.15)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 18)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 3
    wave.inputs["Distortion"].default_value = 6
    wave.inputs["Detail"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    nt.links.new(wave.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def hair_mat(name, melanin=0.05, redness=0.3, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value = melanin
    h.inputs["Melanin Redness"].default_value = redness
    h.inputs["Roughness"].default_value = rough
    h.inputs["Radial Roughness"].default_value = 0.6
    out = nt.nodes["Material Output"]
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    return m


def obj_add(prim, name, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), material=None, smooth=True, subsurf=0, **kw):
    getattr(bpy.ops.mesh, f"primitive_{prim}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if smooth:
        bpy.ops.object.shade_smooth()
    if subsurf:
        mod = o.modifiers.new("sub", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
    if material:
        o.data.materials.append(material)
    return o


def add_fluff(o, material, count=2500, length=0.03, children=12, seed=0, clump=0.3, rough=0.004):
    """Feather fluff as hair particles on an object (scale is applied first so length is in metres)."""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    par = o.parent
    o.parent = None
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.parent = par
    o.data.materials.append(material)
    slot = len(o.data.materials)
    ps = o.modifiers.new("fluff", "PARTICLE_SYSTEM").particle_system
    s = ps.settings
    s.type = "HAIR"
    s.count = count
    s.use_advanced_hair = True
    s.material = slot
    s.child_type = "INTERPOLATED"
    s.rendered_child_count = children
    s.clump_factor = clump
    s.roughness_1 = rough
    s.roughness_endpoint = rough * 2
    s.root_radius = 0.0035
    s.tip_radius = 0.0008
    s.radius_scale = 0.35
    s.normal_factor = 1.0
    s.factor_random = 0.0  # >0 makes hair ~14x longer
    s.brownian_factor = 0.0
    s.use_close_tip = True
    ps.seed = seed
    s.hair_length = length  # must be set last, other settings reset it
    return ps


def chicken(name="chicken", loc=(0, 0, 0), rot_z=0.0, head=False, scale=1.0, plumage=(0.92, 0.88, 0.80),
            fluff=True, fluff_count=2500, melanin=0.12):
    """Stylised-realistic hen. Forward is +X. If head=False the neck ends in a clean feather tuft."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    feather = feather_mat(f"{name}_feather", plumage)
    hair = hair_mat(f"{name}_hair", melanin=melanin, redness=0.5, rough=0.45)
    leg = noise_mat(f"{name}_leg", (0.85, 0.3, 0.0), (0.95, 0.5, 0.02), scale=60, rough=0.45, bump=0.4)
    comb = mat(f"{name}_comb", (0.7, 0.04, 0.03), rough=0.4, sss=0.4)
    beak = mat(f"{name}_beak", (0.8, 0.6, 0.2), rough=0.35)
    eye = mat(f"{name}_eye", (0.02, 0.01, 0.0), rough=0.05)
    furry = []

    def part(o, fl=0):
        o.parent = root
        if fl:
            furry.append((o, fl))
        return o

    body = part(obj_add("uv_sphere", f"{name}_body", (0, 0, 0.27), (0.2, 0.14, 0.15), material=feather, subsurf=1), 1.0)
    for v in body.data.vertices:
        x, y, z = v.co
        if x > 0.3:
            v.co.z -= 0.15 * x
        if x < -0.3 and z > 0:
            v.co.z += 0.35 * (-x) * z
    neck_len = 0.085 if head else 0.065
    part(obj_add("cylinder", f"{name}_neck", (0.15, 0, 0.375 + neck_len / 2), (0.052, 0.047, neck_len),
                 rot=(0, math.radians(25 if not head else 22), 0), material=feather, subsurf=2, vertices=24), 0.3)
    if head:
        part(obj_add("uv_sphere", f"{name}_head", (0.2, 0, 0.51), (0.055, 0.045, 0.055), material=feather, subsurf=1))
        part(obj_add("cone", f"{name}_beak", (0.262, 0, 0.505), (0.016, 0.012, 0.028),
                     rot=(0, math.radians(100), 0), material=beak))
        part(obj_add("uv_sphere", f"{name}_comb", (0.195, 0, 0.57), (0.045, 0.011, 0.028), material=comb))
        part(obj_add("uv_sphere", f"{name}_wattle", (0.238, 0, 0.465), (0.014, 0.009, 0.022), material=comb))
        for sy in (1, -1):
            part(obj_add("uv_sphere", f"{name}_eye{sy}", (0.226, 0.036 * sy, 0.52), (0.008, 0.008, 0.008), material=eye))
    else:
        # clean, flat neck end exactly on top of the neck: feather collar
        a = math.radians(25)
        top = (0.15 + math.sin(a) * neck_len, 0, 0.375 + neck_len / 2 + math.cos(a) * neck_len)
        part(obj_add("cylinder", f"{name}_tuft", top, (0.05, 0.045, 0.008),
                     rot=(0, a, 0), material=feather, subsurf=2, vertices=24), 0.3)
    tailmat = mat(f"{name}_tailf", tuple(c * 0.85 for c in plumage), rough=0.6, sss=0.1)
    for i, a in enumerate((-36, -24, -12, 0, 12, 24, 36)):
        ln = 0.12 - abs(a) * 0.0012
        part(obj_add("uv_sphere", f"{name}_tail{i}", (-0.2 - 0.01 * math.cos(math.radians(a)), math.radians(a) * 0.09, 0.43),
                     (0.03, 0.006, ln), rot=(math.radians(a * 0.9), math.radians(-18), 0),
                     material=tailmat, subsurf=1))
    for sy in (1, -1):
        for k in range(4):  # layered wing feathers, crisp (no fluff)
            part(obj_add("uv_sphere", f"{name}_wing{sy}{k}", (-0.02 - k * 0.035, (0.112 + k * 0.004) * sy, 0.3 - k * 0.012),
                         (0.13 - k * 0.012, 0.012, 0.07 - k * 0.008),
                         rot=(math.radians(-6 * sy), math.radians(16 + k * 4), 0), material=tailmat, subsurf=1))
        part(obj_add("uv_sphere", f"{name}_thigh{sy}", (0.0, 0.06 * sy, 0.17), (0.05, 0.045, 0.06), material=feather), 0.15)
        part(obj_add("cylinder", f"{name}_shank{sy}", (0.01, 0.06 * sy, 0.09), (0.014, 0.014, 0.065),
                     material=leg, vertices=12))
        for k, ta in enumerate((-30, 0, 30, 180)):
            r = math.radians(ta)
            ln = 0.05 if ta != 180 else 0.025
            part(obj_add("cylinder", f"{name}_toe{sy}{k}",
                         (0.01 + math.cos(r) * ln / 2, 0.06 * sy + math.sin(r) * ln / 2, 0.008),
                         (0.007, 0.007, ln / 2), rot=(0, math.radians(90), r), material=leg, vertices=8))
    if fluff:
        for o, f in furry:
            ln = 0.02
            if "tuft" in o.name:
                ln = 0.05
            if "body" in o.name or "thigh" in o.name:
                ln, f = 0.014, f * 0.5
            add_fluff(o, hair, count=max(60, int(fluff_count * f)), length=ln,
                      clump=0.7 if "tuft" in o.name else 0.35)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (scale, scale, scale)
    return root


def sky(strength=1.0, sun_elev=8.0, sun_rot=60.0):
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    s = nt.nodes.new("ShaderNodeTexSky")
    s.sky_type = "MULTIPLE_SCATTERING"
    s.sun_elevation = math.radians(sun_elev)
    s.sun_rotation = math.radians(sun_rot)
    s.sun_disc = False  # direct light comes only from the sun lamp, so shadows have one direction
    nt.links.new(s.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = strength
    return w


def camera_only_sky(sky_world_strength=1.0, light_strength=0.05):
    """Sky stays bright for the camera but barely lights the scene (for silhouettes)."""
    w = bpy.context.scene.world
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = sky_world_strength
    dim = nt.nodes.new("ShaderNodeBackground")
    dim.inputs["Color"].default_value = (0.4, 0.3, 0.25, 1)
    dim.inputs["Strength"].default_value = light_strength
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(dim.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs["Surface"])


def plain_world(color=(0.02, 0.025, 0.04), strength=1.0):
    w = bpy.data.worlds.new("plain")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*color, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength
    return w


def sun(elev=8.0, rot=60.0, energy=4.0, color=(1.0, 0.8, 0.6), angle=2.0, from_pos=None):
    """Sun lamp. from_pos: a point the light comes from (it shines toward the origin)."""
    bpy.ops.object.light_add(type="SUN", location=from_pos or (0, 0, 10))
    l = bpy.context.object
    l.data.energy = energy
    l.data.color = color
    l.data.angle = math.radians(angle)
    if from_pos:
        look_at(l, (0, 0, 0))
    else:
        l.rotation_euler = (math.radians(90 - elev), 0, math.radians(rot + 90))
    return l


def area(loc, target, energy=300, size=2.0, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy = energy
    l.data.size = size
    l.data.color = color
    look_at(l, target)
    return l


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=50, fstop=2.8, focus=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lens
    c.data.sensor_width = 36
    look_at(c, target)
    c.data.dof.use_dof = True
    c.data.dof.aperture_fstop = fstop
    c.data.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = c
    return c


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def capsule(name, a, b, r, material):
    """Capsule (limb) between points a and b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = obj_add("cylinder", name, (a + b) / 2, (r, r, d.length / 2), material=material, vertices=16)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    for p in (a, b):
        obj_add("uv_sphere", name + "_j", p, (r, r, r), material=material)
    return o


def person(name, loc, material, height=1.75, rot_z=0.0, walk=0.0):
    """Simple standing/walking person, meant for silhouettes or out-of-focus backgrounds."""
    import math as _m
    x, y, z = loc
    s = height / 1.75
    c, si = _m.cos(rot_z), _m.sin(rot_z)

    def P(px, py, pz):
        return (x + (px * c - py * si) * s, y + (px * si + py * c) * s, z + pz * s)
    capsule(name + "_legL", P(-walk, 0.09, 0.05), P(0, 0.08, 0.9), 0.075 * s, material)
    capsule(name + "_legR", P(walk, -0.09, 0.05), P(0, -0.08, 0.9), 0.075 * s, material)
    t = obj_add("cylinder", name + "_torso", P(0, 0, 1.22), (0.14 * s, 0.2 * s, 0.33 * s), rot=(0, 0, rot_z),
                material=material, subsurf=1, vertices=24)
    obj_add("uv_sphere", name + "_head", P(0, 0, 1.66), (0.1 * s, 0.095 * s, 0.115 * s), material=material, subsurf=1)
    capsule(name + "_armL", P(0, 0.22, 1.48), P(walk * 0.6, 0.25, 0.85), 0.05 * s, material)
    capsule(name + "_armR", P(0, -0.22, 1.48), P(-walk * 0.6, -0.25, 0.85), 0.05 * s, material)
    return t


def text(body, loc, rot, size, material, extrude=0.005, align="CENTER", font_bold=True):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.align_x = align
    t.data.align_y = "CENTER"
    t.data.size = size
    t.data.extrude = extrude
    t.data.materials.append(material)
    return t


def glass_mat(name, color=(0.95, 0.97, 1.0), rough=0.02, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    return m


def glow_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def ghost_mat(name="ghost", color=(0.25, 0.6, 1.0), blend=0.35):
    """X-ray look: transparent with a glowing rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def xrayify(prefix, material):
    """Swap every mesh of a figure to the x-ray material and drop its feather particles."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(prefix):
            for mod in list(o.modifiers):
                if mod.type == "PARTICLE_SYSTEM":
                    o.modifiers.remove(mod)
            o.data.materials.clear()
            o.data.materials.append(material)
