"""Build the full 2.5D Doc Cuoc — The One-Legged God episode in Blender (28 shots, 97.60s, 5 rich 3D sets).
Sets:
  1. Sacred Sam Son Cliff & Doc Cuoc Temple (X = 0)   -> s01..s07, s23..s28
  2. Ancient Sam Son Fishing Village        (X = 45)  -> s08..s09
  3. Stormy Sea & Monster Waters            (X = 90)  -> s10..s11, s19..s20
  4. Burning Shore & Coastal Battlefield    (X = -45) -> s12..s14, s18, s21..s22
  5. Sacred Splitting Peak                  (X = -90) -> s15..s17

Run: blender -b --python build_scene.py   (writes doc_cuoc.blend)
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
    ('s01',  0.00,  4.15),  # In Vietnamese folklore, there is a striking deity.
    ('s02',  4.15,  7.45),  # He doesn't look majestic or complete.
    ('s03',  7.45, 10.93),  # He is a giant with only half a body.
    ('s04', 10.93, 14.71),  # One leg, one arm, and half a face.
    ('s05', 14.71, 18.53),  # Meet Doc Cuoc, the One-Legged God.
    ('s06', 18.53, 21.39),  # He is worshipped along the coast of Sam Son.
    ('s07', 21.39, 25.27),  # And his missing half tells a brutal story.
    ('s08', 25.27, 28.85),  # Long ago, a giant lived among coastal villagers.
    ('s09', 28.85, 32.03),  # He was their fiercest protector and friend.
    ('s10', 32.03, 36.05),  # Then, disaster struck from two sides at once.
    ('s11', 36.05, 40.17),  # Fierce sea monsters terrorized fishermen at sea.
    ('s12', 40.17, 44.45),  # Meanwhile, ruthless invaders attacked the village on land.
    ('s13', 44.45, 47.57),  # The giant was strong, but he was only one.
    ('s14', 47.57, 50.19),  # He couldn't be in two places at once.
    ('s15', 50.19, 54.25),  # Refusing to abandon anyone, he made a choice.
    ('s16', 54.25, 57.39),  # He grabbed a massive axe and swung it.
    ('s17', 57.39, 61.17),  # He literally split his own body in half.
    ('s18', 61.17, 64.27),  # One half stayed ashore to crush the invaders.
    ('s19', 64.27, 67.23),  # The other leaped into the ocean waves.
    ('s20', 67.23, 70.81),  # There, he fought the sea monsters relentlessly.
    ('s21', 70.81, 74.33),  # Both halves battled until peace was restored.
    ('s22', 74.33, 78.21),  # His sacrifice saved the entire coastal region.
    ('s23', 78.21, 81.13),  # Grateful locals built a temple on a cliff.
    ('s24', 81.13, 85.43),  # Today, Doc Cuoc Temple overlooks Sam Son beach.
    ('s25', 85.43, 88.79),  # Fishermen still pray to him before every voyage.
    ('s26', 88.79, 91.77),  # He proves a god doesn't need perfection.
    ('s27', 91.77, 95.09),  # True divinity is measured by sacrifice.
    ('s28', 95.09, 97.60),  # Half a body, but a whole heart.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(97.60)
rnd = random.Random(202607)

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
wn['Background'].inputs[0].default_value = (0.04, 0.045, 0.075, 1)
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
            noise.inputs['Scale'].default_value = 3.2
            noise.inputs['Detail'].default_value = 7
    _mats[name] = m
    return m

def beam_mat(name, color, strength=0.65, opacity=0.28):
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
    # Keep shadows only on primary key lights so EEVEE doesn't rebuild 19 shadow maps/frame
    ld.use_shadow = name in ('L_cl_key', 'L_vil_sun', 'L_sea_key', 'L_bt_fire', 'L_pk_key')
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

# ---------------------------------------------------------------- shared materials & props
rock_cliff  = proc_mat('rock_cliff', 'rock', (0.24, 0.22, 0.24), (0.14, 0.13, 0.16), scale=1.2)
rock_dark   = proc_mat('rock_dark',  'rock', (0.10, 0.12, 0.15), (0.05, 0.07, 0.10), scale=1.4)
stone_step  = proc_mat('stone_step', 'tiles', (0.36, 0.34, 0.33), (0.28, 0.26, 0.25), (0.12, 0.11, 0.11), 1.0)
sand_m      = proc_mat('sand',       'rock', (0.76, 0.66, 0.48), (0.62, 0.52, 0.36), scale=2.0)
sea_calm    = bsdf_mat('sea_calm',   (0.06, 0.26, 0.34), 0.22, 0.15)
sea_storm   = bsdf_mat('sea_storm',  (0.03, 0.12, 0.17), 0.18, 0.20)
red_lacquer = bsdf_mat('red_lacquer',(0.62, 0.09, 0.08), 0.38)
tile_vn     = bsdf_mat('tile_vn',    (0.56, 0.15, 0.10), 0.65)  # Vietnamese red clay roof tiles
thatch_m    = proc_mat('thatch',     'wood', (0.58, 0.46, 0.26), (0.42, 0.32, 0.16), scale=2.5)
wood_warm   = proc_mat('wood_warm',  'wood', (0.32, 0.18, 0.09), (0.20, 0.11, 0.05))
wood_char   = proc_mat('wood_char',  'wood', (0.10, 0.07, 0.06), (0.05, 0.03, 0.03))
gold_m      = bsdf_mat('gold',       (0.88, 0.66, 0.18), 0.26, 0.74)
bronze_m    = bsdf_mat('bronze',     (0.32, 0.26, 0.16), 0.42, 0.68)
palm_leaf   = bsdf_mat('palm_leaf',  (0.14, 0.38, 0.18), 0.72)
wall_cream  = proc_mat('wall_cream', 'plaster', (0.82, 0.76, 0.64), (0.72, 0.66, 0.54))
lantern_red = emit_mat('lantern_red',(1.0, 0.30, 0.16), 4.6)
lantern_gld = emit_mat('lantern_gld',(1.0, 0.74, 0.28), 4.4)
flame_fire  = emit_mat('flame_fire', (1.0, 0.48, 0.12), 9.0)
spark_gold  = emit_mat('spark_gold', (1.0, 0.82, 0.34), 3.4)
spark_sea   = emit_mat('spark_sea',  (0.55, 0.94, 0.98), 2.8)
smoke_m     = beam_mat('smoke',      (0.95, 0.92, 0.96), strength=0.85, opacity=0.22)

cloud_mat = image_mat('m_cloud', os.path.join(TEX, 'cloud_cutout.png'), 0.95, alpha=True)
wave_mat  = image_mat('m_wave',  os.path.join(TEX, 'wave_foam.png'),    1.05, alpha=True)

SWING_LANTERNS = []
SWAY_PALMS     = []
ROLL_WAVES     = []

def make_lantern(name, top_loc, scale=1.0, mat=lantern_red, add_light=False, energy=110, color=(1.0, 0.54, 0.26), phase=0.0):
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.26 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.13 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.11 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.26 * scale), gold_m, seg=10, noline=True, parent=piv)
    sp = sphere(name + '_body', 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.46 * scale), mat, noline=True, parent=piv)
    sp.scale = (1.0, 1.0, 1.18)
    cyl(name + '_capB', 0.11 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.66 * scale), gold_m, seg=10, noline=True, parent=piv)
    cyl(name + '_tas',  0.025 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.80 * scale), red_lacquer, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.46 * scale), energy, color, size=0.3, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(5.0, 9.5)))
    return piv

def make_palm(prefix, x, y, z=0.0, scale=1.0, lean=0.12, phase=0.0):
    """Coastal Vietnamese coconut palm with swaying frond crown."""
    cyl(f'{prefix}_tr1', 0.15 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), wood_warm, rot=(0.05, lean, 0), seg=10, r2=0.11 * scale, noline=True)
    tx, tz = x + math.sin(lean) * 1.65 * scale, z + 1.85 * scale
    cyl(f'{prefix}_tr2', 0.11 * scale, 1.7 * scale, (tx + math.sin(lean * 1.4) * 0.45 * scale, y, tz + 0.8 * scale), wood_warm, rot=(0.04, lean * 1.4, 0), seg=10, r2=0.08 * scale, noline=True)
    crown_loc = (tx + math.sin(lean * 1.4) * 0.85 * scale, y, tz + 1.62 * scale)
    piv = empty(f'{prefix}_cr', crown_loc)
    for i in range(6):
        ang = i * (2 * math.pi / 6) + 0.2
        fx = crown_loc[0] + math.cos(ang) * 0.95 * scale
        fy = crown_loc[1] + math.sin(ang) * 0.85 * scale
        fz = crown_loc[2] - 0.10 * scale
        b = box(f'{prefix}_fr{i}', (1.75 * scale, 0.36 * scale, 0.06 * scale), (fx, fy, fz), palm_leaf,
                rot=(0.15 * math.sin(ang), 0.32 * math.cos(ang), ang), noline=True, parent=piv)
        b.visible_shadow = False
    SWAY_PALMS.append((piv, phase, rnd.uniform(3.0, 5.5)))
    return piv

def make_vn_temple(prefix, cx, cy, z0=0.0, width=5.0, height=3.8, plaque_tex='plaque_doccuoc.png'):
    """Traditional Vietnamese cliffside temple (Đền Độc Cước) with curved red-tile roofs & gold plaque."""
    # Stone platform & steps
    box(f'{prefix}_plat', (width + 1.4, 3.6, 0.42), (cx, cy, z0 + 0.21), stone_step)
    box(f'{prefix}_st1',  (2.8, 0.65, 0.22), (cx, cy - 2.05, z0 + 0.11), stone_step)
    box(f'{prefix}_st2',  (2.5, 0.45, 0.36), (cx, cy - 1.78, z0 + 0.18), stone_step)
    # Inner sanctuary back wall
    box(f'{prefix}_back', (width + 0.2, 0.28, height - 0.4), (cx, cy + 1.35, z0 + 0.42 + (height - 0.4) / 2), wall_cream)
    # 4 Crimson lacquered columns
    for sx in (-1, -0.45, 0.45, 1):
        px = cx + sx * (width / 2)
        cyl(f'{prefix}_col_{sx}', 0.15, height - 0.3, (px, cy - 1.25, z0 + 0.42 + (height - 0.3) / 2), red_lacquer)
        box(f'{prefix}_cb_{sx}', (0.38, 0.38, 0.24), (px, cy - 1.25, z0 + 0.54), stone_step)
    # Top crimson & gold beams
    box(f'{prefix}_beam1', (width + 0.8, 0.28, 0.24), (cx, cy - 1.25, z0 + height + 0.02), red_lacquer)
    box(f'{prefix}_beam2', (width + 0.5, 0.20, 0.16), (cx, cy - 1.25, z0 + height - 0.38), gold_m)
    # Two-tier Vietnamese red clay tiled roof with upturned corners (đao cong)
    box(f'{prefix}_r1', (width + 1.8, 3.6, 0.22), (cx, cy, z0 + height + 0.32), tile_vn)
    box(f'{prefix}_r2', (width + 0.5, 2.3, 0.28), (cx, cy, z0 + height + 0.72), tile_vn)
    box(f'{prefix}_ridge', (width + 0.7, 0.18, 0.20), (cx, cy, z0 + height + 0.96), gold_m)
    for sx in (-1, 1):
        box(f'{prefix}_eave1_{sx}', (0.65, 3.6, 0.14), (cx + sx * (width / 2 + 1.15), cy, z0 + height + 0.48), tile_vn, rot=(0, sx * math.radians(-26), 0))
        box(f'{prefix}_eave2_{sx}', (0.52, 2.3, 0.14), (cx + sx * (width / 2 + 0.42), cy, z0 + height + 0.86), tile_vn, rot=(0, sx * math.radians(-28), 0))
    if plaque_tex:
        box(f'{prefix}_pfr', (2.05, 0.08, 0.72), (cx, cy - 1.40, z0 + height - 0.22), gold_m)
        plane(f'{prefix}_plq', 1.92, 0.65, (cx, cy - 1.45, z0 + height - 0.22), image_mat(prefix + '_pm', os.path.join(TEX, plaque_tex), 1.18))

def make_hut(prefix, cx, cy, z0=0.0, scale=1.0, charred=False):
    """Traditional Vietnamese coastal thatched hut (nhà tranh)."""
    wm = wood_char if charred else wall_cream
    tm = wood_char if charred else thatch_m
    pm = wood_char if charred else wood_warm
    box(f'{prefix}_body', (3.1 * scale, 2.4 * scale, 1.85 * scale), (cx, cy, z0 + 0.92 * scale), wm)
    box(f'{prefix}_door', (0.78 * scale, 0.08 * scale, 1.35 * scale), (cx, cy - 1.22 * scale, z0 + 0.68 * scale), pm)
    # Pitched thatched roof
    box(f'{prefix}_rfL', (3.8 * scale, 1.75 * scale, 0.18 * scale), (cx, cy - 0.72 * scale, z0 + 2.28 * scale), tm, rot=(math.radians(32), 0, 0))
    box(f'{prefix}_rfR', (3.8 * scale, 1.75 * scale, 0.18 * scale), (cx, cy + 0.72 * scale, z0 + 2.28 * scale), tm, rot=(math.radians(-32), 0, 0))
    box(f'{prefix}_rdg', (3.9 * scale, 0.22 * scale, 0.22 * scale), (cx, cy, z0 + 2.75 * scale), pm)

def add_wave_layer(name, x, y, z, w, h, amp_x=0.9, amp_z=0.18, speed=1.0, phase=0.0):
    ob = plane(name, w, h, (x, y, z), wave_mat)
    ob.visible_shadow = False
    ROLL_WAVES.append((ob, Vector((x, y, z)), amp_x, amp_z, speed, phase))
    return ob

# ==============================================================================
# SET 1: SACRED SAM SON CLIFF & DOC CUOC TEMPLE (X = 0) — s01..s07, s23..s28
# ==============================================================================
TX = 0.0
# Sea below & dramatic rocky cliff promontory
box('cl_sea',   (32, 28, 0.2), (TX, 8.0, -1.6), sea_calm)
box('cl_cliff', (10.5, 13.0, 2.0), (TX, 4.5, -1.0), rock_cliff)
# Jagged side cliff boulders for rich silhouette framing
for i, (rx, ry, rz, sx, sy, sz) in enumerate([
    (-4.6, 2.0, 0.4, 2.2, 2.5, 1.6), (4.7, 2.4, 0.5, 2.4, 2.6, 1.8),
    (-3.9, 6.2, 0.6, 2.0, 2.4, 2.0), (4.1, 6.5, 0.7, 2.2, 2.5, 2.1),
    (-5.6, 8.8, -0.4, 3.0, 3.0, 2.4), (5.8, 9.0, -0.3, 3.2, 3.0, 2.5),
]):
    box(f'cl_rk{i}', (sx, sy, sz), (TX + rx, ry, rz), rock_cliff, rot=(0.08 * i, -0.06 * i, 0.35 * i))

# Temple perched atop the Sam Son cliff
make_vn_temple('dc_tmp', TX, 8.6, z0=0.0, width=5.0, height=3.8, plaque_tex='plaque_doccuoc.png')
# Bronze incense cauldron (đỉnh đồng) in courtyard
cyl('cl_urn',  0.38, 0.62, (TX, 5.2, 0.36), bronze_m, r2=0.48)
cyl('cl_urnR', 0.50, 0.08, (TX, 5.2, 0.68), gold_m)
# Swaying temple lanterns & coastal palms
make_lantern('cl_l1', (TX - 1.95, 7.1, 3.65), scale=0.92, add_light=True, energy=160, phase=0.3)
make_lantern('cl_l2', (TX + 1.95, 7.1, 3.65), scale=0.92, add_light=True, energy=160, phase=1.9)
make_lantern('cl_l3', (TX - 3.25, 4.4, 3.10), scale=0.82, mat=lantern_gld, add_light=True, energy=120, color=(1.0, 0.76, 0.36), phase=3.1)
make_lantern('cl_l4', (TX + 3.25, 4.4, 3.10), scale=0.82, mat=lantern_gld, add_light=True, energy=120, color=(1.0, 0.76, 0.36), phase=4.5)
make_palm('cl_palmL', TX - 4.3, 6.8, 0.0, scale=1.12, lean=-0.16, phase=0.4)
make_palm('cl_palmR', TX + 4.4, 6.5, 0.0, scale=1.08, lean= 0.18, phase=2.1)

# Dual backdrops: Dusk moon (Part I) & Radiant Golden Sunrise (Part IV)
sky_cl_dusk = plane('sky_cl_dusk', 32, 20, (TX, 18.8, 7.6), image_mat('m_sky_dusk',    os.path.join(TEX, 'sky_coast_dusk.png'),    1.18))
sky_cl_dawn = plane('sky_cl_dawn', 32, 20, (TX, 18.6, 7.6), image_mat('m_sky_sunrise', os.path.join(TEX, 'sky_sunrise_peace.png'), 1.24))

# Rolling wave crests & drifting clouds at Set 1
add_wave_layer('cl_wv1', TX - 5.2, 12.2, -0.55, 11.0, 2.2, amp_x=0.85, amp_z=0.16, speed=0.9, phase=0.0)
add_wave_layer('cl_wv2', TX + 5.2, 13.4, -0.35, 11.5, 2.3, amp_x=-0.95, amp_z=0.18, speed=1.1, phase=2.1)

CL_CLOUDS = []
for i, (cx_, cy_, cz_, w_) in enumerate([(-3.8, 12.5, 4.8, 5.2), (4.2, 13.5, 5.8, 5.6), (-2.0, 14.8, 7.0, 6.2), (2.8, 11.6, 3.6, 4.4)]):
    ob = plane(f'cl_cloud{i}', w_, w_ * 0.4, (TX + cx_, cy_, cz_), cloud_mat)
    CL_CLOUDS.append((ob, Vector(ob.location)))

CL_SMOKE = []
for i in range(14):
    p = (TX + rnd.uniform(-0.14, 0.14), 5.2 + rnd.uniform(-0.12, 0.12), 0.78 + i * 0.22)
    sp = sphere(f'cl_smk{i}', rnd.uniform(0.045, 0.085), p, smoke_m, noline=True, seg=8)
    CL_SMOKE.append((sp, Vector(p), i))

CL_SPARKS = []
for i in range(28):
    p = (TX + rnd.uniform(-3.6, 3.6), rnd.uniform(1.0, 9.5), rnd.uniform(0.4, 5.0))
    sp = sphere(f'cl_spk{i}', rnd.uniform(0.022, 0.038), p, spark_gold, noline=True, seg=6)
    CL_SPARKS.append((sp, Vector(p), rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.28)))

# Translucent golden divine light shaft positioned BEHIND character (y=4.5) so character stays crisp!
sun_beam_m = beam_mat('sun_beam_m', (1.0, 0.85, 0.44), strength=1.15, opacity=0.20)
cl_beam = cyl('cl_beam', 1.45, 9.5, (TX, 4.55, 4.6), sun_beam_m, r2=0.52, noline=True)
cl_beam.visible_shadow = False

L_cl_key  = light('L_cl_key',  'AREA',  (TX, -2.6, 4.6), 270, (1.0, 0.86, 0.72), rot=(math.radians(52), 0, 0), size=5.0)
L_cl_rim  = light('L_cl_rim',  'AREA',  (TX, 12.5, 6.8), 420, (1.0, 0.80, 0.52), rot=(math.radians(-62), 0, 0), size=5.5)
L_cl_gold = light('L_cl_gold', 'POINT', (TX, 3.2, 2.4),  160, (1.0, 0.78, 0.36), size=0.9)

# ==============================================================================
# SET 2: ANCIENT SAM SON FISHING VILLAGE (X = 45) — s08..s09
# ==============================================================================
VX = 45.0
box('vil_sand', (26, 22, 0.2), (VX, 4.0, -0.1), sand_m)
box('vil_sea',  (32, 16, 0.2), (VX, 15.0, -0.25), sea_calm)
plane('sky_vil', 32, 20, (VX, 18.8, 7.6), image_mat('m_sky_vil', os.path.join(TEX, 'sky_village_warm.png'), 1.18))

make_hut('vil_hL', VX - 4.1, 6.8, 0.0, scale=1.05)
make_hut('vil_hR', VX + 4.3, 7.2, 0.0, scale=1.00)
# Bamboo fence posts & coastal palms
for i, fx in enumerate((-5.2, -3.4, -1.8, 2.0, 3.6, 5.2)):
    cyl(f'vil_fp{i}', 0.055, 0.95, (VX + fx, 9.5, 0.48), wood_warm)
box('vil_fr1', (11.0, 0.07, 0.07), (VX, 9.5, 0.68), wood_warm)
make_palm('vil_pL', VX - 2.9, 8.6, 0.0, scale=1.18, lean=-0.15, phase=0.8)
make_palm('vil_pR', VX + 3.0, 8.4, 0.0, scale=1.15, lean= 0.14, phase=2.4)
make_lantern('vil_l1', (VX - 2.3, 5.8, 2.9), scale=0.78, mat=lantern_gld, add_light=True, energy=120, phase=1.0)
make_lantern('vil_l2', (VX + 2.4, 6.0, 2.9), scale=0.78, mat=lantern_gld, add_light=True, energy=120, phase=2.7)
add_wave_layer('vil_wv1', VX, 11.4, 0.45, 16.0, 1.6, amp_x=0.75, amp_z=0.10, speed=0.7, phase=1.0)

L_vil_sun = light('L_vil_sun', 'AREA', (VX, -2.5, 6.2), 420, (1.0, 0.90, 0.74), rot=(math.radians(48), 0, 0), size=6.0)
L_vil_sky = light('L_vil_sky', 'AREA', (VX, 10.0, 7.0), 260, (0.72, 0.88, 1.0), rot=(math.radians(-50), 0, 0), size=6.5)

# ==============================================================================
# SET 3: STORMY SEA & MONSTER WATERS (X = 90) — s10..s11, s19..s20
# ==============================================================================
SX = 90.0
box('sea_floor', (34, 28, 0.2), (SX, 6.0, -0.35), sea_storm)
plane('sky_sea', 34, 21, (SX, 19.0, 7.8), image_mat('m_sky_sea', os.path.join(TEX, 'sky_storm_sea.png'), 1.25))

# Jagged storm sea stacks flanking the ocean channel
for i, (rx, ry, rz, sx, sy, sz) in enumerate([
    (-5.2, 7.5, 1.1, 2.4, 2.6, 3.2), (5.5, 8.2, 1.4, 2.8, 2.6, 3.6),
    (-6.8, 12.2, 1.6, 3.2, 2.8, 4.2), (6.6, 12.8, 1.5, 3.0, 2.8, 4.0),
]):
    box(f'sea_rk{i}', (sx, sy, sz), (SX + rx, ry, rz), rock_dark, rot=(0.12, -0.15 * (1 if i % 2 else -1), 0.3 * i))

# 4 layered rolling ocean wave walls for true 2.5D depth!
add_wave_layer('sea_wv1', SX, 1.8,  0.32, 14.0, 1.7, amp_x=1.2,  amp_z=0.22, speed=1.45, phase=0.2)
add_wave_layer('sea_wv2', SX, 4.8,  0.55, 16.0, 2.1, amp_x=-1.4, amp_z=0.28, speed=1.65, phase=1.8)
add_wave_layer('sea_wv3', SX, 8.4,  0.85, 19.0, 2.5, amp_x=1.5,  amp_z=0.30, speed=1.35, phase=3.4)
add_wave_layer('sea_wv4', SX, 12.5, 1.15, 22.0, 2.8, amp_x=-1.3, amp_z=0.25, speed=1.15, phase=4.9)

SEA_SPRAY = []
for i in range(30):
    p = (SX + rnd.uniform(-4.5, 4.5), rnd.uniform(1.0, 9.0), rnd.uniform(0.3, 4.2))
    sp = sphere(f'sea_spr{i}', rnd.uniform(0.024, 0.046), p, spark_sea, noline=True, seg=6)
    SEA_SPRAY.append((sp, Vector(p), rnd.uniform(0.8, 1.8), rnd.uniform(0, 6.28)))

L_sea_key  = light('L_sea_key',  'AREA', (SX, -2.5, 5.2), 260, (0.58, 0.86, 1.0), rot=(math.radians(48), 0, 0), size=5.5)
L_sea_bolt = light('L_sea_bolt', 'AREA', (SX,  5.0, 9.0),  80, (0.82, 0.94, 1.0), rot=(0, 0, 0), size=8.0)
L_sea_gold = light('L_sea_gold', 'POINT',(SX,  3.8, 2.5),   0, (1.0, 0.80, 0.36), size=1.0)

# ==============================================================================
# SET 4: BURNING SHORE & BATTLEFIELD (X = -45) — s12..s14, s18, s21..s22
# ==============================================================================
BX = -45.0
box('bt_ground', (28, 24, 0.2), (BX, 5.0, -0.1), rock_cliff)
plane('sky_bt_fire',  34, 21, (BX, 19.0, 7.8), image_mat('m_sky_fire',  os.path.join(TEX, 'sky_battle_fire.png'),   1.22))
plane('sky_bt_peace', 34, 21, (BX, 18.8, 7.8), image_mat('m_sky_bt_pc', os.path.join(TEX, 'sky_sunrise_peace.png'), 1.20))
sky_bt_peace = bpy.data.objects['sky_bt_peace']

# Charred village huts & defensive timber palisade stakes
make_hut('bt_hL', BX - 4.6, 8.2, 0.0, scale=1.0, charred=True)
make_hut('bt_hR', BX + 4.8, 8.6, 0.0, scale=0.95, charred=True)
for i, px in enumerate((-3.8, -3.1, -2.4, 2.4, 3.1, 3.8)):
    cyl(f'bt_stk{i}', 0.11, 1.85, (BX + px, 7.0, 0.92), wood_char, rot=(0.06, 0.08 * (1 if i % 2 else -1), 0), r2=0.03)
add_wave_layer('bt_wv', BX - 4.5, 11.5, 0.55, 12.0, 2.1, amp_x=1.0, amp_z=0.20, speed=1.2, phase=0.9)

# Flickering 3D battle fires & rising glowing embers
BT_FLAMES = []
for i, (fx, fy, fz, sc_) in enumerate([
    (-3.2, 6.2, 0.55, 0.36), (3.4, 6.4, 0.55, 0.38),
    (-4.5, 7.2, 2.25, 0.42), (4.6, 7.6, 2.10, 0.40),
    (-1.8, 9.2, 0.65, 0.32), (2.1, 9.0, 0.65, 0.32),
]):
    fl = sphere(f'bt_fl{i}', sc_, (BX + fx, fy, fz), flame_fire, noline=True, seg=8)
    fl.scale = (0.75, 0.75, 1.55)
    BT_FLAMES.append((fl, Vector(fl.location), sc_))

BT_EMBERS = []
for i in range(34):
    p = (BX + rnd.uniform(-4.8, 4.8), rnd.uniform(0.5, 9.5), rnd.uniform(0.2, 4.8))
    sp = sphere(f'bt_emb{i}', rnd.uniform(0.022, 0.042), p, flame_fire if i % 2 else spark_gold, noline=True, seg=6)
    BT_EMBERS.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_bt_fire = light('L_bt_fire', 'AREA',  (BX, -2.0, 4.6), 310, (1.0, 0.50, 0.22), rot=(math.radians(52), 0, 0), size=5.5)
L_bt_back = light('L_bt_back', 'AREA',  (BX, 11.5, 5.5), 340, (1.0, 0.42, 0.16), rot=(math.radians(-58), 0, 0), size=6.0)
L_bt_sea  = light('L_bt_sea',  'POINT', (BX - 4.2, 3.5, 3.0), 160, (0.35, 0.78, 1.0), size=1.2)

# ==============================================================================
# SET 5: SACRED SPLITTING PEAK (X = -90) — s15..s17
# ==============================================================================
PX = -90.0
# Monolithic rocky cliff peak pedestal
box('pk_base', (14, 14, 2.2), (PX, 4.5, -1.1), rock_dark)
box('pk_top',  (5.6, 5.6, 0.55), (PX, 4.0, 0.25), rock_cliff)
for i, (rx, ry, rz, sx, sy, sz) in enumerate([
    (-3.8, 5.4, 0.9, 2.2, 2.4, 2.5), (3.9, 5.6, 1.0, 2.3, 2.4, 2.6),
    (-5.2, 9.2, 1.8, 3.0, 2.8, 4.0), (5.4, 9.5, 1.9, 3.1, 2.8, 4.2),
]):
    box(f'pk_rk{i}', (sx, sy, sz), (PX + rx, ry, rz), rock_dark, rot=(0.1 * i, -0.08 * i, 0.4 * i))

plane('sky_pk', 34, 21, (PX, 19.0, 7.8), image_mat('m_sky_split', os.path.join(TEX, 'sky_split_divine.png'), 1.32))

# Blazing divine vertical splitting beam positioned BEHIND character (y=4.9) for crisp silhouette!
split_beam_m = beam_mat('split_beam_m', (1.0, 0.88, 0.48), strength=1.55, opacity=0.26)
pk_beam = cyl('pk_beam', 1.35, 11.0, (PX, 4.95, 5.2), split_beam_m, r2=0.55, noline=True)
pk_beam.visible_shadow = False

PK_CLOUDS = []
for i, (cx_, cy_, cz_, w_) in enumerate([(-3.5, 10.5, 3.4, 5.0), (3.8, 11.2, 4.6, 5.4), (-2.2, 13.0, 6.2, 6.0)]):
    ob = plane(f'pk_cld{i}', w_, w_ * 0.4, (PX + cx_, cy_, cz_), cloud_mat)
    PK_CLOUDS.append((ob, Vector(ob.location)))

PK_SPARKS = []
for i in range(36):
    p = (PX + rnd.uniform(-3.6, 3.6), rnd.uniform(1.2, 7.2), rnd.uniform(0.5, 5.4))
    sp = sphere(f'pk_spk{i}', rnd.uniform(0.025, 0.048), p, spark_gold, noline=True, seg=6)
    PK_SPARKS.append((sp, Vector(p), rnd.uniform(0.9, 2.0), rnd.uniform(0, 6.28)))

L_pk_key  = light('L_pk_key',  'AREA',  (PX, -2.2, 4.8), 260, (0.86, 0.86, 1.0), rot=(math.radians(52), 0, 0), size=5.0)
L_pk_gold = light('L_pk_gold', 'SPOT',  (PX,  4.0, 9.2), 180, (1.0, 0.86, 0.42), rot=(0, 0, 0), size=0.45, spot=42)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (4 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'doccuoc_deity':         (1.42, 2.13),
    'doccuoc_half_detail':   (1.46, 2.19),
    'doccuoc_heart_glow':    (1.46, 2.19),
    'doccuoc_land_smash':    (1.56, 2.34),
    'doccuoc_sea_leap':      (1.52, 2.28),
    'doccuoc_sea_battle':    (1.56, 2.34),
    'doccuoc_temple_statue': (1.36, 2.04),
    'giant_friendly':        (1.48, 2.22),
    'giant_protector':       (1.48, 2.22),
    'giant_dilemma':         (1.52, 2.28),
    'giant_axe_raise':       (1.54, 2.31),
    'giant_split_climax':    (1.62, 2.43),
    'villagers_happy':       (1.36, 1.63),
    'villagers_build':       (1.38, 1.65),
    'villagers_pray':        (1.34, 1.60),
    'fishermen_panic':       (1.78, 1.64),
    'fishermen_pray_boat':   (1.78, 1.64),
    'sea_monster_roar':      (1.88, 2.19),
    'sea_monster_struck':    (1.88, 2.19),
    'invaders_attack':       (1.72, 1.93),
    'invaders_crushed':      (1.74, 1.95),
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
    mp.inputs[1].default_value = 0.62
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
    'doccuoc_deity', 'doccuoc_half_detail', 'doccuoc_heart_glow',
    'doccuoc_land_smash', 'doccuoc_sea_leap', 'doccuoc_sea_battle', 'doccuoc_temple_statue',
    'giant_friendly', 'giant_protector', 'giant_dilemma', 'giant_axe_raise', 'giant_split_climax',
])
A_SEC = Actor('SEC', [
    'doccuoc_sea_battle', 'doccuoc_temple_statue',
    'villagers_happy', 'villagers_build', 'villagers_pray',
    'fishermen_panic', 'fishermen_pray_boat',
    'sea_monster_roar', 'sea_monster_struck',
    'invaders_attack', 'invaders_crushed',
])
A_EXT1 = Actor('EXT1', ['villagers_happy', 'villagers_pray', 'fishermen_panic', 'fishermen_pray_boat', 'sea_monster_roar', 'invaders_attack'])
A_EXT2 = Actor('EXT2', ['villagers_happy', 'villagers_pray', 'invaders_attack'])
ALL_ACTORS = [A_MAIN, A_SEC, A_EXT1, A_EXT2]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'doccuoc_anim.py'), encoding='utf-8').read())

# ---------------------------------------------------------------- Freestyle ink outlines (culled to active camera frustum!)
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
out_blend = os.path.join(HERE, 'doc_cuoc.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
