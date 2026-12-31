"""Build the full 2.5D Tu'er Shen episode in Blender (29 shots, 107.6s, 5 rich 3D sets).
Sets:
  1. Celestial Moon Gate (X = 0)     -> s01..s04, s20..s22
  2. Qing Fujian Street & Manor (X = 45) -> s05..s11
  3. Qing Imperial Courtroom (X = 90)    -> s12..s15
  4. Underworld Hall of Yama (X = -45)   -> s16..s19
  5. Village Shrine & Taiwan Temple (X = -90) -> s23..s29

Run: blender -b --python build_scene.py   (writes tuer_shen.blend)
"""
import bpy, math, os, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')
CHR = os.path.join(HERE, 'chars')
FPS = 30
F = lambda t: int(round(t * FPS))

# 29 shots synced to voice.wav (words.json), cut 0.15s before each sentence start
SHOTS = [
    ('s01',   0.00,   4.65),  # In Chinese folklore, there is a unique deity.
    ('s02',   4.65,   8.33),  # He doesn't rule over war or storms.
    ('s03',   8.33,  11.75),  # He is the god of gay love.
    ('s04',  11.75,  15.87),  # Meet Tu'er Shen, the Rabbit God.
    ('s05',  15.87,  19.55),  # His story begins in Qing Dynasty Fujian.
    ('s06',  19.55,  24.77),  # A man named Hu Tianbao fell deeply in love.
    ('s07',  24.77,  29.39),  # The object of his desire? A handsome inspector.
    ('s08',  29.39,  33.85),  # Separated by status, he only watched from afar.
    ('s09',  33.85,  37.59),  # One day, longing overcame his fear.
    ('s10',  37.59,  40.47),  # He snuck to the manor to see him.
    ('s11',  40.47,  43.23),  # Guards caught him peeking through a wall.
    ('s12',  43.23,  46.77),  # Dragged before the court, he didn't lie.
    ('s13',  46.77,  50.51),  # Tianbao bravely confessed his true feelings.
    ('s14',  50.51,  54.67),  # Furious and humiliated, the inspector snapped.
    ('s15',  54.67,  57.81),  # He ordered Tianbao to be beaten to death.
    ('s16',  57.81,  61.29),  # In the underworld, judges mocked his death.
    ('s17',  61.29,  64.01),  # But the King of Hell saw the truth.
    ('s18',  64.01,  67.83),  # Tianbao had done no evil—he only loved.
    ('s19',  67.83,  72.43),  # Moved by his purity, the King made him a god.
    ('s20',  72.43,  76.11),  # He became Tu'er Shen, the Rabbit God.
    ('s21',  76.11,  79.35),  # Back then, "rabbit" was slang for gay men.
    ('s22',  79.35,  84.29),  # His duty: to protect and bless same-sex couples.
    ('s23',  84.29,  87.59),  # Later, he appeared in a villager's dream.
    ('s24',  87.59,  90.69),  # Touched, the locals built him a shrine.
    ('s25',  90.69,  93.59),  # Even after the empire banned his worship...
    ('s26',  93.59,  97.53),  # His legend survived for over 300 years.
    ('s27',  97.53, 100.91),  # Today, his temple still thrives in Taiwan.
    ('s28', 100.91, 103.93),  # Thousands visit to pray for true love.
    ('s29', 103.93, 107.60),  # Turning a tragedy into eternal hope.
]
SH = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(107.60)
rnd = random.Random(2026)

# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'CONSTANT'
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass

sc.render.resolution_x = 1080
sc.render.resolution_y = 1920
sc.render.resolution_percentage = int(os.environ.get('PCT', '67'))  # 720p upscale-friendly default for Iris Xe
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, END - 1
sc.frame_step = 2  # on-twos (15 fps -> FFmpeg doubles cleanly to 30 fps)
sc.eevee.taa_render_samples = 6
try:
    sc.eevee.use_shadows = True
except AttributeError:
    pass
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.0
sc.render.film_transparent = False

world = bpy.data.worlds.new('World')
sc.world = world
try:
    world.use_nodes = True
except Exception:
    pass
wn = world.node_tree.nodes
wn['Background'].inputs[0].default_value = (0.04, 0.035, 0.075, 1)
wn['Background'].inputs[1].default_value = 0.45

COL = sc.collection
NOLINE = bpy.data.collections.new('NOLINE')
COL.children.link(NOLINE)

# ---------------------------------------------------------------- material helpers
_mats = {}
def bsdf_mat(name, color, rough=0.82, metal=0.0, emit=None, emit_strength=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    _mats[name] = m
    return m

def emit_mat(name, color, strength=1.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    _mats[name] = m
    return m

def image_mat(name, path, strength=1.0, alpha=False, emissive=True):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    img = bpy.data.images.load(path, check_existing=True)
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Cubic'
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if emissive:
        sh = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(tx.outputs['Color'], sh.inputs['Color'])
        sh.inputs['Strength'].default_value = strength
    else:
        sh = nt.nodes.new('ShaderNodeBsdfPrincipled')
        nt.links.new(tx.outputs['Color'], sh.inputs['Base Color'])
        sh.inputs['Roughness'].default_value = 0.88
    if alpha:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tx.outputs['Alpha'], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(sh.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs[0])
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    else:
        nt.links.new(sh.outputs[0], o.inputs[0])
    _mats[name] = m
    return m

def proc_mat(name, kind, c1, c2, c3=(0.05, 0.04, 0.05), scale=1.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value = 0.86
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs[0])
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5.5
    nt.links.new(mp.outputs[0], noise.inputs[0])
    if kind in ('planks', 'bricks', 'tiles'):
        br = nt.nodes.new('ShaderNodeTexBrick')
        nt.links.new(mp.outputs[0], br.inputs[0])
        br.inputs['Color1'].default_value = (*c1, 1)
        br.inputs['Color2'].default_value = (*c2, 1)
        br.inputs['Mortar'].default_value = (*c3, 1)
        if kind == 'planks':
            br.inputs['Mortar Size'].default_value = 0.01
            br.inputs['Brick Width'].default_value = 1.6
            br.inputs['Row Height'].default_value = 0.18
        elif kind == 'tiles':
            br.inputs['Mortar Size'].default_value = 0.015
            br.inputs['Brick Width'].default_value = 0.45
            br.inputs['Row Height'].default_value = 0.45
        else:
            br.inputs['Mortar Size'].default_value = 0.012
            br.inputs['Brick Width'].default_value = 0.30
            br.inputs['Row Height'].default_value = 0.11
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 0.32
        nt.links.new(br.outputs['Color'], mx.inputs[6])
        nt.links.new(noise.outputs['Color'], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*c1, 1)
        ramp.color_ramp.elements[1].color = (*c2, 1)
        nt.links.new(noise.outputs['Fac'], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
        if kind == 'wood':
            noise.inputs['Scale'].default_value = 3.0
            noise.inputs['Detail'].default_value = 7
    _mats[name] = m
    return m

def beam_mat(name, color, strength=0.45, opacity=0.26):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = 0.55
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = opacity
    nt.links.new(inv.outputs[0], mul.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    bo = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], bo.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except AttributeError:
        m.blend_method = 'BLEND'
    return m

# ---------------------------------------------------------------- geometry helpers
def link(ob, noline=False):
    (NOLINE if noline else COL).objects.link(ob)
    return ob

def mesh_obj(name, verts, faces, mat=None, noline=False, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if uv:
        lay = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            lay.data[i].uv = uv[l.vertex_index]
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    return link(ob, noline)

def world_m(o):
    m = Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    return (world_m(o.parent) @ o.matrix_parent_inverse @ m) if o.parent else m

def set_parent(ob, par):
    ob.parent = par
    ob.matrix_parent_inverse = world_m(par).inverted()

def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.25
    link(e, True)
    return e

def box(name, size, loc, mat, rot=(0, 0, 0), noline=False, parent=None):
    sx, sy, sz = [s / 2 for s in size]
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    ob = mesh_obj(name, v, f, mat, noline)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        set_parent(ob, parent)
    return ob

def cyl(name, r, h, loc, mat, rot=(0, 0, 0), seg=18, r2=None, noline=False, parent=None):
    r2 = r if r2 is None else r2
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        v += [(math.cos(a) * r, math.sin(a) * r, -h / 2), (math.cos(a) * r2, math.sin(a) * r2, h / 2)]
    for i in range(seg):
        j = (i + 1) % seg
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f.append(tuple(2 * i for i in reversed(range(seg))))
    f.append(tuple(2 * i + 1 for i in range(seg)))
    ob = mesh_obj(name, v, f, mat, noline)
    ob.location = loc
    ob.rotation_euler = rot
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        set_parent(ob, parent)
    return ob

def sphere(name, r, loc, mat, noline=False, seg=12, parent=None):
    v, f = [], []
    rings = max(4, seg // 2)
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            v.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            f.append((a, b, b + seg, a + seg))
    ob = mesh_obj(name, v, f, mat, noline)
    ob.location = loc
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        set_parent(ob, parent)
    return ob

def plane(name, w, h, loc, mat, rot=(math.pi / 2, 0, 0), noline=True, parent=None):
    v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    ob = mesh_obj(name, v, [(0, 1, 2, 3)], mat, noline, uv={0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)})
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        set_parent(ob, parent)
    return ob

def light(name, kind, loc, energy, color, rot=(0, 0, 0), size=0.35, spot=None, parent=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size
    if kind == 'AREA':
        ld.size = size
    if spot:
        ld.spot_size = math.radians(spot)
        ld.spot_blend = 0.5
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, True)
    if parent:
        set_parent(ob, parent)
    return ob

# Keyframe helpers (Blender 5.x action layers compatible)
WANT = {}
LINEAR_IDS = set()
def key(datablock, path, frame, value, interp='CONSTANT', index=-1):
    if index >= 0:
        getattr(datablock, path)[index] = value
    else:
        setattr(datablock, path, value)
    datablock.keyframe_insert(path, frame=frame, index=index)
    WANT[(datablock.name, path, frame)] = interp

def all_fcurves(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action:
        return []
    act = ad.action
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []):
                out += list(cb.fcurves)
    if not out and hasattr(act, 'fcurves'):
        out = list(act.fcurves)
    return out

def fix_interpolation():
    pools = list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + [m.node_tree for m in bpy.data.materials if m.node_tree]
    n = 0
    for idb in pools:
        dflt = 'LINEAR' if idb.name in LINEAR_IDS else 'CONSTANT'
        for fc in all_fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = WANT.get((idb.name, fc.data_path, int(round(kp.co[0]))), dflt)
                n += 1
    print('interp set on', n, 'keys')

# ---------------------------------------------------------------- shared materials & reusable props
stone_m     = proc_mat('stone', 'tiles', (0.28, 0.27, 0.31), (0.22, 0.21, 0.25), (0.10, 0.09, 0.12), 1.0)
stone_dark  = proc_mat('stone_dark', 'tiles', (0.08, 0.10, 0.12), (0.05, 0.07, 0.09), (0.02, 0.03, 0.04), 1.0)
red_lacquer = bsdf_mat('red_lacquer', (0.58, 0.08, 0.08), 0.38)
gold_m      = bsdf_mat('gold', (0.85, 0.64, 0.18), 0.28, 0.72)
roof_m      = bsdf_mat('roof_tile', (0.13, 0.14, 0.19), 0.72)
wall_white  = proc_mat('wall_white', 'plaster', (0.78, 0.74, 0.67), (0.68, 0.63, 0.56))
wood_dark   = proc_mat('wood_dark', 'wood', (0.11, 0.06, 0.04), (0.20, 0.11, 0.07))
wood_warm   = proc_mat('wood_warm', 'wood', (0.28, 0.14, 0.08), (0.42, 0.22, 0.12))
brick_gray  = proc_mat('brick_gray', 'bricks', (0.34, 0.33, 0.36), (0.26, 0.25, 0.28), (0.15, 0.15, 0.17), 1.1)
lantern_red = emit_mat('lantern_red', (1.0, 0.28, 0.16), 4.5)
lantern_gld = emit_mat('lantern_gld', (1.0, 0.72, 0.30), 4.2)
flame_warm  = emit_mat('flame_warm', (1.0, 0.58, 0.18), 8.5)
flame_jade  = emit_mat('flame_jade', (0.28, 0.96, 0.78), 7.0)
petal_m     = emit_mat('petal', (1.0, 0.56, 0.72), 1.35)
spark_gold  = emit_mat('spark_gold', (1.0, 0.80, 0.32), 2.8)
smoke_m     = beam_mat('smoke', (0.94, 0.90, 0.96), strength=0.85, opacity=0.22)
bronze_m    = bsdf_mat('bronze', (0.28, 0.24, 0.16), 0.45, 0.65)
blossom_m   = bsdf_mat('blossom', (0.94, 0.58, 0.68), 0.7, emit=(0.8, 0.4, 0.5), emit_strength=0.18)

SWING_LANTERNS = []  # list of (pivot_empty, phase, amp_deg)
def make_lantern(name, top_loc, scale=1.0, mat=lantern_red, add_light=False, energy=90, color=(1.0, 0.48, 0.28), phase=0.0):
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.28 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.14 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.11 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.28 * scale), gold_m, parent=piv)
    sp = sphere(name + '_body', 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), mat, noline=True, parent=piv)
    sp.scale = (1.0, 1.0, 1.18)
    cyl(name + '_capB', 0.11 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.68 * scale), gold_m, parent=piv)
    cyl(name + '_tassel', 0.025 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.82 * scale), red_lacquer, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, color, size=0.25, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(5.0, 9.5)))
    return piv

def make_paifang(prefix, cx, cy, z0=0.0, width=4.6, height=4.0, plaque_tex=None):
    # Traditional Chinese red-and-gold ceremonial gate
    for sx in (-1, 1):
        px = cx + sx * (width / 2)
        box(f'{prefix}_base{sx}', (0.48, 0.48, 0.45), (px, cy, z0 + 0.225), stone_m)
        cyl(f'{prefix}_col{sx}', 0.16, height, (px, cy, z0 + height / 2), red_lacquer)
        cyl(f'{prefix}_ring{sx}', 0.19, 0.12, (px, cy, z0 + height - 0.35), gold_m)
    box(f'{prefix}_beam1', (width + 0.9, 0.30, 0.24), (cx, cy, z0 + height - 0.15), red_lacquer)
    box(f'{prefix}_beam2', (width + 0.6, 0.22, 0.18), (cx, cy, z0 + height - 0.62), gold_m)
    # Tiered curved-style roof eaves
    box(f'{prefix}_roof1', (width + 1.5, 1.05, 0.18), (cx, cy, z0 + height + 0.18), roof_m)
    box(f'{prefix}_roof2', (width + 0.7, 0.72, 0.22), (cx, cy, z0 + height + 0.46), roof_m)
    box(f'{prefix}_ridge', (width + 0.9, 0.16, 0.16), (cx, cy, z0 + height + 0.62), gold_m)
    for sx in (-1, 1):
        box(f'{prefix}_eave{sx}', (0.45, 1.05, 0.14), (cx + sx * (width / 2 + 0.85), cy, z0 + height + 0.30), roof_m, rot=(0, sx * math.radians(-22), 0))
    if plaque_tex:
        box(f'{prefix}_pfr', (1.72, 0.08, 0.62), (cx, cy - 0.16, z0 + height - 0.38), gold_m)
        plane(f'{prefix}_plq', 1.62, 0.56, (cx, cy - 0.21, z0 + height - 0.38), image_mat(prefix + '_pm', os.path.join(TEX, plaque_tex), 1.15))

def make_peach_tree(prefix, x, y, z=0.0, scale=1.0):
    cyl(f'{prefix}_tr', 0.16 * scale, 2.5 * scale, (x, y, z + 1.2 * scale), wood_dark, rot=(0.06, -0.10, 0), r2=0.11 * scale)
    cyl(f'{prefix}_br1', 0.08 * scale, 1.7 * scale, (x - 0.55 * scale, y, z + 2.35 * scale), wood_dark, rot=(0, math.radians(-50), 0))
    cyl(f'{prefix}_br2', 0.08 * scale, 1.6 * scale, (x + 0.52 * scale, y, z + 2.45 * scale), wood_dark, rot=(0, math.radians(48), 0))
    clusters = [
        (0.0, 0.0, 3.05, 0.92), (-0.85, -0.15, 2.75, 0.78), (0.82, 0.1, 2.85, 0.80),
        (-0.35, 0.3, 3.45, 0.68), (0.45, -0.25, 3.35, 0.66), (-1.2, 0.1, 2.45, 0.56), (1.15, -0.1, 2.55, 0.58)
    ]
    for i, (dx, dy, dz, r) in enumerate(clusters):
        sphere(f'{prefix}_bl{i}', r * scale, (x + dx * scale, y + dy * scale, z + dz * scale), blossom_m)

# ==============================================================================
# SET 1: CELESTIAL MOON GATE (X = 0)  — s01..s04, s20..s22
# ==============================================================================
CX = 0.0
box('cel_floor', (18, 22, 0.2), (CX, 4.0, -0.1), stone_m)
# Raised stone bridge & red-gold balustrades
box('cel_bridge', (4.4, 9.0, 0.18), (CX, 2.5, 0.09), stone_m)
for sx in (-1, 1):
    for py in (-1.0, 0.8, 2.6, 4.4, 6.2):
        box(f'cel_post{sx}_{py}', (0.20, 0.20, 0.85), (CX + sx * 2.1, py, 0.52), stone_m)
        sphere(f'cel_orb{sx}_{py}', 0.13, (CX + sx * 2.1, py, 1.02), gold_m)
    box(f'cel_rail{sx}', (0.12, 7.4, 0.10), (CX + sx * 2.1, 2.6, 0.78), red_lacquer)

make_paifang('cel_gate', CX, 6.2, z0=0.18, width=4.6, height=4.1)
make_lantern('cel_l1', (CX - 1.75, 5.95, 3.92), scale=0.95, add_light=True, energy=160, phase=0.2)
make_lantern('cel_l2', (CX + 1.75, 5.95, 3.92), scale=0.95, add_light=True, energy=160, phase=1.8)
make_lantern('cel_l3', (CX - 3.3, 4.0, 3.4), scale=0.82, mat=lantern_gld, add_light=True, energy=110, color=(1.0, 0.76, 0.36), phase=3.1)
make_lantern('cel_l4', (CX + 3.3, 4.0, 3.4), scale=0.82, mat=lantern_gld, add_light=True, energy=110, color=(1.0, 0.76, 0.36), phase=4.5)
make_peach_tree('cel_treeL', CX - 4.2, 5.6, 0.0, scale=1.05)
make_peach_tree('cel_treeR', CX + 4.3, 5.4, 0.0, scale=1.0)

# Dual backdrops: Moonlit sky (default) and Storm sky (s02 only)
sky_cel_moon  = plane('sky_cel_moon', 26, 17, (CX, 16.0, 6.2), image_mat('m_sky_moon', os.path.join(TEX, 'sky_moon.png'), 1.15))
sky_cel_storm = plane('sky_cel_storm', 26, 17, (CX, 15.8, 6.2), image_mat('m_sky_storm', os.path.join(TEX, 'sky_storm.png'), 1.35))

# Floating drifting cloud cut-outs in Celestial set
cloud_mat = image_mat('m_cloud', os.path.join(TEX, 'cloud_cutout.png'), 0.95, alpha=True)
CEL_CLOUDS = []
for i, (cx_, cy_, cz_, w_) in enumerate([(-3.5, 9.5, 3.4, 4.5), (3.8, 10.5, 4.4, 5.0), (-2.2, 11.8, 5.8, 5.6), (2.4, 8.8, 2.2, 3.8)]):
    ob = plane(f'cel_cloud{i}', w_, w_ * 0.4, (CX + cx_, cy_, cz_), cloud_mat)
    CEL_CLOUDS.append((ob, Vector(ob.location)))

# Celestial lights
L_cel_key   = light('L_cel_key',   'AREA',  (CX, -2.5, 4.2), 260, (1.0, 0.86, 0.72), rot=(math.radians(52), 0, 0), size=4.5)
L_cel_moon  = light('L_cel_moon',  'AREA',  (CX, 11.0, 6.5), 420, (1.0, 0.88, 0.68), rot=(math.radians(-62), 0, 0), size=5.0)
L_cel_storm = light('L_cel_storm', 'AREA',  (CX, 4.0, 8.0),    0, (0.65, 0.82, 1.0), rot=(0, 0, 0), size=8.0)
L_cel_pink  = light('L_cel_pink',  'POINT', (CX, 2.2, 2.2),  120, (1.0, 0.56, 0.72), size=1.0)

# Floating petals & golden sparkles (Celestial)
CEL_PARTS = []
for i in range(36):
    m = petal_m if i % 2 == 0 else spark_gold
    r = 0.026 if i % 2 == 0 else 0.016
    p = (CX + rnd.uniform(-3.6, 3.6), rnd.uniform(1.4, 7.2), rnd.uniform(0.3, 4.6))
    sp = sphere(f'cel_pt{i}', r, p, m, noline=True, seg=6)
    if i % 2 == 0:
        sp.scale = (1.5, 0.35, 0.85)
    CEL_PARTS.append((sp, Vector(p), rnd.uniform(0.5, 1.6), rnd.uniform(0, 6.28)))

# ==============================================================================
# SET 2: QING DYNASTY FUJIAN STREET & MANOR (X = 45)  — s05..s11
# ==============================================================================
FX = 45.0
box('fuj_ground', (24, 26, 0.2), (FX, 6.0, -0.1), stone_m)
plane('sky_fuj', 32, 20, (FX, 19.0, 7.5), image_mat('m_sky_fuj', os.path.join(TEX, 'sky_fujian.png'), 1.15))

# Left & right Qing-era Fujian houses (white plaster walls, dark curved-eave roofs)
def fuj_house(name, x, y, w, d, h):
    box(name + '_w', (w, d, h), (x, y, h / 2), wall_white)
    box(name + '_tr', (w + 0.1, d + 0.1, 0.22), (x, y, h), wood_dark)
    box(name + '_rf', (w + 0.85, d + 0.85, 0.25), (x, y, h + 0.28), roof_m)
    box(name + '_rd', (w + 0.4, 0.25, 0.28), (x, y, h + 0.52), roof_m)
    # Warm glowing paper window
    box(name + '_win', (0.75, 0.08, 0.95), (x, y - d / 2 - 0.02, h * 0.55), lantern_gld, noline=True)
    box(name + '_wfr', (0.85, 0.10, 1.05), (x, y - d / 2, h * 0.55), wood_dark)

fuj_house('fuj_hL1', FX - 4.4, 2.8, 3.2, 4.2, 3.6)
fuj_house('fuj_hL2', FX - 4.6, 8.2, 3.4, 4.4, 4.0)
fuj_house('fuj_hR1', FX + 4.4, 3.2, 3.2, 4.2, 3.8)
fuj_house('fuj_hR2', FX + 4.6, 8.6, 3.4, 4.4, 4.1)

# Inspector's Grand Manor Gate in background (y = 10.5)
make_paifang('manor_gate', FX, 10.5, z0=0.0, width=4.4, height=3.8)
box('manor_doorL', (1.1, 0.15, 2.6), (FX - 0.6, 10.6, 1.3), red_lacquer)
box('manor_doorR', (1.1, 0.15, 2.6), (FX + 0.6, 10.6, 1.3), red_lacquer)
for dx in (-0.9, -0.3, 0.3, 0.9):
    for dz in (0.7, 1.3, 1.9):
        sphere(f'stud_{dx}_{dz}', 0.04, (FX + dx, 10.51, dz), gold_m, noline=True, seg=6)

# Courtyard peeking wall (y = 5.4, with a clear gap/peep-hole around x = FX + 0.15, z = 1.25 for s10-s11!)
box('peek_wallL', (2.8, 0.32, 2.55), (FX - 1.65, 5.4, 1.275), brick_gray)
box('peek_wallR', (2.8, 0.32, 2.55), (FX + 1.85, 5.4, 1.275), brick_gray)
box('peek_wallB', (0.72, 0.32, 0.95), (FX + 0.10, 5.4, 0.475), brick_gray)
box('peek_wallT', (0.72, 0.32, 0.85), (FX + 0.10, 5.4, 2.125), brick_gray)
box('peek_cap',   (6.8, 0.55, 0.18), (FX + 0.10, 5.4, 2.64), roof_m)

make_peach_tree('fuj_tree', FX - 2.3, 7.6, 0.0, scale=1.05)
make_lantern('fuj_l1', (FX - 2.6, 2.8, 3.3), scale=0.85, add_light=True, energy=150, phase=0.5)
make_lantern('fuj_l2', (FX + 2.6, 3.2, 3.3), scale=0.85, add_light=True, energy=150, phase=2.0)
make_lantern('fuj_l3', (FX - 1.6, 10.2, 3.5), scale=0.95, add_light=True, energy=170, phase=3.7)
make_lantern('fuj_l4', (FX + 1.6, 10.2, 3.5), scale=0.95, add_light=True, energy=170, phase=5.1)
make_lantern('fuj_l5', (FX - 2.1, 5.0, 2.75), scale=0.72, add_light=True, energy=160, phase=1.2)
make_lantern('fuj_l6', (FX + 2.2, 5.0, 2.75), scale=0.72, add_light=True, energy=160, phase=4.1)

L_fuj_sun  = light('L_fuj_sun',  'AREA', (FX - 2.0, -3.5, 5.5), 260, (1.0, 0.84, 0.74), rot=(math.radians(52), 0, 0), size=6.0)
L_fuj_moon = light('L_fuj_moon', 'AREA', (FX + 3.0, 7.0, 6.8),  190, (0.55, 0.68, 1.0), rot=(math.radians(-30), 0, 0), size=6.0)

FUJ_PARTS = []
for i in range(28):
    p = (FX + rnd.uniform(-3.2, 3.2), rnd.uniform(1.6, 9.5), rnd.uniform(0.4, 4.2))
    sp = sphere(f'fuj_pt{i}', 0.025, p, petal_m, noline=True, seg=6)
    sp.scale = (1.5, 0.35, 0.85)
    FUJ_PARTS.append((sp, Vector(p), rnd.uniform(0.5, 1.3), rnd.uniform(0, 6.28)))

# ==============================================================================
# SET 3: QING IMPERIAL COURTROOM (X = 90)  — s12..s15
# ==============================================================================
QX = 90.0
box('crt_floor', (16, 18, 0.2), (QX, 4.0, -0.1), wood_dark)
box('crt_back',  (16, 0.3, 9.0), (QX, 10.2, 4.5), wood_dark)
box('crt_wallL', (0.3, 18, 9.0), (QX - 6.5, 4.0, 4.5), wood_dark)
box('crt_wallR', (0.3, 18, 9.0), (QX + 6.5, 4.0, 4.5), wood_dark)
box('crt_ceil',  (16, 18, 0.3), (QX, 4.0, 7.8), wood_dark)

# Dais (2-step platform) + Judge's magistrate table
box('crt_step1', (6.4, 4.4, 0.26), (QX, 7.6, 0.13), stone_m)
box('crt_step2', (5.4, 3.4, 0.28), (QX, 7.9, 0.40), red_lacquer)
box('crt_desk',  (3.4, 1.0, 1.05), (QX, 6.9, 1.06), wood_warm)
box('crt_cloth', (3.44, 0.08, 0.92), (QX, 6.38, 1.02), red_lacquer)
box('crt_goldb', (3.1, 0.09, 0.10), (QX, 6.36, 1.40), gold_m)
# Magistrate gavel block & bamboo tally holder
box('crt_gavel', (0.30, 0.10, 0.08), (QX - 0.6, 6.65, 1.62), wood_dark)
cyl('crt_tally', 0.10, 0.34, (QX + 0.85, 6.70, 1.75), red_lacquer)
# Screen & Imperial Court Plaque ("明鏡高懸")
box('crt_scr', (5.0, 0.18, 3.4), (QX, 9.4, 2.2), red_lacquer)
box('crt_pfr', (3.3, 0.10, 1.15), (QX, 9.25, 4.75), gold_m)
plane('crt_plq', 3.15, 1.05, (QX, 9.18, 4.75), image_mat('m_plq_crt', os.path.join(TEX, 'plaque_court.png'), 1.1))

# 4 Tall red lacquer pillars + 2 flaming braziers
for px in (-3.6, 3.6):
    for py in (2.2, 7.2):
        cyl(f'crt_col_{px}_{py}', 0.24, 7.6, (QX + px, py, 3.8), red_lacquer)
        box(f'crt_cb_{px}_{py}', (0.64, 0.64, 0.38), (QX + px, py, 0.19), stone_m)

CRT_FLAMES = []
for sx in (-1, 1):
    bx = QX + sx * 2.55
    cyl(f'crt_brz{sx}', 0.34, 0.85, (bx, 5.2, 0.425), bronze_m, r2=0.45)
    fl = sphere(f'crt_fl{sx}', 0.26, (bx, 5.2, 1.02), flame_warm, noline=True)
    fl.scale = (0.8, 0.8, 1.45)
    CRT_FLAMES.append((fl, Vector(fl.location)))

L_crt_key   = light('L_crt_key',   'AREA',  (QX, 1.5, 4.6), 210, (1.0, 0.78, 0.56), rot=(math.radians(42), 0, 0), size=4.0)
L_crt_fireL = light('L_crt_fireL', 'POINT', (QX - 2.55, 5.0, 1.45), 180, (1.0, 0.46, 0.18), size=0.35)
L_crt_fireR = light('L_crt_fireR', 'POINT', (QX + 2.55, 5.0, 1.45), 180, (1.0, 0.46, 0.18), size=0.35)
L_crt_rage  = light('L_crt_rage',  'AREA',  (QX, 6.2, 5.5), 0, (1.0, 0.12, 0.10), rot=(0, 0, 0), size=5.0)

# ==============================================================================
# SET 4: UNDERWORLD HALL OF YAMA (X = -45)  — s16..s19
# ==============================================================================
UX = -45.0
# Glowing jade soul river + black obsidian bridge & platform
box('uw_river',  (24, 24, 0.1), (UX, 6.0, -0.35), emit_mat('soul_river', (0.12, 0.58, 0.52), 1.4), noline=True)
box('uw_bridge', (3.6, 8.2, 0.36), (UX, 1.8, -0.18), stone_dark)
box('uw_hall',   (10.0, 8.0, 0.40), (UX, 8.8, -0.12), stone_dark)
plane('sky_uw', 30, 19, (UX, 18.0, 7.0), image_mat('m_sky_uw', os.path.join(TEX, 'sky_underworld.png'), 1.2))

# Yama's raised throne on tiered dark stone steps
box('uw_step1', (5.4, 3.6, 0.34), (UX, 9.2, 0.25), stone_dark)
box('uw_step2', (4.0, 2.5, 0.36), (UX, 9.5, 0.60), stone_dark)
box('uw_thrn',  (2.4, 0.9, 2.6),  (UX, 10.2, 2.0), red_lacquer)
box('uw_tgold', (2.6, 0.18, 0.24), (UX, 9.75, 3.35), gold_m)

# Obsidian pillars topped with ghostly jade soul flames
UW_FLAMES = []
for sx in (-1, 1):
    for py in (1.5, 5.2, 8.8):
        px = UX + sx * (2.2 if py < 4 else 3.4)
        box(f'uw_pil_{sx}_{py}', (0.55, 0.55, 2.6), (px, py, 1.3), stone_dark)
        fl = sphere(f'uw_fl_{sx}_{py}', 0.26, (px, py, 2.85), flame_jade, noline=True)
        fl.scale = (0.75, 0.75, 1.55)
        UW_FLAMES.append((fl, Vector(fl.location)))

# Divine golden ascension light beam (translucent shaft, hidden except s19)
ascend_beam_m = beam_mat('ascend_beam_m', (1.0, 0.85, 0.42), strength=1.25, opacity=0.28)
ascend_beam = cyl('ascend_beam', 1.35, 9.0, (UX, 4.5, 4.5), ascend_beam_m, r2=0.48, noline=True)
ascend_beam.visible_shadow = False

L_uw_jade = light('L_uw_jade', 'AREA',  (UX, 2.0, 4.2), 230, (0.28, 0.92, 0.78), rot=(math.radians(40), 0, 0), size=5.5)
L_uw_yama = light('L_uw_yama', 'SPOT',  (UX, 6.2, 5.6), 450, (1.0, 0.44, 0.24), rot=(math.radians(45), 0, 0), size=0.4, spot=48)
L_uw_gold = light('L_uw_gold', 'SPOT',  (UX, 4.2, 8.2),   0, (1.0, 0.84, 0.42), rot=(0, 0, 0), size=0.4, spot=36)

UW_WISPS = []
for i in range(30):
    p = (UX + rnd.uniform(-4.0, 4.0), rnd.uniform(-0.5, 10.0), rnd.uniform(0.3, 4.8))
    sp = sphere(f'uw_wisp{i}', rnd.uniform(0.035, 0.07), p, flame_jade, noline=True, seg=6)
    UW_WISPS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

# ==============================================================================
# SET 5: VILLAGE SHRINE & TAIWAN TEMPLE (X = -90)  — s23..s29
# ==============================================================================
TX = -90.0
box('tmp_floor', (22, 24, 0.2), (TX, 5.5, -0.1), stone_m)
plane('sky_tmp', 32, 20, (TX, 18.5, 7.6), image_mat('m_sky_tmp', os.path.join(TEX, 'sky_taiwan.png'), 1.18))

# Grand Temple Gate with "兔兒神廟 / TU'ER SHEN TEMPLE" plaque
make_paifang('tmp_gate', TX, 9.2, z0=0.0, width=5.2, height=4.2, plaque_tex='plaque_temple.png')
# Inner altar & bronze incense burner
box('tmp_altar', (3.4, 1.1, 1.05), (TX, 7.6, 0.525), red_lacquer)
box('tmp_atop',  (3.6, 1.25, 0.10), (TX, 7.6, 1.08), gold_m)
cyl('tmp_urn',   0.38, 0.58, (TX, 5.6, 0.36), bronze_m, r2=0.46)
cyl('tmp_urnL',  0.48, 0.08, (TX, 5.6, 0.68), gold_m)
for sx in (-1, 1):
    cyl(f'tmp_cnd{sx}', 0.06, 0.42, (TX + sx * 1.2, 7.45, 1.32), red_lacquer)
    sphere(f'tmp_cfl{sx}', 0.07, (TX + sx * 1.2, 7.45, 1.58), flame_warm, noline=True)

# Festive rows of red lanterns flanking the temple courtyard
TMP_LANTERNS = []
for i, y_ in enumerate((1.5, 3.6, 5.8, 7.8)):
    for sx in (-1, 1):
        lp = make_lantern(f'tmp_l_{i}_{sx}', (TX + sx * 2.75, y_, 3.55), scale=0.88,
                          mat=lantern_red if (i + (1 if sx > 0 else 0)) % 2 == 0 else lantern_gld,
                          add_light=(i in (1, 3)), energy=140, phase=i * 1.1 + (0.7 if sx > 0 else 0.0))
        TMP_LANTERNS.append(lp)

make_peach_tree('tmp_treeL', TX - 4.8, 7.5, 0.0, scale=1.1)
make_peach_tree('tmp_treeR', TX + 4.8, 7.5, 0.0, scale=1.1)

# Imperial Ban Edict scroll prop (drops dramatically in s25, fades out in s26)
edict_piv = empty('EDICT', (TX, 3.8, 2.2))
plane('edict_paper', 1.45, 1.92, (TX, 3.8, 2.2), image_mat('m_edict', os.path.join(TEX, 'edict_ban.png'), 1.15), parent=edict_piv)
cyl('edict_rodT', 0.045, 1.65, (TX, 3.8, 3.16), gold_m, rot=(0, math.pi / 2, 0), parent=edict_piv)
cyl('edict_rodB', 0.045, 1.65, (TX, 3.8, 1.24), gold_m, rot=(0, math.pi / 2, 0), parent=edict_piv)

# Rising incense smoke puffs (wispy translucent ribbons) & golden wish sparkles
TMP_SMOKE = []
for i in range(14):
    p = (TX + rnd.uniform(-0.14, 0.14), 5.6 + rnd.uniform(-0.12, 0.12), 0.8 + i * 0.22)
    sp = sphere(f'tmp_smk{i}', rnd.uniform(0.045, 0.085), p, smoke_m, noline=True, seg=8)
    TMP_SMOKE.append((sp, Vector(p), i))

TMP_SPARKS = []
for i in range(30):
    p = (TX + rnd.uniform(-3.6, 3.6), rnd.uniform(1.5, 8.8), rnd.uniform(0.4, 4.8))
    sp = sphere(f'tmp_spk{i}', rnd.uniform(0.018, 0.032), p, spark_gold if i % 3 else petal_m, noline=True, seg=6)
    TMP_SPARKS.append((sp, Vector(p), rnd.uniform(0.5, 1.4), rnd.uniform(0, 6.28)))

L_tmp_key   = light('L_tmp_key',   'AREA',  (TX, -1.8, 4.6), 240, (1.0, 0.82, 0.62), rot=(math.radians(48), 0, 0), size=5.0)
L_tmp_altar = light('L_tmp_altar', 'POINT', (TX, 6.4, 2.4),  220, (1.0, 0.68, 0.36), size=0.6)
L_tmp_dream = light('L_tmp_dream', 'POINT', (TX, 3.0, 2.6),    0, (0.68, 0.82, 1.0), size=1.2)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (5 independent slots so multiple characters share shots!)
# ==============================================================================
ALL_CHARS = {
    'tuer_serene':       (1.20, 1.80),
    'tuer_bless':        (1.24, 1.86),
    'tuer_dream':        (1.22, 1.83),
    'tianbao_yearning':  (1.12, 1.68),
    'tianbao_afar':      (1.12, 1.68),
    'tianbao_sneak':     (1.12, 1.68),
    'tianbao_peek':      (1.12, 1.68),
    'tianbao_caught':    (1.14, 1.71),
    'tianbao_brave':     (1.14, 1.71),
    'tianbao_soul':      (1.14, 1.71),
    'tianbao_ascend':    (1.18, 1.77),
    'inspector_poised':  (1.18, 1.77),
    'inspector_furious': (1.22, 1.83),
    'guard_alert':       (1.16, 1.74),
    'judge_mock':        (1.18, 1.77),
    'yama_wise':         (1.36, 2.04),
    'yama_decree':       (1.38, 2.07),
    'villager_sleep':    (1.10, 1.65),
    'villager_awe':      (1.10, 1.65),
    'couple_blessed':    (1.56, 1.70),
    'rabbit_spirit':     (1.05, 1.05),
}

# Preload character image materials once
CHAR_MATS = {
    nm: image_mat('cmat_' + nm, os.path.join(CHR, nm + '.png'), 1.05, alpha=True)
    for nm in ALL_CHARS
}

# Soft oval contact shadow material
def make_shadow_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    gr = nt.nodes.new('ShaderNodeTexGradient')
    gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs[0])
    mp = nt.nodes.new('ShaderNodeMath')
    mp.operation = 'MULTIPLY'
    mp.inputs[1].default_value = 0.65
    nt.links.new(gr.outputs['Fac'], mp.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (0, 0, 0, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    so = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(mp.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], so.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except AttributeError:
        m.blend_method = 'BLEND'
    return m

SHADOW_MAT = make_shadow_mat('contact_shadow')

class Actor:
    def __init__(self, slot_name, allowed_imgs):
        self.root = empty('ACT_' + slot_name, (0, 0, -50))
        self.planes = {}
        for nm in allowed_imgs:
            w, h = ALL_CHARS[nm]
            ob = mesh_obj(
                f'{slot_name}_{nm}',
                [(-w / 2, 0, -0.04), (w / 2, 0, -0.04), (w / 2, 0, h - 0.04), (-w / 2, 0, h - 0.04)],
                [(0, 1, 2, 3)], CHAR_MATS[nm], True,
                uv={0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)},
            )
            ob.parent = self.root
            ob.visible_shadow = False
            self.planes[nm] = ob
        self.shadow = mesh_obj(f'{slot_name}_sh', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], SHADOW_MAT, True)
        self.shadow.scale = (0.50, 0.22, 1)
        self.shadow.location = (0, 0, 0.008)
        self.shadow.parent = self.root
        self.shadow.visible_shadow = False

    def hide(self, f):
        for ob in self.planes.values():
            key(ob, 'hide_render', f, True)
        key(self.shadow, 'hide_render', f, True)

    def place(self, f, loc, img, scale=1.0, rot_z=0.0, shadow=True, interp='CONSTANT'):
        key(self.root, 'location', f, Vector(loc), interp)
        key(self.root, 'rotation_euler', f, Vector((0, 0, rot_z)), interp)
        key(self.root, 'scale', f, Vector((scale, scale, scale)), interp)
        for nm, ob in self.planes.items():
            key(ob, 'hide_render', f, nm != img)
        key(self.shadow, 'hide_render', f, not shadow)

    def breathe(self, a, b, base_loc, scale=1.0, rot_z=0.0, bob=0.035, sway_deg=1.6, period=26, drift=(0.0, 0.0, 0.0)):
        """Continuous living motion (breathing bob + gentle sway + optional drift) across the entire shot, including pauses."""
        step = max(6, period // 2)
        frames = list(range(a, b, step))
        if not frames or frames[-1] < b - 2:
            frames.append(b - 1)
        span = max(1, b - a)
        for idx, fr in enumerate(frames):
            k = (fr - a) / span
            sgn = 1.0 if idx % 2 == 1 else 0.0
            sw = math.radians(sway_deg) * (1.0 if idx % 4 == 1 else (-1.0 if idx % 4 == 3 else 0.0))
            pos = Vector((
                base_loc[0] + drift[0] * k,
                base_loc[1] + drift[1] * k,
                base_loc[2] + drift[2] * k + bob * sgn,
            ))
            sc_z = scale * (1.0 + 0.018 * sgn)
            sc_x = scale * (1.0 - 0.008 * sgn)
            key(self.root, 'location', fr, pos, 'BEZIER')
            key(self.root, 'scale', fr, Vector((sc_x, scale, sc_z)), 'BEZIER')
            key(self.root, 'rotation_euler', fr, Vector((0, sw, rot_z)), 'BEZIER')

A_MAIN = Actor('MAIN', [
    'tuer_serene', 'tuer_bless', 'tuer_dream',
    'tianbao_yearning', 'tianbao_afar', 'tianbao_sneak', 'tianbao_peek',
    'tianbao_caught', 'tianbao_brave', 'tianbao_soul', 'tianbao_ascend',
    'rabbit_spirit',
])
A_SEC  = Actor('SEC', [
    'inspector_poised', 'inspector_furious', 'yama_wise', 'yama_decree',
    'villager_sleep', 'villager_awe', 'couple_blessed', 'rabbit_spirit', 'tuer_serene',
])
A_EXT1 = Actor('EXT1', ['guard_alert', 'judge_mock', 'villager_awe', 'couple_blessed'])
A_EXT2 = Actor('EXT2', ['guard_alert', 'judge_mock', 'villager_awe'])
ALL_ACTORS = [A_MAIN, A_SEC, A_EXT1, A_EXT2]

# ---------------------------------------------------------------- load animation script
exec(open(os.path.join(HERE, 'tuer_anim.py'), encoding='utf-8').read())

# ---------------------------------------------------------------- Freestyle ink outlines
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 2.4
vl = sc.view_layers[0]
fs = vl.freestyle_settings
fs.crease_angle = math.radians(138)
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('lines')
ls.select_by_visibility = True
ls.select_by_edge_types = True
ls.select_by_collection = True
ls.collection = NOLINE
ls.collection_negation = 'EXCLUSIVE'
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = True
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new('outline')
ls.linestyle.color = (0.06, 0.04, 0.08)
ls.linestyle.thickness = 1.0
ls.linestyle.alpha = 1.0

fix_interpolation()
out_blend = os.path.join(HERE, 'tuer_shen.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
