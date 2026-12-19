# Mars pendant lamp

A 200 mm Mars globe that hangs from an E14 pendant cord (ElectroGEAR 94049, white, with flange). The globe is a lithophane in translucent red PETG: the wall is thin where Mars is bright and thick where it is dark, so a bulb at its centre shows the real surface. The map comes from NASA's MOLA laser-altimeter elevation and the Viking MDIM 2.1 photo mosaic. A black PETG cap screws onto the globe's neck and holds everything.

![Lit](renders/render_lit_tharsis.png)

| | |
|---|---|
| ![Daylight](renders/render_daylight.png) | ![From below](renders/render_lit_from_below.png) |
| ![Cut away](renders/render_cutaway.png) | ![Parts](renders/render_parts.png) |

The other side (Syrtis Major and Hellas): [render_lit_syrtis_hellas.png](renders/render_lit_syrtis_hellas.png). Dimensioned section: [section_drawing.png](renders/section_drawing.png). Interactive 3D viewer: open [viewer/index.html](viewer/index.html) through any web server (`python3 -m http.server` in `viewer/`).

## Parts

| File | Part | Filament | Weight | On the bed | Layer |
|---|---|---|---|---|---|
| `print/mars_test_litho_tile.stl` | Test tile, Valles Marineris, 64 x 64 mm | red PETG | 15 g | standing on its foot | 0.12 mm |
| `print/mars_test_neck_thread.stl` | Test of the globe's neck thread | red PETG | 11 g | rim down | 0.12 mm |
| `print/mars_globe_200mm.3mf` | Globe, Ø200 mm, 2.3 M triangles | red PETG | 327 g | neck down | 0.12 mm |
| `print/mars_cap.stl` | Cap, Ø74 mm, twisted grooves like your test print | black PETG | 44 g | top down | 0.2 mm |
| `print/mars_hanger.stl` | Hanger, Ø60 mm, holds the E14 holder | black PETG | 29 g | floor down | 0.2 mm |
| `print/mars_e14_ring.stl` | E14 shade ring, only if your cord has none | any PETG | 5 g | flat | 0.16 mm |

All files are already turned the way they print; drop them on the plate as they are. The four lamp parts take about 405 g. `print/report.json` lists every check run on the models (sizes, wall thickness, fits).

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
| Time | roughly 12 to 18 hours; Creality Print will give the exact figure |

The globe stands on its neck (Ø64 mm), so the brim matters. The first 30 mm above the neck is the steepest overhang (up to about 70°); 10 wall loops let each line lean on the one inside it, which is why no supports are needed. The south pole closes like a dome at the top of the print; a few loose strands inside are normal and hardly show when lit.

Cap, hanger and ring: 0.2 mm layers (0.16 mm for the ring), 4 walls, 25 % infill, no supports.

## Assembly

1. Push the E14 holder down through the hanger from the top. Its flange rests on the hanger floor.
2. Screw the shade ring onto the holder's thread under the floor and tighten by hand.
3. Thread the free end of the cord through the cap's 9 mm centre hole, from below.
4. Screw in the bulb.
5. Lower the bulb and hanger into the globe's neck until the hanger's flange sits on the neck rim.
6. Screw the cap onto the neck. It clamps the hanger's flange, and the globe hangs from the cord.

To change the bulb: unscrew the cap and lift the hanger out.

How the weight is carried: globe → neck thread → cap → cap presses on the hanger flange → hanger → hanger floor → holder flange → cord. The cord itself takes the load, as a pendant cord is made to.

## Bulb and safety

* E14 LED, G45 (golf ball) frosted, 4 to 6 W, warm white 2700 K. A G45 bulb passes through the 55.5 mm neck.
* Never an incandescent or halogen bulb: PETG softens at about 75 °C.
* Connect the cord to the ceiling only with the power off at the breaker. If you are not sure about mains wiring, have an electrician do it.

## Measurements I took from the photos (please check)

* **Holder flange under Ø46 mm.** The hanger tube is Ø47 mm inside. The flange was not measured; I estimated 42 to 43 mm from the photos.
* **Thread length about 30 mm** past the flange (the 19.9 mm caliper reading was part of it). The floor and ring use 11 mm; a different length only moves the bulb a little.
* **Thread pitch 2.0 mm**, thread Ø27.5 mm, tip lip Ø25.8 mm (your caliper readings).
* If the cord came with its own shade ring, use it instead of the printed one.

## Design

* Globe: inner sphere R 97.8 mm, outer surface displaced by wall thickness 0.8 mm (brightest) to 3.2 mm (darkest), on a geodesic mesh with 0.33 mm triangles. Under the cap the wall is a plain 3.0 mm.
* Neck: 4 mm pitch thread, 45° flanks, Ø64 mm, about 3 turns, right hand; 55.5 mm bore. The cap's thread has 0.45 mm radial clearance.
* The bulb's centre sits 5 mm below the globe's centre, at least 40 mm from the wall.
* Map: B = 0.62 × albedo (Viking MDIM 2.1 + Solar System Scope 8k) + 0.38 × relief (MOLA elevation hill-shaded from the north-west, 5x vertical exaggeration). The 8-bit MOLA steps are smoothed out so they do not print as contour lines. `maps/mars_lithophane_map_8192x4096.png` is the final map (white = thin), usable in other lithophane tools.

## Rebuilding

Python 3 with `numpy scipy pillow manifold3d trimesh matplotlib`, and Node for the renders.

```
cd source
python3 export.py          # all print files from the committed map (about 1 minute)
python3 drawing.py         # section drawing
```

To change the map itself:

```
python3 fetch.py           # downloads the source tiles into ../data (about 250 MB)
python3 maps.py            # mosaics -> equirectangular
python3 litho.py           # the lithophane map
```

Renders and viewer: `python3 tex_export.py`, then in `source/render`: `npm install`, `python3 -m http.server 8767 --bind 127.0.0.1` and `node render.mjs`; `python3 viewer_export.py` updates `viewer/`.

All sizes are parameters at the top of `source/build.py`.

## Data credits

* Elevation: NASA / Mars Global Surveyor MOLA, via OpenPlanetaryMap.
* Photo mosaic: NASA / USGS Viking MDIM 2.1, via OpenPlanetaryMap.
* Poles: Solar System Scope 8k Mars texture, CC BY 4.0, based on NASA data.
