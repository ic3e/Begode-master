"""Build every part at full resolution, check it, and write the print files (each lying as it prints).

  python3 maps.py      (once: downloads -> data/*.npy)
  python3 litho.py     (lithophane map)
  python3 export.py    -> ../print/*.3mf / *.stl, ../build/*.npz (for the renders), ../print/report.json
"""
import os, json, time, numpy as np
import manifold3d as mf
import build as b

OUT = os.path.join(b.HERE, '..', 'print'); BLD = os.path.join(b.HERE, '..', 'build')
os.makedirs(OUT, exist_ok=True); os.makedirs(BLD, exist_ok=True)

def to_bed(m, flip):
    if flip: m = m.rotate([180, 0, 0])            # a rotation, not a mirror: threads keep their hand
    bb = m.bounding_box(); return m.translate([-(bb[0] + bb[3]) / 2, -(bb[1] + bb[4]) / 2, -bb[2]])

def info(m):
    bb = np.array(m.bounding_box()); return dict(tris=m.num_tri(), volume_cm3=round(m.volume() / 1000, 1),
        grams_petg=round(m.volume() / 1000 * 1.27), size_mm=[round(x, 1) for x in (bb[3:] - bb[:3])], genus=m.genus())

if __name__ == '__main__':
    t0 = time.time(); rep = {}
    g, P, t = b.make_globe(return_t=True)
    print('globe built', round(time.time() - t0, 1), 's', g.num_tri())
    rep['globe'] = info(g); rep['globe']['wall_mm'] = [round(float(t.min()), 2), round(float(t.max()), 2), round(float(t.mean()), 2)]
    V, F = b.mesh_of(g); np.savez_compressed(f'{BLD}/globe_hanging.npz', V=V.astype(np.float32), F=F.astype(np.uint32))
    Vb, Fb = b.mesh_of(to_bed(g, True))
    b.write_3mf(f'{OUT}/mars_globe_200mm.3mf', Vb, Fb, 'mars_globe_200mm')
    print('globe written', round(time.time() - t0, 1), 's')
    cap = b.make_cap(); hanger = b.make_hanger(); ring, D = b.make_ring()
    for name, m, flip in (('cap', cap, True), ('hanger', hanger, False), ('e14_ring', ring, False)):
        rep[name] = info(m)
        V, F = b.mesh_of(m); np.savez_compressed(f'{BLD}/{name}_hanging.npz', V=V.astype(np.float32), F=F.astype(np.uint32))
        Vb, Fb = b.mesh_of(to_bed(m, flip)); b.write_stl(f'{OUT}/mars_{name}.stl', Vb, Fb)
    for name, m, flip in (('test_litho_tile', b.make_litho_tile(), False), ('test_neck_thread', b.make_neck_test(), True)):
        rep[name] = info(m); Vb, Fb = b.mesh_of(to_bed(m, flip)); b.write_stl(f'{OUT}/mars_{name}.stl', Vb, Fb)
    hold = b.holder_model(); bulb, zc = b.bulb_model()
    for name, m in (('holder', hold), ('bulb', bulb)):
        V, F = b.mesh_of(m); np.savez_compressed(f'{BLD}/{name}_hanging.npz', V=V.astype(np.float32), F=F.astype(np.uint32))
    # fit checks on the real (full resolution) globe
    rep['fit'] = dict(
        cap_globe_overlap_mm3=round((cap ^ g).volume(), 3), cap_globe_min_gap=round(cap.min_gap(g, 3), 3),
        cap_engaged_if_shifted_0p6=round((cap.translate([0, 0, -0.6]) ^ g).volume(), 1),
        hanger_globe_overlap_mm3=round((hanger ^ g).volume(), 3), hanger_cap_overlap_mm3=round((hanger ^ cap).volume(), 3),
        holder_hanger_overlap_mm3=round((hold ^ hanger).volume(), 3), bulb_centre_z=zc,
        bulb_globe_gap=round(bulb.min_gap(g, 40), 1), ring_thread_depth=round(D, 2))
    rep['seconds'] = round(time.time() - t0, 1)
    json.dump(rep, open(f'{OUT}/report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
