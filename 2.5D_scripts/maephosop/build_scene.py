"""Build the full 2.5D Mae Phosop — Thai & Lao Rice Goddess episode in Blender (28 shots, 97.34s, 5 rich 3D Thai/Lao sets).
Sets:
  1. Golden Emerald Rice Terraces & Thai Teak Sala Shrine (X = 0)   -> s01..s03, s05..s07, s28
  2. Ancient Pre-Buddhist Golden Stupa & Lotus Sanctuary  (X = 45)  -> s04, s15
  3. Blooming Rice Field Offering Altar (Chaleo Shrine)   (X = 90)  -> s08..s14, s18..s19
  4. Parched Barren Drought Field & Stormy Sky            (X = -45) -> s16..s17
  5. Warm Teakwood Thai Rice Barn & Family Dining Home    (X = -90) -> s20..s27

Run: blender -b --python build_scene.py   (writes maephosop.blend)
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
    ('s01',  0.00,  4.35),  # Across Thailand and Laos, rice is sacred.
    ('s02',  4.35,  7.93),  # It's not just food—it has a soul.
    ('s03',  7.93, 12.59),  # Meet Mae Phosop, the ancient Rice Goddess.
    ('s04', 12.59, 15.43),  # She is older than Buddhism in the region.
    ('s05', 15.43, 19.47),  # Depicted as a graceful woman in golden silk.
    ('s06', 19.47, 23.21),  # Holding a bundle of freshly harvested grain.
    ('s07', 23.21, 26.03),  # And farmers treat her like a pregnant mother.
    ('s08', 26.03, 29.05),  # When rice stalks swell with new grain...
    ('s09', 29.05, 33.05),  # Locals believe Mae Phosop is expecting a child.
    ('s10', 33.05, 35.49),  # Just like any mother, she has cravings.
    ('s11', 35.49, 38.93),  # So farmers bring gifts straight to the fields.
    ('s12', 38.93, 43.03),  # They offer sour fruits like tamarind and oranges.
    ('s13', 43.03, 46.73),  # They even lay out mirrors, combs, and perfume.
    ('s14', 46.73, 49.69),  # All to keep the goddess happy and calm.
    ('s15', 49.69, 54.61),  # Because Mae Phosop is famously gentle and shy.
    ('s16', 54.61, 58.15),  # Loud noises or anger can scare her away.
    ('s17', 58.15, 62.15),  # If she flees, the entire harvest fails.
    ('s18', 62.15, 65.99),  # Before cutting a single stalk, farmers apologize.
    ('s19', 65.99, 69.19),  # They whisper sweet words to invite her home.
    ('s20', 69.19, 71.69),  # Guiding her spirit safely into the barn.
    ('s21', 71.69, 74.61),  # So the family won't starve next year.
    ('s22', 74.61, 78.27),  # Even today, her quiet legacy lives on.
    ('s23', 78.27, 81.07),  # Children are taught never to waste rice.
    ('s24', 81.07, 84.31),  # Stepping on a grain is a deep disrespect.
    ('s25', 84.31, 87.73),  # Some still press their palms together before eating.
    ('s26', 87.73, 90.89),  # Silently thanking the mother who feeds them.
    ('s27', 90.89, 94.15),  # A reminder that our daily meals are precious.
    ('s28', 94.15, 97.34),  # And every single grain deserves our gratitude.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(97.34)
rnd = random.Random(202703)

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
wn['Background'].inputs[0].default_value = (0.04, 0.042, 0.06, 1)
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
    ld.use_shadow = name in ('L_pd_key', 'L_tp_key', 'L_al_key', 'L_dr_key', 'L_hm_key')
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


# ---------------------------------------------------------------- shared Thai/Lao materials
teak_flr   = proc_mat('teak_flr',   'planks', (0.44, 0.25, 0.12), (0.32, 0.17, 0.08), (0.14, 0.07, 0.03), 1.0)
teak_dark  = proc_mat('teak_dark',  'wood',   (0.24, 0.13, 0.07), (0.14, 0.08, 0.04))
bamboo_m   = proc_mat('bamboo_m',   'wood',   (0.66, 0.56, 0.28), (0.50, 0.42, 0.18), scale=2.2)
paddy_grn  = proc_mat('paddy_grn',  'rock',   (0.24, 0.52, 0.16), (0.16, 0.38, 0.11), scale=1.8)
paddy_gld  = proc_mat('paddy_gld',  'rock',   (0.76, 0.62, 0.18), (0.58, 0.44, 0.12), scale=2.0)
dry_crack  = proc_mat('dry_crack',  'rock',   (0.36, 0.26, 0.17), (0.22, 0.15, 0.10), scale=1.6)
thai_tile  = bsdf_mat('thai_tile',  (0.64, 0.18, 0.10), 0.52)   # Thai terracotta-crimson temple roof
thai_grn   = bsdf_mat('thai_grn',   (0.10, 0.42, 0.28), 0.50)   # Emerald trim on Thai sala roof
gold_m     = bsdf_mat('gold',       (0.92, 0.70, 0.18), 0.24, 0.80)
stone_m    = proc_mat('stone_m',    'tiles',  (0.46, 0.43, 0.38), (0.36, 0.33, 0.29), (0.18, 0.16, 0.14), 0.9)
pond_blu   = bsdf_mat('pond_blu',   (0.08, 0.32, 0.42), 0.16, 0.14)
lotus_pnk  = bsdf_mat('lotus_pnk',  (0.96, 0.60, 0.74), 0.56, 0.0, emit=(0.98, 0.68, 0.80), emit_strength=0.25)
palm_leaf  = bsdf_mat('palm_leaf',  (0.16, 0.42, 0.18), 0.70)
marigold_m = emit_mat('marigold_m', (1.0, 0.68, 0.14), 2.8)
lantern_gd = emit_mat('lantern_gd', (1.0, 0.78, 0.30), 4.2)
spark_gold = emit_mat('spark_gold', (1.0, 0.86, 0.36), 3.6)
spark_grn  = emit_mat('spark_grn',  (0.68, 0.98, 0.58), 2.6)
woven_mat  = proc_mat('woven_mat',  'tiles',  (0.76, 0.64, 0.38), (0.64, 0.52, 0.28), (0.42, 0.32, 0.16), 1.4)
straw_sk   = proc_mat('straw_sk',   'wood',   (0.74, 0.58, 0.30), (0.58, 0.44, 0.20), scale=2.4)
red_silk   = bsdf_mat('red_silk',   (0.70, 0.12, 0.14), 0.46)

lattice_mat = image_mat('m_lattice', os.path.join(TEX, 'lattice_thai.png'), 0.92)
fog_dr_mat  = image_mat('m_fog_dr',  os.path.join(TEX, 'cloud_cutout.png'), 0.26, alpha=True)

SWING_LANTERNS = []
SWAY_PALMS     = []
SWAY_STALKS    = []


def make_thai_lantern(name, top_loc, scale=1.0, add_light=False, energy=115, phase=0.0):
    """Hanging Thai Lanna golden-silk lantern (khom)."""
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.12 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.13 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.25 * scale), gold_m, seg=8, noline=True, parent=piv)
    cyl(name + '_body', 0.18 * scale, 0.44 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), lantern_gd, seg=8, r2=0.14 * scale, noline=True, parent=piv)
    cyl(name + '_capB', 0.12 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.72 * scale), gold_m, seg=8, noline=True, parent=piv)
    cyl(name + '_tas',  0.025 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.86 * scale), red_silk, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, (1.0, 0.78, 0.36), size=0.35, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(4.5, 8.0)))
    return piv


def make_palm(prefix, x, y, z=0.0, scale=1.0, lean=0.12, phase=0.0):
    cyl(f'{prefix}_tr1', 0.14 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), teak_dark, rot=(0.04, lean, 0), seg=10, r2=0.10 * scale, noline=True)
    tx, tz = x + math.sin(lean) * 1.65 * scale, z + 1.85 * scale
    cyl(f'{prefix}_tr2', 0.10 * scale, 1.7 * scale, (tx + math.sin(lean * 1.4) * 0.42 * scale, y, tz + 0.8 * scale), teak_dark, rot=(0.04, lean * 1.4, 0), seg=10, r2=0.07 * scale, noline=True)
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
    SWAY_PALMS.append((piv, phase, rnd.uniform(3.0, 5.0)))
    return piv


def make_rice_clump(prefix, x, y, z=0.0, scale=1.0, golden=True, phase=0.0):
    """Swaying clump of lush Southeast Asian rice stalks."""
    piv = empty(f'{prefix}_rc', (x, y, z))
    mat_t = paddy_gld if golden else paddy_grn
    for i, (dx, dy, ang) in enumerate([(-0.14, 0, -0.18), (0.0, 0.05, 0.02), (0.14, -0.04, 0.18), (-0.07, -0.08, -0.10)]):
        cyl(f'{prefix}_s{i}', 0.045 * scale, 0.92 * scale, (x + dx * scale, y + dy * scale, z + 0.46 * scale),
            mat_t, rot=(0.08, ang, 0), seg=6, r2=0.08 * scale, noline=True, parent=piv)
    SWAY_STALKS.append((piv, phase, rnd.uniform(3.5, 6.5)))
    return piv


def make_thai_sala(prefix, cx, cy, z0=0.0, width=5.6, height=3.8, plaque_tex='plaque_maephosop.png'):
    """Iconic Thai teakwood Sala pavilion with tiered crimson-emerald roof & golden chofa spire finials."""
    box(f'{prefix}_plat', (width + 1.2, 3.6, 0.42), (cx, cy, z0 + 0.21), teak_flr)
    box(f'{prefix}_st1',  (2.6, 0.65, 0.22), (cx, cy - 2.05, z0 + 0.11), stone_m)
    box(f'{prefix}_back', (width + 0.2, 0.26, height - 0.3), (cx, cy + 1.35, z0 + 0.42 + (height - 0.3) / 2), teak_dark)
    for sx in (-1, -0.44, 0.44, 1):
        px = cx + sx * (width / 2)
        cyl(f'{prefix}_col_{sx}', 0.14, height - 0.25, (px, cy - 1.25, z0 + 0.42 + (height - 0.25) / 2), teak_dark)
        cyl(f'{prefix}_cg_{sx}',  0.17, 0.22,          (px, cy - 1.25, z0 + height - 0.15), gold_m, noline=True)
    # Tiered Thai roof (crimson center, emerald border, golden chofa spires!)
    box(f'{prefix}_r1', (width + 1.8, 3.6, 0.24), (cx, cy, z0 + height + 0.35), thai_grn)
    box(f'{prefix}_r2', (width + 0.8, 2.5, 0.30), (cx, cy, z0 + height + 0.78), thai_tile)
    box(f'{prefix}_rdg',(width + 1.0, 0.20, 0.22),(cx, cy, z0 + height + 1.06), gold_m)
    for sx in (-1, 1):
        # Iconic upturned golden Thai chofa spire finials at gable ends
        cyl(f'{prefix}_cf_{sx}', 0.10, 0.82, (cx + sx * (width / 2 + 0.68), cy - 0.35, z0 + height + 1.26), gold_m, rot=(0, sx * math.radians(-28), 0), seg=8, r2=0.02, noline=True)
    if plaque_tex:
        box(f'{prefix}_pfr', (2.35, 0.08, 0.82), (cx, cy - 1.42, z0 + height - 0.20), gold_m)
        plane(f'{prefix}_plq', 2.22, 0.74, (cx, cy - 1.47, z0 + height - 0.20), image_mat(prefix + '_pm', os.path.join(TEX, plaque_tex), 1.15))


def make_rice_sack_3d(name, loc, scale=1.0, rot_z=0.0):
    s = sphere(name + '_b', 0.42 * scale, (loc[0], loc[1], loc[2] + 0.36 * scale), straw_sk, seg=12)
    s.scale = (1.05, 0.88, 1.18)
    s.rotation_euler = (0, 0, rot_z)
    cyl(name + '_tie', 0.20 * scale, 0.07 * scale, (loc[0], loc[1], loc[2] + 0.82 * scale), red_silk, seg=10, noline=True)
    cyl(name + '_top', 0.18 * scale, 0.16 * scale, (loc[0], loc[1], loc[2] + 0.92 * scale), straw_sk, seg=10, r2=0.28 * scale, noline=True)
    return s


# ==============================================================================
# SET 1: GOLDEN EMERALD RICE TERRACES & THAI TEAK SALA SHRINE  (X = 0)  s01..s03, s05..s07, s28
# ==============================================================================
PX = 0.0
sky_pd = plane('sky_pd', 30, 18, (PX, 16.0, 6.6), image_mat('m_sky_pd', os.path.join(TEX, 'sky_paddy_gold.png'), 1.12))
box('pd_ground', (22.0, 18.0, 0.30), (PX, 2.0, -0.15), paddy_gld)
# Raised wooden boardwalk & lush terraced green-gold rice ridges
box('pd_walk', (3.2, 7.6, 0.12), (PX, 0.8, 0.06), teak_flr)
box('pd_terL', (7.5, 4.5, 0.35), (PX - 5.2, 5.2, 0.18), paddy_grn)
box('pd_terR', (7.5, 4.5, 0.35), (PX + 5.2, 5.2, 0.18), paddy_grn)

# Sacred Thai Sala Pavilion in center-back with แม่โพสพ · MAE PHOSOP signboard
make_thai_sala('pd_sala', PX, 5.5, z0=0.0, width=5.6, height=3.8, plaque_tex='plaque_maephosop.png')
make_thai_lantern('pd_L1', (PX - 2.3, 4.1, 3.85), 0.82, add_light=True, energy=130, phase=0.3)
make_thai_lantern('pd_L2', (PX + 2.3, 4.1, 3.85), 0.82, add_light=True, energy=130, phase=2.4)

# Swaying golden rice clumps & tropical coconut palms
for i, (rx, ry, gld) in enumerate([(-2.8, 1.4, True), (-2.2, 2.6, False), (2.8, 1.4, True), (2.2, 2.6, False), (-3.5, 3.4, True), (3.5, 3.4, True)]):
    make_rice_clump(f'pd_rc{i}', PX + rx, ry, 0.0, scale=1.08, golden=gld, phase=i * 0.9)
make_palm('pd_pL', PX - 4.6, 5.0, 0.0, scale=1.15, lean=-0.16, phase=0.5)
make_palm('pd_pR', PX + 4.6, 5.0, 0.0, scale=1.12, lean=0.16, phase=2.3)

pd_beam = cyl('pd_beam', 0.62, 8.2, (PX, 2.90, 3.9), beam_mat('m_pd_beam', (1.0, 0.86, 0.42), 0.85, 0.20), seg=18, r2=1.85, noline=True)
pd_beam.visible_shadow = False

PD_SPARKS = []
for i in range(24):
    p = (PX + rnd.uniform(-3.8, 3.8), rnd.uniform(-0.8, 4.2), rnd.uniform(0.4, 4.6))
    sp = sphere(f'pd_spk{i}', rnd.uniform(0.025, 0.046), p, spark_gold if i % 2 == 0 else spark_grn, noline=True, seg=6)
    PD_SPARKS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_pd_key  = light('L_pd_key',  'AREA', (PX - 1.0, -3.2, 5.2), 295, (1.0, 0.90, 0.70), rot=(math.radians(52), 0, 0), size=5.5)
L_pd_gold = light('L_pd_gold', 'SPOT', (PX,  1.2, 6.4), 340, (1.0, 0.84, 0.40), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 2: ANCIENT PRE-BUDDHIST GOLDEN STUPA & LOTUS SANCTUARY  (X = 45)  s04, s15
# ==============================================================================
TX = 45.0
sky_tp = plane('sky_tp', 30, 18, (TX, 16.0, 6.5), image_mat('m_sky_tp', os.path.join(TEX, 'sky_temple_dawn.png'), 1.08))
box('tp_pond', (22.0, 18.0, 0.24), (TX, 2.5, -0.12), pond_blu, noline=True)
# Carved stone lotus sanctuary terrace
box('tp_terr', (9.2, 7.6, 0.36), (TX, 1.6, 0.10), stone_m)
# Distant golden chedi / stupa spires behind terrace
for sx, sh, sr in [(0.0, 4.8, 0.95), (-3.2, 3.2, 0.65), (3.2, 3.2, 0.65)]:
    cyl(f'tp_stb_{sx}', sr, 0.75, (TX + sx, 6.8, 0.40), gold_m, seg=14)
    cyl(f'tp_stm_{sx}', sr * 0.72, sh * 0.52, (TX + sx, 6.8, 0.75 + sh * 0.26), gold_m, seg=14, r2=sr * 0.26)
    cyl(f'tp_stt_{sx}', sr * 0.22, sh * 0.44, (TX + sx, 6.8, 0.75 + sh * 0.52 + sh * 0.22), gold_m, seg=12, r2=0.03)
# Blooming pink lotus blossoms floating on flanking water
for lx, ly in [(-3.6, 2.4), (-4.2, 3.8), (3.6, 2.4), (4.2, 3.8), (-2.8, 4.8), (2.8, 4.8)]:
    cyl(f'tp_lp_{lx}_{ly}', 0.42, 0.04, (TX + lx, ly, 0.04), palm_leaf, seg=10, noline=True)
    sphere(f'tp_lf_{lx}_{ly}', 0.22, (TX + lx, ly, 0.18), lotus_pnk, noline=True, seg=8)

tp_beam = cyl('tp_beam', 0.60, 8.2, (TX, 2.95, 3.9), beam_mat('m_tp_beam', (1.0, 0.84, 0.46), 0.85, 0.20), seg=18, r2=1.85, noline=True)
tp_beam.visible_shadow = False

L_tp_key = light('L_tp_key', 'AREA', (TX, -3.0, 5.2), 260, (1.0, 0.88, 0.76), rot=(math.radians(52), 0, 0), size=5.2)
L_tp_rim = light('L_tp_rim', 'AREA', (TX,  9.0, 5.5), 220, (1.0, 0.74, 0.46), rot=(math.radians(-62), 0, 0), size=6.5)

# ==============================================================================
# SET 3: BLOOMING RICE FIELD OFFERING ALTAR (CHALEO SHRINE)  (X = 90)  s08..s14, s18..s19
# ==============================================================================
AX = 90.0
sky_al = plane('sky_al', 30, 18, (AX, 16.0, 6.4), image_mat('m_sky_al', os.path.join(TEX, 'sky_field_emerald.png'), 1.10))
box('al_field', (22.0, 18.0, 0.30), (AX, 2.0, -0.15), paddy_grn)
# Raised earthen paddy bund path + woven bamboo spirit offering shrine (Chaleo / Sala altar)
box('al_bund', (4.4, 9.5, 0.16), (AX, 1.5, 0.08), teak_flr)
# Bamboo offering shrine arch behind the altar
for sx in (-1.95, 1.95):
    cyl(f'al_bp_{sx}', 0.09, 3.4, (AX + sx, 4.1, 1.7), bamboo_m, seg=10)
box('al_broof', (4.8, 1.9, 0.22), (AX, 4.1, 3.55), straw_sk)
# Bright marigold garland draped across bamboo shrine!
for i in range(9):
    gx = AX - 1.7 + i * 0.425
    gz = 3.25 - 0.32 * math.sin(math.pi * i / 8)
    sphere(f'al_mg{i}', 0.13, (gx, 3.95, gz), marigold_m, noline=True, seg=8)

# Lush emerald & golden swaying rice clumps surrounding the offering ridge
for i, (rx, ry, gld) in enumerate([
    (-3.2, 1.2, False), (-2.6, 2.8, True), (-3.8, 3.8, False),
    ( 3.2, 1.2, False), ( 2.6, 2.8, True), ( 3.8, 3.8, False),
    (-1.6, 4.8, True),  ( 1.6, 4.8, True),
]):
    make_rice_clump(f'al_rc{i}', AX + rx, ry, 0.0, scale=1.14, golden=gld, phase=i * 0.75)

make_palm('al_pL', AX - 4.8, 5.2, 0.0, scale=1.10, lean=-0.14, phase=1.1)
make_palm('al_pR', AX + 4.8, 5.2, 0.0, scale=1.10, lean=0.14, phase=2.9)

L_al_key = light('L_al_key', 'AREA', (AX - 1.0, -3.2, 5.2), 305, (1.0, 0.94, 0.80), rot=(math.radians(52), 0, 0), size=5.5)

# ==============================================================================
# SET 4: PARCHED BARREN DROUGHT FIELD & STORMY SKY  (X = -45)  s16..s17
# ==============================================================================
DX = -45.0
sky_dr = plane('sky_dr', 30, 18, (DX, 16.0, 6.4), image_mat('m_sky_dr', os.path.join(TEX, 'sky_drought_storm.png'), 1.02))
box('dr_earth', (22.0, 18.0, 0.30), (DX, 2.0, -0.15), dry_crack)
# Broken leaning bamboo fence & dead twisted tree
for sx in (-3.2, -1.8, 1.8, 3.2):
    cyl(f'dr_fp_{sx}', 0.07, 1.35, (DX + sx, 4.4, 0.62), teak_dark, rot=(0.12, 0.18 * (1 if sx > 0 else -1), 0), seg=8)
cyl('dr_deadL', 0.16, 3.4, (DX - 4.2, 4.6, 1.6), teak_dark, rot=(0.08, 0.24, 0), seg=8, r2=0.05)
cyl('dr_deadR', 0.15, 3.1, (DX + 4.3, 4.8, 1.5), teak_dark, rot=(0.06, -0.22, 0), seg=8, r2=0.05)

# Low drifting dust mist planes (kept low so faces remain clear)
DR_MIST = []
for i in range(5):
    p = (DX + rnd.uniform(-3.4, 3.4), rnd.uniform(3.2, 4.8), rnd.uniform(0.32, 0.60))
    ob = plane(f'dr_mst{i}', rnd.uniform(3.6, 5.0), rnd.uniform(0.85, 1.2), p, fog_dr_mat)
    ob.visible_shadow = False
    DR_MIST.append((ob, Vector(p), rnd.uniform(0.5, 1.0), rnd.uniform(0, 6.28)))

L_dr_key = light('L_dr_key', 'AREA',  (DX, -2.8, 5.0), 185, (0.94, 0.68, 0.56), rot=(math.radians(52), 0, 0), size=5.0)
L_dr_red = light('L_dr_red', 'POINT', (DX,  1.2, 2.8), 160, (1.0, 0.32, 0.22), size=1.0)

# ==============================================================================
# SET 5: WARM TEAKWOOD THAI RICE BARN & FAMILY DINING HOME  (X = -90)  s20..s27
# ==============================================================================
HX = -90.0
sky_hm = plane('sky_hm', 24, 15, (HX, 12.0, 5.0), image_mat('m_sky_hm', os.path.join(TEX, 'sky_home_warm.png'), 1.08))
box('hm_floor', (11.0, 10.0, 0.26), (HX, 0.8, -0.13), teak_flr)
box('hm_ceil',  (11.0, 10.0, 0.24), (HX, 0.8, 4.85), teak_dark, noline=True)
box('hm_wallL', (0.28, 10.0, 4.9),  (HX - 4.1, 0.8, 2.45), teak_flr)
box('hm_wallR', (0.28, 10.0, 4.9),  (HX + 4.1, 0.8, 2.45), teak_flr)
box('hm_wallB', (8.5,  0.28, 4.9),  (HX, 4.6, 2.45), teak_flr)
# Warm carved Thai lattice windows & Mae Phosop wall plaque
plane('hm_latL', 1.65, 2.45, (HX - 2.35, 4.44, 2.05), lattice_mat)
plane('hm_latR', 1.65, 2.45, (HX + 2.35, 4.44, 2.05), lattice_mat)
box('hm_pfr', (2.30, 0.08, 0.80), (HX, 4.42, 3.68), gold_m)
plane('hm_plq', 2.18, 0.72, (HX, 4.37, 3.68), image_mat('hm_pm', os.path.join(TEX, 'plaque_maephosop.png'), 1.15))

# Woven reed dining mat on teak floor + flanking plump rice sacks (barn/home feel)
box('hm_mat', (4.2, 3.2, 0.03), (HX, 1.35, 0.015), woven_mat, noline=True)
for idx, (sx, sy, sc_) in enumerate([(-3.1, 3.3, 1.05), (-2.3, 3.5, 0.96), (3.1, 3.3, 1.05), (2.3, 3.5, 0.96)]):
    make_rice_sack_3d(f'hm_sk{idx}', (HX + sx, sy, 0.0), sc_)

make_thai_lantern('hm_L1', (HX - 2.0, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=0.6)
make_thai_lantern('hm_L2', (HX + 2.0, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=2.8)

hm_beam = cyl('hm_beam', 0.60, 7.6, (HX, 2.80, 3.5), beam_mat('m_hm_beam', (1.0, 0.86, 0.44), 0.85, 0.20), seg=18, r2=1.80, noline=True)
hm_beam.visible_shadow = False

HM_SPARKS = []
for i in range(20):
    p = (HX + rnd.uniform(-3.0, 3.0), rnd.uniform(-0.6, 3.4), rnd.uniform(0.35, 4.0))
    sp = sphere(f'hm_spk{i}', rnd.uniform(0.022, 0.042), p, spark_gold, noline=True, seg=6)
    HM_SPARKS.append((sp, Vector(p), rnd.uniform(0.7, 1.6), rnd.uniform(0, 6.28)))

L_hm_key  = light('L_hm_key',  'AREA', (HX, -2.5, 4.3), 265, (1.0, 0.88, 0.66), rot=(math.radians(52), 0, 0), size=4.6)
L_hm_gold = light('L_hm_gold', 'SPOT', (HX,  1.2, 5.4), 310, (1.0, 0.84, 0.40), rot=(0, 0, 0), size=0.45, spot=48)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (3 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'sacred_rice_soul':         (1.58, 2.37),
    'maephosop_reveal':         (1.62, 2.43),
    'maephosop_ancient':        (1.60, 2.40),
    'maephosop_silk_grace':     (1.62, 2.43),
    'maephosop_pregnant':       (1.60, 2.40),
    'maephosop_shy':            (1.56, 2.34),
    'maephosop_fleeing':        (1.58, 2.37),
    'maephosop_blessing_home':  (1.60, 2.40),
    'rice_bundle_hero':         (1.58, 2.37),
    'swollen_rice_stalks':      (1.56, 2.34),
    'sour_fruits_offering':     (1.56, 2.34),
    'vanity_gifts_offering':    (1.58, 2.37),
    'farmers_bringing_gifts':   (1.58, 2.37),
    'angry_shouting_farmer':    (1.50, 2.25),
    'withered_harvest_fail':    (1.54, 2.31),
    'farmer_apologize_harvest': (1.50, 2.25),
    'farmer_whisper_invite':    (1.58, 2.37),
    'abundant_rice_barn':       (1.56, 2.34),
    'child_respect_rice':       (1.58, 2.37),
    'single_grain_warning':     (1.54, 2.31),
    'family_wai_meal':          (1.60, 2.40),
    'gratitude_rice_bowl':      (1.58, 2.37),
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
    'sacred_rice_soul', 'maephosop_reveal', 'maephosop_ancient',
    'maephosop_silk_grace', 'maephosop_pregnant', 'maephosop_shy',
    'maephosop_fleeing', 'maephosop_blessing_home', 'rice_bundle_hero',
    'swollen_rice_stalks', 'sour_fruits_offering', 'vanity_gifts_offering',
    'withered_harvest_fail', 'abundant_rice_barn', 'single_grain_warning',
    'gratitude_rice_bowl',
])
A_SEC = Actor('SEC', [
    'farmers_bringing_gifts', 'angry_shouting_farmer', 'farmer_apologize_harvest',
    'farmer_whisper_invite', 'child_respect_rice', 'family_wai_meal',
    'maephosop_pregnant', 'maephosop_blessing_home', 'sour_fruits_offering',
])
A_EXT = Actor('EXT', ['maephosop_blessing_home', 'abundant_rice_barn'])
ALL_ACTORS = [A_MAIN, A_SEC, A_EXT]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'maephosop_anim.py'), encoding='utf-8').read())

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
out_blend = os.path.join(HERE, 'maephosop.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
