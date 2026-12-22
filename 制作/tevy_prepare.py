"""Expand tevy.dev GLB to single-buffer GLB with ordinary RGBA8 PNGs, using Blender 5.3's glTF decoders.
blender -b --factory-startup --python-exit-code 1 -P tevy_prepare.py -- scots-pine-lod1.glb plane-tree-lod1.glb
The importable function prepare(path) writes a sibling <stem>.ready.glb and returns its Path.
No scene operators, no network, no external packages. Input is a self-contained tevy CC0 v1 GLB.
"""
import json
import struct
import sys
import tempfile
import zlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from io_scene_gltf2.io.imp.gltf2_io_ktx import KtxDecoder
from io_scene_gltf2.io.imp.gltf2_io_binary_meshopt import MeshoptDecoder


def png_rgba(w, h, rgba):
    # KtxDecoder's output rows are bottom-up, ready for Blender image pixels.
    # Restore top-down PNG orientation without changing UVs, RGB gamma or alpha.
    a = np.frombuffer(rgba, dtype=np.float32).reshape(h, w, 4)[::-1]
    data = np.rint(np.clip(a, 0, 1)*255).astype(np.uint8)
    rows = np.zeros((h, 1+4*w), dtype=np.uint8)
    rows[:, 1:] = data.reshape(h, -1)
    def chunk(tag, payload):
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', zlib.crc32(tag+payload))
    return (b'\x89PNG\r\n\x1a\n' +
            chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(rows.tobytes(), 5)) + chunk(b'IEND', b''))


def parse(raw):
    magic, version, total, n, chunk = struct.unpack_from('<4sIII4s',raw)
    if (magic, version, total, chunk) != (b'glTF', 2, len(raw), b'JSON'):
        raise ValueError("Expected a GLB 2.0 file")
    size, tag = struct.unpack_from('<I4s', raw, 20+n)
    if tag != b'BIN\x00' or len(raw) != 28+n+size:
        raise ValueError("Expected a single binary data chunk")
    return json.loads(raw[20:20+n]), raw[28+n:]


def serialize(d, buf):
    d['buffers'] = [{'byteLength': len(buf)}]
    js = json.dumps(d, separators=(',',':'), ensure_ascii=False).encode('utf-8')
    js += b' '*(-len(js)%4)
    buf += b'\0'*(-len(buf)%4)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(js)+len(buf), len(js), b'JSON') + js +
            struct.pack('<I4s', len(buf), b'BIN\0') + buf)


def prepare(path, destination=None, *, keep_textures=False):
    path = Path(path).resolve()
    out = Path(destination).resolve() if destination else path.with_suffix('.ready.glb')
    if out == path:
        raise ValueError("Keep the source GLB intact")
    d, src = parse(path.read_bytes())
    if 'CC0' not in d['asset'].get('copyright',''):
        raise ValueError('Check model license before use')
    views = d['bufferViews']
    gltf = SimpleNamespace(data=SimpleNamespace(buffer_views=[SimpleNamespace(
        extensions=v.get('extensions',{})) for v in views]), buffers={0:src})
    im_by_view = {im['bufferView']:im for im in d.get('images',[]) if im.get('mimeType')=='image/ktx2'}
    mesh_exts = {'EXT_meshopt_compression', 'KHR_meshopt_compression'}
    removed = mesh_exts | {'KHR_texture_basisu'}
    bin_out = bytearray()
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        ktx = Path(tmp)/'decode.ktx2'
        for i, view in enumerate(views):
            ext = view.get('extensions', {})
            if mesh_exts.intersection(ext):
                data = bytes(MeshoptDecoder.get_buffer_view(gltf, i))
                for key in mesh_exts:
                    ext.pop(key, None)
                if not ext:
                    view.pop('extensions', None)
            else:
                if view['buffer'] != 0:
                    raise ValueError('Unsupported non-embedded buffer')
                start = view.get('byteOffset',0)
                data = src[start:start+view['byteLength']]
            if len(data) != view['byteLength']:
                raise ValueError(f'Wrong byte length in view {i}')
            if i in im_by_view:
                ktx.write_bytes(data)
                w,h,rgba = KtxDecoder.decode_file(gltf,ktx)
                data = png_rgba(w,h,rgba)
                im_by_view[i]['mimeType']='image/png'
                if keep_textures:
                    path.with_suffix(f'.img{i}.png').write_bytes(data)
            bin_out.extend(b'\0'*(-len(bin_out)%4))
            view.update(buffer=0, byteOffset=len(bin_out), byteLength=len(data))
            bin_out.extend(data)
    for tex in d.get('textures',[]):
        ext=tex.get('extensions',{})
        if 'KHR_texture_basisu' in ext:
            tex['source'] = ext.pop('KHR_texture_basisu')['source']
            if not ext:
                tex.pop('extensions',None)
    for entry in ('extensionsRequired','extensionsUsed'):
        if entry in d:
            d[entry] = [e for e in d[entry] if e not in removed]
            if not d[entry]:
                del d[entry]
    out.write_bytes(serialize(d,bin_out))
    print(f'Tevy {out.name}: {len(im_by_view)} KTX2 textures, {len(views)} views, {out.stat().st_size} bytes')
    return out


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for p in args:
        if not p.startswith('--'):
            prepare(p,keep_textures='--png' in args)
