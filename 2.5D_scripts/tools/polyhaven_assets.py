"""Headless CC0 3D Asset, PBR Texture & HDRI Loader powered by the public Poly Haven API (100% Free, No API Key).
Works seamlessly inside `blender -b` headless renders and caches downloads locally in `2.5D_scripts/_assets_cache/`.

Usage inside any episode's build_scene.py:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
    import polyhaven_assets as ph

    wood_mat = ph.load_pbr_mat('wood_planks', res='1k', uv_scale=2.0, tint=(0.95, 0.85, 0.72))
    stone_mat = ph.load_pbr_mat('cobblestone_floor_04', res='1k', uv_scale=2.5)
    ph.load_hdri('kloofendal_48d_partly_cloudy_puresky', res='1k', strength=0.65)
    prop = ph.import_model('wooden_lantern_01', loc=(0, 2, 0), scale=1.0)
"""
import json
import os
import ssl
import urllib.request

try:
    import certifi
    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    _SSL_CTX = ssl.create_default_context()

CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '_assets_cache', 'polyhaven'))
UA = 'hoat-hinh-2.5d-blender/1.0'


def _get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, context=_SSL_CTX, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def _download(url, dst_path):
    if os.path.exists(dst_path) and os.path.getsize(dst_path) > 0:
        return dst_path
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    tmp = dst_path + '.tmp'
    with urllib.request.urlopen(req, context=_SSL_CTX, timeout=60) as r, open(tmp, 'wb') as f:
        while True:
            chunk = r.read(65536)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dst_path)
    return dst_path


def search_assets(kind='textures', category=None, query=None, limit=12):
    """Search Poly Haven CC0 library. kind: 'textures' | 'hdris' | 'models'."""
    url = f'https://api.polyhaven.com/assets?t={kind}'
    if category:
        url += f'&c={category}'
    data = _get_json(url)
    out = []
    q = (query or '').lower().strip()
    for aid, info in data.items():
        hay = (aid + ' ' + info.get('name', '') + ' ' + ' '.join(info.get('tags', []))).lower()
        if not q or all(tok in hay for tok in q.split()):
            out.append((aid, info.get('name', aid), info.get('tags', [])[:6]))
            if len(out) >= limit:
                break
    return out


def fetch_pbr_maps(asset_id, res='1k'):
    """Download Diffuse, Roughness & Normal maps for a Poly Haven PBR texture asset."""
    files = _get_json(f'https://api.polyhaven.com/files/{asset_id}')
    base_dir = os.path.join(CACHE_DIR, 'textures', asset_id, res)
    maps = {}
    for key, out_name in [('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')]:
        entry = files.get(key, {}).get(res, {})
        fmt = entry.get('jpg') or entry.get('png') or entry.get('exr')
        if fmt and 'url' in fmt:
            ext = os.path.splitext(fmt['url'])[1] or '.jpg'
            maps[out_name] = _download(fmt['url'], os.path.join(base_dir, f'{out_name}{ext}'))
    if 'diff' not in maps:
        raise RuntimeError(f'Poly Haven texture "{asset_id}" has no Diffuse map at res={res}')
    return maps


def load_pbr_mat(asset_id, name=None, res='1k', uv_scale=1.5, tint=None, normal_strength=0.65, rough_bias=0.0):
    """Create a Blender 5.x Principled BSDF material driven by real CC0 Poly Haven PBR maps (Box-projected, no UV needed!)."""
    import bpy
    mat_name = name or f'PH_{asset_id}_{res}'
    existing = bpy.data.materials.get(mat_name)
    if existing:
        return existing

    maps = fetch_pbr_maps(asset_id, res=res)
    m = bpy.data.materials.new(mat_name)
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')

    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    # Diffuse (Box projection works cleanly on procedural boxes/cylinders without manual UV unwrapping!)
    t_diff = nt.nodes.new('ShaderNodeTexImage')
    t_diff.image = bpy.data.images.load(maps['diff'], check_existing=True)
    t_diff.projection = 'BOX'
    t_diff.projection_blend = 0.20
    nt.links.new(mp.outputs['Vector'], t_diff.inputs['Vector'])

    if tint:
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1.0)
        nt.links.new(t_diff.outputs['Color'], mx.inputs[6])
        nt.links.new(mx.outputs[2], bsdf.inputs['Base Color'])
    else:
        nt.links.new(t_diff.outputs['Color'], bsdf.inputs['Base Color'])

    # Roughness
    if 'rough' in maps:
        t_r = nt.nodes.new('ShaderNodeTexImage')
        t_r.image = bpy.data.images.load(maps['rough'], check_existing=True)
        t_r.image.colorspace_settings.name = 'Non-Color'
        t_r.projection = 'BOX'
        t_r.projection_blend = 0.20
        nt.links.new(mp.outputs['Vector'], t_r.inputs['Vector'])
        if rough_bias != 0.0:
            add = nt.nodes.new('ShaderNodeMath')
            add.operation = 'ADD'
            add.use_clamp = True
            add.inputs[1].default_value = rough_bias
            nt.links.new(t_r.outputs['Color'], add.inputs[0])
            nt.links.new(add.outputs['Value'], bsdf.inputs['Roughness'])
        else:
            nt.links.new(t_r.outputs['Color'], bsdf.inputs['Roughness'])

    # Normal Map
    if 'nor' in maps and normal_strength > 0:
        t_n = nt.nodes.new('ShaderNodeTexImage')
        t_n.image = bpy.data.images.load(maps['nor'], check_existing=True)
        t_n.image.colorspace_settings.name = 'Non-Color'
        t_n.projection = 'BOX'
        t_n.projection_blend = 0.20
        nt.links.new(mp.outputs['Vector'], t_n.inputs['Vector'])
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        nt.links.new(t_n.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    return m


def load_hdri(asset_id, res='1k', strength=0.65, rot_z=0.0):
    """Download & assign a real CC0 Poly Haven HDRI environment map to the active scene World."""
    import bpy
    files = _get_json(f'https://api.polyhaven.com/files/{asset_id}')
    entry = files.get('hdri', {}).get(res, {})
    fmt = entry.get('hdr') or entry.get('exr')
    if not fmt or 'url' not in fmt:
        raise RuntimeError(f'Poly Haven HDRI "{asset_id}" not found at res={res}')
    ext = os.path.splitext(fmt['url'])[1] or '.hdr'
    path = _download(fmt['url'], os.path.join(CACHE_DIR, 'hdris', f'{asset_id}_{res}{ext}'))

    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('World')
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, 0.0, rot_z)
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(path, check_existing=True)
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return path


def fetch_model_gltf(asset_id, res='1k'):
    """Download a CC0 Poly Haven glTF 3D model + all included textures into local cache."""
    files = _get_json(f'https://api.polyhaven.com/files/{asset_id}')
    gltf = files.get('gltf', {}).get(res, {}).get('gltf')
    if not gltf or 'url' not in gltf:
        raise RuntimeError(f'Poly Haven model "{asset_id}" has no glTF at res={res}')
    base_dir = os.path.join(CACHE_DIR, 'models', asset_id, res)
    main_name = os.path.basename(gltf['url'])
    main_path = _download(gltf['url'], os.path.join(base_dir, main_name))
    for rel_path, inc in gltf.get('include', {}).items():
        _download(inc['url'], os.path.join(base_dir, rel_path))
    return main_path


def import_model(asset_id, loc=(0, 0, 0), scale=1.0, rot_z=0.0, res='1k', collection=None):
    """Import a cached CC0 Poly Haven 3D model cleanly into Blender and return its parent Empty."""
    import bpy
    gltf_path = fetch_model_gltf(asset_id, res=res)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=gltf_path)
    imported = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(f'PHM_{asset_id}', None)
    root.location = loc
    root.rotation_euler = (0.0, 0.0, rot_z)
    root.scale = (scale, scale, scale)
    target_col = collection or bpy.context.scene.collection
    target_col.objects.link(root)
    for o in imported:
        if o.parent is None:
            o.parent = root
    return root


if __name__ == '__main__':
    print('Testing Poly Haven CC0 search (wood textures):')
    for aid, nm, tags in search_assets('textures', category='wood', limit=5):
        print(f'  - {aid}: {nm} ({", ".join(tags)})')
