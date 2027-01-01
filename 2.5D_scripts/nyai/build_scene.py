"""Build the full 2.5D Nyai Roro Kidul — Queen of the Southern Sea episode in Blender (28 shots, 98.90s, 5 rich 3D Indonesian sets).
Sets:
  1. Dramatic Southern Java Coastline (Parangtritis Beach)  (X = 0)   -> s01..s05, s07, s15..s16, s25..s28
  2. Sunken Emerald Underwater Palace (Indian Ocean)        (X = 45)  -> s06, s11..s12, s18..s21
  3. Stormy Volcanic Cliff & Raging Rogue Wave              (X = -45) -> s09..s10, s13, s17
  4. Samudra Beach Hotel — Room 308 (All-Emerald Suite)     (X = 90)  -> s22..s24
  5. Ancient Javanese Kraton Palace Court (Pendopo)         (X = -90) -> s08, s14

Run: blender -b --python build_scene.py   (writes nyai.blend)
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
    ('s01',  0.00,  3.11),  # If you visit the beaches of southern Java...
    ('s02',  3.11,  6.39),  # Locals will give you one chilling warning.
    ('s03',  6.39, 10.05),  # Never, ever wear the color green.
    ('s04', 10.05, 13.47),  # It's not a fashion rule—it's about survival.
    ('s05', 13.47, 17.39),  # Because green belongs to one terrifying deity.
    ('s06', 17.39, 22.71),  # Meet Nyai Roro Kidul, Queen of the Southern Sea.
    ('s07', 22.71, 25.49),  # And she does not like sharing her color.
    ('s08', 25.49, 29.11),  # Legend says she was once a cursed princess.
    ('s09', 29.11, 33.07),  # Banished from her kingdom, she leaped into the ocean.
    ('s10', 33.07, 37.03),  # The sea healed her and crowned her its queen.
    ('s11', 37.03, 40.43),  # She now rules a palace beneath the Indian Ocean.
    ('s12', 40.43, 43.77),  # Dressed in flowing silk of emerald green.
    ('s13', 43.77, 48.21),  # Commanding massive waves, storms, and ocean spirits.
    ('s14', 48.21, 52.35),  # Even ancient Javanese kings sought her mystical protection.
    ('s15', 52.35, 55.51),  # So what happens if you wear green there?
    ('s16', 55.51, 58.99),  # Locals believe the Queen will spot you instantly.
    ('s17', 58.99, 61.99),  # She'll send a rogue wave to drag you under.
    ('s18', 61.99, 65.63),  # Pulling you down into her sunken kingdom forever.
    ('s19', 65.63, 68.91),  # Not to drown you—but to claim you.
    ('s20', 68.91, 71.77),  # Forcing you to serve as her eternal servant.
    ('s21', 71.77, 75.73),  # Or, if you're unlucky, her captive consort.
    ('s22', 75.73, 78.93),  # Even today, the taboo is taken seriously.
    ('s23', 78.93, 83.25),  # A famous local hotel keeps Room 308 permanently empty.
    ('s24', 83.25, 87.61),  # Decorated entirely in green, reserved just for her.
    ('s25', 87.61, 91.05),  # Science blames the drownings on deadly rip currents.
    ('s26', 91.05, 93.57),  # Locals know better than to test the Queen.
    ('s27', 93.57, 96.99),  # So if you ever swim in southern Java...
    ('s28', 96.99, 98.90),  # Leave the green shirt back at home.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(98.90)
rnd = random.Random(202705)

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
wn['Background'].inputs[0].default_value = (0.02, 0.05, 0.06, 1)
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
    ld.use_shadow = name in ('L_bc_key', 'L_uw_key', 'L_st_key', 'L_ht_key', 'L_kr_key')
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


# ---------------------------------------------------------------- shared Javanese & Oceanic materials
volc_sand  = proc_mat('volc_sand',  'rock',   (0.24, 0.22, 0.22), (0.14, 0.13, 0.14), scale=2.0)  # Black volcanic sand of Parangtritis!
rock_cliff = proc_mat('rock_cliff', 'rock',   (0.18, 0.19, 0.20), (0.09, 0.11, 0.12), scale=1.4)
jade_floor = proc_mat('jade_floor', 'tiles',  (0.08, 0.34, 0.28), (0.04, 0.22, 0.20), (0.18, 0.56, 0.42), 0.9)
emer_velv  = bsdf_mat('emer_velv',  (0.06, 0.36, 0.24), 0.72)
emer_wall  = proc_mat('emer_wall',  'plaster',(0.07, 0.32, 0.22), (0.04, 0.22, 0.15))
teak_kr    = proc_mat('teak_kr',    'wood',   (0.30, 0.16, 0.08), (0.18, 0.09, 0.05))
kraton_flr = proc_mat('kraton_flr', 'tiles',  (0.56, 0.48, 0.38), (0.44, 0.36, 0.28), (0.22, 0.18, 0.14), 1.0)
gold_m     = bsdf_mat('gold',       (0.92, 0.70, 0.18), 0.24, 0.80)
palm_leaf  = bsdf_mat('palm_leaf',  (0.12, 0.36, 0.20), 0.70)
sea_deep   = bsdf_mat('sea_deep',   (0.03, 0.18, 0.20), 0.16, 0.15)
lamp_emer  = emit_mat('lamp_emer',  (0.38, 1.0, 0.72), 4.0)
lamp_gold  = emit_mat('lamp_gold',  (1.0, 0.78, 0.32), 4.2)
spark_emer = emit_mat('spark_emer', (0.42, 1.0, 0.76), 3.6)
spark_gold = emit_mat('spark_gold', (1.0, 0.86, 0.36), 3.6)
bubble_m   = emit_mat('bubble_m',   (0.76, 1.0, 0.94), 2.2)

wave_mat = image_mat('m_wave', os.path.join(TEX, 'wave_emerald.png'), 1.06, alpha=True)

SWAY_PALMS = []
ROLL_WAVES = []
SWING_LAMPS = []


def make_palm(prefix, x, y, z=0.0, scale=1.0, lean=0.14, phase=0.0):
    cyl(f'{prefix}_tr1', 0.14 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), teak_kr, rot=(0.04, lean, 0), seg=10, r2=0.10 * scale, noline=True)
    tx, tz = x + math.sin(lean) * 1.65 * scale, z + 1.85 * scale
    cyl(f'{prefix}_tr2', 0.10 * scale, 1.7 * scale, (tx + math.sin(lean * 1.4) * 0.42 * scale, y, tz + 0.8 * scale), teak_kr, rot=(0.04, lean * 1.4, 0), seg=10, r2=0.07 * scale, noline=True)
    crown = (tx + math.sin(lean * 1.4) * 0.82 * scale, y, tz + 1.62 * scale)
    piv = empty(f'{prefix}_cr', crown)
    for i in range(6):
        ang = i * (2 * math.pi / 6) + 0.2
        fx = crown[0] + math.cos(ang) * 0.92 * scale
        fy = crown[1] + math.sin(ang) * 0.82 * scale
        fz = crown[2] - 0.10 * scale
        b = box(f'{prefix}_fr{i}', (1.72 * scale, 0.34 * scale, 0.06 * scale), (fx, fy, fz), palm_leaf,
                rot=(0.15 * math.sin(ang), 0.30 * math.cos(ang), ang), noline=True, parent=piv)
        b.visible_shadow = False
    SWAY_PALMS.append((piv, phase, rnd.uniform(3.2, 5.5)))
    return piv


def make_javanese_lamp(name, top_loc, scale=1.0, mat=lamp_gold, add_light=False, energy=120, phase=0.0):
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.014 * scale, 0.26 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.13 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.15 * scale, 0.07 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.28 * scale), gold_m, seg=8, noline=True, parent=piv)
    sp = sphere(name + '_body', 0.21 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), mat, noline=True, parent=piv)
    sp.scale = (0.95, 0.95, 1.25)
    cyl(name + '_capB', 0.12 * scale, 0.06 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.70 * scale), gold_m, seg=8, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, (0.68, 1.0, 0.84) if mat == lamp_emer else (1.0, 0.82, 0.46), size=0.35, parent=piv)
    SWING_LAMPS.append((piv, phase, rnd.uniform(4.0, 7.5)))
    return piv


# ==============================================================================
# SET 1: DRAMATIC SOUTHERN JAVA COASTLINE (PARANGTRITIS)  (X = 0)  s01..s05, s07, s15..s16, s25..s28
# ==============================================================================
BX = 0.0
sky_bc = plane('sky_bc', 30, 18, (BX, 16.0, 6.4), image_mat('m_sky_bc', os.path.join(TEX, 'sky_java_beach.png'), 1.08))
box('bc_sand', (22.0, 10.0, 0.30), (BX, 0.0, -0.15), volc_sand)
box('bc_sea',  (24.0, 14.0, 0.20), (BX, 10.0, -0.12), sea_deep, noline=True)
# Coastal volcanic boulders & swaying Javanese coconut palms
for idx, (rx, ry, rr) in enumerate([(-4.2, 3.8, 1.3), (-3.2, 4.8, 0.95), (4.2, 3.8, 1.35), (3.1, 4.9, 0.90)]):
    sp = sphere(f'bc_rk{idx}', rr, (BX + rx, ry, rr * 0.45), rock_cliff, seg=10)
    sp.scale = (1.3, 1.0, 0.85)
make_palm('bc_pL', BX - 4.5, 4.2, 0.0, scale=1.18, lean=-0.16, phase=0.5)
make_palm('bc_pR', BX + 4.5, 4.2, 0.0, scale=1.15, lean=0.16, phase=2.4)

# Rolling emerald ocean wave layers behind the black-sand beach!
for i, (wy, wz, ww, wh, ax, az, spd, ph) in enumerate([
    (5.2, 0.65, 16.0, 2.0, 0.55, 0.14, 1.4, 0.0),
    (7.4, 0.85, 18.0, 2.3, 0.70, 0.18, 1.1, 2.2),
]):
    w = plane(f'bc_wv{i}', ww, wh, (BX, wy, wz), wave_mat)
    ROLL_WAVES.append((w, Vector((BX, wy, wz)), ax, az, spd, ph))

L_bc_key  = light('L_bc_key',  'AREA', (BX - 1.0, -3.2, 5.2), 260, (0.82, 0.98, 0.92), rot=(math.radians(52), 0, 0), size=5.5)
L_bc_emer = light('L_bc_emer', 'SPOT', (BX,  1.2, 6.2), 240, (0.36, 1.0, 0.72), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 2: SUNKEN EMERALD UNDERWATER PALACE (INDIAN OCEAN)  (X = 45)  s06, s11..s12, s18..s21
# ==============================================================================
UX = 45.0
sky_uw = plane('sky_uw', 26, 16, (UX, 13.5, 5.6), image_mat('m_sky_uw', os.path.join(TEX, 'sky_underwater.png'), 1.12))
box('uw_floor', (16.0, 14.0, 0.30), (UX, 1.5, -0.15), jade_floor)
# Ornate carved Javanese underwater palace columns & architrave
for sx in (-3.6, -1.75, 1.75, 3.6):
    cyl(f'uw_col_{sx}', 0.22, 4.8, (UX + sx, 4.6, 2.4), emer_velv, seg=12)
    cyl(f'uw_cb_{sx}',  0.34, 0.35,(UX + sx, 4.6, 0.18), gold_m, seg=12)
    cyl(f'uw_ct_{sx}',  0.32, 0.30,(UX + sx, 4.6, 4.65), gold_m, seg=12)
box('uw_beam', (8.8, 0.45, 0.45), (UX, 4.6, 4.95), gold_m)

# Grand NYAI RORO KIDUL emerald-gold crest signboard
box('uw_pfr', (2.40, 0.10, 0.84), (UX, 4.46, 3.82), gold_m)
plane('uw_plq', 2.26, 0.76, (UX, 4.39, 3.82), image_mat('uw_pm', os.path.join(TEX, 'plaque_nyai.png'), 1.15))

make_javanese_lamp('uw_L1', (UX - 2.3, 2.2, 4.65), 0.84, lamp_emer, add_light=True, energy=140, phase=0.6)
make_javanese_lamp('uw_L2', (UX + 2.3, 2.2, 4.65), 0.84, lamp_emer, add_light=True, energy=140, phase=2.7)

uw_beam = cyl('uw_beam', 0.65, 8.2, (UX, 2.90, 3.9), beam_mat('m_uw_beam', (0.42, 1.0, 0.76), 0.88, 0.20), seg=18, r2=1.90, noline=True)
uw_beam.visible_shadow = False

UW_BUBBLES = []
for i in range(28):
    p = (UX + rnd.uniform(-3.6, 3.6), rnd.uniform(-0.8, 4.4), rnd.uniform(0.3, 4.6))
    sp = sphere(f'uw_bb{i}', rnd.uniform(0.025, 0.052), p, bubble_m if i % 2 == 0 else spark_emer, noline=True, seg=6)
    UW_BUBBLES.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_uw_key  = light('L_uw_key',  'AREA', (UX, -2.8, 4.8), 260, (0.66, 1.0, 0.88), rot=(math.radians(52), 0, 0), size=5.0)
L_uw_gold = light('L_uw_gold', 'SPOT', (UX,  1.2, 6.0), 340, (0.46, 1.0, 0.76), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 3: STORMY VOLCANIC CLIFF & RAGING ROGUE WAVE  (X = -45)  s09..s10, s13, s17
# ==============================================================================
SX = -45.0
sky_st = plane('sky_st', 30, 18, (SX, 16.0, 6.4), image_mat('m_sky_st', os.path.join(TEX, 'sky_storm_cliff.png'), 1.08))
box('st_sea', (24.0, 18.0, 0.30), (SX, 2.0, -0.15), sea_deep, noline=True)
# Dark coastal cliff ledge on foreground/sides
box('st_ledge', (5.4, 3.2, 0.50), (SX, 0.4, 0.15), rock_cliff)
for i, (wy, wz, ww, wh, ax, az, spd, ph) in enumerate([
    (3.2, 0.75, 16.0, 2.4, 0.65, 0.22, 2.0, 0.4),
    (5.8, 1.15, 19.0, 2.9, 0.85, 0.28, 1.6, 2.5),
]):
    w = plane(f'st_wv{i}', ww, wh, (SX, wy, wz), wave_mat)
    ROLL_WAVES.append((w, Vector((SX, wy, wz)), ax, az, spd, ph))

ST_SPRAY = []
for i in range(22):
    p = (SX + rnd.uniform(-3.6, 3.6), rnd.uniform(-0.4, 4.2), rnd.uniform(0.35, 4.2))
    sp = sphere(f'st_sp{i}', rnd.uniform(0.025, 0.048), p, bubble_m, noline=True, seg=6)
    ST_SPRAY.append((sp, Vector(p), rnd.uniform(0.9, 1.9), rnd.uniform(0, 6.28)))

L_st_key  = light('L_st_key',  'AREA',  (SX, -3.0, 5.2), 240, (0.68, 0.96, 0.92), rot=(math.radians(52), 0, 0), size=5.4)
L_st_bolt = light('L_st_bolt', 'POINT', (SX,  4.0, 6.0), 120, (0.58, 1.0, 0.86), size=1.4)

# ==============================================================================
# SET 4: SAMUDRA BEACH HOTEL — ROOM 308 (ALL-EMERALD SUITE)  (X = 90)  s22..s24
# ==============================================================================
HX = 90.0
sky_ht = plane('sky_ht', 22, 14, (HX, 11.0, 4.8), image_mat('m_sky_ht', os.path.join(TEX, 'sky_hotel_green.png'), 1.05))
box('ht_floor', (11.0, 10.0, 0.26), (HX, 0.8, -0.13), jade_floor)
box('ht_ceil',  (11.0, 10.0, 0.24), (HX, 0.8, 4.85), emer_wall, noline=True)
box('ht_wallL', (0.28, 10.0, 4.9),  (HX - 4.0, 0.8, 2.45), emer_wall)
box('ht_wallR', (0.28, 10.0, 4.9),  (HX + 4.0, 0.8, 2.45), emer_wall)
box('ht_wallB', (8.4,  0.28, 4.9),  (HX, 4.5, 2.45), emer_wall)
# Lush vertical emerald velvet drapes & golden trim molding
for sx in (-3.2, -2.5, 2.5, 3.2):
    cyl(f'ht_drp_{sx}', 0.26, 4.6, (HX + sx, 4.2, 2.3), emer_velv, seg=10)
box('ht_mold', (8.2, 0.14, 0.16), (HX, 4.30, 4.55), gold_m, noline=True)

# Iconic Brass ROOM 308 Plaque above center wall!
box('ht_pfr', (2.35, 0.08, 0.82), (HX, 4.34, 3.68), gold_m)
plane('ht_plq', 2.22, 0.74, (HX, 4.29, 3.68), image_mat('ht_pm', os.path.join(TEX, 'plaque_room308.png'), 1.15))

make_javanese_lamp('ht_L1', (HX - 2.0, 1.5, 4.50), 0.78, lamp_emer, add_light=True, energy=125, phase=0.8)
make_javanese_lamp('ht_L2', (HX + 2.0, 1.5, 4.50), 0.78, lamp_emer, add_light=True, energy=125, phase=2.9)

L_ht_key = light('L_ht_key', 'AREA', (HX, -2.5, 4.3), 240, (0.76, 1.0, 0.86), rot=(math.radians(52), 0, 0), size=4.8)

# ==============================================================================
# SET 5: ANCIENT JAVANESE KRATON PALACE COURT (PENDOPO)  (X = -90)  s08, s14
# ==============================================================================
KX = -90.0
sky_kr = plane('sky_kr', 28, 17, (KX, 15.0, 6.2), image_mat('m_sky_kr', os.path.join(TEX, 'sky_kraton_gold.png'), 1.08))
box('kr_floor', (16.0, 14.0, 0.30), (KX, 1.5, -0.15), kraton_flr)
# Carved Javanese teakwood pendopo pillars & gilded roof beam
for sx in (-3.6, -1.6, 1.6, 3.6):
    box(f'kr_col_{sx}', (0.28, 0.28, 4.6), (KX + sx, 4.4, 2.3), teak_kr)
    box(f'kr_cb_{sx}',  (0.46, 0.46, 0.32),(KX + sx, 4.4, 0.16), gold_m)
box('kr_roof', (9.2, 2.8, 0.42), (KX, 4.4, 4.78), teak_kr)
box('kr_gld',  (9.0, 0.16, 0.18),(KX, 4.18, 4.45), gold_m, noline=True)
make_javanese_lamp('kr_L1', (KX - 2.1, 2.0, 4.55), 0.82, lamp_gold, add_light=True, energy=130, phase=1.2)
make_javanese_lamp('kr_L2', (KX + 2.1, 2.0, 4.55), 0.82, lamp_gold, add_light=True, energy=130, phase=3.2)

L_kr_key = light('L_kr_key', 'AREA', (KX, -3.0, 5.0), 275, (1.0, 0.88, 0.66), rot=(math.radians(52), 0, 0), size=5.2)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (3 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'local_warning':        (1.48, 2.22),
    'forbidden_green_shirt':(1.56, 2.34),
    'nyai_reveal':          (1.62, 2.43),
    'nyai_jealous_glare':   (1.62, 2.43),
    'cursed_princess':      (1.54, 2.31),
    'princess_ocean_leap':  (1.56, 2.34),
    'nyai_crowned_sea':     (1.62, 2.43),
    'nyai_emerald_silk':    (1.64, 2.46),
    'nyai_command_storms':  (1.64, 2.46),
    'javanese_king_bow':    (1.52, 2.28),
    'tourist_green_shirt':  (1.48, 2.22),
    'tourist_panic_wave':   (1.48, 2.22),
    'giant_rogue_wave':     (1.74, 2.61),
    'underwater_drag':      (1.52, 2.28),
    'eternal_servant':      (1.48, 2.22),
    'captive_consort':      (1.60, 2.40),
    'room308_door':         (1.56, 2.34),
    'room308_throne':       (1.58, 2.37),
    'rip_current_diagram':  (1.56, 2.34),
    'locals_respect_sea':   (1.58, 2.37),
    'tourist_leave_green':  (1.52, 2.28),
    'ocean_spirits_trio':   (1.64, 2.46),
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
    'forbidden_green_shirt', 'nyai_reveal', 'nyai_jealous_glare', 'cursed_princess',
    'princess_ocean_leap', 'nyai_crowned_sea', 'nyai_emerald_silk', 'nyai_command_storms',
    'giant_rogue_wave', 'underwater_drag', 'captive_consort', 'room308_door',
    'room308_throne', 'rip_current_diagram', 'ocean_spirits_trio',
])
A_SEC = Actor('SEC', [
    'local_warning', 'javanese_king_bow', 'tourist_green_shirt', 'tourist_panic_wave',
    'eternal_servant', 'locals_respect_sea', 'tourist_leave_green', 'ocean_spirits_trio',
    'nyai_jealous_glare', 'nyai_reveal',
])
ALL_ACTORS = [A_MAIN, A_SEC]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'nyai_anim.py'), encoding='utf-8').read())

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
ls.linestyle.color = (0.04, 0.06, 0.08)
ls.linestyle.thickness = 1.0
ls.linestyle.alpha = 1.0

fix_interpolation()
out_blend = os.path.join(HERE, 'nyai.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
