# MDC-400: source files of the 3D model and the project books

MDC-400 is a mobile modular data centre for 400 kW of IT load.
It consists of five transportable modules 12 720 × 2 500 × 3 000 mm.
The design package is published at https://victorromanovsite.github.io/projects/mdc-400/ .

This folder holds the sources behind two parts of the package:

- the interactive 3D model (`3D/`);
- the books of the album as editable Word files (`Books_DOCX/`).

## Contents

| Path | What it is |
|---|---|
| `3D/viewer/viewer.js` | three.js viewer: guided tour, nine systems, room walk-in, stages (factory, road, rail, convoy, crane lift, site with the split of supply and Customer scope, inside the MDC), free walk, delivery path of each item, scenarios “Loss of an incomer” and “Fire”, search, sections, measuring. |
| `3D/viewer/page_template.html` | Page template: side panel and styles; takes the scene JSON and the viewer bundle. |
| `3D/build/build_page.py` | Builds the single-file page `MDC-400-AR_3D_Model.html` (works offline). |
| `3D/build/export_glb.mjs` | Exports the scene to GLB (glTF 2.0). |
| `3D/build/package.json` | Node dependencies: three 0.187.0, esbuild 0.28.2. |
| `3D/data/scene.json` | Scene data of revision 13: names, codes and boxes of all objects, tray and refrigerant routes, delivery paths of the equipment. The geometry source of the viewer. |
| `3D/data/MDC-400_3D_scene.glb` | The scene as GLB, assembled on the site. |
| `Books_DOCX/` | Books 0–10 of the album, the project composition and the cover letter, in DOCX. |

Books 2 and 4 consist of drawing sheets only.
Their sheets are in the album and in the DXF drawings of the published package.

The text of the Customer's Terms of Reference (ToR) is not published.
The books keep the references to ToR clauses.

## Scene data

`scene.json` has seven parts:

- dimensions: `L`, `B`, `W`, `NM`, `H`, `ZF`, `ZT`, `ZC` (module length and width, MDC width, number of modules, module height, floor levels);
- `objs`: objects of the MDC and of the project site;
- `cust`: objects provided by the Customer;
- `TR`: cable tray routes;
- `BLK`: refrigerant routes of the air conditioners AC01–AC14;
- `routes`: delivery path of each item from its place to the porch (points in centimetres and the rotation angle) and the smallest clearance per side;
- `doors`: closed and open positions of the doors.

Fields of an object:

| Field | Meaning |
|---|---|
| `m` | Module 1…5; 0 = project object on the site (condensers, DGS, porch). |
| `k` | Kind: `rack`, `inrow`, `ups`, `board`, `bat`, `gas`, `tray`, `lum`, `cam`, `wall`, `door` and others. |
| `layer` | Viewer layer: `frame`, `walls`, `racks`, `cool`, `equip`, `trays`, `light`, `cctv`, `svc`, `vent`, `fire`, `entry`, `outdoor` and others. |
| `id` | Object code as on the drawings: `A01`, `AC01`, `UPS-A`, `MDB-1`, `PT-A0`, `CCTV-01`. |
| `sys` | Tray system: `power`, `opt` (SCS fibre), `low` (SCS copper and low-voltage). |
| `lab` | Description shown in the viewer. |
| `b` | Box `[x0, y0, z0, x1, y1, z1]`, m. |
| `dz` | Inclined tray part (S-offset): bottom level at the start and at the end. |

Coordinates of `objs`: x along the module, west to east, 0…12.72 m.
y across the module, 0…2.5 m, within its module (`m`); for `m = 0` y runs across the whole MDC from its south side.
z up from the bottom of the corner fitting.

In the GLB every node has the object code (or kind) as its name.
The same fields (`k`, `layer`, `sys`, `id`, `lab`, `m`) are stored in the node extras.
The GLB uses simplified geometry: boxes, sheared boxes for S-offsets, thin boxes for cable routes.
The detailed view with stages is the HTML viewer.

## Build

Requirements: Python 3.10 or newer, Node.js 18 or newer.

```
cd 3D/build
npm install
python3 build_page.py
node export_glb.mjs ../data/scene.json ../data/MDC-400_3D_scene.glb
```

## Verification

The scene data equal the scene of the published 3D model:
https://victorromanovsite.github.io/projects/mdc-400/3D/MDC-400-AR_3D_Model.html
The page built by `build_page.py` equals the published page, except for the two site links in the side panel.

## License

Copyright © 2026 Victor Romanov. All rights reserved.
