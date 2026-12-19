"""Meshes and textures for the interactive viewer (../viewer): run after tex_export.py.

parts.json holds every mesh (base64, in 'data') as 16-bit quantised positions (in its own bounding box) + 16-bit indices (32-bit past 65535 vertices);
'meshes' says where each one starts. The globe itself is a textured sphere in the viewer.
"""
import os, json, base64, numpy as np
from PIL import Image
import build as b

OUT = os.path.join(b.HERE, '..', 'viewer'); TEX = os.path.join(b.HERE, 'render', 'tex')
os.makedirs(OUT, exist_ok=True)

def pack(meshes):
    blob, head, off = [], {}, 0
    for name, m in meshes:
        V, F = b.mesh_of(m); V = V.astype(np.float64)
        lo, hi = V.min(0), V.max(0); q = np.round((V - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype('<u2')
        big = len(V) >= 65536; idx = F.astype('<u4' if big else '<u2').ravel()
        head[name] = dict(off=off, nv=len(V), ni=len(idx), i32=big, lo=lo.round(4).tolist(), hi=hi.round(4).tolist())
        for a in (q.ravel(), idx):
            by = a.tobytes(); blob.append(by); off += len(by)
            if off % 4: blob.append(b'\0' * (4 - off % 4)); off += 4 - off % 4
    return b''.join(blob), head

if __name__ == '__main__':
    cap = b.make_cap(); hanger = b.make_hanger(); ring, _ = b.make_ring()
    hold = b.holder_model(); bulb, zc = b.bulb_model()
    ring_at = ring.rotate([180, 0, 0]).translate([0, 0, b.PLATE_TOP - b.PLATE_T])
    keep = lambda m: m.trim_by_plane([0, 1, 0], 0.0)
    g = b.make_globe(k=96, inner_segs=192)        # light version: the cut-away only
    blob, head = pack([('cap', cap), ('hanger', hanger), ('ring', ring_at), ('holder', hold), ('bulb', bulb),
                       ('globe_cut', keep(g)), ('cap_cut', keep(cap)), ('hanger_cut', keep(hanger)), ('ring_cut', keep(ring_at))])
    rep = json.load(open(os.path.join(b.HERE, '..', 'print', b.TAG, 'report.json')))       # run export.py first
    grams = {k: v['grams_petg'] for k, v in rep.items() if isinstance(v, dict) and 'grams_petg' in v}
    meta = dict(R_IN=b.R_IN, S=b.S, D=round(b.GLOBE_D), bulb_z=zc, neck_top=b.NECK_TOP, cap_top=b.CAP_PLATE[1], cap_plate=b.CAP_PLATE[0],
                cap_r=b.CAP_R, root_r=b.NECK_ROOT_R, flange_r=b.FLANGE_R, plate_top=b.PLATE_TOP, grams=grams, bytes=len(blob))
    json.dump(dict(meshes=head, meta=meta, data=base64.b64encode(blob).decode()), open(f'{OUT}/parts.json', 'w'))
    for n in ('glow', 'day'):
        Image.open(f'{TEX}/{n}_4k.jpg').save(f'{OUT}/{n}_4k.jpg', quality=88, optimize=True)
    Image.open(f'{TEX}/normal_4k.png').convert('RGB').save(f'{OUT}/normal_4k.jpg', quality=88, optimize=True)
    print({k: v['ni'] // 3 for k, v in head.items()}, len(blob))
