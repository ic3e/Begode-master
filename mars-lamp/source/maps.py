"""Build the Mars lithophane map (equirectangular, lon -180..180 left->right, lat +90..-90 top->bottom).

Sources (all NASA / USGS data):
  * MOLA elevation  - OpenPlanetaryMap 'mola-gray' tiles (Mars Global Surveyor laser altimeter), zoom 5
  * Viking MDIM 2.1 - OpenPlanetaryMap 'viking_mdim21_global' tiles (colour photo mosaic), zoom 5
  * Poles (above 85 deg, where web-mercator tiles stop): Solar System Scope 8k Mars (CC BY 4.0, from NASA data)

Run maps.py once; it writes ../maps/*.png and data/*.npy used by build.py.
"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None

DATA = os.environ.get('MARS_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
OUT = os.path.join(os.path.dirname(__file__), '..', 'maps')
W, H = 8192, 4096          # output equirectangular size
Z = 5; N = 2 ** Z; T = 256  # tiles

def mosaic(layer, rgb):
    ch = 3 if rgb else 1
    m = np.zeros((N * T, N * T, ch), np.uint8)
    for x in range(N):
        for y in range(N):
            a = np.array(Image.open(f'{DATA}/z5/{layer}/{x}_{y}.png').convert('RGB'))
            r = N - 1 - y   # tiles are TMS (row 0 = south)
            m[r*T:(r+1)*T, x*T:(x+1)*T] = a if rgb else a[..., :1]
    return m

def to_equirect(m):
    """web-mercator mosaic -> equirectangular W x H (float32), NaN above 85.05 deg."""
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    lon = -180 + (np.arange(W) + 0.5) * 360 / W
    S = m.shape[0]
    phi = np.radians(np.clip(lat, -85.05, 85.05))
    ym = (1 - np.log(np.tan(phi) + 1 / np.cos(phi)) / np.pi) / 2 * S - 0.5
    xm = (lon + 180) / 360 * S - 0.5
    YY, XX = np.meshgrid(ym, xm, indexing='ij')
    out = np.stack([ndimage.map_coordinates(m[..., c].astype(np.float32), [YY, XX], order=1, mode='wrap')
                    for c in range(m.shape[2])], -1)
    out[np.abs(lat) > 85.0] = np.nan
    return out

def dequantise(m, it=40, sigma=1.6):
    """8-bit elevation steps (~115 m) would print as contour lines. Smooth the surface but keep every
    pixel inside its original quantisation interval, so real edges (crater rims, canyon walls) stay put."""
    q = m[..., 0].astype(np.float32); lo, hi = q - 0.5, q + 0.5; z = q.copy()
    for _ in range(it):
        z = np.clip(ndimage.gaussian_filter(z, sigma, mode=('nearest', 'wrap')), lo, hi)
    return z[..., None]

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    # ---- Solar System Scope 8k (poles + reference) ----
    sss = np.array(Image.open(f'{DATA}/sss_8k_mars.jpg').convert('RGB')).astype(np.float32)
    if sss.shape[:2] != (H, W):
        sss = np.array(Image.fromarray(sss.astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)
    # ---- MOLA elevation ----
    print('mola'); mola = to_equirect(dequantise(mosaic('mola-gray', False)))[..., 0]
    # ---- Viking colour ----
    print('viking'); vik = to_equirect(mosaic('viking_mdim21_global', True))
    np.save(f'{DATA}/mola_eq.npy', mola.astype(np.float32))
    np.save(f'{DATA}/viking_eq.npy', vik.astype(np.float16))
    np.save(f'{DATA}/sss_eq.npy', sss.astype(np.float16))
    Image.fromarray(np.nan_to_num(vik, nan=0).clip(0, 255).astype(np.uint8)).resize((2048, 1024)).save(f'{OUT}/_viking_preview.png')
    Image.fromarray(sss.astype(np.uint8)).resize((2048, 1024)).save(f'{OUT}/_sss_preview.png')
    m = np.nan_to_num(mola, nan=0)
    Image.fromarray(m.clip(0, 255).astype(np.uint8)).resize((2048, 1024)).save(f'{OUT}/_mola_preview.png')
    print('done', np.nanmin(mola), np.nanmax(mola))
