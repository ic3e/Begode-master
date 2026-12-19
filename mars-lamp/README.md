# Mars pendant lamp

A Mars globe that hangs from an E14 pendant cord (ElectroGEAR 94049, white, with flange). The globe is a lithophane in translucent red PETG: the wall is thin where Mars is bright and thick where it is dark, so a bulb at its centre shows the real surface. The map comes from NASA's MOLA laser-altimeter elevation and the Viking MDIM 2.1 photo mosaic. A black PETG cap screws onto the globe's neck and holds everything.

There are two sizes:

* **Ø330 mm** (`print/330mm/`): the largest globe a Creality K2 Plus can print. It stands 337 mm tall on the 350 mm build volume.
* **Ø200 mm** (`print/200mm/`): the first design, about a third of the filament and print time.

The two are the same design scaled. The neck, cap and hanger grow with the globe. The wall (0.8 to 3.2 mm), the threads and the E14 parts stay the same, so both glow the same way.

![Lit](renders/render_lit_tharsis.png)

![Size comparison](renders/render_size_comparison.png)

| | |
|---|---|
| ![Daylight](renders/render_daylight.png) | ![From below](renders/render_lit_from_below.png) |
| ![Cut away](renders/render_cutaway.png) | ![Parts](renders/render_parts.png) |

The other side (Syrtis Major and Hellas): [render_lit_syrtis_hellas.png](renders/render_lit_syrtis_hellas.png). Dimensioned sections: [Ø330](renders/section_drawing_330mm.png), [Ø200](renders/section_drawing_200mm.png). Interactive 3D viewer: open [viewer/index.html](viewer/index.html) through any web server (`python3 -m http.server` in `viewer/`).

## Parts

Every file name ends in its size (`_330mm` or `_200mm`), and each folder has a `report.json` with the checks run on its models (sizes, wall thickness, fits). The files are already turned the way they print: drop them on the plate as they are. Weights are for solid parts; the cap and hanger come out lighter with normal infill.

| File | Part | Filament | Ø330 | Ø200 | On the bed | Layer |
|---|---|---|---|---|---|---|
| `mars_test_litho_tile` | Test tile, Valles Marineris, 64 x 64 mm | red PETG | 14 g | 15 g | standing on its foot | 0.12 mm |
| `mars_test_neck_thread` | Test of the globe's neck thread | red PETG | 19 g, Ø102 | 11 g, Ø64 | rim down | 0.12 mm |
| `mars_globe` (.3mf) | Globe | red PETG | **889 g**, 330 x 330 x 337 mm | 327 g, 200 x 200 x 210 mm | neck down | 0.12 mm |
| `mars_cap` | Cap, twisted grooves like your test print | black PETG | 145 g, Ø123 | 44 g, Ø74 | top down | 0.2 mm |
| `mars_hanger` | Hanger, holds the E14 holder | black PETG | 60 g, 121 mm long | 29 g, 59 mm long | floor down | 0.2 mm |
| `mars_e14_ring` | E14 shade ring, only if your cord has none | any PETG | 5 g | 5 g | flat | 0.16 mm |

## Print the two tests first

1. **Test tile.** Hold it against a lit LED bulb. It shows how your red PETG renders the 0.8 to 3.2 mm range. If the dark areas are too dark or the bright areas too pale, say so and the range can be changed before the big print.
2. **Neck test.** Screw the cap onto it (print the cap too, it is needed anyway). It should turn by hand with a little play and sit firm when tight. Too tight: print the cap at 100.5 % in X and Y. Too loose: 99.6 %.
3. **Shade ring** (if you print it). Screw it onto the holder's thread. The 2 mm pitch was read from your photos.

## Globe settings (K2 Plus, 0.4 mm nozzle)

| Setting | Value |
|---|---|
| Layer height | 0.12 mm |
| Wall loops | 10, so the whole wall is walls; set infill to 100 % as a backup |
| Wall generator | Arachne |
| Speed | outer wall 60 mm/s, inner walls 120 mm/s |
| Seam | rear, or scarf seam |
| Supports | none. If the first curved part curls up: tree supports, on build plate only, threshold 20° |
| Brim | 15 mm outer brim, textured PEI plate |
| Cooling | full fan from layer 3 |
| Chamber | lid open or chamber heating off (PETG) |
| Temperatures | your red PETG's usual ones; the test print shows they work |
| Time | Ø330: roughly 35 to 45 hours. Ø200: roughly 12 to 18 hours. Creality Print will give the exact figure |
| Filament | Ø330: 889 g, so start on a full 1 kg spool, or load a second spool from the same batch in the CFS so it can switch when the first runs out. A different batch can show as a band of different colour |

The globe stands on its neck, so the brim matters. The first part above the neck is the steepest overhang (up to about 70°); 10 wall loops let each line lean on the one inside it, which is why no supports are needed. The overhang angles are the same at both sizes, because the neck and cap grow with the globe. The south pole closes like a dome at the top of the print; a few loose strands inside are normal and hardly show when lit.

For the Ø330 globe, check the plate preview: it should show 337 mm of the 350 mm height used. Keep the slicer's height limit at its K2 Plus default and add nothing under the part (no raft).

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

**Weight on the cord:** the Ø330 lamp weighs about 1.1 kg (globe 889 g, cap and hanger up to 205 g, plus holder and bulb). The Ø200 lamp weighs about 0.45 kg. Check the maximum load printed on your cord's pack before hanging the big one.

## Bulb and safety

* E14 LED, frosted, warm white 2700 K. Ø330: 7 to 9 W (about 806 lm); the wall is 65 % further from the bulb, so it needs more light for the same glow. Bulbs up to about Ø85 mm pass its 92 mm neck. Ø200: 4 to 6 W, G45 (golf ball), which passes its 55.5 mm neck.
* Never an incandescent or halogen bulb: PETG softens at about 75 °C.
* Connect the cord to the ceiling only with the power off at the breaker. If you are not sure about mains wiring, have an electrician do it.

## Measurements I took from the photos (please check)

* **Holder flange under Ø46 mm.** The hanger tube is Ø47 mm inside. The flange was not measured; I estimated 42 to 43 mm from the photos.
* **Thread length about 30 mm** past the flange (the 19.9 mm caliper reading was part of it). The floor and ring use 11 mm; a different length only moves the bulb a little.
* **Thread pitch 2.0 mm**, thread Ø27.5 mm, tip lip Ø25.8 mm (your caliper readings).
* If the cord came with its own shade ring, use it instead of the printed one.

## Design

* Globe: inner sphere R 162.8 mm (Ø330) or 97.8 mm (Ø200), outer surface displaced by wall thickness 0.8 mm (brightest) to 3.2 mm (darkest), on a geodesic mesh with 0.40 mm (Ø330) or 0.33 mm (Ø200) triangles. Under the cap the wall is a plain 3.0 mm.
* Neck: 4 mm pitch thread, 45° flanks, about 3 turns, right hand; Ø102 mm with a 92 mm bore (Ø330), Ø64 mm with a 55.5 mm bore (Ø200). The cap's thread has 0.45 mm radial clearance.
* The bulb's centre sits 5 mm below the globe's centre: 130 mm from the wall in the Ø330, 65 mm in the Ø200.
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
