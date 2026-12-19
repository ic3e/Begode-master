"""Download the source maps once (about 2 x 1024 tiles + one 8k image, ~250 MB) into ../data.

  python3 fetch.py            then  python3 maps.py  and  python3 litho.py

* OpenPlanetaryMap tiles (NASA MGS MOLA elevation 'mola-gray', Viking MDIM 2.1 colour mosaic), zoom 5,
  served as TMS (row 0 = south); maps.py flips them.
* Solar System Scope 8k Mars (CC BY 4.0), used only above 85 deg latitude where the tiles stop.
"""
import os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

DATA = os.environ.get('MARS_DATA', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
TILES = 'https://s3-eu-west-1.amazonaws.com/whereonmars.cartodb.net/{layer}/5/{x}/{y}.png'
LAYERS = ('mola-gray', 'viking_mdim21_global')
SSS = ('https://media.githubusercontent.com/media/computationalcore/worldline-kinematics/HEAD/'
       'apps/web/public/textures/8k_mars.jpg')

def get(url, path, tries=4):
    if os.path.exists(path) and os.path.getsize(path) > 0: return True
    for _ in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: data = r.read()
            if data[:4] in (b'\x89PNG', b'\xff\xd8\xff\xe0', b'\xff\xd8\xff\xe1', b'\xff\xd8\xff\xdb'):
                open(path, 'wb').write(data); return True
        except Exception:
            pass
    print('failed', url); return False

if __name__ == '__main__':
    jobs = []
    for layer in LAYERS:
        os.makedirs(f'{DATA}/z5/{layer}', exist_ok=True)
        jobs += [(TILES.format(layer=layer, x=x, y=y), f'{DATA}/z5/{layer}/{x}_{y}.png') for x in range(32) for y in range(32)]
    jobs.append((SSS, f'{DATA}/sss_8k_mars.jpg'))
    with ThreadPoolExecutor(16) as ex:
        ok = list(ex.map(lambda j: get(*j), jobs))
    print(f'{sum(ok)}/{len(ok)} files in {DATA}')
    sys.exit(0 if all(ok) else 1)
