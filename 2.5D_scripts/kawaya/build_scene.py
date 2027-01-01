"""Build the full 2.5D Kawaya-no-kami — Shinto Toilet God episode in Blender (28 shots, 96.43s, 5 rich 3D Japanese sets).
Sets:
  1. Sacred Shinto Mountain & Vermilion Torii Shrine  (X = 0)   -> s01..s02, s04, s07, s10
  2. Traditional Edo Hinoki Outhouse / Kawaya (Clean) (X = 45)  -> s03, s05..s06, s11..s14, s25
  3. Dark Ancient Outhouse & Cursed Shadow Room       (X = -45) -> s08..s09, s15..s17
  4. Festive New Year's Eve Candlelit Kawaya (Omisoka)(X = 90)  -> s18..s21
  5. Gleaming Spotless Modern Japanese Restroom       (X = -90) -> s22..s24, s26..s28

Run: blender -b --python build_scene.py   (writes kawaya.blend)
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
    ('s01',  0.00,  3.63),  # In Japan, every corner holds a spirit.
    ('s02',  3.63,  8.41),  # Mountains, rivers, trees—and even your bathroom.
    ('s03',  8.41, 12.45),  # Yes, there is a literal Toilet God.
    ('s04', 12.45, 17.19),  # Meet Kawaya-no-kami, an ancient Shinto deity.
    ('s05', 17.19, 19.29),  # You might think this sounds like a joke.
    ('s06', 19.29, 22.67),  # But in old Japan, people took him seriously.
    ('s07', 22.67, 26.13),  # Because he held the power over beauty.
    ('s08', 26.13, 30.23),  # Long ago, toilets were dark, dangerous places.
    ('s09', 30.23, 33.97),  # So a protective spirit was deeply needed.
    ('s10', 33.97, 37.95),  # Kawaya-no-kami was linked to fertility and childbirth.
    ('s11', 37.95, 41.55),  # Expectant mothers had one crucial daily chore.
    ('s12', 41.55, 44.83),  # They had to scrub the toilet spotless.
    ('s13', 44.83, 48.21),  # People believed a clean toilet blessed the baby.
    ('s14', 48.21, 51.61),  # Ensuring the child grew up healthy and beautiful.
    ('s15', 51.61, 54.03),  # A dirty toilet, however, brought the opposite.
    ('s16', 54.03, 56.91),  # It was said to cause difficult births.
    ('s17', 56.91, 59.79),  # Or even curse the family with bad luck.
    ('s18', 59.79, 62.91),  # In some regions, families went even further.
    ('s19', 62.91, 66.29),  # On New Year's Eve, they lit candles inside.
    ('s20', 66.29, 68.89),  # They placed fresh rice cakes on the floor.
    ('s21', 68.89, 72.39),  # And everyone ate a bite to honor him.
    ('s22', 72.39, 76.47),  # Centuries later, this belief still echoes today.
    ('s23', 76.47, 80.39),  # It's one reason Japanese restrooms are famously spotless.
    ('s24', 80.39, 84.65),  # Cleanliness isn't just a habit—it's sacred respect.
    ('s25', 84.65, 88.09),  # Even the humblest room deserves a little grace.
    ('s26', 88.09, 91.37),  # So the next time you skip cleaning yours...
    ('s27', 91.37, 94.21),  # Remember, a god might be watching.
    ('s28', 94.21, 96.43),  # And he definitely notices the mess.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(96.43)
rnd = random.Random(202702)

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
wn['Background'].inputs[0].default_value = (0.04, 0.045, 0.072, 1)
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
    b.inputs['Roughness'].default_value = 0.84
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
            br.inputs['Mortar Size'].default_value = 0.014
            br.inputs['Brick Width'].default_value = 0.42
            br.inputs['Row Height'].default_value = 0.42
        else:
            br.inputs['Mortar Size'].default_value = 0.012
            br.inputs['Brick Width'].default_value = 0.34
            br.inputs['Row Height'].default_value = 0.14
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 0.28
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


def beam_mat(name, color, strength=0.72, opacity=0.22):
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
    ld.use_shadow = name in ('L_sh_key', 'L_kw_key', 'L_dk_key', 'L_ny_key', 'L_md_key')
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


# ---------------------------------------------------------------- shared Japanese materials
hinoki_flr  = proc_mat('hinoki_flr',  'planks', (0.64, 0.48, 0.28), (0.50, 0.36, 0.20), (0.22, 0.14, 0.08), 1.0)
cedar_warm  = proc_mat('cedar_warm',  'wood',   (0.36, 0.21, 0.11), (0.24, 0.13, 0.07))
cedar_dark  = proc_mat('cedar_dark',  'wood',   (0.11, 0.08, 0.07), (0.06, 0.04, 0.04))
torii_red   = bsdf_mat('torii_red',   (0.76, 0.14, 0.10), 0.38)
black_lacq  = bsdf_mat('black_lacq',  (0.06, 0.06, 0.08), 0.30, 0.12)
stone_path  = proc_mat('stone_path',  'tiles',  (0.46, 0.45, 0.44), (0.36, 0.35, 0.34), (0.16, 0.16, 0.16), 0.9)
moss_stone  = proc_mat('moss_stone',  'rock',   (0.28, 0.36, 0.26), (0.20, 0.22, 0.20), scale=1.4)
stream_blu  = bsdf_mat('stream_blu',  (0.12, 0.42, 0.56), 0.18, 0.12)
modern_tile = proc_mat('modern_tile', 'tiles',  (0.88, 0.87, 0.84), (0.82, 0.81, 0.78), (0.68, 0.67, 0.64), 1.1)
modern_wall = proc_mat('modern_wall', 'tiles',  (0.94, 0.93, 0.90), (0.90, 0.89, 0.86), (0.76, 0.75, 0.72), 1.3)
ceramic_wh  = bsdf_mat('ceramic_wh',  (0.96, 0.96, 0.95), 0.14, 0.04)
oak_light   = proc_mat('oak_light',   'wood',   (0.72, 0.56, 0.36), (0.58, 0.44, 0.26))
gold_m      = bsdf_mat('gold',        (0.92, 0.70, 0.20), 0.24, 0.78)
bamboo_grn  = bsdf_mat('bamboo_grn',  (0.22, 0.52, 0.26), 0.52)
sakura_pnk  = bsdf_mat('sakura_pnk',  (0.96, 0.66, 0.76), 0.64, 0.0, emit=(0.98, 0.74, 0.82), emit_strength=0.22)
lantern_red = emit_mat('lantern_red', (1.0, 0.32, 0.18), 4.2)
lantern_gld = emit_mat('lantern_gld', (1.0, 0.80, 0.36), 4.2)
candle_flm  = emit_mat('candle_flm',  (1.0, 0.62, 0.16), 8.5)
spark_gold  = emit_mat('spark_gold',  (1.0, 0.86, 0.36), 3.6)
spark_pink  = emit_mat('spark_pink',  (1.0, 0.78, 0.86), 2.5)
spark_clean = emit_mat('spark_clean', (0.72, 0.94, 1.0), 3.4)
snow_white  = emit_mat('snow_white',  (0.96, 0.98, 1.0), 1.8)
led_blue    = emit_mat('led_blue',    (0.38, 0.82, 1.0), 3.8)
clutter_m   = bsdf_mat('clutter_m',   (0.38, 0.30, 0.22), 0.90)

shoji_mat  = image_mat('m_shoji',  os.path.join(TEX, 'shoji_lattice.png'), 0.92)
cloud_mat  = image_mat('m_cloud',  os.path.join(TEX, 'cloud_cutout.png'), 0.85, alpha=True)
fog_dk_mat = image_mat('m_fog_dk', os.path.join(TEX, 'cloud_cutout.png'), 0.22, alpha=True)
mirror_mat = image_mat('m_mirror', os.path.join(TEX, 'mirror_glow.png'),  1.05, alpha=True)

SWING_LANTERNS = []
SWAY_TREES     = []
CANDLE_FLAMES  = []


def make_chochin(name, top_loc, scale=1.0, mat=lantern_red, add_light=False, energy=115, phase=0.0):
    """Traditional Japanese hanging paper lantern (chochin)."""
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.12 * scale), black_lacq, noline=True, parent=piv)
    cyl(name + '_capT', 0.14 * scale, 0.06 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.26 * scale), black_lacq, seg=10, noline=True, parent=piv)
    sp = sphere(name + '_body', 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), mat, noline=True, parent=piv)
    sp.scale = (0.95, 0.95, 1.25)
    cyl(name + '_capB', 0.14 * scale, 0.06 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.72 * scale), black_lacq, seg=10, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, (1.0, 0.72, 0.38), size=0.35, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(4.5, 8.5)))
    return piv


def make_torii(prefix, cx, cy, z0=0.0, width=4.6, height=4.4):
    """Iconic vermilion Japanese Shinto Torii gate."""
    for sx in (-1, 1):
        px = cx + sx * (width / 2)
        cyl(f'{prefix}_b_{sx}', 0.22, 0.50, (px, cy, z0 + 0.25), black_lacq, seg=12)
        cyl(f'{prefix}_p_{sx}', 0.17, height, (px, cy, z0 + height / 2 + 0.25), torii_red, seg=14)
    # Lower nuki tie-beam & upper kasagi curved lintel
    box(f'{prefix}_nuki',   (width + 1.3, 0.20, 0.24), (cx, cy, z0 + height - 0.55), torii_red)
    box(f'{prefix}_kasagi', (width + 2.0, 0.34, 0.28), (cx, cy, z0 + height + 0.28), torii_red)
    box(f'{prefix}_cap',    (width + 2.2, 0.40, 0.16), (cx, cy, z0 + height + 0.48), black_lacq)
    box(f'{prefix}_gaku',   (0.52, 0.14, 0.74),        (cx, cy, z0 + height - 0.14), black_lacq)
    box(f'{prefix}_gfr',    (0.36, 0.16, 0.58),        (cx, cy, z0 + height - 0.14), gold_m, noline=True)


def make_sakura_tree(prefix, x, y, z=0.0, scale=1.0, phase=0.0):
    cyl(f'{prefix}_tr1', 0.16 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), cedar_dark, rot=(0.06, 0.14, 0), seg=10, r2=0.11 * scale, noline=True)
    tx, tz = x + 0.24 * scale, z + 1.80 * scale
    cyl(f'{prefix}_tr2', 0.11 * scale, 1.5 * scale, (tx - 0.14 * scale, y, tz + 0.65 * scale), cedar_dark, rot=(-0.05, -0.22, 0), seg=10, r2=0.07 * scale, noline=True)
    crown = (tx - 0.20 * scale, y, tz + 1.34 * scale)
    piv = empty(f'{prefix}_cr', crown)
    for dx, dy, dz, r in [(-0.72, 0.1, 0.16, 0.65), (0.68, -0.1, 0.22, 0.60), (0.0, 0.15, 0.50, 0.72), (-0.32, -0.2, -0.08, 0.50)]:
        sp = sphere(f'{prefix}_f_{dx}', r * scale, (crown[0] + dx * scale, crown[1] + dy * scale, crown[2] + dz * scale), sakura_pnk, noline=True, seg=10, parent=piv)
        sp.scale = (1.28, 0.95, 0.72)
        sp.visible_shadow = False
    SWAY_TREES.append((piv, phase, rnd.uniform(2.5, 4.5)))
    return piv


def make_stone_toro(prefix, x, y, z=0.0, scale=1.0):
    """Traditional Japanese mossy stone lantern (ishi-doro)."""
    box(f'{prefix}_b', (0.64 * scale, 0.64 * scale, 0.24 * scale), (x, y, z + 0.12 * scale), moss_stone)
    cyl(f'{prefix}_p', 0.15 * scale, 1.05 * scale, (x, y, z + 0.76 * scale), moss_stone, seg=8)
    box(f'{prefix}_m', (0.46 * scale, 0.46 * scale, 0.42 * scale), (x, y, z + 1.48 * scale), lantern_gld, noline=True)
    box(f'{prefix}_r', (0.82 * scale, 0.82 * scale, 0.22 * scale), (x, y, z + 1.80 * scale), moss_stone)


def make_warosoku_candle(prefix, x, y, z=0.0, scale=1.0):
    """Glowing Japanese tall taper candle on wooden stand."""
    cyl(f'{prefix}_st', 0.09 * scale, 0.06 * scale, (x, y, z + 0.03 * scale), black_lacq, seg=10, noline=True)
    cyl(f'{prefix}_cd', 0.038 * scale, 0.34 * scale, (x, y, z + 0.22 * scale), ceramic_wh, seg=10, r2=0.048 * scale, noline=True)
    fl = sphere(f'{prefix}_fl', 0.065 * scale, (x, y, z + 0.46 * scale), candle_flm, noline=True, seg=8)
    fl.scale = (0.72, 0.72, 1.75)
    CANDLE_FLAMES.append((fl, Vector((x, y, z + 0.46 * scale))))


# ==============================================================================
# SET 1: SACRED SHINTO MOUNTAIN & VERMILION TORII SHRINE  (X = 0)  s01..s02, s04, s07, s10
# ==============================================================================
SX = 0.0
sky_sh_dawn = plane('sky_sh_dawn', 30, 18, (SX, 16.0, 6.5), image_mat('m_sky_sh_dn', os.path.join(TEX, 'sky_shinto_dawn.png'), 1.10))
sky_sh_dusk = plane('sky_sh_dusk', 30, 18, (SX, 15.8, 6.5), image_mat('m_sky_sh_dk', os.path.join(TEX, 'sky_shinto_dusk.png'), 1.05))

box('sh_ground', (20.0, 18.0, 0.30), (SX, 2.0, -0.15), stone_path)
# Winding sacred mountain stream across foreground/midground with arched wooden bridge
box('sh_stream', (18.0, 2.4, 0.06), (SX, 4.6, 0.02), stream_blu, noline=True)
box('sh_bridge', (2.6, 2.8, 0.14), (SX, 4.6, 0.12), torii_red)
# Grand Vermilion Torii gate
make_torii('sh_torii', SX, 3.8, z0=0.0, width=4.6, height=4.4)
# Stone lanterns & blooming sakura trees framing the shrine
make_stone_toro('sh_stL', SX - 2.9, 2.4, 0.0, 0.96)
make_stone_toro('sh_stR', SX + 2.9, 2.4, 0.0, 0.96)
make_sakura_tree('sh_skL', SX - 4.4, 4.6, 0.0, 1.16, phase=0.4)
make_sakura_tree('sh_skR', SX + 4.4, 4.6, 0.0, 1.12, phase=2.2)

sh_beam = cyl('sh_beam', 0.62, 8.2, (SX, 2.85, 3.9), beam_mat('m_sh_beam', (1.0, 0.88, 0.56), 0.85, 0.20), seg=18, r2=1.85, noline=True)
sh_beam.visible_shadow = False

SH_PETALS = []
for i in range(26):
    p = (SX + rnd.uniform(-4.0, 4.0), rnd.uniform(-0.8, 4.4), rnd.uniform(0.4, 4.8))
    sp = sphere(f'sh_pt{i}', rnd.uniform(0.026, 0.048), p, spark_pink if i % 2 == 0 else spark_gold, noline=True, seg=6)
    SH_PETALS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_sh_key  = light('L_sh_key',  'AREA', (SX - 1.0, -3.2, 5.2), 290, (1.0, 0.90, 0.78), rot=(math.radians(52), 0, 0), size=5.5)
L_sh_gold = light('L_sh_gold', 'SPOT', (SX,  1.2, 6.4), 320, (1.0, 0.84, 0.48), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 2: TRADITIONAL EDO HINOKI OUTHOUSE / KAWAYA (CLEAN)  (X = 45)  s03, s05..s06, s11..s14, s25
# ==============================================================================
KX = 45.0
sky_kw = plane('sky_kw', 22, 14, (KX, 11.0, 4.8), image_mat('m_sky_kw', os.path.join(TEX, 'sky_shinto_dawn.png'), 1.05))
box('kw_floor', (11.0, 10.0, 0.26), (KX, 0.8, -0.13), hinoki_flr)
box('kw_ceil',  (11.0, 10.0, 0.24), (KX, 0.8, 4.85), cedar_warm, noline=True)
box('kw_wallL', (0.28, 10.0, 4.9),  (KX - 4.1, 0.8, 2.45), cedar_warm)
box('kw_wallR', (0.28, 10.0, 4.9),  (KX + 4.1, 0.8, 2.45), cedar_warm)
box('kw_wallB', (8.5,  0.28, 4.9),  (KX, 4.6, 2.45), cedar_warm)

# Warm backlit shoji sliding windows & Kawaya-no-kami wooden shrine plaque
plane('kw_shojiL', 1.65, 2.45, (KX - 2.35, 4.44, 2.05), shoji_mat)
plane('kw_shojiR', 1.65, 2.45, (KX + 2.35, 4.44, 2.05), shoji_mat)
box('kw_pfr', (2.30, 0.08, 0.80), (KX, 4.42, 3.68), black_lacq)
plane('kw_plq', 2.18, 0.72, (KX, 4.37, 3.68), image_mat('kw_pm', os.path.join(TEX, 'plaque_kawaya.png'), 1.15))

# Timber beams & raised clean hinoki floor stall box + wooden water bucket (oke) & bamboo ladle
for px in (-3.8, -1.35, 1.35, 3.8):
    box(f'kw_pil_{px}', (0.22, 0.22, 4.8), (KX + px, 4.32, 2.4), cedar_dark)
box('kw_plat', (1.95, 1.35, 0.22), (KX, 3.35, 0.11), hinoki_flr)
# Wooden washing bucket (oke) & bamboo ladle on right
cyl('kw_bkt', 0.30, 0.42, (KX + 2.45, 2.35, 0.21), hinoki_flr, seg=14, r2=0.34)
cyl('kw_hoop', 0.33, 0.05, (KX + 2.45, 2.35, 0.28), gold_m, seg=14, noline=True)
cyl('kw_ldle', 0.03, 0.65, (KX + 2.55, 2.35, 0.56), bamboo_grn, rot=(0, math.radians(24), 0), seg=8, noline=True)
# Decorative wooden shelf & blooming sakura branch vase on left
box('kw_shlf', (1.2, 0.55, 0.82), (KX - 2.45, 2.45, 0.41), cedar_dark)
cyl('kw_vase', 0.13, 0.42, (KX - 2.45, 2.45, 1.02), ceramic_wh, seg=12, r2=0.08)
sphere('kw_blm', 0.24, (KX - 2.45, 2.45, 1.35), sakura_pnk, noline=True, seg=8)

make_chochin('kw_L1', (KX - 2.1, 1.6, 4.50), 0.78, lantern_gld, add_light=True, energy=120, phase=0.5)
make_chochin('kw_L2', (KX + 2.1, 1.6, 4.50), 0.78, lantern_gld, add_light=True, energy=120, phase=2.6)

kw_beam = cyl('kw_beam', 0.60, 7.6, (KX, 2.80, 3.5), beam_mat('m_kw_beam', (1.0, 0.88, 0.46), 0.86, 0.20), seg=18, r2=1.80, noline=True)
kw_beam.visible_shadow = False

KW_SPARKS = []
for i in range(22):
    p = (KX + rnd.uniform(-3.0, 3.0), rnd.uniform(-0.6, 3.4), rnd.uniform(0.35, 4.0))
    sp = sphere(f'kw_spk{i}', rnd.uniform(0.022, 0.044), p, spark_gold if i % 2 == 0 else spark_clean, noline=True, seg=6)
    KW_SPARKS.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_kw_key  = light('L_kw_key',  'AREA', (KX, -2.6, 4.3), 260, (1.0, 0.90, 0.72), rot=(math.radians(52), 0, 0), size=4.6)
L_kw_gold = light('L_kw_gold', 'SPOT', (KX,  1.2, 5.4), 320, (1.0, 0.84, 0.42), rot=(0, 0, 0), size=0.45, spot=48)

# ==============================================================================
# SET 3: DARK ANCIENT OUTHOUSE & CURSED SHADOW ROOM  (X = -45)  s08..s09, s15..s17
# ==============================================================================
DX = -45.0
sky_dk = plane('sky_dk', 28, 17, (DX, 15.0, 6.2), image_mat('m_sky_dk', os.path.join(TEX, 'sky_dark_night.png'), 1.0))
box('dk_floor', (16.0, 14.0, 0.28), (DX, 1.5, -0.14), cedar_dark)
# Weathered dark cedar outhouse shelter with cracked wooden slats
box('dk_wallL', (0.30, 8.0, 4.4), (DX - 3.6, 2.2, 2.2), cedar_dark)
box('dk_wallR', (0.30, 8.0, 4.4), (DX + 3.6, 2.2, 2.2), cedar_dark)
for sx in (-3.2, -2.1, 2.1, 3.2):
    box(f'dk_slat_{sx}', (0.72, 0.16, 4.2), (DX + sx, 4.6, 2.1), cedar_dark)
box('dk_roof', (8.4, 5.6, 0.28), (DX, 3.0, 4.48), black_lacq, rot=(math.radians(10), 0, 0))
# Overturned bucket & crooked boards
cyl('dk_bkt', 0.28, 0.40, (DX + 2.2, 1.6, 0.26), cedar_warm, rot=(math.radians(82), 0, math.radians(32)), seg=12)
box('dk_brd', (1.8, 0.22, 0.08), (DX - 2.3, 1.8, 0.08), cedar_warm, rot=(0, 0, math.radians(22)))

# Low moody purple-slate mist planes (kept low so faces stay 100% clear)
DK_MIST = []
for i in range(5):
    p = (DX + rnd.uniform(-3.2, 3.2), rnd.uniform(3.0, 4.5), rnd.uniform(0.30, 0.58))
    ob = plane(f'dk_mst{i}', rnd.uniform(3.4, 4.8), rnd.uniform(0.85, 1.2), p, fog_dk_mat)
    ob.visible_shadow = False
    DK_MIST.append((ob, Vector(p), rnd.uniform(0.4, 0.9), rnd.uniform(0, 6.28)))

L_dk_key  = light('L_dk_key',  'AREA',  (DX, -2.8, 4.8), 165, (0.64, 0.72, 0.98), rot=(math.radians(52), 0, 0), size=4.8)
L_dk_cur  = light('L_dk_cur',  'POINT', (DX,  1.2, 2.6), 140, (0.72, 0.36, 0.96), size=1.0)
L_dk_gold = light('L_dk_gold', 'SPOT',  (DX,  1.2, 5.6),   0, (1.0, 0.86, 0.46), rot=(0, 0, 0), size=0.5, spot=48)  # Protective glow on s09!

# ==============================================================================
# SET 4: FESTIVE NEW YEAR'S EVE CANDLELIT KAWAYA (OMISOKA)  (X = 90)  s18..s21
# ==============================================================================
NX = 90.0
sky_ny = plane('sky_ny', 24, 15, (NX, 12.5, 5.0), image_mat('m_sky_ny', os.path.join(TEX, 'sky_newyear_snow.png'), 1.08))
box('ny_floor', (11.0, 10.0, 0.26), (NX, 0.8, -0.13), hinoki_flr)
box('ny_ceil',  (11.0, 10.0, 0.24), (NX, 0.8, 4.85), cedar_dark, noline=True)
box('ny_wallL', (0.28, 10.0, 4.9),  (NX - 4.1, 0.8, 2.45), cedar_warm)
box('ny_wallR', (0.28, 10.0, 4.9),  (NX + 4.1, 0.8, 2.45), cedar_warm)
# Open center winter window framed by warm shoji panels
box('ny_backL', (2.3, 0.24, 4.8), (NX - 3.1, 4.4, 2.4), cedar_warm)
box('ny_backR', (2.3, 0.24, 4.8), (NX + 3.1, 4.4, 2.4), cedar_warm)
box('ny_lint',  (8.4, 0.28, 1.0), (NX, 4.4, 4.35), cedar_dark)
box('ny_sill',  (8.4, 0.34, 0.32),(NX, 4.4, 0.16), cedar_dark)
plane('ny_shjL', 1.55, 3.2, (NX - 2.35, 4.24, 1.95), shoji_mat)
plane('ny_shjR', 1.55, 3.2, (NX + 2.35, 4.24, 1.95), shoji_mat)

# Festive New Year bamboo kadomatsu ornaments flanking the room
for sx in (-2.55, 2.55):
    cyl(f'ny_kb_{sx}', 0.26, 0.56, (NX + sx, 3.15, 0.28), gold_m, seg=12)
    cyl(f'ny_b1_{sx}', 0.06, 1.25, (NX + sx, 3.15, 0.85), bamboo_grn, seg=10)
    cyl(f'ny_b2_{sx}', 0.055, 1.05, (NX + sx - 0.10, 3.15, 0.75), bamboo_grn, seg=10)
    cyl(f'ny_b3_{sx}', 0.055, 0.92, (NX + sx + 0.10, 3.15, 0.68), bamboo_grn, seg=10)

# Warm glowing Japanese warosoku candles lining the New Year's Eve room!
for idx, (cx, cy) in enumerate([(-1.75, 2.65), (-1.15, 3.25), (1.15, 3.25), (1.75, 2.65), (-2.1, 1.25), (2.1, 1.25)]):
    make_warosoku_candle(f'ny_cd{idx}', NX + cx, cy, 0.0, scale=1.05)

make_chochin('ny_L1', (NX - 1.9, 1.5, 4.50), 0.82, lantern_red, add_light=True, energy=130, phase=0.8)
make_chochin('ny_L2', (NX + 1.9, 1.5, 4.50), 0.82, lantern_red, add_light=True, energy=130, phase=2.9)

NY_SNOW = []
for i in range(22):
    p = (NX + rnd.uniform(-2.6, 2.6), rnd.uniform(4.8, 7.6), rnd.uniform(0.6, 4.4))
    sp = sphere(f'ny_sn{i}', rnd.uniform(0.025, 0.045), p, snow_white, noline=True, seg=6)
    NY_SNOW.append((sp, Vector(p), rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.28)))

L_ny_key  = light('L_ny_key',  'AREA',  (NX, -2.5, 4.2), 235, (1.0, 0.78, 0.46), rot=(math.radians(52), 0, 0), size=4.6)
L_ny_warm = light('L_ny_warm', 'POINT', (NX,  2.2, 1.4), 190, (1.0, 0.66, 0.28), size=0.9)

# ==============================================================================
# SET 5: GLEAMING SPOTLESS MODERN JAPANESE RESTROOM  (X = -90)  s22..s24, s26..s28
# ==============================================================================
MX = -90.0
sky_md = plane('sky_md', 22, 14, (MX, 10.5, 4.8), image_mat('m_sky_md', os.path.join(TEX, 'sky_modern_bright.png'), 1.05))
box('md_floor', (11.0, 10.0, 0.26), (MX, 0.8, -0.13), modern_tile)
box('md_ceil',  (11.0, 10.0, 0.24), (MX, 0.8, 4.85), ceramic_wh, noline=True)
box('md_wallL', (0.28, 10.0, 4.9),  (MX - 4.0, 0.8, 2.45), modern_wall)
box('md_wallR', (0.28, 10.0, 4.9),  (MX + 4.0, 0.8, 2.45), modern_wall)
box('md_wallB', (8.4,  0.28, 4.9),  (MX, 4.5, 2.45), modern_wall)
# Minimalist light-oak Japanese wainscoting & vanity counter
box('md_trimB', (8.2, 0.14, 1.15), (MX, 4.30, 0.58), oak_light)
box('md_vanL',  (1.55, 0.72, 0.88),(MX - 2.45, 3.25, 0.44), oak_light)
cyl('md_sink',  0.34, 0.16, (MX - 2.45, 3.25, 0.96), ceramic_wh, seg=16, r2=0.38)
# Sleek backlit circular mirror on back wall + tiny potted bamboo plant
plane('md_mirr', 1.85, 1.85, (MX, 4.32, 2.65), mirror_mat)
cyl('md_pot',  0.16, 0.26, (MX + 2.55, 3.25, 0.13), ceramic_wh, seg=12)
cyl('md_bam1', 0.03, 0.85, (MX + 2.50, 3.25, 0.62), bamboo_grn, seg=8, noline=True)
cyl('md_bam2', 0.03, 0.68, (MX + 2.60, 3.25, 0.54), bamboo_grn, seg=8, noline=True)
# Subtle blue-white LED light strip along baseboard
box('md_led', (7.8, 0.06, 0.06), (MX, 4.22, 1.18), led_blue, noline=True)

# Optional messy clutter objects on the floor (hidden during clean shots s22..s24, shown on s26..s28!)
MD_MESS = []
for idx, (mx_, my_, sz, rz) in enumerate([
    (1.45, 1.95, (0.36, 0.28, 0.22), 0.4),
    (1.85, 1.45, (0.28, 0.24, 0.18), -0.5),
    (-1.55, 1.75, (0.32, 0.26, 0.20), 0.8),
    (0.85, 2.45, (0.24, 0.24, 0.16), 0.2),
]):
    ob = box(f'md_mess{idx}', sz, (MX + mx_, my_, sz[2] / 2), clutter_m, rot=(0, 0, rz))
    MD_MESS.append(ob)

MD_SPARKS = []
for i in range(22):
    p = (MX + rnd.uniform(-3.0, 3.0), rnd.uniform(-0.6, 3.6), rnd.uniform(0.4, 4.1))
    sp = sphere(f'md_spk{i}', rnd.uniform(0.022, 0.042), p, spark_clean if i % 2 == 0 else spark_gold, noline=True, seg=6)
    MD_SPARKS.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_md_key  = light('L_md_key',  'AREA',  (MX, -2.5, 4.3), 310, (0.96, 0.98, 1.0), rot=(math.radians(52), 0, 0), size=5.0)
L_md_gold = light('L_md_gold', 'SPOT',  (MX,  1.2, 5.4),   0, (1.0, 0.84, 0.42), rot=(0, 0, 0), size=0.45, spot=48)  # Dramatic deity spot on s27..s28

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (3 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'nature_kami_trio':      (1.64, 2.46),
    'kawaya_deity_reveal':   (1.60, 2.40),
    'kawaya_beauty_mirror':  (1.60, 2.40),
    'kawaya_protector_glow': (1.60, 2.40),
    'kawaya_blessing_aura':  (1.60, 2.40),
    'kawaya_watching_stern': (1.62, 2.43),
    'kawaya_clean_grace':    (1.60, 2.40),
    'villager_laugh_joke':   (1.48, 2.22),
    'villager_respect_bow':  (1.58, 2.37),
    'dark_shadow_spirits':   (1.64, 2.46),
    'mother_expectant':      (1.48, 2.22),
    'mother_scrubbing':      (1.52, 2.28),
    'mother_happy_baby':     (1.54, 2.31),
    'child_healthy_radiant': (1.46, 2.19),
    'dirty_curse_cloud':     (1.58, 2.37),
    'family_bad_luck':       (1.58, 2.37),
    'newyear_candle_family': (1.58, 2.37),
    'mochi_offering_floor':  (1.54, 2.31),
    'family_eating_mochi':   (1.58, 2.37),
    'modern_spotless_shine': (1.54, 2.31),
    'modern_skip_cleaning':  (1.48, 2.22),
    'modern_mess_shock':     (1.50, 2.25),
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
    mp.inputs[1].default_value = 0.58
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
            z0 = -0.10 * h  # align drawn feet/stands squarely with floor contact shadow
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
    'nature_kami_trio', 'kawaya_deity_reveal', 'kawaya_beauty_mirror',
    'kawaya_protector_glow', 'kawaya_blessing_aura', 'kawaya_watching_stern',
    'kawaya_clean_grace', 'dark_shadow_spirits', 'dirty_curse_cloud',
    'mochi_offering_floor', 'modern_spotless_shine',
])
A_SEC = Actor('SEC', [
    'villager_laugh_joke', 'villager_respect_bow', 'mother_expectant',
    'mother_scrubbing', 'mother_happy_baby', 'child_healthy_radiant',
    'family_bad_luck', 'newyear_candle_family', 'family_eating_mochi',
    'modern_skip_cleaning', 'modern_mess_shock', 'modern_spotless_shine',
])
A_EXT = Actor('EXT', ['kawaya_deity_reveal', 'mochi_offering_floor', 'mother_happy_baby'])
ALL_ACTORS = [A_MAIN, A_SEC, A_EXT]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'kawaya_anim.py'), encoding='utf-8').read())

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
out_blend = os.path.join(HERE, 'kawaya.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
