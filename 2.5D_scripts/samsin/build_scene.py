"""Build the full 2.5D Samsin Halmoni — Korean Goddess of Childbirth episode in Blender (28 shots, 101.87s, 5 rich 3D Korean sets).
Sets:
  1. Warm Korean Hanok Nursery Room (Anbang)             (X = 0)   -> s01..s05, s15..s16, s27..s28
  2. Celestial Starlit Cloud Sanctuary (Womb Realm)      (X = 45)  -> s06..s14
  3. Moonlit Hanok Courtyard & Protective Geumjul Ward   (X = -45) -> s17
  4. Sacred Samsin-sang Ritual Table Hall                (X = 90)  -> s18..s21, s25..s26
  5. Sunlit Blooming Korean Plum-Blossom Courtyard       (X = -90) -> s22..s24

Run: blender -b --python build_scene.py   (writes samsin.blend)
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
    ('s01',  0.00,   3.41),  # Have you ever seen a blue birthmark on a baby?
    ('s02',  3.41,   6.91),  # Doctors call it a harmless Mongolian spot.
    ('s03',  6.91,  10.87),  # But Korean folklore has a much sweeter explanation.
    ('s04', 10.87,  14.43),  # It's actually the handprint of a goddess.
    ('s05', 14.43,  18.95),  # Meet Samsin Halmoni, the Goddess of Childbirth.
    ('s06', 18.95,  22.53),  # She is often depicted as three wise grandmothers.
    ('s07', 22.53,  26.48),  # And she's the reason babies finally enter the world.
    ('s08', 26.48,  30.39),  # Legend says every baby is cozy in the womb.
    ('s09', 30.39,  33.43),  # When it's time to be born, they hesitate.
    ('s10', 33.43,  36.81),  # They don't want to leave their safe, warm home.
    ('s11', 36.81,  40.89),  # That's when Samsin Halmoni steps in to help.
    ('s12', 40.89,  43.97),  # She gives the stubborn baby a gentle spank.
    ('s13', 43.97,  46.75),  # Pushing them out to take their first breath.
    ('s14', 46.75,  51.35),  # Her loving slap leaves behind that famous blue bruise.
    ('s15', 51.35,  53.95),  # Her job doesn't end in the delivery room.
    ('s16', 53.95,  57.45),  # She stays by the newborn's side as a guardian.
    ('s17', 57.45,  61.63),  # Protecting them from evil spirits and childhood illness.
    ('s18', 61.63,  65.61),  # To thank her, Korean families hold sacred rituals.
    ('s19', 65.61,  68.37),  # They set a table with white rice and water.
    ('s20', 68.37,  71.83),  # And a steaming bowl of nutritious seaweed soup.
    ('s21', 71.83,  75.31),  # Praying she keeps the little one healthy and strong.
    ('s22', 75.31,  79.65),  # As the child grows, the blue mark slowly fades.
    ('s23', 79.65,  83.77),  # Folklore says Samsin Halmoni watches until age seven.
    ('s24', 83.77,  87.83),  # Once the child is strong, she quietly moves on.
    ('s25', 87.83,  91.35),  # Even today, new mothers still eat seaweed soup.
    ('s26', 91.35,  94.63),  # A quiet nod to the grandmother who brought them here.
    ('s27', 94.63,  97.97),  # So that little blue mark isn't just a birthmark.
    ('s28', 97.97, 101.87),  # It's a goddess's very first welcome to the world.
]
SH  = {k: (F(a), F(b)) for k, a, b in SHOTS}
END = F(101.87)
rnd = random.Random(202704)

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
wn['Background'].inputs[0].default_value = (0.04, 0.042, 0.070, 1)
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
    ld.use_shadow = name in ('L_nr_key', 'L_cl_key', 'L_wd_key', 'L_rt_key', 'L_sp_key')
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


# ---------------------------------------------------------------- shared Korean Hanok & celestial materials
maru_honey = proc_mat('maru_honey', 'planks', (0.58, 0.40, 0.22), (0.44, 0.29, 0.15), (0.18, 0.11, 0.06), 1.0)
wood_pine  = proc_mat('wood_pine',  'wood',   (0.34, 0.20, 0.11), (0.22, 0.12, 0.06))
wood_dark  = proc_mat('wood_dark',  'wood',   (0.14, 0.09, 0.06), (0.08, 0.05, 0.04))
wall_cream = proc_mat('wall_cream', 'plaster',(0.90, 0.85, 0.76), (0.82, 0.77, 0.68))
giwa_tile  = bsdf_mat('giwa_tile',  (0.18, 0.20, 0.25), 0.56, 0.08)
stone_yard = proc_mat('stone_yard', 'tiles',  (0.48, 0.46, 0.42), (0.38, 0.36, 0.33), (0.18, 0.17, 0.16), 0.9)
stone_wall = proc_mat('stone_wall', 'bricks', (0.36, 0.35, 0.35), (0.26, 0.25, 0.26), (0.14, 0.13, 0.14), 1.1)
silk_peach = bsdf_mat('silk_peach', (0.94, 0.68, 0.64), 0.55)
silk_jade  = bsdf_mat('silk_jade',  (0.42, 0.70, 0.60), 0.50)
cloud_rosy = bsdf_mat('cloud_rosy', (0.96, 0.80, 0.82), 0.88, 0.0, emit=(0.98, 0.82, 0.84), emit_strength=0.22)
gold_m     = bsdf_mat('gold',       (0.92, 0.70, 0.20), 0.24, 0.78)
straw_rope = bsdf_mat('straw_rope', (0.76, 0.64, 0.34), 0.84)
chili_red  = bsdf_mat('chili_red',  (0.84, 0.14, 0.12), 0.34)
plum_pink  = bsdf_mat('plum_pink',  (0.96, 0.66, 0.78), 0.64, 0.0, emit=(0.98, 0.74, 0.84), emit_strength=0.24)
lantern_rd = emit_mat('lantern_rd', (1.0, 0.36, 0.22), 4.0)
lantern_bl = emit_mat('lantern_bl', (0.34, 0.62, 1.0), 3.6)
candle_flm = emit_mat('candle_flm', (1.0, 0.66, 0.20), 8.2)
spark_gold = emit_mat('spark_gold', (1.0, 0.88, 0.42), 3.6)
spark_blue = emit_mat('spark_blue', (0.56, 0.84, 1.0), 3.4)
spark_pink = emit_mat('spark_pink', (1.0, 0.80, 0.88), 2.6)

hanji_mat = image_mat('m_hanji', os.path.join(TEX, 'hanji_warm.png'), 0.94)
cloud_mat = image_mat('m_cloud', os.path.join(TEX, 'cloud_cutout.png'), 0.92, alpha=True)

SWING_LANTERNS = []
SWAY_TREES     = []
CANDLE_FLAMES  = []


def make_cheongsachorong(name, top_loc, scale=1.0, add_light=False, energy=115, phase=0.0):
    piv = empty('LP_' + name, top_loc)
    cyl(name + '_cord', 0.012 * scale, 0.24 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.12 * scale), gold_m, noline=True, parent=piv)
    cyl(name + '_capT', 0.13 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.25 * scale), wood_dark, seg=10, noline=True, parent=piv)
    cyl(name + '_red',  0.16 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.38 * scale), lantern_rd, seg=12, noline=True, parent=piv)
    cyl(name + '_blu',  0.16 * scale, 0.22 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.60 * scale), lantern_bl, seg=12, noline=True, parent=piv)
    cyl(name + '_capB', 0.13 * scale, 0.05 * scale, (top_loc[0], top_loc[1], top_loc[2] - 0.72 * scale), wood_dark, seg=10, noline=True, parent=piv)
    if add_light:
        light(name + '_L', 'POINT', (top_loc[0], top_loc[1], top_loc[2] - 0.48 * scale), energy, (1.0, 0.80, 0.56), size=0.35, parent=piv)
    SWING_LANTERNS.append((piv, phase, rnd.uniform(4.5, 8.0)))
    return piv


def make_plum_tree(prefix, x, y, z=0.0, scale=1.0, phase=0.0):
    cyl(f'{prefix}_tr1', 0.16 * scale, 1.9 * scale, (x, y, z + 0.92 * scale), wood_dark, rot=(0.06, 0.14, 0), seg=10, r2=0.11 * scale, noline=True)
    tx, tz = x + 0.24 * scale, z + 1.80 * scale
    cyl(f'{prefix}_tr2', 0.11 * scale, 1.5 * scale, (tx - 0.14 * scale, y, tz + 0.65 * scale), wood_dark, rot=(-0.05, -0.22, 0), seg=10, r2=0.07 * scale, noline=True)
    crown = (tx - 0.20 * scale, y, tz + 1.34 * scale)
    piv = empty(f'{prefix}_cr', crown)
    for dx, dy, dz, r in [(-0.72, 0.1, 0.16, 0.65), (0.68, -0.1, 0.22, 0.60), (0.0, 0.15, 0.50, 0.72), (-0.32, -0.2, -0.08, 0.50)]:
        sp = sphere(f'{prefix}_f_{dx}', r * scale, (crown[0] + dx * scale, crown[1] + dy * scale, crown[2] + dz * scale), plum_pink, noline=True, seg=10, parent=piv)
        sp.scale = (1.28, 0.95, 0.72)
        sp.visible_shadow = False
    SWAY_TREES.append((piv, phase, rnd.uniform(2.5, 4.5)))
    return piv


def make_hanok_pavilion(prefix, cx, cy, z0=0.0, width=5.6, height=3.6):
    box(f'{prefix}_gidan', (width + 1.2, 3.8, 0.42), (cx, cy, z0 + 0.21), stone_wall)
    box(f'{prefix}_maru',  (width + 0.8, 3.4, 0.14), (cx, cy - 0.15, z0 + 0.48), maru_honey)
    box(f'{prefix}_step',  (2.4, 0.65, 0.22), (cx, cy - 2.15, z0 + 0.11), stone_yard)
    box(f'{prefix}_wall',  (width + 0.2, 0.26, height - 0.3), (cx, cy + 1.25, z0 + 0.55 + (height - 0.3) / 2), wall_cream)
    for dx in (-1.35, 0.0, 1.35):
        plane(f'{prefix}_hj_{dx}', 1.15, 2.05, (cx + dx, cy + 1.10, z0 + 1.65), hanji_mat)
    for sx in (-1, -0.42, 0.42, 1):
        px = cx + sx * (width / 2)
        cyl(f'{prefix}_col_{sx}', 0.14, height - 0.2, (px, cy - 1.35, z0 + 0.55 + (height - 0.2) / 2), wood_pine)
    box(f'{prefix}_beam', (width + 0.9, 0.26, 0.26), (cx, cy - 1.35, z0 + height + 0.28), wood_dark)
    box(f'{prefix}_r1', (width + 2.0, 4.0, 0.24), (cx, cy, z0 + height + 0.55), giwa_tile)
    box(f'{prefix}_r2', (width + 0.7, 2.6, 0.32), (cx, cy, z0 + height + 0.96), giwa_tile)
    for sx in (-1, 1):
        box(f'{prefix}_eave1_{sx}', (0.78, 4.0, 0.14), (cx + sx * (width / 2 + 1.25), cy, z0 + height + 0.74), giwa_tile, rot=(0, sx * math.radians(-24), 0))


# ==============================================================================
# SET 1: WARM KOREAN HANOK NURSERY ROOM (ANBANG)  (X = 0)  s01..s05, s15..s16, s27..s28
# ==============================================================================
NX = 0.0
sky_nr = plane('sky_nr', 22, 14, (NX, 11.0, 4.8), image_mat('m_sky_nr', os.path.join(TEX, 'sky_nursery_warm.png'), 1.05))
box('nr_floor', (11.0, 10.0, 0.26), (NX, 0.8, -0.13), maru_honey)
box('nr_ceil',  (11.0, 10.0, 0.24), (NX, 0.8, 4.85), wood_pine, noline=True)
box('nr_wallL', (0.28, 10.0, 4.9),  (NX - 4.1, 0.8, 2.45), wall_cream)
box('nr_wallR', (0.28, 10.0, 4.9),  (NX + 4.1, 0.8, 2.45), wall_cream)
box('nr_wallB', (8.5,  0.28, 4.9),  (NX, 4.6, 2.45), wall_cream)

# Warm backlit hanji lattice windows & Samsin Halmoni wooden plaque
plane('nr_hjL', 1.65, 2.45, (NX - 2.35, 4.44, 2.05), hanji_mat)
plane('nr_hjR', 1.65, 2.45, (NX + 2.35, 4.44, 2.05), hanji_mat)
box('nr_pfr', (2.35, 0.08, 0.82), (NX, 4.42, 3.68), gold_m)
plane('nr_plq', 2.22, 0.74, (NX, 4.37, 3.68), image_mat('nr_pm', os.path.join(TEX, 'plaque_samsin.png'), 1.15))

for px in (-3.8, -1.35, 1.35, 3.8):
    box(f'nr_pil_{px}', (0.22, 0.22, 4.8), (NX + px, 4.32, 2.4), wood_pine)

# Plush quilted silk Korean nursery mat (yo) on the floor + wooden nursery chest & jade bolster pillow
box('nr_yo',    (3.6, 2.6, 0.08), (NX, 1.45, 0.04), silk_peach, noline=True)
cyl('nr_pilw',  0.16, 0.95, (NX, 2.45, 0.22), silk_jade, rot=(0, math.pi / 2, 0), seg=12, noline=True)
box('nr_chest', (1.25, 0.58, 0.82), (NX - 2.55, 2.75, 0.41), wood_pine)
box('nr_clasp', (0.22, 0.06, 0.22), (NX - 2.55, 2.45, 0.52), gold_m, noline=True)

make_cheongsachorong('nr_L1', (NX - 2.1, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=0.4)
make_cheongsachorong('nr_L2', (NX + 2.1, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=2.5)

nr_beam = cyl('nr_beam', 0.60, 7.6, (NX, 2.80, 3.5), beam_mat('m_nr_beam', (1.0, 0.88, 0.56), 0.85, 0.20), seg=18, r2=1.80, noline=True)
nr_beam.visible_shadow = False

NR_SPARKS = []
for i in range(22):
    p = (NX + rnd.uniform(-3.0, 3.0), rnd.uniform(-0.6, 3.4), rnd.uniform(0.35, 4.0))
    sp = sphere(f'nr_spk{i}', rnd.uniform(0.022, 0.042), p, spark_gold if i % 2 == 0 else spark_blue, noline=True, seg=6)
    NR_SPARKS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_nr_key  = light('L_nr_key',  'AREA', (NX, -2.5, 4.3), 270, (1.0, 0.90, 0.78), rot=(math.radians(52), 0, 0), size=4.6)
L_nr_gold = light('L_nr_gold', 'SPOT', (NX,  1.2, 5.4), 310, (1.0, 0.86, 0.52), rot=(0, 0, 0), size=0.45, spot=48)

# ==============================================================================
# SET 2: CELESTIAL STARLIT CLOUD SANCTUARY (WOMB REALM)  (X = 45)  s06..s14
# ==============================================================================
CX = 45.0
sky_cl = plane('sky_cl', 30, 18, (CX, 16.0, 6.4), image_mat('m_sky_cl', os.path.join(TEX, 'sky_celestial_womb.png'), 1.12))
# Soft glowing rosy-ivory floating cloud terrace!
sp_flr = sphere('cl_floor', 4.6, (CX, 1.8, -2.6), cloud_rosy, noline=True, seg=18)
sp_flr.scale = (1.5, 1.15, 0.62)
for i, (dx, dy, dz, r_) in enumerate([(-3.2, 3.2, -0.3, 1.45), (3.2, 3.2, -0.3, 1.45), (-2.2, 4.8, 0.2, 1.65), (2.2, 4.8, 0.2, 1.65)]):
    c = sphere(f'cl_pf{i}', r_, (CX + dx, dy, dz), cloud_rosy, noline=True, seg=12)
    c.scale = (1.35, 0.95, 0.65)

CL_CLOUDS = []
for i, (dx, dy, dz, cw, ch) in enumerate([(-4.6, 11.2, 5.8, 5.4, 2.0), (4.6, 11.8, 6.6, 5.8, 2.1)]):
    ob = plane(f'cl_cld{i}', cw, ch, (CX + dx, dy, dz), cloud_mat)
    CL_CLOUDS.append((ob, Vector((CX + dx, dy, dz))))

CL_STARS = []
for i in range(28):
    p = (CX + rnd.uniform(-3.8, 3.8), rnd.uniform(-0.8, 4.4), rnd.uniform(0.4, 4.6))
    sp = sphere(f'cl_st{i}', rnd.uniform(0.025, 0.046), p, spark_gold if i % 3 != 0 else spark_pink, noline=True, seg=6)
    CL_STARS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

cl_beam = cyl('cl_beam', 0.62, 8.2, (CX, 2.90, 3.9), beam_mat('m_cl_beam', (1.0, 0.88, 0.64), 0.85, 0.20), seg=18, r2=1.90, noline=True)
cl_beam.visible_shadow = False

L_cl_key  = light('L_cl_key',  'AREA', (CX, -3.0, 5.2), 275, (1.0, 0.90, 0.86), rot=(math.radians(52), 0, 0), size=5.5)
L_cl_gold = light('L_cl_gold', 'SPOT', (CX,  1.2, 6.4), 330, (1.0, 0.86, 0.56), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 3: MOONLIT HANOK COURTYARD & PROTECTIVE GEUMJUL WARD  (X = -45)  s17
# ==============================================================================
WX = -45.0
sky_wd = plane('sky_wd', 30, 18, (WX, 16.0, 6.5), image_mat('m_sky_wd', os.path.join(TEX, 'sky_night_ward.png'), 1.05))
box('wd_yard',  (20.0, 18.0, 0.30), (WX, 2.0, -0.15), stone_yard)
box('wd_wallL', (4.8, 0.45, 2.1),   (WX - 4.6, 5.2, 1.05), stone_wall)
box('wd_wallR', (4.8, 0.45, 2.1),   (WX + 4.6, 5.2, 1.05), stone_wall)
# Hanok gate posts + sacred Korean Geumjul woven straw birth rope with red chili & white paper charms!
box('wd_postL', (0.28, 0.28, 3.4), (WX - 1.95, 5.0, 1.7), wood_dark)
box('wd_postR', (0.28, 0.28, 3.4), (WX + 1.95, 5.0, 1.7), wood_dark)
box('wd_groof', (5.0, 1.6, 0.26),  (WX, 5.0, 3.65), giwa_tile)
cyl('wd_rope',  0.045, 3.9, (WX, 4.85, 2.95), straw_rope, rot=(0, math.pi / 2, 0), seg=8, noline=True)
for idx, gx in enumerate([-1.1, -0.4, 0.4, 1.1]):
    mat_c = chili_red if idx % 2 == 0 else wall_cream
    box(f'wd_chm{idx}', (0.12, 0.08, 0.34), (WX + gx, 4.82, 2.75), mat_c, noline=True)

L_wd_key  = light('L_wd_key',  'AREA', (WX, -3.0, 5.0), 195, (0.72, 0.80, 1.0), rot=(math.radians(52), 0, 0), size=5.2)
L_wd_gold = light('L_wd_gold', 'SPOT', (WX,  1.2, 5.8), 440, (1.0, 0.86, 0.44), rot=(0, 0, 0), size=0.5, spot=48)

# ==============================================================================
# SET 4: SACRED SAMSIN-SANG RITUAL TABLE HALL  (X = 90)  s18..s21, s25..s26
# ==============================================================================
RX = 90.0
sky_rt = plane('sky_rt', 22, 14, (RX, 11.0, 4.8), image_mat('m_sky_rt', os.path.join(TEX, 'sky_ritual_dawn.png'), 1.08))
box('rt_floor', (11.0, 10.0, 0.26), (RX, 0.8, -0.13), maru_honey)
box('rt_ceil',  (11.0, 10.0, 0.24), (RX, 0.8, 4.85), wood_dark, noline=True)
box('rt_wallL', (0.28, 10.0, 4.9),  (RX - 4.1, 0.8, 2.45), wall_cream)
box('rt_wallR', (0.28, 10.0, 4.9),  (RX + 4.1, 0.8, 2.45), wall_cream)
box('rt_wallB', (8.5,  0.28, 4.9),  (RX, 4.6, 2.45), wall_cream)

plane('rt_hjL', 1.65, 2.45, (RX - 2.35, 4.44, 2.05), hanji_mat)
plane('rt_hjR', 1.65, 2.45, (RX + 2.35, 4.44, 2.05), hanji_mat)
box('rt_pfr', (2.35, 0.08, 0.82), (RX, 4.42, 3.68), gold_m)
plane('rt_plq', 2.22, 0.74, (RX, 4.37, 3.68), image_mat('rt_pm', os.path.join(TEX, 'plaque_samsin.png'), 1.15))

# Glowing beeswax ritual candles flanking the Samsin-sang space
for idx, cx in enumerate([-1.75, 1.75]):
    cyl(f'rt_cdl_{idx}', 0.04, 0.34, (RX + cx, 2.85, 0.17), wall_cream, seg=10, noline=True)
    fl = sphere(f'rt_flm_{idx}', 0.06, (RX + cx, 2.85, 0.40), candle_flm, noline=True, seg=8)
    fl.scale = (0.75, 0.75, 1.70)
    CANDLE_FLAMES.append((fl, Vector((RX + cx, 2.85, 0.40))))

make_cheongsachorong('rt_L1', (RX - 2.0, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=1.0)
make_cheongsachorong('rt_L2', (RX + 2.0, 1.5, 4.50), 0.78, add_light=True, energy=120, phase=3.1)

L_rt_key  = light('L_rt_key',  'AREA', (RX, -2.5, 4.3), 270, (1.0, 0.88, 0.68), rot=(math.radians(52), 0, 0), size=4.6)
L_rt_gold = light('L_rt_gold', 'SPOT', (RX,  1.2, 5.4), 310, (1.0, 0.84, 0.44), rot=(0, 0, 0), size=0.45, spot=48)

# ==============================================================================
# SET 5: SUNLIT BLOOMING KOREAN PLUM-BLOSSOM COURTYARD  (X = -90)  s22..s24
# ==============================================================================
SX = -90.0
sky_sp = plane('sky_sp', 30, 18, (SX, 16.0, 6.5), image_mat('m_sky_sp', os.path.join(TEX, 'sky_spring_bright.png'), 1.12))
box('sp_yard', (20.0, 18.0, 0.30), (SX, 2.0, -0.15), stone_yard)
make_hanok_pavilion('sp_hanok', SX, 5.8, z0=0.0, width=6.0, height=3.6)
make_plum_tree('sp_tL', SX - 4.4, 4.4, 0.0, scale=1.18, phase=0.5)
make_plum_tree('sp_tR', SX + 4.4, 4.4, 0.0, scale=1.15, phase=2.6)

SP_PETALS = []
for i in range(26):
    p = (SX + rnd.uniform(-4.0, 4.0), rnd.uniform(-0.8, 4.4), rnd.uniform(0.4, 4.8))
    sp = sphere(f'sp_pt{i}', rnd.uniform(0.025, 0.046), p, spark_pink if i % 2 == 0 else spark_gold, noline=True, seg=6)
    SP_PETALS.append((sp, Vector(p), rnd.uniform(0.6, 1.5), rnd.uniform(0, 6.28)))

L_sp_key = light('L_sp_key', 'AREA', (SX - 1.0, -3.2, 5.2), 310, (1.0, 0.94, 0.84), rot=(math.radians(52), 0, 0), size=5.5)

# ==============================================================================
# 2D CUT-OUT CHARACTER ACTORS (3 independent slots for rich multi-character shots)
# ==============================================================================
ALL_CHARS = {
    'baby_blue_mark':         (1.56, 2.34),
    'doctor_explaining':      (1.48, 2.22),
    'goddess_handprint':      (1.58, 2.37),
    'samsin_reveal':          (1.60, 2.40),
    'three_grandmothers':     (1.68, 2.52),
    'baby_cozy_womb':         (1.60, 2.40),
    'baby_hesitating':        (1.56, 2.34),
    'samsin_gentle_spank':    (1.60, 2.40),
    'baby_first_breath':      (1.58, 2.37),
    'samsin_guardian_cradle': (1.60, 2.40),
    'samsin_protective_ward': (1.62, 2.43),
    'evil_spirit_shadows':    (1.60, 2.40),
    'family_ritual_bow':      (1.58, 2.37),
    'samsin_rice_water_table':(1.58, 2.37),
    'seaweed_soup_hero':      (1.58, 2.37),
    'baby_fading_mark':       (1.56, 2.34),
    'child_growing_seven':    (1.50, 2.25),
    'samsin_farewell_wave':   (1.58, 2.37),
    'modern_mom_seaweed_soup':(1.50, 2.25),
    'baby_welcome_finale':    (1.60, 2.40),
    'samsin_blessing_hands':  (1.58, 2.37),
    'family_happy_baby':      (1.60, 2.40),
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
    'baby_blue_mark', 'goddess_handprint', 'samsin_reveal', 'three_grandmothers',
    'baby_cozy_womb', 'baby_hesitating', 'samsin_gentle_spank', 'baby_first_breath',
    'samsin_guardian_cradle', 'samsin_protective_ward', 'samsin_rice_water_table',
    'seaweed_soup_hero', 'baby_fading_mark', 'samsin_farewell_wave',
    'baby_welcome_finale', 'samsin_blessing_hands',
])
A_SEC = Actor('SEC', [
    'doctor_explaining', 'baby_blue_mark', 'baby_hesitating', 'evil_spirit_shadows',
    'family_ritual_bow', 'child_growing_seven', 'modern_mom_seaweed_soup',
    'family_happy_baby', 'samsin_reveal', 'samsin_blessing_hands',
])
ALL_ACTORS = [A_MAIN, A_SEC]

# ---------------------------------------------------------------- load choreography & moving cameras
exec(open(os.path.join(HERE, 'samsin_anim.py'), encoding='utf-8').read())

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
out_blend = os.path.join(HERE, 'samsin.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('BUILD OK ->', out_blend, 'frames', sc.frame_start, sc.frame_end, 'res', sc.render.resolution_percentage, '%')
