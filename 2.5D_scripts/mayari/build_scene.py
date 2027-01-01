"""Build the full 2.5D Mayari & Apolaki — Tagalog Goddess of the Moon episode in Blender (28 shots, 97.31s, 5 rich Philippine celestial sets).
Sets:
  1. Silver Moonlit Philippine Archipelago Sky Terrace  (X = 0)   -> s01, s03..s07, s24..s28
  2. Blazing Golden Solar Sanctuary of Apolaki          (X = 45)  -> s02, s09, s23
  3. Bathala's Celestial Cloud Throne Hall              (X = 90)  -> s08, s10..s13, s22
  4. Shattered Celestial Battlefield (War in Heaven)    (X = -45) -> s14..s19
  5. Quiet Eclipse Dusk Cloud Sea (Regret & Peace)      (X = -90) -> s20..s21

Run: blender -b --python build_scene.py   (writes mayari.blend)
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
    ('s01',  0.00,  3.67),  # Have you ever wondered why moonlight is so soft?
    ('s02',  3.67,  7.31),  # While the sun burns bright and blinding?
    ('s03',  7.31, 11.23),  # Philippine folklore has a tragic explanation.
    ('s04', 11.23, 14.39),  # The moon goddess is missing an eye.
    ('s05', 14.39, 19.43),  # Meet Mayari, the Tagalog Goddess of the Moon.
    ('s06', 19.43, 22.75),  # She is the symbol of beauty and equality.
    ('s07', 22.75, 26.21),  # And her scar came from her own brother.
    ('s08', 26.21, 29.05),  # Mayari was the daughter of the supreme creator.
    ('s09', 29.05, 33.47),  # Her brother was Apolaki, the God of the Sun.
    ('s10', 33.47, 36.69),  # When their father died, he left no heir.
    ('s11', 36.69, 40.01),  # Apolaki demanded to rule the earth alone.
    ('s12', 40.01, 44.05),  # Mayari refused—she wanted equal power.
    ('s13', 44.05, 46.71),  # Neither sibling was willing to back down.
    ('s14', 46.71, 50.17),  # So, a brutal war broke out in heaven.
    ('s15', 50.17, 53.95),  # Armed with bamboo clubs, they fought relentlessly.
    ('s16', 53.95, 57.25),  # The sky shook with their divine fury.
    ('s17', 57.25, 61.43),  # Then, Apolaki swung a devastating blow.
    ('s18', 61.43, 64.33),  # It struck Mayari directly in the face.
    ('s19', 64.33, 68.37),  # Instantly, one of her glowing eyes went dark.
    ('s20', 68.37, 72.89),  # Seeing his sister's pain, Apolaki froze in horror.
    ('s21', 72.89, 75.97),  # Regret finally ended their bloody battle.
    ('s22', 75.97, 79.73),  # Ashamed, Apolaki agreed to share the throne.
    ('s23', 79.73, 82.47),  # He would rule the bright, fiery day.
    ('s24', 82.47, 85.75),  # While Mayari would reign over the peaceful night.
    ('s25', 85.75, 88.15),  # Because she only has one eye left...
    ('s26', 88.15, 91.27),  # Her moonlight shines gentler than the sun.
    ('s27', 91.27, 93.93),  # A timeless reminder in the night sky.
    ('s28', 93.93, 97.31),  # That even a scar can still illuminate the dark.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(97.31)
rnd = random.Random(202706)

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
wn['Background'].inputs[0].default_value = (0.03, 0.04, 0.08, 1)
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
            br.inputs['Brick Width'].default_value = 0.45
            br.inputs['Row Height'].default_value = 0.45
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


def beam_mat(name, color, strength=0.72, opacity=0.20):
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
    ld.use_shadow = name in ('L_mn_key', 'L_sn_key', 'L_th_key', 'L_wr_key', 'L_ec_key')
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


# ---------------------------------------------------------------- shared celestial materials
moon_stone = proc_mat('moon_stone', 'tiles', (0.18, 0.24, 0.42), (0.12, 0.16, 0.30), (0.34, 0.46, 0.72), 0.9)
sun_stone  = proc_mat('sun_stone',  'tiles', (0.58, 0.34, 0.14), (0.42, 0.22, 0.08), (0.86, 0.62, 0.22), 0.9)
heav_marb  = proc_mat('heav_marb',  'tiles', (0.68, 0.64, 0.72), (0.52, 0.48, 0.58), (0.86, 0.74, 0.42), 1.0)
war_rock   = proc_mat('war_rock',   'rock',  (0.18, 0.14, 0.20), (0.09, 0.08, 0.12), scale=1.4)
cloud_silv = bsdf_mat('cloud_silv', (0.76, 0.80, 0.94), 0.88, 0.0, emit=(0.74, 0.78, 0.96), emit_strength=0.18)
gold_m     = bsdf_mat('gold',       (0.94, 0.72, 0.20), 0.24, 0.82)
silver_m   = bsdf_mat('silver',     (0.84, 0.90, 0.98), 0.24, 0.78)
spark_silv = emit_mat('spark_silv', (0.76, 0.90, 1.0), 3.6)
spark_gold = emit_mat('spark_gold', (1.0, 0.84, 0.32), 3.8)
spark_fire = emit_mat('spark_fire', (1.0, 0.46, 0.16), 4.2)

cloud_mat = image_mat('m_cloud', os.path.join(TEX, 'cloud_cutout.png'), 0.88, alpha=True)

# ==============================================================================
# SET 1: SILVER MOONLIT PHILIPPINE ARCHIPELAGO TERRACE  (X = 0)  s01, s03..s07, s24..s28
# ==============================================================================
MX = 0.0
sky_mn = plane('sky_mn', 30, 18, (MX, 16.0, 6.4), image_mat('m_sky_mn', os.path.join(TEX, 'sky_moon_night.png'), 1.10))
box('mn_floor', (16.0, 14.0, 0.30), (MX, 1.5, -0.15), moon_stone)
# Carved silver-blue celestial pillars & crescent altar arch
for sx in (-3.6, -1.8, 1.8, 3.6):
    cyl(f'mn_col_{sx}', 0.20, 4.7, (MX + sx, 4.6, 2.35), moon_stone, seg=12)
    cyl(f'mn_cb_{sx}',  0.30, 0.32,(MX + sx, 4.6, 0.16), silver_m, seg=12)
    cyl(f'mn_ct_{sx}',  0.28, 0.28,(MX + sx, 4.6, 4.60), silver_m, seg=12)
box('mn_arch', (8.8, 0.42, 0.38), (MX, 4.6, 4.88), silver_m)

# Grand MAYARI celestial plaque!
box('mn_pfr', (2.35, 0.10, 0.82), (MX, 4.46, 3.80), silver_m)
plane('mn_plq', 2.22, 0.74, (MX, 4.39, 3.80), image_mat('mn_pm', os.path.join(TEX, 'plaque_mayari.png'), 1.15))

mn_beam = cyl('mn_beam', 0.62, 8.2, (MX, 2.90, 3.9), beam_mat('m_mn_beam', (0.76, 0.90, 1.0), 0.88, 0.20), seg=18, r2=1.90, noline=True)
mn_beam.visible_shadow = False

MN_STARS = []
for i in range(26):
    p = (MX + rnd.uniform(-3.8, 3.8), rnd.uniform(-0.8, 4.4), rnd.uniform(0.35, 4.6))
    sp = sphere(f'mn_st{i}', rnd.uniform(0.025, 0.048), p, spark_silv if i % 2 == 0 else spark_gold, noline=True, seg=6)
    MN_STARS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_mn_key  = light('L_mn_key',  'AREA', (MX, -2.8, 5.0), 260, (0.82, 0.90, 1.0), rot=(math.radians(52), 0, 0), size=5.2)
L_mn_silv = light('L_mn_silv', 'SPOT', (MX,  1.2, 6.2), 340, (0.78, 0.90, 1.0), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 2: BLAZING GOLDEN SOLAR SANCTUARY OF APOLAKI  (X = 45)  s02, s09, s23
# ==============================================================================
SX = 45.0
sky_sn = plane('sky_sn', 30, 18, (SX, 16.0, 6.4), image_mat('m_sky_sn', os.path.join(TEX, 'sky_sun_blaze.png'), 1.12))
box('sn_floor', (16.0, 14.0, 0.30), (SX, 1.5, -0.15), sun_stone)
for sx in (-3.4, -1.7, 1.7, 3.4):
    cyl(f'sn_col_{sx}', 0.22, 4.8, (SX + sx, 4.6, 2.4), sun_stone, seg=12)
    cyl(f'sn_ct_{sx}',  0.34, 0.34,(SX + sx, 4.6, 4.65), gold_m, seg=12)
box('sn_arch', (8.4, 0.44, 0.42), (SX, 4.6, 4.95), gold_m)

sn_beam = cyl('sn_beam', 0.65, 8.2, (SX, 2.90, 3.9), beam_mat('m_sn_beam', (1.0, 0.80, 0.32), 0.92, 0.22), seg=18, r2=1.95, noline=True)
sn_beam.visible_shadow = False

SN_EMBERS = []
for i in range(24):
    p = (SX + rnd.uniform(-3.8, 3.8), rnd.uniform(-0.8, 4.4), rnd.uniform(0.35, 4.6))
    sp = sphere(f'sn_em{i}', rnd.uniform(0.025, 0.048), p, spark_gold if i % 2 == 0 else spark_fire, noline=True, seg=6)
    SN_EMBERS.append((sp, Vector(p), rnd.uniform(0.8, 1.8), rnd.uniform(0, 6.28)))

L_sn_key  = light('L_sn_key',  'AREA', (SX, -2.8, 5.0), 300, (1.0, 0.86, 0.56), rot=(math.radians(52), 0, 0), size=5.4)
L_sn_gold = light('L_sn_gold', 'SPOT', (SX,  1.2, 6.2), 380, (1.0, 0.78, 0.32), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 3: BATHALA'S CELESTIAL CLOUD THRONE HALL  (X = 90)  s08, s10..s13, s22
# ==============================================================================
TX = 90.0
sky_th = plane('sky_th', 30, 18, (TX, 16.0, 6.4), image_mat('m_sky_th', os.path.join(TEX, 'sky_heaven_throne.png'), 1.10))
box('th_floor', (16.0, 14.0, 0.30), (TX, 1.5, -0.15), heav_marb)
for sx in (-3.6, 3.6):
    cyl(f'th_col_{sx}', 0.26, 5.0, (TX + sx, 4.8, 2.5), heav_marb, seg=12)
    cyl(f'th_cg_{sx}',  0.38, 0.38,(TX + sx, 4.8, 4.85), gold_m, seg=12)
box('th_step', (5.4, 2.6, 0.26), (TX, 3.6, 0.13), gold_m)

TH_CLOUDS = []
for i, (dx, dy, dz, cw, ch) in enumerate([(-4.6, 11.4, 5.8, 5.4, 2.0), (4.6, 12.0, 6.6, 5.8, 2.1)]):
    ob = plane(f'th_cld{i}', cw, ch, (TX + dx, dy, dz), cloud_mat)
    TH_CLOUDS.append((ob, Vector((TX + dx, dy, dz))))

L_th_key = light('L_th_key', 'AREA', (TX, -3.0, 5.2), 285, (1.0, 0.90, 0.78), rot=(math.radians(52), 0, 0), size=5.4)

# ==============================================================================
# SET 4: SHATTERED CELESTIAL BATTLEFIELD (WAR IN HEAVEN)  (X = -45)  s14..s19
# ==============================================================================
WX = -45.0
sky_wr = plane('sky_wr', 30, 18, (WX, 16.0, 6.4), image_mat('m_sky_wr', os.path.join(TEX, 'sky_heaven_war.png'), 1.12))
box('wr_plat', (12.0, 10.0, 0.36), (WX, 1.2, -0.18), war_rock)
# Floating shattered heavenly boulders flanking the battle!
for idx, (rx, ry, rz, rr) in enumerate([(-4.2, 3.6, 1.8, 0.95), (4.2, 3.8, 2.1, 1.05), (-3.4, 5.2, 3.4, 0.72), (3.6, 5.4, 3.2, 0.78)]):
    sp = sphere(f'wr_rk{idx}', rr, (WX + rx, ry, rz), war_rock, seg=8)
    sp.scale = (1.3, 0.9, 0.8)

WR_SPARKS = []
for i in range(26):
    p = (WX + rnd.uniform(-3.8, 3.8), rnd.uniform(-0.8, 4.4), rnd.uniform(0.35, 4.6))
    sp = sphere(f'wr_sp{i}', rnd.uniform(0.028, 0.052), p, spark_fire if i % 2 == 0 else spark_silv, noline=True, seg=6)
    WR_SPARKS.append((sp, Vector(p), rnd.uniform(1.0, 2.1), rnd.uniform(0, 6.28)))

L_wr_key  = light('L_wr_key',  'AREA',  (WX, -3.0, 5.2), 260, (1.0, 0.82, 0.76), rot=(math.radians(52), 0, 0), size=5.4)
L_wr_bolt = light('L_wr_bolt', 'POINT', (WX,  3.5, 5.8), 140, (1.0, 0.92, 0.78), size=1.4)

# ==============================================================================
# SET 5: QUIET ECLIPSE DUSK CLOUD SEA (REGRET & PEACE)  (X = -90)  s20..s21
# ==============================================================================
EX = -90.0
sky_ec = plane('sky_ec', 30, 18, (EX, 16.0, 6.4), image_mat('m_sky_ec', os.path.join(TEX, 'sky_eclipse_dusk.png'), 1.10))
sp_ec = sphere('ec_floor', 4.6, (EX, 1.8, -2.6), cloud_silv, noline=True, seg=18)
sp_ec.scale = (1.5, 1.15, 0.62)
for i, (dx, dy, dz, r_) in enumerate([(-3.2, 3.4, -0.3, 1.45), (3.2, 3.4, -0.3, 1.45)]):
    c = sphere(f'ec_pf{i}', r_, (EX + dx, dy, dz), cloud_silv, noline=True, seg=12)
    c.scale = (1.35, 0.95, 0.65)

L_ec_key = light('L_ec_key', 'AREA', (EX, -3.0, 5.0), 235, (0.94, 0.88, 0.98), rot=(math.radians(52), 0, 0), size=5.2)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (3 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'soft_moon_orb':           (1.58, 2.37),
    'blazing_sun_orb':         (1.58, 2.37),
    'mayari_one_eye_closeup':  (1.62, 2.43),
    'mayari_reveal':           (1.62, 2.43),
    'mayari_equality_scales':  (1.62, 2.43),
    'mayari_two_eyes_young':   (1.60, 2.40),
    'apolaki_sun_reveal':      (1.62, 2.43),
    'bathala_empty_throne':    (1.58, 2.37),
    'apolaki_demand':          (1.62, 2.43),
    'mayari_refuse_equal':     (1.62, 2.43),
    'mayari_bamboo_fight':     (1.64, 2.46),
    'apolaki_bamboo_swing':    (1.64, 2.46),
    'heaven_clash_sparks':     (1.64, 2.46),
    'blinding_blow_impact':    (1.64, 2.46),
    'mayari_eye_darkened':     (1.60, 2.40),
    'apolaki_horror_freeze':   (1.60, 2.40),
    'apolaki_ashamed_regret':  (1.60, 2.40),
    'apolaki_day_reign':       (1.62, 2.43),
    'mayari_night_reign':      (1.62, 2.43),
    'sun_moon_harmony':        (1.60, 2.40),
    'dropped_bamboo_clubs':    (1.54, 2.31),
    'mayari_scar_light_finale':(1.62, 2.43),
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
    mp.inputs[1].default_value = 0.56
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
            z0 = -0.10 * h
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
    'soft_moon_orb', 'blazing_sun_orb', 'mayari_one_eye_closeup', 'mayari_reveal',
    'mayari_equality_scales', 'mayari_two_eyes_young', 'bathala_empty_throne',
    'mayari_refuse_equal', 'mayari_bamboo_fight', 'heaven_clash_sparks',
    'blinding_blow_impact', 'mayari_eye_darkened', 'mayari_night_reign',
    'sun_moon_harmony', 'dropped_bamboo_clubs', 'mayari_scar_light_finale',
])
A_SEC = Actor('SEC', [
    'apolaki_sun_reveal', 'apolaki_demand', 'apolaki_bamboo_swing',
    'apolaki_horror_freeze', 'apolaki_ashamed_regret', 'apolaki_day_reign',
    'mayari_eye_darkened', 'mayari_reveal',
])
ALL_ACTORS = [A_MAIN, A_SEC]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'mayari_anim.py'), encoding='utf-8').read())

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
ls.linestyle.color = (0.04, 0.05, 0.10)
ls.linestyle.thickness = 1.0
ls.linestyle.alpha = 1.0

fix_interpolation()
out_blend = os.path.join(HERE, 'mayari.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
