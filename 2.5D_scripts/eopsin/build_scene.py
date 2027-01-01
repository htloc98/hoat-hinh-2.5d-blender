"""Build the full 2.5D Eopsin — Korean Deity of Wealth episode in Blender (28 shots, 104.35s, 5 rich 3D Korean sets).
Sets:
  1. Traditional Hanok Living Room / Maru Hall  (X = 0)   -> s01..s05, s16, s26..s28
  2. Family Granary (Gokgan) Storehouse         (X = 45)  -> s06, s10..s14, s18..s20
  3. Hanok Courtyard (Madang) & Gashin Shrines  (X = 90)  -> s08..s09, s15, s21
  4. Withered Courtyard & Barren Fields         (X = -45) -> s07, s17, s22..s23
  5. Moonlit Plum-Blossom Sanctuary             (X = -90) -> s24..s25

Run: blender -b --python build_scene.py   (writes eopsin.blend)
"""
import bpy, math, os, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
TEX  = os.path.join(HERE, 'tex')
CHR  = os.path.join(HERE, 'chars')
FPS  = 30
F    = lambda t: int(round(t * FPS))

# 28 shots synced to voice.wav (words.json), cut 0.15s before each sentence start
SHOTS = [
    ('s01',   0.00,   4.33),  # Imagine finding a black snake in your house.
    ('s02',   4.33,   7.77),  # Your first instinct is probably to run.
    ('s03',   7.77,  11.07),  # Or grab a broom and chase it out.
    ('s04',  11.07,  15.61),  # In Korean folklore, that's a massive mistake.
    ('s05',  15.61,  19.41),  # That snake might actually be a god.
    ('s06',  19.41,  23.39),  # Meet Eopsin, the Korean deity of wealth.
    ('s07',  23.39,  27.03),  # And kicking him out could ruin your life.
    ('s08',  27.03,  31.35),  # Eopsin is part of the Gashin, household gods.
    ('s09',  31.35,  34.51),  # While other gods guard the kitchen or gate...
    ('s10',  34.51,  38.61),  # Eopsin hides deep inside the family granary.
    ('s11',  38.61,  42.29),  # He protects the harvest and multiplies your fortune.
    ('s12',  42.29,  45.71),  # Sometimes he appears as a weasel or toad.
    ('s13',  45.71,  49.27),  # But his most famous form is a black snake.
    ('s14',  49.27,  53.09),  # Quietly coiling among the sacks of rice.
    ('s15',  53.09,  57.49),  # Ancient Koreans followed one strict, sacred rule.
    ('s16',  57.49,  61.41),  # Never harm, yell at, or chase the snake.
    ('s17',  61.41,  65.45),  # If you drive it away, your wealth leaves too.
    ('s18',  65.45,  69.49),  # Instead, families treated the reptile like royalty.
    ('s19',  69.49,  72.77),  # They left out bowls of rice and offerings.
    ('s20',  72.77,  76.39),  # They spoke softly and kept the storage clean.
    ('s21',  76.39,  79.75),  # A happy snake meant a prosperous home.
    ('s22',  79.75,  84.37),  # If Eopsin ever vanished, disaster soon followed.
    ('s23',  84.37,  87.71),  # Crops would fail, and money would disappear.
    ('s24',  87.71,  91.85),  # Even today, his legend carries a quiet lesson.
    ('s25',  91.85,  95.01),  # Good fortune doesn't always look glamorous.
    ('s26',  95.01,  98.15),  # Sometimes, it looks a little terrifying.
    ('s27',  98.15, 101.37),  # So if a black snake visits your home...
    ('s28', 101.37, 104.35),  # Maybe just say thank you, and let it stay.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(104.35)
rnd = random.Random(202701)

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
sc.render.resolution_percentage = int(os.environ.get('PCT', '67'))  # 720p crisp -> FFmpeg lanczos 1080p
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 0, END - 1
sc.frame_step = 2  # on-twos (15fps -> FFmpeg doubles cleanly to 30fps)
sc.eevee.taa_render_samples = 4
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
wn['Background'].inputs[0].default_value = (0.04, 0.042, 0.068, 1)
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
    noise.inputs['Scale'].default_value = 5.0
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
            br.inputs['Row Height'].default_value = 0.22
        elif kind == 'tiles':
            br.inputs['Mortar Size'].default_value = 0.015
            br.inputs['Brick Width'].default_value = 0.45
            br.inputs['Row Height'].default_value = 0.45
        else:
            br.inputs['Mortar Size'].default_value = 0.012
            br.inputs['Brick Width'].default_value = 0.34
            br.inputs['Row Height'].default_value = 0.14
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 0.30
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
            noise.inputs['Scale'].default_value = 3.2
            noise.inputs['Detail'].default_value = 7
    _mats[name] = m
    return m


def beam_mat(name, color, strength=0.72, opacity=0.30):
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


def cyl(name, r, h, loc, mat, rot=(0, 0, 0), seg=16, r2=None, noline=False, parent=None):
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
    ld.use_shadow = name in ('L_hk_key', 'L_gr_key', 'L_cy_key', 'L_br_key', 'L_mn_key')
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
    pools = (
        list(bpy.data.objects)
        + list(bpy.data.lights)
        + list(bpy.data.cameras)
        + [m.node_tree for m in bpy.data.materials if m.node_tree]
    )
    n = 0
    for idb in pools:
        dflt = 'LINEAR' if idb.name in LINEAR_IDS else 'CONSTANT'
        for fc in all_fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = WANT.get((idb.name, fc.data_path, int(round(kp.co[0]))), dflt)
                n += 1
    print('interp set on', n, 'keys')


# ---------------------------------------------------------------- shared Korean materials & props
maru_floor  = proc_mat('maru_floor',  'planks', (0.42, 0.27, 0.14), (0.30, 0.19, 0.09), (0.12, 0.07, 0.04), 1.0)
wood_pine   = proc_mat('wood_pine',   'wood',   (0.28, 0.16, 0.08), (0.18, 0.10, 0.05))
wood_dark   = proc_mat('wood_dark',   'wood',   (0.14, 0.09, 0.06), (0.08, 0.05, 0.03))
giwa_tile   = bsdf_mat('giwa_tile',   (0.16, 0.18, 0.22), 0.58, 0.08)   # Iconic Korean dark charcoal roof tile
wall_hanok  = proc_mat('wall_hanok',  'plaster',(0.84, 0.79, 0.69), (0.74, 0.69, 0.59))
stone_wall  = proc_mat('stone_wall',  'bricks', (0.36, 0.35, 0.34), (0.26, 0.25, 0.25), (0.14, 0.13, 0.13), 1.1)
stone_yard  = proc_mat('stone_yard',  'tiles',  (0.46, 0.43, 0.38), (0.38, 0.35, 0.30), (0.18, 0.16, 0.14), 0.9)
dry_earth   = proc_mat('dry_earth',   'rock',   (0.26, 0.22, 0.18), (0.15, 0.13, 0.11), scale=1.6)
straw_sack  = proc_mat('straw_sack',  'wood',   (0.72, 0.58, 0.32), (0.56, 0.42, 0.20), scale=2.4)
onggi_clay  = bsdf_mat('onggi_clay',  (0.22, 0.11, 0.06), 0.26, 0.06)   # Glossy dark-brown Korean earthenware
celadon_m   = bsdf_mat('celadon',     (0.44, 0.64, 0.56), 0.22, 0.08)   # Korean Goryeo celadon vase
red_silk    = bsdf_mat('red_silk',    (0.66, 0.11, 0.12), 0.48)
blue_silk   = bsdf_mat('blue_silk',   (0.14, 0.24, 0.54), 0.48)
gold_m      = bsdf_mat('gold',        (0.90, 0.68, 0.18), 0.26, 0.78)
pine_leaf   = bsdf_mat('pine_leaf',   (0.13, 0.30, 0.18), 0.74)
plum_pink   = bsdf_mat('plum_pink',   (0.92, 0.60, 0.70), 0.65, 0.0, emit=(0.98, 0.72, 0.80), emit_strength=0.25)
lantern_red = emit_mat('lantern_red', (1.0, 0.32, 0.18), 4.4)
lantern_blu = emit_mat('lantern_blu', (0.28, 0.54, 1.0), 3.6)
lantern_gld = emit_mat('lantern_gld', (1.0, 0.78, 0.32), 4.2)
candle_flm  = emit_mat('candle_flm',  (1.0, 0.62, 0.16), 8.5)
spark_gold  = emit_mat('spark_gold',  (1.0, 0.84, 0.34), 3.8)
spark_petal = emit_mat('spark_petal', (1.0, 0.78, 0.86), 2.4)
mist_cold   = beam_mat('mist_cold',   (0.64, 0.74, 0.88), strength=0.75, opacity=0.22)

hanji_mat = image_mat('m_hanji', os.path.join(TEX, 'hanji_lattice.png'), 0.92)
cloud_mat = image_mat('m_cloud', os.path.join(TEX, 'cloud_cutout.png'), 0.90, alpha=True)

SWING_LANTERNS = []
SWAY_TREES     = []
CANDLE_FLAMES  = []


def make_cheongsachorong(name, top_loc, scale=1.0, add_light=False, energy=115, phase=0.0):
    """Iconic Korean traditional red-and-blue silk lantern (cheongsachorong)."""
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.12 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.13 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.25 * scale), wood_dark, seg=10, noline=True, parent=piv)
    # Upper red silk half & lower blue silk half
    cyl(name + '_red', 0.16 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.38 * scale), lantern_red, seg=12, noline=True, parent=piv)
    cyl(name + '_blu', 0.16 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.60 * scale), lantern_blu, seg=12, noline=True, parent=piv)
    cyl(name + '_capB', 0.13 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.72 * scale), wood_dark, seg=10, noline=True, parent=piv)
    cyl(name + '_tas',  0.024 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.85 * scale), red_silk, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, (1.0, 0.72, 0.42), size=0.35, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(4.5, 8.5)))
    return piv


def make_rice_sack_3d(name, loc, scale=1.0, rot_z=0.0):
    """3D woven Korean straw rice sack (gamani) with crimson tie."""
    s = sphere(name + '_b', 0.42 * scale, (loc[0], loc[1], loc[2] + 0.36 * scale), straw_sack, seg=12)
    s.scale = (1.05, 0.88, 1.18)
    s.rotation_euler = (0, 0, rot_z)
    cyl(name + '_tie', 0.20 * scale, 0.07 * scale, (loc[0], loc[1], loc[2] + 0.82 * scale), red_silk, seg=10, noline=True)
    cyl(name + '_top', 0.18 * scale, 0.16 * scale, (loc[0], loc[1], loc[2] + 0.92 * scale), straw_sack, seg=10, r2=0.28 * scale, noline=True)
    return s


def make_onggi(name, loc, scale=1.0, fallen=False):
    """Glossy dark-brown Korean fermented-food earthenware jar (onggi)."""
    rot = (math.radians(86), 0, math.radians(28)) if fallen else (0, 0, 0)
    z_off = 0.28 * scale if fallen else 0.46 * scale
    b = sphere(name + '_jar', 0.34 * scale, (loc[0], loc[1], loc[2] + z_off), onggi_clay, seg=14)
    b.scale = (0.95, 0.95, 1.32)
    b.rotation_euler = rot
    if not fallen:
        cyl(name + '_lid', 0.24 * scale, 0.08 * scale, (loc[0], loc[1], loc[2] + 0.88 * scale), onggi_clay, seg=12, r2=0.26 * scale, noline=True)
    return b


def make_hanok_pavilion(prefix, cx, cy, z0=0.0, width=5.6, height=3.6, plaque_tex=None):
    """Authentic Korean Hanok structure with curved charcoal giwa roof, wooden maru porch & hanji doors."""
    # Raised stone foundation (gidan) & wooden porch (daecheong maru)
    box(f'{prefix}_gidan', (width + 1.2, 3.8, 0.42), (cx, cy, z0 + 0.21), stone_wall)
    box(f'{prefix}_maru',  (width + 0.8, 3.4, 0.14), (cx, cy - 0.15, z0 + 0.48), maru_floor)
    box(f'{prefix}_step',  (2.4, 0.65, 0.22), (cx, cy - 2.15, z0 + 0.11), stone_yard)
    # Back wall & glowing hanji lattice doors
    box(f'{prefix}_wall',  (width + 0.2, 0.26, height - 0.3), (cx, cy + 1.25, z0 + 0.55 + (height - 0.3) / 2), wall_hanok)
    for dx in (-1.35, 0.0, 1.35):
        plane(f'{prefix}_hj_{dx}', 1.15, 2.05, (cx + dx, cy + 1.10, z0 + 1.65), hanji_mat)
    # Dark pine pillars
    for sx in (-1, -0.42, 0.42, 1):
        px = cx + sx * (width / 2)
        cyl(f'{prefix}_col_{sx}', 0.14, height - 0.2, (px, cy - 1.35, z0 + 0.55 + (height - 0.2) / 2), wood_pine)
        box(f'{prefix}_cb_{sx}', (0.36, 0.36, 0.20), (px, cy - 1.35, z0 + 0.62), stone_yard)
    # Horizontal roof beam
    box(f'{prefix}_beam', (width + 0.9, 0.26, 0.26), (cx, cy - 1.35, z0 + height + 0.28), wood_dark)
    # Iconic curved dark-grey Korean Giwa tiled roof (cheoma)
    box(f'{prefix}_r1', (width + 2.0, 4.0, 0.24), (cx, cy, z0 + height + 0.55), giwa_tile)
    box(f'{prefix}_r2', (width + 0.7, 2.6, 0.32), (cx, cy, z0 + height + 0.96), giwa_tile)
    box(f'{prefix}_ridge', (width + 1.0, 0.22, 0.22), (cx, cy, z0 + height + 1.24), giwa_tile)
    for sx in (-1, 1):
        box(f'{prefix}_eave1_{sx}', (0.78, 4.0, 0.14), (cx + sx * (width / 2 + 1.25), cy, z0 + height + 0.74), giwa_tile, rot=(0, sx * math.radians(-24), 0))
        box(f'{prefix}_eave2_{sx}', (0.62, 2.6, 0.14), (cx + sx * (width / 2 + 0.52), cy, z0 + height + 1.12), giwa_tile, rot=(0, sx * math.radians(-26), 0))
    if plaque_tex:
        box(f'{prefix}_pfr', (2.15, 0.08, 0.74), (cx, cy - 1.48, z0 + height - 0.18), wood_dark)
        plane(f'{prefix}_plq', 2.02, 0.66, (cx, cy - 1.53, z0 + height - 0.18), image_mat(prefix + '_pm', os.path.join(TEX, plaque_tex), 1.15))


def make_plum_tree(prefix, x, y, z=0.0, scale=1.0, blossom=True, phase=0.0):
    """Twisted Korean plum blossom (maehwa) or pine tree with swaying crown."""
    cyl(f'{prefix}_tr1', 0.16 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), wood_dark, rot=(0.06, 0.14, 0), seg=10, r2=0.11 * scale, noline=True)
    tx, tz = x + 0.24 * scale, z + 1.80 * scale
    cyl(f'{prefix}_tr2', 0.11 * scale, 1.5 * scale, (tx - 0.14 * scale, y, tz + 0.65 * scale), wood_dark, rot=(-0.05, -0.22, 0), seg=10, r2=0.07 * scale, noline=True)
    crown = (tx - 0.22 * scale, y, tz + 1.32 * scale)
    piv = empty(f'{prefix}_cr', crown)
    fol_mat = plum_pink if blossom else pine_leaf
    for dx, dy, dz, r in [(-0.7, 0.1, 0.15, 0.62), (0.65, -0.1, 0.22, 0.58), (0.0, 0.15, 0.48, 0.68), (-0.35, -0.2, -0.1, 0.48)]:
        sp = sphere(f'{prefix}_f_{dx}', r * scale, (crown[0] + dx * scale, crown[1] + dy * scale, crown[2] + dz * scale), fol_mat, noline=True, seg=10, parent=piv)
        sp.scale = (1.25, 0.95, 0.72)
        sp.visible_shadow = False
    SWAY_TREES.append((piv, phase, rnd.uniform(2.5, 4.5)))
    return piv


# ==============================================================================
# SET 1: TRADITIONAL HANOK LIVING ROOM / MARU HALL  (X = 0)  s01..s05, s16, s26..s28
# ==============================================================================
HX = 0.0
sky_hk = plane('sky_hk', 24, 15, (HX, 12.5, 5.2), image_mat('m_sky_hk', os.path.join(TEX, 'sky_hanok_dusk.png'), 1.05))
box('hk_floor', (11.0, 10.0, 0.26), (HX, 0.5, -0.13), maru_floor)
box('hk_ceil',  (11.0, 9.5, 0.24),  (HX, 0.8, 4.85), wood_dark, noline=True)
# Left & right Hanok walls
box('hk_wallL', (0.28, 9.5, 4.9), (HX - 4.2, 0.8, 2.45), wall_hanok)
box('hk_wallR', (0.28, 9.5, 4.9), (HX + 4.2, 0.8, 2.45), wall_hanok)
# Back sliding Hanji lattice doors (center open slightly showing moonlit mountains!)
box('hk_backL', (2.3, 0.22, 4.8), (HX - 3.15, 4.2, 2.4), wall_hanok)
box('hk_backR', (2.3, 0.22, 4.8), (HX + 3.15, 4.2, 2.4), wall_hanok)
box('hk_lintel',(8.6, 0.30, 0.95),(HX, 4.2, 4.35), wood_pine)
box('hk_sill',  (8.6, 0.36, 0.28),(HX, 4.2, 0.14), wood_dark)
# Glowing Hanji sliding panels flanking moonlit opening
plane('hk_hanjiL', 1.65, 3.45, (HX - 2.35, 4.06, 2.02), hanji_mat)
plane('hk_hanjiR', 1.65, 3.45, (HX + 2.35, 4.06, 2.02), hanji_mat)
# Timber pillars framing the room
for px in (-4.0, -1.45, 1.45, 4.0):
    box(f'hk_pil_{px}', (0.24, 0.24, 4.8), (HX + px, 3.95, 2.4), wood_dark)
for py in (-1.2, 1.6):
    box(f'hk_beam_{py}', (8.6, 0.24, 0.26), (HX, py, 4.55), wood_dark, noline=True)

# Low Korean wooden tea table (soban) + Celadon vase on right side
box('hk_soban', (1.15, 0.72, 0.07), (HX + 2.25, 2.25, 0.42), wood_dark)
for lx in (-0.46, 0.46):
    for ly in (-0.26, 0.26):
        cyl(f'hk_sl_{lx}_{ly}', 0.035, 0.40, (HX + 2.25 + lx, 2.25 + ly, 0.20), wood_dark, noline=True)
cyl('hk_vase_b', 0.14, 0.48, (HX + 2.25, 2.25, 0.70), celadon_m, seg=14, r2=0.08)
cyl('hk_vase_n', 0.06, 0.16, (HX + 2.25, 2.25, 0.98), celadon_m, seg=12, r2=0.09, noline=True)
# Decorative wooden chest (bandaji) on left side
box('hk_chest', (1.35, 0.62, 0.88), (HX - 2.45, 2.65, 0.44), wood_pine)
box('hk_clasp', (0.24, 0.06, 0.24), (HX - 2.45, 2.33, 0.56), gold_m, noline=True)

# Hanging Cheongsachorong lanterns
make_cheongsachorong('hk_L1', (HX - 2.3, 1.6, 4.45), 0.78, add_light=True, energy=110, phase=0.4)
make_cheongsachorong('hk_L2', (HX + 2.3, 1.6, 4.45), 0.78, add_light=True, energy=110, phase=2.3)

# Divine sunbeam inside Set 1 (placed behind characters so ink stays crisp!)
hk_beam = cyl('hk_beam', 0.55, 7.5, (HX, 2.75, 3.3), beam_mat('m_hk_beam', (1.0, 0.86, 0.44), 0.90, 0.22), seg=18, r2=1.65, noline=True)
hk_beam.visible_shadow = False

HK_SPARKS = []
for i in range(18):
    p = (HX + rnd.uniform(-3.0, 3.0), rnd.uniform(-0.8, 3.2), rnd.uniform(0.3, 3.8))
    sp = sphere(f'hk_spk{i}', rnd.uniform(0.02, 0.04), p, spark_gold, noline=True, seg=6)
    HK_SPARKS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_hk_key  = light('L_hk_key',  'AREA',  (HX, -2.5, 4.2), 230, (1.0, 0.84, 0.62), rot=(math.radians(52), 0, 0), size=4.2)
L_hk_rim  = light('L_hk_rim',  'POINT', (HX,  5.5, 3.2), 220, (0.64, 0.78, 1.0), size=1.4)
L_hk_warn = light('L_hk_warn', 'POINT', (HX,  0.5, 2.8),   0, (1.0, 0.22, 0.14), size=0.8)  # Crimson warning pulse on s04!
L_hk_gold = light('L_hk_gold', 'SPOT',  (HX,  0.8, 5.2),   0, (1.0, 0.84, 0.38), rot=(0, 0, 0), size=0.45, spot=46)

# ==============================================================================
# SET 2: FAMILY GRANARY (GOKGAN) STOREHOUSE  (X = 45)  s06, s10..s14, s18..s20
# ==============================================================================
GX = 45.0
sky_gr = plane('sky_gr', 22, 14, (GX, 10.5, 4.8), image_mat('m_sky_gr', os.path.join(TEX, 'sky_granary_warm.png'), 1.05))
box('gr_floor', (12.0, 11.0, 0.26), (GX, 1.0, -0.13), maru_floor)
box('gr_ceil',  (12.0, 10.5, 0.26), (GX, 1.0, 5.15), wood_dark, noline=True)
box('gr_wallL', (0.30, 10.5, 5.2),  (GX - 4.4, 1.0, 2.6), wood_pine)
box('gr_wallR', (0.30, 10.5, 5.2),  (GX + 4.4, 1.0, 2.6), wood_pine)
box('gr_wallB', (9.2,  0.30, 5.2),  (GX, 5.2, 2.6), wood_pine)
# Exposed granary rafters & pillars
for px in (-4.1, -1.8, 1.8, 4.1):
    box(f'gr_pil_{px}', (0.26, 0.26, 5.1), (GX + px, 4.9, 2.55), wood_dark)
for py in (-1.0, 1.5, 3.8):
    box(f'gr_raft_{py}', (9.0, 0.24, 0.28), (GX, py, 4.82), wood_dark, noline=True)

# Sacred Eopsin granary signboard hanging on back wall
box('gr_pfr', (2.35, 0.10, 0.82), (GX, 4.98, 3.72), wood_dark)
plane('gr_plq', 2.22, 0.74, (GX, 4.91, 3.72), image_mat('gr_pm', os.path.join(TEX, 'plaque_eopsin.png'), 1.15))

# Stacked plump straw rice sacks (gamani) lining left, right & back of granary!
for idx, (sx, sy, sz, sc_, rz) in enumerate([
    (-3.0, 3.6, 0.0, 1.15, 0.2), (-2.1, 3.8, 0.0, 1.10, -0.15), (-2.55, 3.7, 0.82, 1.02, 0.1),
    ( 3.0, 3.6, 0.0, 1.15, -0.2), ( 2.1, 3.8, 0.0, 1.10, 0.18), ( 2.55, 3.7, 0.82, 1.02, -0.1),
    (-3.3, 1.8, 0.0, 1.05, 0.4), ( 3.3, 1.8, 0.0, 1.05, -0.35),
    (-0.9, 4.2, 0.0, 1.00, 0.12), ( 0.9, 4.2, 0.0, 1.00, -0.12),
]):
    make_rice_sack_3d(f'gr_sk{idx}', (GX + sx, sy, sz), sc_, rz)

# Glossy Korean Onggi earthenware jars
for idx, (ox, oy, osc) in enumerate([
    (-3.4, 0.2, 0.92), (-2.8, -0.4, 0.75), (3.4, 0.3, 0.94), (2.7, -0.3, 0.72),
]):
    make_onggi(f'gr_og{idx}', (GX + ox, oy, 0.0), osc)

# Low wooden offering table (soban) with glowing brass candles near center-front (y = -0.3)
box('gr_altar', (1.45, 0.65, 0.08), (GX, 2.35, 0.38), wood_dark)
for lx in (-0.56, 0.56):
    for ly in (-0.22, 0.22):
        cyl(f'gr_al_{lx}_{ly}', 0.035, 0.36, (GX + lx, 2.35 + ly, 0.18), wood_dark, noline=True)
# Brass rice bowl + twin offering candles
cyl('gr_bowl', 0.16, 0.12, (GX, 2.35, 0.48), gold_m, seg=14, r2=0.22, noline=True)
for sx in (-0.48, 0.48):
    cyl(f'gr_cdl_{sx}', 0.035, 0.22, (GX + sx, 2.35, 0.52), wall_hanok, seg=10, noline=True)
    fl = sphere(f'gr_flm_{sx}', 0.055, (GX + sx, 2.35, 0.68), candle_flm, noline=True, seg=8)
    fl.scale = (0.75, 0.75, 1.65)
    CANDLE_FLAMES.append((fl, Vector((GX + sx, 2.35, 0.68))))

# Hanging golden lanterns & divine fortune beam
make_cheongsachorong('gr_L1', (GX - 2.1, 1.5, 4.70), 0.76, add_light=True, energy=125, phase=1.1)
make_cheongsachorong('gr_L2', (GX + 2.1, 1.5, 4.70), 0.76, add_light=True, energy=125, phase=3.5)

gr_beam = cyl('gr_beam', 0.65, 7.8, (GX, 2.85, 3.6), beam_mat('m_gr_beam', (1.0, 0.84, 0.36), 0.88, 0.22), seg=18, r2=1.85, noline=True)
gr_beam.visible_shadow = False

GR_SPARKS = []
for i in range(24):
    p = (GX + rnd.uniform(-3.2, 3.2), rnd.uniform(-0.8, 3.8), rnd.uniform(0.3, 4.2))
    sp = sphere(f'gr_spk{i}', rnd.uniform(0.022, 0.045), p, spark_gold, noline=True, seg=6)
    GR_SPARKS.append((sp, Vector(p), rnd.uniform(0.7, 1.8), rnd.uniform(0, 6.28)))

L_gr_key  = light('L_gr_key',  'AREA',  (GX, -2.5, 4.3), 260, (1.0, 0.86, 0.56), rot=(math.radians(52), 0, 0), size=4.6)
L_gr_gold = light('L_gr_gold', 'SPOT',  (GX,  1.2, 5.4), 380, (1.0, 0.82, 0.34), rot=(0, 0, 0), size=0.45, spot=48)
L_gr_fill = light('L_gr_fill', 'POINT', (GX,  2.4, 1.8), 110, (1.0, 0.74, 0.38), size=0.8)

# ==============================================================================
# SET 3: HANOK COURTYARD (MADANG) & GASHIN SHRINES  (X = 90)  s08..s09, s15, s21
# ==============================================================================
CX = 90.0
sky_cy_dusk = plane('sky_cy_dusk', 30, 18, (CX, 16.0, 6.6), image_mat('m_sky_cy_d', os.path.join(TEX, 'sky_courtyard_dusk.png'), 1.05))
sky_cy_gold = plane('sky_cy_gold', 30, 18, (CX, 15.8, 6.6), image_mat('m_sky_cy_g', os.path.join(TEX, 'sky_courtyard_gold.png'), 1.12))

box('cy_yard', (20.0, 18.0, 0.30), (CX, 2.0, -0.15), stone_yard)
# Traditional Korean stone-and-tile courtyard wall (damjang) in background
box('cy_wallL', (5.0, 0.45, 2.1), (CX - 5.8, 7.6, 1.05), stone_wall)
box('cy_wallR', (5.0, 0.45, 2.1), (CX + 5.8, 7.6, 1.05), stone_wall)
box('cy_wcapL', (5.3, 0.72, 0.20), (CX - 5.8, 7.6, 2.20), giwa_tile)
box('cy_wcapR', (5.3, 0.72, 0.20), (CX + 5.8, 7.6, 2.20), giwa_tile)

# Main Hanok Pavilion in center-back
make_hanok_pavilion('cy_main', CX, 5.6, z0=0.0, width=6.2, height=3.6, plaque_tex='plaque_eopsin.png')

# Side wing lanterns & abundant courtyard rice sacks + onggi terrace (jangdokdae)
make_cheongsachorong('cy_L1', (CX - 2.4, 4.0, 3.65), 0.85, add_light=True, energy=140, phase=0.2)
make_cheongsachorong('cy_L2', (CX + 2.4, 4.0, 3.65), 0.85, add_light=True, energy=140, phase=2.0)
for idx, (ox, oy, osc) in enumerate([(-4.0, 3.2, 0.88), (-3.3, 2.6, 0.72), (-4.4, 2.2, 0.78)]):
    make_onggi(f'cy_og{idx}', (CX + ox, oy, 0.0), osc)
for idx, (sx, sy, sc_) in enumerate([(3.6, 3.2, 1.05), (4.3, 2.6, 0.96), (3.9, 2.9, 0.92)]):
    make_rice_sack_3d(f'cy_sk{idx}', (CX + sx, sy, 0.0 if idx < 2 else 0.78), sc_)

# Korean trees framing the courtyard
make_plum_tree('cy_tL', CX - 4.8, 4.8, 0.0, scale=1.08, blossom=True, phase=0.7)
make_plum_tree('cy_tR', CX + 4.8, 4.6, 0.0, scale=1.05, blossom=False, phase=2.4)

CY_CLOUDS = []
for i, (dx, dy, dz, cw, ch) in enumerate([(-5.2, 12.2, 6.8, 5.5, 2.1), (4.8, 12.8, 7.6, 6.0, 2.2)]):
    ob = plane(f'cy_cld{i}', cw, ch, (CX + dx, dy, dz), cloud_mat)
    CY_CLOUDS.append((ob, Vector((CX + dx, dy, dz))))

CY_SPARKS = []
for i in range(20):
    p = (CX + rnd.uniform(-4.0, 4.0), rnd.uniform(-0.5, 4.5), rnd.uniform(0.4, 4.5))
    sp = sphere(f'cy_spk{i}', rnd.uniform(0.025, 0.048), p, spark_gold, noline=True, seg=6)
    CY_SPARKS.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_cy_key  = light('L_cy_key',  'AREA', (CX - 1.2, -3.2, 5.2), 280, (1.0, 0.88, 0.68), rot=(math.radians(52), 0, 0), size=5.5)
L_cy_rim  = light('L_cy_rim',  'AREA', (CX,  9.0, 5.5), 240, (1.0, 0.74, 0.42), rot=(math.radians(-62), 0, 0), size=7.0)

# ==============================================================================
# SET 4: WITHERED COURTYARD & BARREN FIELDS  (X = -45)  s07, s17, s22..s23
# ==============================================================================
BX = -45.0
sky_br = plane('sky_br', 30, 18, (BX, 16.0, 6.4), image_mat('m_sky_br', os.path.join(TEX, 'sky_barren_storm.png'), 1.0))
box('br_ground', (22.0, 18.0, 0.30), (BX, 2.0, -0.15), dry_earth)

# Gloomy abandoned granary wooden gate & broken courtyard wall
box('br_wallL', (4.5, 0.45, 2.0), (BX - 4.4, 5.2, 1.0), stone_wall)
box('br_wallR', (4.5, 0.45, 2.0), (BX + 4.4, 5.2, 1.0), stone_wall)
box('br_postL', (0.28, 0.28, 3.2), (BX - 1.85, 5.2, 1.6), wood_dark)
box('br_postR', (0.28, 0.28, 3.2), (BX + 1.85, 5.2, 1.6), wood_dark)
box('br_gbeam', (4.4, 0.32, 0.32), (BX, 5.2, 3.18), wood_dark)
box('br_groof', (5.0, 1.55, 0.24), (BX, 5.2, 3.55), giwa_tile)
# Half-open creaking dark gate doors
box('br_doorL', (1.5, 0.12, 2.7), (BX - 1.25, 4.75, 1.35), wood_dark, rot=(0, 0, math.radians(-38)))
box('br_doorR', (1.5, 0.12, 2.7), (BX + 1.25, 4.75, 1.35), wood_dark, rot=(0, 0, math.radians(32)))

# Fallen empty onggi jars & barren dead twisted branches
make_onggi('br_og1', (BX - 2.6, 1.4, 0.0), 0.90, fallen=True)
make_onggi('br_og2', (BX + 2.8, 2.1, 0.0), 0.82, fallen=True)
for sx, lean in [(-4.2, 0.22), (4.3, -0.25)]:
    cyl(f'br_dead_{sx}', 0.15, 3.4, (BX + sx, 4.2, 1.6), wood_dark, rot=(0.08, lean, 0), seg=8, r2=0.05)
    cyl(f'br_br1_{sx}',  0.07, 1.6, (BX + sx - lean * 2.4, 4.2, 2.7), wood_dark, rot=(0.1, -lean * 2.2, 0), seg=6, r2=0.02, noline=True)

# Drifting low moody dark-slate mist planes across barren ground
fog_br_mat = image_mat('m_fog_br', os.path.join(TEX, 'cloud_cutout.png'), 0.24, alpha=True)
BR_MIST = []
for i in range(5):
    p = (BX + rnd.uniform(-3.6, 3.6), rnd.uniform(3.2, 4.8), rnd.uniform(0.32, 0.62))
    ob = plane(f'br_mst{i}', rnd.uniform(3.6, 5.2), rnd.uniform(0.85, 1.25), p, fog_br_mat)
    ob.visible_shadow = False
    BR_MIST.append((ob, Vector(p), rnd.uniform(0.4, 0.9), rnd.uniform(0, 6.28)))

L_br_key = light('L_br_key', 'AREA', (BX, -3.0, 5.2), 185, (0.68, 0.78, 0.96), rot=(math.radians(52), 0, 0), size=5.5)
L_br_rim = light('L_br_rim', 'AREA', (BX,  9.0, 4.6), 140, (0.56, 0.68, 0.92), rot=(math.radians(-62), 0, 0), size=6.5)

# ==============================================================================
# SET 5: MOONLIT PLUM-BLOSSOM SANCTUARY  (X = -90)  s24..s25
# ==============================================================================
MX = -90.0
sky_mn = plane('sky_mn', 30, 18, (MX, 16.5, 6.6), image_mat('m_sky_mn', os.path.join(TEX, 'sky_moon_sanctuary.png'), 1.10))
box('mn_terrace', (14.0, 12.0, 0.40), (MX, 1.5, -0.20), stone_yard)
# Low carved Korean stone balustrade along back edge
box('mn_railB', (10.5, 0.34, 0.72), (MX, 5.2, 0.36), stone_wall)
for rx in (-4.8, -2.4, 0.0, 2.4, 4.8):
    box(f'mn_post_{rx}', (0.42, 0.42, 1.05), (MX + rx, 5.2, 0.52), stone_yard)

# Traditional Korean stone lanterns (seokdeung) flanking the sanctuary
for sx in (-2.6, 2.6):
    box(f'mn_slb_{sx}', (0.62, 0.62, 0.22), (MX + sx, 3.5, 0.11), stone_yard)
    cyl(f'mn_slp_{sx}', 0.16, 1.10, (MX + sx, 3.5, 0.76), stone_wall, seg=8)
    box(f'mn_slm_{sx}', (0.48, 0.48, 0.44), (MX + sx, 3.5, 1.52), lantern_gld, noline=True)
    box(f'mn_slr_{sx}', (0.78, 0.78, 0.20), (MX + sx, 3.5, 1.84), giwa_tile)

# Blooming plum-blossom trees framing the full moon
make_plum_tree('mn_tL', MX - 3.6, 4.0, 0.0, scale=1.18, blossom=True, phase=0.5)
make_plum_tree('mn_tR', MX + 3.6, 4.0, 0.0, scale=1.15, blossom=True, phase=2.6)

# Soft golden moonlight shaft behind Eopsin
mn_beam = cyl('mn_beam', 0.62, 8.2, (MX, 2.85, 3.9), beam_mat('m_mn_beam', (1.0, 0.88, 0.52), 0.82, 0.20), seg=18, r2=1.85, noline=True)
mn_beam.visible_shadow = False

MN_PETALS = []
for i in range(26):
    p = (MX + rnd.uniform(-3.8, 3.8), rnd.uniform(-1.0, 4.2), rnd.uniform(0.4, 4.8))
    mat_p = spark_petal if i % 2 == 0 else spark_gold
    sp = sphere(f'mn_pt{i}', rnd.uniform(0.025, 0.048), p, mat_p, noline=True, seg=6)
    MN_PETALS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_mn_key  = light('L_mn_key',  'AREA', (MX, -2.8, 5.0), 230, (0.86, 0.90, 1.0), rot=(math.radians(52), 0, 0), size=5.2)
L_mn_gold = light('L_mn_gold', 'SPOT', (MX,  1.2, 6.5), 340, (1.0, 0.86, 0.48), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (4 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'snake_visitor':        (1.48, 2.22),
    'snake_alert':          (1.48, 2.22),
    'eopsin_deity_reveal':  (1.62, 2.43),
    'eopsin_granary_peek':  (1.56, 2.34),
    'eopsin_fortune_coil':  (1.58, 2.37),
    'eopsin_rice_rest':     (1.56, 2.34),
    'eopsin_royal_cushion': (1.58, 2.37),
    'eopsin_leaving':       (1.54, 2.31),
    'eopsin_eyes_dramatic': (1.64, 2.46),
    'eopsin_moon_spirit':   (1.62, 2.43),
    'weasel_spirit':        (1.36, 2.04),
    'toad_spirit':          (1.36, 2.04),
    'homeowner_panic':      (1.46, 2.19),
    'homeowner_broom':      (1.52, 2.28),
    'elder_stop_rule':      (1.50, 2.25),
    'family_bow_royal':     (1.58, 2.37),
    'family_offering':      (1.46, 2.19),
    'family_clean_care':    (1.46, 2.19),
    'family_prosperous':    (1.60, 2.40),
    'family_despair':       (1.52, 2.28),
    'gashin_kitchen_gate':  (1.64, 2.46),
    'homeowner_thankyou':   (1.48, 2.22),
}

CHAR_MATS = {
    nm: image_mat('cmat_' + nm, os.path.join(CHR, nm + '.png'), 1.06, alpha=True)
    for nm in ALL_CHARS
}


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
    mp.inputs[1].default_value = 0.60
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
            z0 = -0.10 * h  # align drawn feet/coils squarely with floor contact shadow
            ob = mesh_obj(
                f'{slot_name}_{nm}',
                [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, h + z0), (-w / 2, 0, h + z0)],
                [(0, 1, 2, 3)], CHAR_MATS[nm], True,
                uv={0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)},
            )
            ob.parent = self.root
            ob.visible_shadow = False
            self.planes[nm] = ob
        self.shadow = mesh_obj(f'{slot_name}_sh', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], SHADOW_MAT, True)
        self.shadow.scale = (0.55, 0.24, 1)
        self.shadow.location = (0, 0, 0.01)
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

    def breathe(self, a, b, base_loc, scale=1.0, rot_z=0.0, bob=0.04, sway_deg=1.8, period=26, drift=(0.0, 0.0, 0.0)):
        """Continuous living motion (breathing bob + gentle sway + optional drift) across the entire shot."""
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
            sc_z = scale * (1.0 + 0.020 * sgn)
            sc_x = scale * (1.0 - 0.008 * sgn)
            key(self.root, 'location', fr, pos, 'BEZIER')
            key(self.root, 'scale', fr, Vector((sc_x, scale, sc_z)), 'BEZIER')
            key(self.root, 'rotation_euler', fr, Vector((0, sw, rot_z)), 'BEZIER')


A_MAIN = Actor('MAIN', [
    'snake_visitor', 'snake_alert', 'eopsin_deity_reveal', 'eopsin_granary_peek',
    'eopsin_fortune_coil', 'eopsin_rice_rest', 'eopsin_royal_cushion',
    'eopsin_leaving', 'eopsin_eyes_dramatic', 'eopsin_moon_spirit', 'weasel_spirit',
])
A_SEC = Actor('SEC', [
    'homeowner_panic', 'homeowner_broom', 'elder_stop_rule', 'family_bow_royal',
    'family_offering', 'family_clean_care', 'family_prosperous', 'family_despair',
    'gashin_kitchen_gate', 'homeowner_thankyou', 'toad_spirit',
])
A_EXT = Actor('EXT', ['family_bow_royal', 'gashin_kitchen_gate', 'eopsin_deity_reveal', 'snake_visitor'])
ALL_ACTORS = [A_MAIN, A_SEC, A_EXT]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'eopsin_anim.py'), encoding='utf-8').read())

# ---------------------------------------------------------------- Freestyle ink outlines (culled to active camera frustum)
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 2.4
vl = sc.view_layers[0]
fs = vl.freestyle_settings
fs.use_culling = True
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
out_blend = os.path.join(HERE, 'eopsin.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
