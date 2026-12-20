"""Textures and meshes for the renders (render/*.html), from the same functions the print files use.

  render/tex/thick_8k.png   wall thickness, 0 = T_MIN .. 255 = T_MAX (equirectangular, lon -180..180)
  render/tex/normal_8k.png  outer-surface relief as a tangent-space normal map
  render/data.js            cap, hanger, ring, holder, bulb (+ cut-away halves) as base64 float32/uint32
"""
import os, base64, json, numpy as np
from PIL import Image
import manifold3d as mf
import build as b

R = os.path.join(b.HERE, 'render'); T = os.path.join(R, 'tex'); os.makedirs(T, exist_ok=True)

def textures():
    from scipy import ndimage
    Tg = b.wall_grid(); H, W = 2 * Tg.shape[0], 2 * Tg.shape[1]
    Tg = ndimage.zoom(Tg, 2, order=1)
    lat = np.radians(90 - (np.arange(H) + 0.5) * 180 / H)[:, None]
    lon = np.radians(-180 + (np.arange(W) + 0.5) * 360 / W)[None, :]
    P = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat) * np.ones_like(lon)], -1).reshape(-1, 3)
    t = b.thickness_of(Tg.reshape(-1), P).reshape(H, W)
    tn = (t - b.T_MIN) / (b.T_MAX - b.T_MIN)
    Image.fromarray((np.clip(tn, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{T}/thick_8k.png')
    Image.fromarray((np.clip(tn, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((4096, 2048), Image.LANCZOS).save(f'{T}/thick_4k.png')
    glow_and_day(t, lat)
    r = b.R_IN + t
    Rm = b.R_IN + 2.0
    dx = Rm * np.maximum(np.cos(lat), 0.02) * (2 * np.pi / W); dy = Rm * np.pi / H
    ge = (np.roll(r, -1, 1) - np.roll(r, 1, 1)) / (2 * dx)                       # east
    gn = np.zeros_like(r); gn[1:-1] = (r[:-2] - r[2:]) / (2 * dy)               # north
    s = 1.6
    n = np.stack([-s * ge, -s * gn, np.ones_like(r)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    img = ((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(img).save(f'{T}/normal_8k.png')
    Image.fromarray(img).resize((4096, 2048), Image.LANCZOS).save(f'{T}/normal_4k.png')
    print('textures', t.min(), t.max())

ALPHA = 0.40          # light absorption of the red PETG, 1/mm: estimated from the test tile photos (very translucent)

def glow_and_day(t, lat):
    """Emissive (lit) and albedo (daylight) textures, sRGB."""
    H, W = t.shape
    I = np.exp(-ALPHA * (t - b.T_MIN))
    th = np.pi / 2 - lat                                   # polar angle from the cap (north)
    Rm, zb = b.R_IN + 1.2, b.PLATE_TOP - b.E14_LEN - b.BULB_LIGHT   # the bulb's light centre
    d2 = Rm ** 2 - 2 * Rm * zb * np.cos(th) + zb ** 2
    shade = 0.42 + 0.58 * b.smoothstep(np.radians(18), np.radians(55), th)   # bulb base / holder shadow upward
    E = I * (Rm ** 2 / d2) * shade
    E = np.broadcast_to(E, (H, W))
    # displayed colour (sRGB) of warm-white light through translucent orange-red PETG, matched to the test print:
    # deep red where the wall is thick, orange, then yellow-orange where it is thin. u is log-brightness, i.e.
    # linear in wall thickness, which is how a lithophane reads.
    u = np.clip((np.log(E) - np.log(0.08)) / (np.log(1.05) - np.log(0.08)), 0, 1)
    stops = np.array([0.0, 0.22, 0.45, 0.68, 0.86, 1.0])
    cols = np.array([[34, 4, 0], [104, 14, 2], [196, 40, 6], [255, 104, 20], [255, 160, 58], [255, 214, 130]]) / 255.0
    srgb = np.stack([np.interp(u, stops, cols[:, c]) for c in range(3)], -1)
    img = (srgb * 255 + 0.5).astype(np.uint8)
    Image.fromarray(img).save(f'{T}/glow_8k.jpg', quality=93)
    Image.fromarray(img).resize((4096, 2048), Image.LANCZOS).save(f'{T}/glow_4k.jpg', quality=90)
    tn = np.clip((t - b.T_MIN) / (b.T_MAX - b.T_MIN), 0, 1)[..., None]
    thin, thick = np.array([255, 118, 62.]), np.array([196, 48, 16.])
    day = (thin * (1 - tn) + thick * tn).astype(np.uint8)
    Image.fromarray(day).save(f'{T}/day_8k.jpg', quality=92)
    Image.fromarray(day).resize((4096, 2048), Image.LANCZOS).save(f'{T}/day_4k.jpg', quality=90)

def enc(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()

def meshes():
    out = {}
    def add(name, m):
        V, F = b.mesh_of(m); out[name] = dict(pos=enc(V.astype(np.float32)), idx=enc(F.astype(np.uint32)), n=len(F))
    cap = b.make_cap(); hanger = b.make_hanger(); ring, _ = b.make_ring()
    hold = b.holder_model(); bulb, zc = b.bulb_model()
    ring_at = ring.rotate([180, 0, 0]).translate([0, 0, b.PLATE_TOP - b.PLATE_T])   # under the hanger's floor
    add('cap', cap); add('hanger', hanger); add('ring', ring_at); add('holder', hold); add('bulb', bulb)
    g = b.make_globe(k=160)
    keep = lambda m: m.trim_by_plane([0, 1, 0], 0.0)          # keep y >= 0 (the far half, seen from -y)
    for name, m in (('globe_cut', g), ('cap_cut', cap), ('hanger_cut', hanger), ('ring_cut', ring_at)):
        add(name, keep(m))
    meta = dict(R_IN=b.R_IN, S=b.S, D=b.GLOBE_D, T_MIN=b.T_MIN, T_MAX=b.T_MAX, bulb_z=zc, neck_top=b.NECK_TOP, cap_top=b.CAP_PLATE[1],
                cap_plate=b.CAP_PLATE[0], cap_r=b.CAP_R, root_r=b.NECK_ROOT_R, flange_r=b.FLANGE_R, plate_top=b.PLATE_TOP, e14_len=b.E14_LEN)
    with open(f'{R}/data.js', 'w') as f:
        f.write('const DATA=' + json.dumps(dict(meshes=out, meta=meta)) + ';\n')
    print('meshes', {k: v['n'] for k, v in out.items()})

if __name__ == '__main__':
    textures(); meshes()
