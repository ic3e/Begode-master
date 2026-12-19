"""Dimensioned cross-section of the assembled lamp (the real part geometry, cut through the axis)."""
import os, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import build as b

def section(m):
    cs = m.rotate([90, 0, 0]).slice(0.0)           # plane y = 0 -> z' = 0; original z -> -y'
    return [np.c_[p[:, 0], -p[:, 1]] for p in cs.to_polygons()]

def draw(ax, m, fc, ec='#222', lw=0.6, z=1):
    for p in section(m):
        ax.add_patch(Polygon(p, closed=True, fc=fc, ec=ec, lw=lw, zorder=z))

def dim_h(ax, x0, x1, y, text, off=0, c='#0b5394'):
    ax.annotate('', (x0, y), (x1, y), arrowprops=dict(arrowstyle='<->', color=c, lw=1.0, shrinkA=0, shrinkB=0), zorder=9)
    ax.text((x0 + x1) / 2, y + 1.6 + off, text, ha='center', va='bottom', fontsize=9, color=c, zorder=9,
            bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.85))

def dim_v(ax, x, y0, y1, text, side=1, c='#0b5394'):
    ax.annotate('', (x, y0), (x, y1), arrowprops=dict(arrowstyle='<->', color=c, lw=1.0, shrinkA=0, shrinkB=0), zorder=9)
    ax.text(x + 2.0 * side, (y0 + y1) / 2, text, ha='left' if side > 0 else 'right', va='center', fontsize=9, color=c,
            zorder=9, bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.85))

def note(ax, xy, xyt, text):
    ax.annotate(text, xy, xyt, fontsize=9, color='#222', ha='left' if xyt[0] > xy[0] else 'right', va='center',
                arrowprops=dict(arrowstyle='-', color='#555', lw=0.7), zorder=9)

if __name__ == '__main__':
    g = b.make_globe(k=200); cap = b.make_cap(); hg = b.make_hanger(); ring, _ = b.make_ring()
    ring = ring.rotate([180, 0, 0]).translate([0, 0, b.PLATE_TOP - b.PLATE_T])
    hold = b.holder_model(); bulb, zc = b.bulb_model()
    fig, ax = plt.subplots(figsize=(17, 9.5), dpi=150)
    draw(ax, g, '#ef6a35'); draw(ax, cap, '#2a2b2f', '#000'); draw(ax, hg, '#8b9098'); draw(ax, ring, '#d8d3c8')
    draw(ax, hold, '#f4f2ec', '#777', z=0.5); draw(ax, bulb, '#fbf6e8', '#999', z=0.4)
    ax.plot([0, 0], [-112, 135], color='#999', lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=0)
    ax.plot([-3.1, -3.1, 3.1, 3.1], [b.CAP_PLATE[1] + 30, b.PLATE_TOP + 30, b.PLATE_TOP + 30, b.CAP_PLATE[1] + 30], color='#bbb', lw=0.8, zorder=0.3)
    ro = b.R_IN + 2.0
    dim_h(ax, -ro, ro, -118, 'Ø200 globe')
    dim_v(ax, -106, -ro, b.CAP_PLATE[1], f'{b.CAP_PLATE[1] + ro:.0f} overall', -1)
    ax.plot([-108, -b.CAP_R - 2], [b.CAP_PLATE[1]] * 2, color='#0b5394', lw=0.5); ax.plot([-108, -2], [-ro] * 2, color='#0b5394', lw=0.5)
    dim_v(ax, 52, 0, b.PLATE_TOP, f'{b.PLATE_TOP:.0f}', 1)
    ax.plot([-60, 60], [0, 0], color='#999', lw=0.5, zorder=0)
    L, Rx = -112, 112
    note(ax, (-31.5, 113.5), (L, 130), 'cap clamps the hanger flange onto the neck rim')
    note(ax, (-b.NECK_BORE_R, 100), (L, 112), 'neck hole Ø55.5 (a G45 bulb passes)')
    note(ax, (-17, 51), (L, 66), 'shade ring under the hanger floor')
    note(ax, (-12.5, 40), (L, 44), 'E14 holder: ~30 mm of thread below its flange')
    note(ax, (-22, zc), (L, -40), 'G45 LED bulb: centre 5 mm below the globe centre')
    note(ax, (b.CAP_R, 108), (Rx, 130), 'cap Ø74: 6 vent holes and a Ø9 cord hole')
    note(ax, (32.0, 104), (Rx, 112), 'neck thread Ø64, 4 mm pitch, 3 turns')
    note(ax, (b.HANGER_R_IN, 88), (Rx, 90), 'hanger Ø47 inside (holder flange < Ø46), 3 windows')
    note(ax, (b.HOLE_E14_R, 56), (Rx, 66), 'Ø28.5 floor hole for the Ø27.5 E14 thread')
    note(ax, (ro - 1, -30), (Rx, -40), 'wall 0.8–3.2 mm (map); 3.0 mm plain under the cap')
    ax.set_xlim(-250, 290); ax.set_ylim(-128, 140); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title('Mars pendant lamp: section through the axis (mm)', fontsize=14, loc='left')
    out = os.path.join(b.HERE, '..', 'renders', 'section_drawing.png')
    fig.savefig(out, bbox_inches='tight', facecolor='white'); print(out)
