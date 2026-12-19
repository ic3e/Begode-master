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
    S = b.S; ro = b.R_IN + 2.0; top = b.CAP_PLATE[1]
    draw(ax, g, '#ef6a35'); draw(ax, cap, '#2a2b2f', '#000'); draw(ax, hg, '#8b9098'); draw(ax, ring, '#d8d3c8')
    draw(ax, hold, '#f4f2ec', '#777', z=0.5); draw(ax, bulb, '#fbf6e8', '#999', z=0.4)
    ax.plot([0, 0], [-ro - 12, top + 18], color='#999', lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=0)
    ax.plot([-3.1, -3.1, 3.1, 3.1], [top + 30 * S, b.PLATE_TOP + 30, b.PLATE_TOP + 30, top + 30 * S], color='#bbb', lw=0.8, zorder=0.3)
    dim_h(ax, -ro, ro, -ro - 18, f'Ø{b.GLOBE_D:.0f} globe')
    xd = -ro - 6.2
    dim_v(ax, xd, -ro, top, f'{top + ro:.0f} overall', -1)
    ax.plot([xd - 2, -b.CAP_R - 2], [top] * 2, color='#0b5394', lw=0.5); ax.plot([xd - 2, -2], [-ro] * 2, color='#0b5394', lw=0.5)
    dim_v(ax, b.HANGER_R_OUT + 26, 0, b.PLATE_TOP, f'{b.PLATE_TOP:.0f}', 1)
    ax.plot([-60, 60], [0, 0], color='#999', lw=0.5, zorder=0)
    L, Rx = -ro - 12, ro + 12
    zh = (b.PLATE_TOP + b.NECK_TOP) / 2 + 4
    note(ax, (-(b.FLANGE_R + 1.5), b.CAP_PLATE[0] + 0.5), (L, top + 13), 'cap clamps the hanger flange onto the neck rim')
    note(ax, (-b.NECK_BORE_R, b.NECK_TOP - 10), (L, b.NECK_TOP + 2), f'neck hole Ø{2 * b.NECK_BORE_R:.1f} (the bulb passes through)')
    p = b.PLATE_TOP
    note(ax, (-17, p - 7), (L, p + 8), 'shade ring under the hanger floor')
    note(ax, (-12.5, p - 18), (L, p - 14), 'E14 holder: 31 mm of thread below its flange')
    note(ax, (-16, zc - 10), (L, -40 * S), 'your E14 LED candle (Ø35, 5.7 W): its light at the centre')
    note(ax, (b.CAP_R, b.NECK_TOP - 2), (Rx, top + 13), f'cap Ø{2 * b.CAP_R:.0f}: {b.VENT_N} vent holes and a Ø9 cord hole')
    note(ax, (b.NECK_ROOT_R + 1.6, b.NECK_TOP - 6), (Rx, b.NECK_TOP + 2), f'neck thread Ø{2 * (b.NECK_ROOT_R + 1.6):.0f}, 4 mm pitch, about 3 turns')
    note(ax, (b.HANGER_R_IN, zh), (Rx, zh + 2), 'hanger Ø47 inside (holder flange < Ø46), 3 windows')
    note(ax, (b.HOLE_E14_R, p - 2), (Rx, p + 8), 'Ø28.5 floor hole for the Ø27.5 E14 thread')
    note(ax, (ro - 1, -30 * S), (Rx, -40 * S), f'wall {b.T_MIN:g}–{b.T_MAX:g} mm (map); 3.0 mm plain under the cap')
    ax.set_xlim(-250 * S, 290 * S); ax.set_ylim(-128 * S, 140 * S); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(f'Mars pendant lamp, Ø{b.GLOBE_D:.0f} mm: section through the axis (mm)', fontsize=14, loc='left')
    out = os.path.join(b.HERE, '..', 'renders', f'section_drawing_{b.TAG}.png')
    fig.savefig(out, bbox_inches='tight', facecolor='white'); print(out)
