"""Mars pendant lamp: every printed part, built from the lithophane map and the E14 holder's measurements.

Frame (hanging): z up, globe centre at the origin, Mars' north pole at +z (where the cord comes in).

Parts
  globe   - lithophane shell, Ø330 mm by default (0.8 .. 3.2 mm wall), threaded neck at the north pole
  cap     - screws onto the neck, clamps the hanger's flange; cord hole + vents
  hanger  - tube hanging in the neck; the E14 holder sits on its floor so the bulb is at the globe's centre
  ring    - E14 shade ring (nut) for the holder's 27.5 mm thread, in case the cord came without one
"""
import os, sys, json, numpy as np
from scipy import ndimage
import manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('MARS_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))

# ---------------------------------------------------------------- parameters
# Size: MARS_D is the globe's outer diameter in mm. 330 is the largest that prints on a K2 Plus
# (350 mm build height: the globe stands on its neck, ~338 mm tall). The neck, cap and hanger scale
# with the globe; the lithophane wall, threads and E14 parts keep their real sizes.
GLOBE_D = float(os.environ.get('MARS_D', 330))
R_IN = GLOBE_D / 2 - 2.2    # inner (smooth) radius of the globe (Ø200 -> 97.8)
S = R_IN / 97.8             # scale against the first, 200 mm design
# Wall: thin = bright, thick = dark. The first design (0.8-3.2 mm, map as is) was too faint in the very translucent
# red PETG: one region only used ~1 mm of the range. Now each region's detail is boosted by how flat it is (adaptive
# local contrast: quiet areas such as the polar ice get more, busy ones less), the brightest areas are rolled off so
# their detail stays visible, the range is 0.6-8.4 mm and GAMMA keeps most of the wall thin with only dark features
# thick. Together: ~4.3x the wall variation of the first design, at the same weight.
T_MIN, T_MAX = map(float, os.environ.get('MARS_T', '0.6,8.4').split(','))
GAMMA = float(os.environ.get('MARS_GAMMA', 3.0))
BOOST = dict(target=0.40, gmax=8.0, fine=1.4, large=0.8, knee=0.62, rolloff=0.35, k=1.3)
T_COLLAR = 3.0              # plain, strong wall under the cap
COLLAR_DEG = (22.0, 27.0)   # polar angle where the map fades in (just outside the cap's rim)
GEO_K = int(os.environ.get('GEO_K', max(320, 8 * round(2.65 * R_IN / 8))))   # geodesic frequency: ~0.33 mm (200) .. 0.40 mm (330) triangles
SIGMA_MM = 0.20 * max(1.0, 2.65 * R_IN / 320) # map pre-filter (anti-alias to the mesh spacing)

# neck / cap thread: 4 mm pitch, 45 deg flanks, right hand
P_NECK, D_NECK = 4.0, 1.6
NECK_BORE_R = round(27.75 * S, 2)            # 55.5 mm hole at Ø200: the bulb and the hanger pass through
NECK_ROOT_R = round(NECK_BORE_R + 2.65 + 0.5 * (S - 1), 2)   # thread root; crest = root + 1.6
_zj = np.sqrt((R_IN + T_COLLAR) ** 2 - NECK_ROOT_R ** 2)       # where the neck meets the globe's surface
NECK_TOP = round(float(_zj) + 13.9, 1)       # 110.0 at Ø200
NECK_Z0 = NECK_TOP - 15.5
NECK_THREAD = tuple(NECK_TOP - d for d in (12.4, 11.2, 1.4, 0.6))   # fade in .. full .. full .. fade out
CLR_THREAD = 0.45           # radial clearance cap <-> neck (PETG)

CAP_R = round(37.0 * S, 1)
CAP_GAP = 1.6               # gap between cap skirt and globe surface
CAP_PLATE = (NECK_TOP + 3.0, NECK_TOP + 7.0)  # inner face (clamps the hanger flange) .. top
CORD_R = 4.5                # 9 mm cord hole
VENT_R, VENT_N, VENT_AT = round(1.8 * S, 1), 6, round(17.0 * S, 1)

HANGER_R_IN, HANGER_R_OUT = 23.5, 26.0      # 47 mm inside: the holder's flange (~42-43 mm) drops in
FLANGE_R = NECK_ROOT_R - 0.4                 # rests on the neck rim, under the cap plate
CAP_CBORE_R = FLANGE_R + 1.2
PLATE_TOP, PLATE_T = 72.0, 3.5               # E14 holder flange sits on z = 72: puts the candle bulb's light at the globe's centre
HOLE_E14_R = 14.25                           # 28.5 mm hole for the 27.5 mm thread

# E14 holder (measured): thread 27.5 mm OD, tip lip 25.8 mm, pitch ~2 mm, 31.1 mm of thread below the flange
E14_MAJOR_R, E14_TIP_R, E14_P = 27.5 / 2, 25.8 / 2, 2.0
E14_LEN = 31.1
# the bulb (measured): E14 LED candle, 5.7 W 2700 K, Ø35.3 mm, reaches 78.4 mm below the holder's mouth;
# its light comes from the frosted part, centred ~45 mm below the mouth
BULB_LIGHT = 45.0
RING_OD, RING_H = 38.0, 7.0
RING_CLR = 0.35
TAG = f'{GLOBE_D:.0f}mm'

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def to_manifold(V, F):
    return mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(V, np.float32),
                               tri_verts=np.ascontiguousarray(F, np.uint32)))

def mesh_of(m):
    me = m.to_mesh(); return np.asarray(me.vert_properties)[:, :3].astype(np.float64), np.asarray(me.tri_verts)

def check(m, name):
    st = m.status()
    assert st == mf.Error.NoError, (name, st)
    assert not m.is_empty(), name
    return m

# ---------------------------------------------------------------- geodesic sphere
def geodesic(k):
    t = (1 + 5 ** 0.5) / 2
    V0 = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
                   [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], float)
    V0 /= np.linalg.norm(V0, axis=1)[:, None]
    F0 = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2],
                   [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5],
                   [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    ii, jj = [], []
    for i in range(k + 1):
        for j in range(k + 1 - i): ii.append(i); jj.append(j)
    ii, jj = np.array(ii), np.array(jj); n_loc = len(ii)
    loc = -np.ones((k + 1, k + 1), int); loc[ii, jj] = np.arange(n_loc)
    tris = []
    for i in range(k):
        for j in range(k - i):
            tris.append((loc[i, j], loc[i + 1, j], loc[i, j + 1]))
            if i + j <= k - 2: tris.append((loc[i + 1, j], loc[i + 1, j + 1], loc[i, j + 1]))
    tris = np.array(tris)
    Ps, Fs = [], []
    for f, (a, b, c) in enumerate(F0):
        A, B, C = V0[a], V0[b], V0[c]
        # interpolate on the sphere (slerp-like): normalise the linear blend -> fairly even triangles
        P = (A[None] * (k - ii - jj)[:, None] + B[None] * ii[:, None] + C[None] * jj[:, None]) / k
        Ps.append(P / np.linalg.norm(P, axis=1)[:, None]); Fs.append(tris + f * n_loc)
    P = np.concatenate(Ps); F = np.concatenate(Fs)
    key = np.round(P * 2 ** 24).astype(np.int64)
    _, uidx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    P = P[uidx]; F = inv.ravel()[F]
    # outward orientation
    v0, v1, v2 = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    if np.einsum('ij,ij->i', np.cross(v1 - v0, v2 - v0), v0).sum() < 0: F = F[:, ::-1]
    return P, F

# ---------------------------------------------------------------- lithophane thickness
MAP_PNG = os.path.join(HERE, '..', 'maps', 'mars_lithophane_map_8192x4096.png')

def load_B():
    """The lithophane map: data/B.npy from litho.py if present, else the committed 8-bit PNG
    (8 bits = 0.01 mm steps of wall thickness, far below what a printer can show)."""
    if os.path.exists(f'{DATA}/B.npy'): return np.load(f'{DATA}/B.npy')
    from PIL import Image; Image.MAX_IMAGE_PIXELS = None
    return np.asarray(Image.open(MAP_PNG), np.float32) / 255.0

def blur_deg(A, sdeg):
    """Gaussian blur with sigma in degrees of arc on the sphere (wider in x towards the poles)."""
    H, W = A.shape; sy = sdeg / 180 * H; out = np.empty_like(A)
    for r0 in range(0, H, 32):
        c = max(np.cos(np.radians(90 - (r0 + 16) * 180 / H)), 0.02)
        out[r0:r0 + 32] = ndimage.gaussian_filter1d(A[r0:r0 + 32], min(sy / c, W / 4), axis=1, mode='wrap')
    return ndimage.gaussian_filter1d(out, sy, axis=0, mode='nearest')

_SHAPED = []
def shaped_B():
    """The map with adaptive local contrast, softly clipped to 0..1 (1 = bright = thin wall)."""
    if not _SHAPED:
        p = BOOST; B = load_B().astype(np.float32)
        G1 = blur_deg(B, 0.35); G2 = blur_deg(B, 4.0)                  # fine / regional / planet-scale split
        SD = np.sqrt(blur_deg((B - G2) ** 2, 2.0))                     # how much detail an area already has
        g = np.clip(p['target'] / np.maximum(SD, 0.03), 1.0, p['gmax'])
        L = 0.5 + p['large'] * (G2 - 0.5)
        L = np.where(L > p['knee'], p['knee'] + p['rolloff'] * (L - p['knee']), L)   # room for detail in bright areas
        x = L + g * ((G1 - G2) + p['fine'] * (B - G1)); k = p['k']
        _SHAPED.append(np.clip(0.5 + 0.5 * np.tanh(2 * k * (x - 0.5)) / np.tanh(k), 0, 1).astype(np.float32))
    return _SHAPED[0]

def wall(x, tmin=None, tmax=None):
    """Wall thickness for map value x (1 = bright), before the slope limit."""
    tmin = T_MIN if tmin is None else tmin; tmax = T_MAX if tmax is None else tmax
    return tmin + (tmax - tmin) * (1 - np.clip(x, 0, 1)) ** GAMMA

SMOOTH_MM = 0.5      # detail finer than this is below what a 0.4 mm nozzle can draw: it only printed as fuzz
SLOPE = 1.2          # then the steepest relief is capped at 50 deg (rise per run): steeper flanks hang in the air
                     # where the globe's side prints standing up (the strong test tile came out fuzzy and stringy)

def wall_grid():
    """Wall thickness on the map grid (2048 x 4096), smoothed and slope-capped at this globe's size. Cached in ../build."""
    key = f'{GLOBE_D:.0f}_{T_MIN}_{T_MAX}_{GAMMA}_{BOOST}_{SMOOTH_MM}_{SLOPE}'.replace(' ', '').replace("'", '')
    cache = os.path.join(HERE, '..', 'build', f'wall_{abs(hash(key)) % 10**10}.npy')
    if os.path.exists(cache): return np.load(cache)
    t = ndimage.zoom(wall(prefilter(shaped_B())), 0.5, order=1).astype(np.float32)
    H, W = t.shape; R = R_IN + 2.0
    lat = np.radians(90 - (np.arange(H) + 0.5) * 180 / H)
    dy = np.pi * R / H; dxr = (2 * np.pi * R * np.maximum(np.cos(lat), 0.02) / W).astype(np.float32)
    out = np.empty_like(t)                         # Gaussian blur of SMOOTH_MM on the sphere (wider in x near the poles)
    for r0 in range(0, H, 16):
        out[r0:r0 + 16] = ndimage.gaussian_filter1d(t[r0:r0 + 16], min(SMOOTH_MM / dxr[r0 + 8], W / 4), axis=1, mode='wrap')
    t = ndimage.gaussian_filter1d(out, SMOOTH_MM / dy, axis=0, mode='nearest')
    dx = dxr[:, None]; dd = np.sqrt(dx ** 2 + dy ** 2)
    def envelope(sign, it=30):          # the closest surface to t whose slope is at most SLOPE, from below / above
        f = t.copy()
        for _ in range(it):
            up = np.vstack([f[:1], f[:-1]]); dn = np.vstack([f[1:], f[-1:]])
            c = [np.roll(f, 1, 1) + sign * SLOPE * dx, np.roll(f, -1, 1) + sign * SLOPE * dx, up + sign * SLOPE * dy, dn + sign * SLOPE * dy,
                 np.roll(up, 1, 1) + sign * SLOPE * dd, np.roll(up, -1, 1) + sign * SLOPE * dd,
                 np.roll(dn, 1, 1) + sign * SLOPE * dd, np.roll(dn, -1, 1) + sign * SLOPE * dd]
            f = np.minimum(f, np.minimum.reduce(c)) if sign > 0 else np.maximum(f, np.maximum.reduce(c))
        return f
    f = np.clip(0.5 * (envelope(+1) + envelope(-1)), T_MIN, T_MAX).astype(np.float32)
    os.makedirs(os.path.dirname(cache), exist_ok=True); np.save(cache, f)
    return f

def prefilter(B, R=None, sigma_mm=SIGMA_MM):
    R = R or R_IN + 2.0
    H, W = B.shape
    px = 2 * np.pi * R / W
    sy = sigma_mm / px
    out = np.empty_like(B)
    band = 16
    for r0 in range(0, H, band):
        lat = 90 - (r0 + band / 2) * 180 / H
        sx = min(sy / max(np.cos(np.radians(lat)), 1e-3), W / 8)
        out[r0:r0 + band] = ndimage.gaussian_filter1d(B[r0:r0 + band], sx, axis=1, mode='wrap')
    return ndimage.gaussian_filter1d(out, sy, axis=0, mode='nearest')

def sample(Bf, P):
    H, W = Bf.shape
    lat = np.degrees(np.arcsin(np.clip(P[:, 2], -1, 1)))
    lon = np.degrees(np.arctan2(P[:, 1], P[:, 0]))
    x = (lon + 180) / 360 * W - 0.5; y = (90 - lat) / 180 * H - 0.5
    Bx = np.concatenate([Bf, Bf[:, :2]], 1)          # wrap
    return ndimage.map_coordinates(Bx, [np.clip(y, 0, H - 1), np.mod(x, W)], order=1, mode='nearest')

def thickness_of(tval, P):
    """tval: wall thickness sampled from wall_grid(); fades to the plain collar under the cap."""
    t = tval
    polar = np.degrees(np.arccos(np.clip(P[:, 2], -1, 1)))
    w = smoothstep(COLLAR_DEG[0], COLLAR_DEG[1], polar)
    return T_COLLAR * (1 - w) + t * w

# ---------------------------------------------------------------- radial-function solids (threads)
def thread_h(z, theta, P, D, z0=0.0):
    """45-degree trapezoid thread height (0..D) at height z and angle theta (right hand)."""
    u = np.mod(z - z0 - P * theta / (2 * np.pi), P)
    fl = D                                    # 45 deg: flank axial length = depth
    flat = (P - 2 * fl) / 2
    h = np.where(u < flat, D,
        np.where(u < flat + fl, D - (u - flat),
        np.where(u < 2 * flat + fl, 0.0, (u - 2 * flat - fl))))
    return h

def radial_tube(r_out, r_in, z0, z1, n_th=360, dz=0.1):
    """Closed tube whose outer radius is r_out(theta, z) (vectorised) and inner radius r_in (const or None)."""
    nz = int(np.ceil((z1 - z0) / dz)) + 1
    zs = np.linspace(z0, z1, nz); th = np.linspace(0, 2 * np.pi, n_th, endpoint=False)
    TH, ZZ = np.meshgrid(th, zs)
    RO = r_out(TH, ZZ)
    Vo = np.stack([RO * np.cos(TH), RO * np.sin(TH), ZZ], -1).reshape(-1, 3)
    idx = np.arange(nz * n_th).reshape(nz, n_th)
    a, b = idx[:-1], np.roll(idx[:-1], -1, 1); c, d = idx[1:], np.roll(idx[1:], -1, 1)
    Fo = np.concatenate([np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)])
    if r_in is None:   # solid: cap the ends with centre fans
        cb = len(Vo); ct = cb + 1
        V = np.concatenate([Vo, [[0, 0, z0], [0, 0, z1]]])
        bot = np.stack([np.full(n_th, cb), np.roll(idx[0], -1), idx[0]], -1)
        top = np.stack([np.full(n_th, ct), idx[-1], np.roll(idx[-1], -1)], -1)
        return to_manifold(V, np.concatenate([Fo, bot, top]))
    Vi = np.stack([r_in * np.cos(TH), r_in * np.sin(TH), ZZ], -1).reshape(-1, 3)
    o = len(Vo); idi = idx + o
    a, b = idi[:-1], np.roll(idi[:-1], -1, 1); c, d = idi[1:], np.roll(idi[1:], -1, 1)
    Fi = np.concatenate([np.stack([a, d, b], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    bo, bi = idx[0], idi[0]; to, ti = idx[-1], idi[-1]
    Fb = np.concatenate([np.stack([bo, bi, np.roll(bi, -1)], -1), np.stack([bo, np.roll(bi, -1), np.roll(bo, -1)], -1)])
    Ft = np.concatenate([np.stack([to, np.roll(ti, -1), ti], -1), np.stack([to, np.roll(to, -1), np.roll(ti, -1)], -1)])
    return to_manifold(np.concatenate([Vo, Vi]), np.concatenate([Fo, Fi, Fb, Ft]))

def neck_thread_fade(z):
    a, b, c, d = NECK_THREAD
    return smoothstep(a, b, z) * (1 - smoothstep(c, d, z))

def neck_solid():
    def r_out(th, z):
        r = NECK_ROOT_R + thread_h(z, th, P_NECK, D_NECK) * neck_thread_fade(z)
        zc = NECK_TOP - 0.6                     # 0.6 mm chamfer on the rim's outer edge (the thread has run out by then)
        return np.where(z > zc, np.minimum(r, NECK_ROOT_R - (z - zc)), r)
    return radial_tube(r_out, NECK_BORE_R - 0.5, NECK_Z0, NECK_TOP, n_th=int(360 * S), dz=0.1)

def cap_thread_cutter():
    r0 = NECK_ROOT_R + CLR_THREAD
    def r_out(th, z):
        return r0 + thread_h(z, th, P_NECK, D_NECK)     # full-depth groove all the way (the neck fades, the cap doesn't)
    return radial_tube(r_out, None, NECK_Z0 - 6.5, NECK_TOP + 0.3, n_th=int(360 * S), dz=0.1)

def revolve(pts, segs=256):
    return mf.Manifold.revolve(mf.CrossSection([np.asarray(pts, float)]), segs)

# ---------------------------------------------------------------- parts
def make_globe(k=GEO_K, return_t=False, inner_segs=720):
    P, F = geodesic(k)
    t = thickness_of(sample(wall_grid(), P), P)
    outer = to_manifold(P * (R_IN + t)[:, None], F)
    inner = mf.Manifold.sphere(R_IN, inner_segs)
    shell = outer - inner
    neck = neck_solid()
    bore = mf.Manifold.cylinder(40, NECK_BORE_R, NECK_BORE_R, int(360 * S)).translate([0, 0, NECK_Z0 - 14.5])
    g = check((shell + neck) - bore, 'globe')
    return (g, P, t) if return_t else g

def cap_bottom_z(r):
    Rb = R_IN + T_COLLAR + CAP_GAP
    return np.sqrt(Rb ** 2 - r ** 2)

def make_cap():
    zt = CAP_PLATE[1]; ch = 2.5
    # outer profile (r, z), counter-clockwise; bottom follows the globe at CAP_GAP
    rr = np.linspace(CAP_R - 0.8, 1.0, 40)
    bottom = [(r, cap_bottom_z(r)) for r in rr[::-1]]       # from r=1 out to the rim
    prof = [(0, cap_bottom_z(0.0))] + bottom + [(CAP_R, cap_bottom_z(CAP_R - 0.8) + 0.8)]
    # cylinder side, fine steps so the grooves can be warped in
    zs = np.arange(cap_bottom_z(CAP_R - 0.8) + 1.0, zt - ch, 0.25)
    prof += [(CAP_R, z) for z in zs] + [(CAP_R, zt - ch), (CAP_R - ch, zt), (0, zt)]
    body = revolve(prof, 360)
    # decorative twisted grooves (like the test print): 36 starts, 0.6 mm deep
    NG, DEPTH, TW = int(round(36 * S)), 0.6, np.radians(40) / 14.0 / S
    zlo, zhi = cap_bottom_z(CAP_R - 0.8) + 2.0, zt - ch - 1.0
    def warp(v):
        v = np.asarray(v)
        r = np.hypot(v[:, 0], v[:, 1]); th = np.arctan2(v[:, 1], v[:, 0]); z = v[:, 2]
        on = (r > CAP_R - 0.01) & (z > zlo) & (z < zhi)
        g = DEPTH * np.clip(np.cos(NG * (th - TW * z)) * 1.6 - 0.6, 0, 1) * smoothstep(zlo, zlo + 1.2, z) * (1 - smoothstep(zhi - 1.2, zhi, z))
        s = np.where(on, (r - g) / np.maximum(r, 1e-9), 1.0)
        return np.stack([v[:, 0] * s, v[:, 1] * s, z], -1)
    body = body.warp_batch(warp)
    cut = cap_thread_cutter()
    cbore = mf.Manifold.cylinder(CAP_PLATE[0] - (NECK_TOP - 0.4), CAP_CBORE_R, CAP_CBORE_R, 256).translate([0, 0, NECK_TOP - 0.4])
    bottom_clear = mf.Manifold.cylinder(10, NECK_ROOT_R + CLR_THREAD, NECK_ROOT_R + CLR_THREAD, 256).translate([0, 0, NECK_Z0 - 6.5])
    cord = revolve([(0, CAP_PLATE[0] - 1), (CORD_R + 0.8, CAP_PLATE[0] - 1), (CORD_R + 0.8, CAP_PLATE[0]),
                    (CORD_R, CAP_PLATE[0] + 0.8), (CORD_R, zt - 0.8), (CORD_R + 0.8, zt), (CORD_R + 0.8, zt + 1), (0, zt + 1)], 96)
    vents = [mf.Manifold.cylinder(10, VENT_R, VENT_R, 32).translate([VENT_AT * np.cos(a), VENT_AT * np.sin(a), CAP_PLATE[0] - 2])
             for a in np.radians(np.arange(VENT_N) * 360 / VENT_N + 30)]
    cap = body - cut - cbore - bottom_clear - cord - mf.Manifold.batch_boolean(vents, mf.OpType.Add)
    # big caps: an annular pocket, open towards the globe (hidden), between the threaded wall and the skirt
    r0 = NECK_ROOT_R + CLR_THREAD + D_NECK + 2.4; r1 = CAP_R - 0.6 - 2.2
    if r1 - r0 >= 2.0:
        zb = cap_bottom_z(r1) - 3.0; zt_p = zt - 2.4
        cap = cap - revolve([(r0, zb), (r1, zb), (r1, zt_p), (r0, zt_p)], 360)
    return check(cap, 'cap')

def make_hanger():
    zb = PLATE_TOP - PLATE_T
    rc = NECK_BORE_R - 0.25                      # the 45-degree cone reaches the bore's edge at the rim
    zc0 = NECK_TOP - (rc - HANGER_R_OUT)
    if NECK_TOP - zc0 > 4:                       # bigger globes: a 2.5 mm thick cone, not a solid ring
        ti = HANGER_R_OUT - 2.5 * 2 ** 0.5
        r_top = min(FLANGE_R - 3.5, ti + (NECK_TOP + 3.0 - zc0))
        inner = [(r_top, NECK_TOP + 3.0), (HANGER_R_IN, zc0 + (HANGER_R_IN - ti))]
    else:
        inner = [(HANGER_R_IN, NECK_TOP + 3.0)]
    prof = [(HOLE_E14_R + 0.5, zb), (HANGER_R_OUT, zb), (HANGER_R_OUT, zc0),
            (rc, NECK_TOP), (FLANGE_R, NECK_TOP), (FLANGE_R, NECK_TOP + 3.0)] + inner + [
            (HANGER_R_IN, PLATE_TOP), (HOLE_E14_R + 0.5, PLATE_TOP), (HOLE_E14_R, PLATE_TOP - 0.5), (HOLE_E14_R, zb + 0.5)]
    h = revolve(prof, 256)
    # three windows with 45-degree pointed tops (print without support), for air and fingers
    wins = []
    w, z0, zs = 24.0, PLATE_TOP + 5.0, zc0 - 18.5
    poly = np.array([(-w / 2, z0), (w / 2, z0), (w / 2, zs), (0, zs + w / 2), (-w / 2, zs)])
    # polygon (tangent, z) extruded radially: local (x, y, z) -> world (z + 20, x, y)
    win = mf.Manifold.extrude(mf.CrossSection([poly]), 12.0).transform(np.array([[0, 0, 1, 20.0], [1, 0, 0, 0], [0, 1, 0, 0]]))
    for a in (0, 120, 240): wins.append(win.rotate([0, 0, a + 60]))
    h = h - mf.Manifold.batch_boolean(wins, mf.OpType.Add)
    return check(h, 'hanger')

def make_ring():
    # knurled outside
    def r_out(th, z):
        return RING_OD / 2 + 0.7 * np.clip(np.cos(20 * th) * 1.5 - 0.5, 0, 1) - np.maximum(0, np.abs(z - RING_H / 2) - (RING_H / 2 - 0.6))
    body = radial_tube(r_out, None, 0.0, RING_H, n_th=480, dz=0.1)
    r0 = E14_TIP_R + 0.4   # nut crest at 13.3 (holder root ~12.9)
    D = (E14_MAJOR_R + RING_CLR) - r0
    def cut_r(th, z):
        return r0 + thread_h(z, th, E14_P, D) * 1.0
    cut = radial_tube(cut_r, None, -1.0, RING_H + 1.0, n_th=360, dz=0.05)
    cham = revolve([(0, -1), (E14_MAJOR_R + 1.0, -1), (E14_MAJOR_R + 1.0, 0), (r0, 1.0), (r0, RING_H - 1.0),
                    (E14_MAJOR_R + 1.0, RING_H), (E14_MAJOR_R + 1.0, RING_H + 1), (0, RING_H + 1)], 180)
    return check(body - cut - cham, 'ring'), D

# ---------------------------------------------------------------- reference hardware (for checks/renders only)
def holder_model():
    """E14 pendant holder, mouth down. Flange on z=PLATE_TOP."""
    z = PLATE_TOP
    thread = mf.Manifold.cylinder(E14_LEN, E14_MAJOR_R - 0.3, E14_MAJOR_R - 0.3, 96).translate([0, 0, z - E14_LEN])
    cone = revolve([(0, z), (21.3, z), (21.3, z + 2.5), (15.0, z + 12), (7.5, z + 26), (6.0, z + 34), (0, z + 34)], 96)
    return thread + cone

def bulb_model(kind='C35'):
    """The bulb hanging from the holder's mouth; returns (mesh, z of its light centre)."""
    mouth = PLATE_TOP - E14_LEN
    if kind == 'C35':     # the E14 LED candle in the photos: plastic body 26 mm, frosted tip, Ø35.3, 78.4 mm long
        prof = [(0, mouth + 20), (7.0, mouth + 20), (7.0, mouth), (14.0, mouth), (16.5, mouth - 26.0), (17.65, mouth - 33.0),
                (17.2, mouth - 44.0), (15.0, mouth - 56.0), (11.0, mouth - 67.0), (5.5, mouth - 75.5), (0, mouth - 78.4)]
        return revolve(prof[::-1], 96), mouth - BULB_LIGHT    # counter-clockwise in (r, z)
    if kind == 'G45':
        base = mf.Manifold.cylinder(26, 7.0, 7.0, 48).translate([0, 0, mouth - 22])        # E14 screw part inside the holder
        neck = revolve([(0, mouth - 2), (12.0, mouth - 2), (16.0, mouth - 14), (0, mouth - 14)], 64)
        glass = mf.Manifold.sphere(22.5, 96).translate([0, 0, mouth - 33])
        return base + neck + glass, mouth - 33
    raise ValueError(kind)

# ---------------------------------------------------------------- 3MF writer
def write_3mf(path, V, F, name='mars_globe'):
    import zipfile, io
    vs = '\n'.join(f'<vertex x="{x:.3f}" y="{y:.3f}" z="{z:.3f}"/>' for x, y, z in V)
    ts = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F)
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n<resources>\n'
             f'<object id="1" name="{name}" type="model"><mesh><vertices>\n{vs}\n</vertices><triangles>\n{ts}\n'
             '</triangles></mesh></object>\n</resources>\n<build><item objectid="1"/></build>\n</model>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels); z.writestr('3D/3dmodel.model', model)

def write_stl(path, V, F):
    tri = V[F].astype(np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    rec = np.zeros(len(F), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'] = n; rec['v'] = tri
    with open(path, 'wb') as f:
        f.write(b'Mars lamp'.ljust(80, b' ')); f.write(np.uint32(len(F)).tobytes()); f.write(rec.tobytes())


# ---------------------------------------------------------------- test prints
def litho_patch(lon=-70.0, lat=-8.0, w=64.0, h=64.0, k=None):
    """A curved w x h mm piece of the globe around (lat, lon), lying as the globe prints (north down)."""
    P, F = geodesic(k or GEO_K)
    # rotate the sphere so (lat, lon) comes to +x on the equator, then cut there only
    a, bb = np.radians(-lon), np.radians(lat)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Ry = np.array([[np.cos(bb), 0, np.sin(bb)], [0, 1, 0], [-np.sin(bb), 0, np.cos(bb)]])
    Tg = wall_grid()
    Q = P @ (Ry @ Rz).T                             # rotated directions; the map is sampled at the original P
    sel_f = np.all(Q[F][:, :, 0] > 0.90, axis=1)    # only the faces facing +x (keeps the mesh small)
    used = np.unique(F[sel_f]); remap = -np.ones(len(P), int); remap[used] = np.arange(len(used))
    t = sample(Tg, P[used])
    # close the patch into a solid (outer = displaced, inner pushed 8 mm in), then cut the shell with a box
    Fo = remap[F[sel_f]]; n = len(used)
    V = np.concatenate([Q[used] * (R_IN + t)[:, None], Q[used] * (R_IN - 8.0)])
    e = np.concatenate([Fo[:, [0, 1]], Fo[:, [1, 2]], Fo[:, [2, 0]]])
    key = np.sort(e, 1); _, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    bnd = e[idx[cnt == 1]]
    side = np.concatenate([np.stack([bnd[:, 1], bnd[:, 0], bnd[:, 0] + n], 1), np.stack([bnd[:, 1], bnd[:, 0] + n, bnd[:, 1] + n], 1)])
    patch = to_manifold(V, np.concatenate([Fo, Fo[:, ::-1] + n, side]))
    shell = patch - mf.Manifold.sphere(R_IN, 720)
    tile = shell ^ mf.Manifold.cube([40, w, h], center=True).translate([R_IN + 10, 0, 0])
    return tile.rotate([180, 0, 0])                 # north down, like the globe on the bed

def make_litho_tile(w=64.0, h=64.0):
    """Valles Marineris, 64 x 64 mm of the globe exactly as it prints (north down), standing on a foot.
    Hold it to the lit bulb before the big print."""
    m = litho_patch(w=w, h=h)
    bx = m.bounding_box()
    depth = (bx[3] - bx[0]) + 10.0                    # under the whole curved piece, 5 mm in front and behind
    foot = mf.Manifold.cube([depth, w, 3.5]).translate([bx[0] - 5, -w / 2, bx[2] - 3.0])   # 0.5 mm into the piece
    return check(m + foot, 'tile')

def make_neck_test():
    """The globe's threaded neck alone (15 mm), rim down as it prints, to try the cap on before the big print."""
    n = neck_solid() - mf.Manifold.cylinder(40, NECK_BORE_R, NECK_BORE_R, int(360 * S)).translate([0, 0, NECK_Z0 - 14.5])
    n = n.trim_by_plane([0, 0, 1], NECK_Z0 + 1.5)
    return check(n, 'neck_test')
