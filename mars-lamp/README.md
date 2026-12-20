# Mars pendant lamp

A Mars globe that hangs from an E14 pendant cord (ElectroGEAR 94049, white, with flange). The globe is a lithophane in translucent red PETG: the wall is thin where Mars is bright and thick where it is dark, so a bulb at its centre shows the real surface. The map comes from NASA's MOLA laser-altimeter elevation and the Viking MDIM 2.1 photo mosaic. A black PETG cap screws onto the globe's neck and holds everything.

There are two sizes:

* **Ø330 mm** (`print/330mm/`): the largest globe a Creality K2 Plus can print. It stands 342 mm tall on the 350 mm build volume.
* **Ø200 mm** (`print/200mm/`): the first design, about a third of the filament and print time.

The two are the same design scaled. The neck, cap and hanger grow with the globe; the threads and the E14 parts stay the same.

The wall runs from 0.6 mm (bright) to about 8 mm (dark). The first test tile (0.8 to 3.2 mm, map as is) was too faint in this very translucent red PETG: one region only used about 1 mm of the range. Now each region's detail is boosted by how flat it is, so quiet areas such as the south polar ice get more boost and busy ones less. The brightest areas are toned down so their detail stays visible, and most of the wall stays thin, with only dark features thick. The three-piece test tile showed the contrast working when lit, but its surface came out fuzzy and stringy: detail finer than the 0.4 mm nozzle can draw printed as fuzz, and steep bumps hung in the air where the globe's side prints standing up. So the relief is now smoothed to 0.5 mm and its flanks capped at 50°. That cut the downward-facing steep area of the test tile from 17 % to 2 %, and keeps about 3 times the visible contrast of the first tile, the same as the three-piece tile showed. Seen from below, the bottom of the lamp is Mars' south polar cap, so there is no extra part there.

![Lit](renders/render_lit_tharsis.png)

![Size comparison](renders/render_size_comparison.png)

| | |
|---|---|
| ![Daylight](renders/render_daylight.png) | ![From below](renders/render_lit_from_below.png) |
| ![Cut away](renders/render_cutaway.png) | ![Parts](renders/render_parts.png) |

The other side (Syrtis Major and Hellas): [render_lit_syrtis_hellas.png](renders/render_lit_syrtis_hellas.png). Looking straight up at the bottom (the south pole): [render_bottom_south_pole.png](renders/render_bottom_south_pole.png). Dimensioned sections: [Ø330](renders/section_drawing_330mm.png), [Ø200](renders/section_drawing_200mm.png). Interactive 3D viewer: open [viewer/index.html](viewer/index.html) through any web server (`python3 -m http.server` in `viewer/`).

## Parts

Every file name ends in its size (`_330mm` or `_200mm`), and each folder has a `report.json` with the checks run on its models (sizes, wall thickness, fits). The files are already turned the way they print: drop them on the plate as they are. Weights are for solid parts; the cap and hanger come out lighter with normal infill.

| File | Part | Filament | Ø330 | Ø200 | On the bed | Layer |
|---|---|---|---|---|---|---|
| `mars_test_litho_tile` | Test tile: Valles Marineris, 64 x 64 mm, one piece | red PETG | 16 g | 18 g | standing on its foot | 0.12 mm |
| `mars_test_neck_thread` | Test of the globe's neck thread | red PETG | 19 g, Ø102 | 11 g, Ø64 | rim down | 0.12 mm |
| `mars_globe` (.3mf) | Globe, wall 0.6 to about 8 mm | red PETG | **917 g**, 336 x 334 x 342 mm | 328 g, 206 x 204 x 214 mm | neck down | 0.12 mm |
| `mars_cap` | Cap, twisted grooves like your test print | black PETG | 100 g, Ø123, hollow ring inside | 44 g, Ø74 | top down | 0.2 mm |
| `mars_hanger` | Hanger, holds the E14 holder | black PETG | 56 g, 107 mm long | 25 g, 45 mm long | floor down | 0.2 mm |
| `mars_e14_ring` | E14 shade ring, only if your cord has none | any PETG | 5 g | 5 g | flat | 0.16 mm |

## Print the two tests first

1. **Test tile.** 64 x 64 mm of the globe, exactly as it will print, in one piece (no gaps for the nozzle to string across). Check the surface: it should be smooth bumps with no hanging loops. Hold it against your lit bulb: the canyon and dark areas should be as clear as on the three-piece tile.
2. **Neck test.** Screw the cap onto it (print the cap too, it is needed anyway). It should turn by hand with a little play and sit firm when tight. Too tight: print the cap at 100.5 % in X and Y. Too loose: 99.6 %.
3. **Shade ring** (if you print it). Screw it onto the holder's thread. The 2 mm pitch was read from your photos.

## Globe settings (K2 Plus, 0.4 mm nozzle)

| Setting | Value |
|---|---|
| Layer height | 0.12 mm |
| Wall loops and infill | 10 wall loops and **100 % infill**: the wall is up to about 8 mm thick and must be solid, or the infill pattern shows when lit |
| Wall generator | Arachne |
| Speed | outer wall 60 mm/s, inner walls 120 mm/s |
| Seam | rear, or scarf seam |
| Supports | none. If the first curved part curls up: tree supports, on build plate only, threshold 20° |
| Brim | 15 mm outer brim, textured PEI plate |
| Cooling | full fan from layer 3; overhang fan 100 %, "slow down for overhangs" on |
| Chamber | lid open or chamber heating off (PETG) |
| Temperatures | your red PETG's usual ones, at the low end (5 to 10 °C below what you used for the test tile if it strung) |
| Against stringing | dry the filament first (65 °C for 4 to 6 hours in a dryer or oven); PETG takes up moisture and then strings and fuzzes. Retraction 0.8 to 1.0 mm at 40 mm/s, wipe on, z-hop off, "avoid crossing walls" on, travel at full speed |
| Time | Ø330: roughly 35 to 45 hours. Ø200: roughly 12 to 18 hours. Creality Print will give the exact figure |
| Filament | Ø330: 917 g, so start on a new 1 kg spool, and put a second spool from the same batch in the CFS in case the first runs out (a spool from another batch can show as a band of different colour). Ø200: 328 g |

The globe stands on its neck, so the brim matters. The first part above the neck is the steepest overhang (up to about 70°); 10 wall loops let each line lean on the one inside it, which is why no supports are needed. The overhang angles are the same at both sizes, because the neck and cap grow with the globe. The south pole closes like a dome at the top of the print; a few loose strands inside are normal and hardly show when lit.

For the Ø330 globe, check the plate preview: it should show 342 mm of the 350 mm height used. Keep the slicer's height limit at its K2 Plus default and add nothing under the part (no raft).

Cap, hanger and ring: 0.2 mm layers (0.16 mm for the ring), 4 walls, 25 % infill, no supports.

## Assembly

1. Push the E14 holder down through the hanger from the top. Its flange rests on the hanger floor.
2. Screw the shade ring onto the holder's thread under the floor and tighten by hand.
3. Thread the free end of the cord through the cap's 9 mm centre hole, from below.
4. Screw in the bulb.
5. Lower the bulb and hanger into the globe's neck until the hanger's flange sits on the neck rim.
6. Screw the cap onto the neck. It clamps the hanger's flange, and the globe hangs from the cord.

To change the bulb: unscrew the cap and lift the hanger out.

How the weight is carried: globe → neck thread → cap → cap presses on the hanger flange → hanger → the hanger floor rests on the shade ring → holder thread → cord. The shade ring carries the lamp, so screw it on firmly.

**Weight on the cord:** the Ø330 lamp weighs about 1.1 kg (globe 917 g, cap 100 g, hanger 56 g, ring, holder and bulb). The Ø200 lamp weighs about 0.45 kg. Check the maximum load printed on your cord's pack before hanging the big one.

## Bulb and safety

* The design is set up for your bulb: an E14 LED candle (C35), 5.7 W, 2700 K, Ø35.3 mm, reaching 78.4 mm below the holder. The hanger floor sits where it puts the bulb's light at the globe's centre, so the globe glows evenly top to bottom. It works in both sizes. In the Ø330 it gives a soft glow (the wall is 65 % further from the bulb; the thinner wall makes up part of that). For a brighter lamp, use a 7 to 9 W E14 candle (about 806 lm) of the same size.
* Never an incandescent or halogen bulb: PETG softens at about 75 °C.
* Connect the cord to the ceiling only with the power off at the breaker. If you are not sure about mains wiring, have an electrician do it.

## Measurements I took from the photos (please check)

* **Holder flange under Ø46 mm.** The hanger tube is Ø47 mm inside. The flange was not measured; I estimated 42 to 43 mm from the photos.
* **Thread length 31.1 mm** past the flange (measured).
* **Thread pitch 2.0 mm**, thread Ø27.5 mm, tip lip Ø25.8 mm (your caliper readings).
* If the cord came with its own shade ring, use it instead of the printed one.

## Design

* Globe: inner sphere R 162.8 mm (Ø330) or 97.8 mm (Ø200), outer surface displaced by wall thickness 0.6 mm (brightest) to about 8 mm (darkest), from the map with adaptive local contrast (`shaped_B` in `build.py`), smoothed to 0.5 mm with flanks capped at 50° (`wall_grid`), on a geodesic mesh with 0.40 mm (Ø330) or 0.33 mm (Ø200) triangles. Under the cap the wall is a plain 3.0 mm.
* Neck: 4 mm pitch thread, 45° flanks, about 3 turns, right hand; Ø102 mm with a 92 mm bore (Ø330), Ø64 mm with a 55.5 mm bore (Ø200). The cap's thread has 0.45 mm radial clearance.
* The bulb's light (the middle of its frosted part) sits 4 mm below the globe's centre; the bulb is at least 120 mm from the wall in the Ø330, 55 mm in the Ø200.
* Larger than Ø330 would not fit the K2 Plus in one piece. It would have to be printed in parts and glued, and the seams would show when lit.
* Map: B = 0.62 × albedo (Viking MDIM 2.1 + Solar System Scope 8k) + 0.38 × relief (MOLA elevation hill-shaded from the north-west, 5x vertical exaggeration). The 8-bit MOLA steps are smoothed out so they do not print as contour lines. `maps/mars_lithophane_map_8192x4096.png` is the final map (white = thin), usable in other lithophane tools.

## Rebuilding

Python 3 with `numpy scipy pillow manifold3d trimesh matplotlib`, and Node for the renders.

```
cd source
python3 export.py               # Ø330 print files from the committed map (about 1.5 minutes)
MARS_D=200 python3 export.py    # Ø200 (any size works: MARS_D is the globe's diameter in mm)
python3 drawing.py              # section drawing (MARS_D as above)
```

To change the map itself:

```
python3 fetch.py           # downloads the source tiles into ../data (about 250 MB)
python3 maps.py            # mosaics -> equirectangular
python3 litho.py           # the lithophane map
```

Renders and viewer: `python3 tex_export.py`, then in `source/render`: `npm install`, `python3 -m http.server 8767 --bind 127.0.0.1` and `node render.mjs` (the parts view is rendered at `W=1500 H=2400`); `python3 viewer_export.py` updates `viewer/`.

All sizes are parameters at the top of `source/build.py`.

## Data credits

* Elevation: NASA / Mars Global Surveyor MOLA, via OpenPlanetaryMap.
* Photo mosaic: NASA / USGS Viking MDIM 2.1, via OpenPlanetaryMap.
* Poles: Solar System Scope 8k Mars texture, CC BY 4.0, based on NASA data.
