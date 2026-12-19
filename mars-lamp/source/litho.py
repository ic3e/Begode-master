"""Compose the lithophane brightness map B (0 = dark/thick, 1 = bright/thin) and the wall-thickness map.

B = albedo (Viking MDIM 2.1 photo mosaic + Solar System Scope 8k, both from NASA data)
  + relief  (hill-shading of MOLA laser-altimeter elevation, light from the north-west)
"""
import os, numpy as np
from PIL import Image
from scipy import ndimage

DATA = os.environ.get('MARS_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
OUT = os.path.join(os.path.dirname(__file__), '..', 'maps')
R_MARS = 3389.5e3
M_PER_LEVEL = 115.0        # mola-gray: 0..255 spans about -8.2 .. +21.2 km

# --- look ---
W_ALBEDO, W_RELIEF = 0.62, 0.38
Z_FACTOR = 5.0             # vertical exaggeration for the hill-shading
SUN_AZ, SUN_ALT = 315.0, 38.0

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def norm(x, lo=1, hi=99, mask=None):
    v = x[mask] if mask is not None else x[np.isfinite(x)]
    a, b = np.percentile(v, [lo, hi]); return np.clip((x - a) / (b - a), 0, 1)

def lum(rgb): return rgb[..., 0] * 0.30 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11

def hillshade(e, lat):
    H, W = e.shape
    dy = np.pi * R_MARS / H
    dx = (2 * np.pi * R_MARS / W) * np.maximum(np.cos(np.radians(lat)), 0.05)[:, None]
    z = e * M_PER_LEVEL * Z_FACTOR
    gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * dx)
    gy = np.zeros_like(z); gy[1:-1] = (z[:-2] - z[2:]) / (2 * dy)      # +y = north
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, -gy)  # direction the slope faces
    zen = np.radians(90 - SUN_ALT); az = np.radians(SUN_AZ)
    hs = np.cos(zen) * np.cos(slope) + np.sin(zen) * np.sin(slope) * np.cos(az - aspect)
    return hs

def build():
    mola = np.load(f'{DATA}/mola_eq.npy'); vik = np.load(f'{DATA}/viking_eq.npy').astype(np.float32)
    sss = np.load(f'{DATA}/sss_eq.npy').astype(np.float32)
    H, W = mola.shape
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    alat = np.abs(lat)[:, None] * np.ones((1, W))
    pole = smoothstep(82.0, 84.8, alat)                      # 0 = tiles, 1 = 8k map only
    band = alat < 80
    Ls = norm(lum(sss), mask=band)
    Lv = lum(np.nan_to_num(vik, nan=0)); Lv = norm(Lv, mask=band & np.isfinite(lum(vik)))
    Lv = ndimage.gaussian_filter(Lv, 1.0)                    # soften jpeg/tile noise
    albedo = 0.4 * Lv + 0.6 * Ls
    albedo = albedo * (1 - pole) + Ls * pole
    e = np.nan_to_num(mola, nan=np.nanmedian(mola))
    e = ndimage.gaussian_filter(e, 0.8, mode=('nearest', 'wrap'))
    hs = hillshade(e, lat)
    hs0 = np.median(hs[band]); relief = np.clip(0.5 + (hs - hs0) * 1.35, 0, 1)
    relief = relief * (1 - pole) + 0.5 * pole
    B = W_ALBEDO * albedo + W_RELIEF * relief
    B = norm(B, 0.5, 99.7, mask=band)
    return B, dict(albedo=albedo, relief=relief, lat=lat)

if __name__ == '__main__':
    B, d = build()
    np.save(f'{DATA}/B.npy', B.astype(np.float32))
    Image.fromarray(np.round(B * 255).astype(np.uint8)).save(f'{OUT}/mars_lithophane_map_8192x4096.png', optimize=True)
    for k in ('albedo', 'relief'):
        Image.fromarray((d[k] * 255).astype(np.uint8)).resize((2048, 1024)).save(f'{OUT}/_{k}.png')
    print('ok', B.shape)
