# ZG-42 "Defying Gravity" — a fully 3D-printed 24 mm model rocket

Zero-G Hacks 2026 · theme **Defying Gravity** (flight & space hardware) · designed from scratch during the event window (4–6 Dec 2026).

ZG-42 is a 42 mm diameter, 409 mm long model rocket for a commercial 24 mm motor (Estes D12). It prints as **four parts with no supports** that hold together with **3D-printed geometry alone: no glue, no screws, no tape, no added ballast**, and it was designed around one question: **will it fly straight?** Every dimension was chosen by calculating stability (Barrowman method), mass and thrust-to-weight, then checked against the slicer.

![lift-off](renders/00_liftoff.png)

## Key numbers

| | |
|---|---|
| Length × diameter | 409 × 42 mm |
| Printed parts | 4 (fin can, coupler, body tube, nose cone), **no supports**, joined by printed **bayonet locks** (push, twist 18°, click) |
| Print | about 11 h total, 132 g PLA (PrusaSlicer, 0.2 mm layers) |
| Lift-off mass | 194.5 g, of which 132 g printed; the ballast is **printed**: the front 63.3 mm of the nose is solid PLA |
| Centre of pressure (CP) | 335.9 mm from the nose tip (Barrowman) |
| Centre of gravity (CG) | 271.0 mm from the tip (loaded motor) |
| **Static stability margin** | **1.55 calibres** (target 1–2) |
| Thrust-to-weight, Estes D12 | 6.2 average, 15.6 peak (recommended ≥ 5) |
| Mesh check | all 4 parts watertight (0 non-manifold edges) |

## Parts and print orientation

| Part | Print orientation | Why no supports | Slicer: time / filament |
|---|---|---|---|
| **Fin can** — body section, 24 mm motor tube, 2 centering rings, thrust ring, 3 clipped-delta fins with rounded edges, root fillets, 1/8" launch lug, flexible motor-retention tongue | aft end down | fins are vertical plates whose span shrinks with height; lug and tube are vertical | 5 h 22 min / 59.0 g |
| **Coupler** with alignment stop band and 2 × 3 bayonet lugs | upright | straight cylinder; band and lugs are short steps | 1 h 01 min / 13.4 g |
| **Body tube** (parachute bay) with 3 × 2 mm vent holes and 3 bayonet channels | upright | plain cylinder; channel tops are 2.4 mm bridges | 1 h 58 min / 19.4 g |
| **Nose cone** — 3:1 tangent ogive with a **solid 63.3 mm tip (printed ballast)**, hollow rear, slip-fit shoulder, internal shock-cord eyelet | tip up | the ogive leans inwards; the eyelet arch is self-supporting | 2 h 39 min / 40.5 g (100 % infill) |

Slicer settings (PrusaSlicer 2.9.7): 0.4 mm nozzle, 0.2 mm layers, 2 perimeters (= 0.8 mm walls), 15 % gyroid infill (nose cone 100 %, which is its ballast), PLA 215 °C / 60 °C bed, 5 mm brim on the fin can. Slicer preview: `renders/slicer_fin_can.png`. Project files (`slice/*.3mf`) contain the exact settings.

## Livery printed, not painted

The colour scheme uses only horizontal bands, so it can be printed with filament colour changes (PrusaSlicer "add colour change" / M600 at the given height). No paint is needed, and the colours are part of the plastic.

| Part (printed from its base) | Colour changes at print height |
|---|---|
| Body tube (starts white) | 107.0 mm → black · 123.0 mm → white · 127.0 mm → orange · 131.0 mm → white |
| Nose cone (starts orange; the shoulder is hidden inside the tube) | 30.0 mm → white · 34.0 mm → orange · 139.0 mm → black tip |
| Fin can, coupler | single colour (black) |

The fins carry embossed lettering, raised 0.6 mm: **ZG-42** on one fin and **DEFYING GRAVITY** on another. The letters are watertight solids fused into the fin, so they print on the vertical fin face without supports.

![assembly](renders/01_assembly.png)

## Design for printing

- **Walls = whole perimeters.** Tubes are 0.8 mm (2 lines of a 0.4 mm nozzle); the motor tube is 1.2 mm (3 lines). No thin slivers the slicer would drop.
- **Fits.** Coupler and nose shoulder have 0.15 mm radial clearance for a snug slip fit. The motor tube is 24.4 mm for 24 mm motors (+0.4 mm).
- **Motor retention without metal.** A tongue cut into the motor tube flexes when the motor slides in. A 0.8 mm lip at its aft end snaps behind the motor case. The thrust ring at the forward end takes the thrust load.
- **Bayonet locks instead of glue.** The coupler carries three 2 × 2 mm lugs at each end. The fin can and body tube have L-shaped channels through their wall: a 2.4 mm entry, an 18° run, a 1 mm neck only 1.8 mm wide and a pocket. The 0.8 mm wall flexes as the 2.0 mm lug passes the neck, so the joint clicks shut and cannot twist open by itself. The rocket also comes apart for inspection.
- **Printed ballast.** The stability calculation solves the length of the solid nose tip by bisection (63.3 mm). Printed at 100 % infill, it weighs as much as the calculation says: slicer 40.5 g vs mesh 40.6 g.
- **One-piece fin can.** Fins, fillets, centering rings and launch lug are part of a single solid, so there is no glue joint at the highest-load area.

## Stability — Barrowman method

The rocket flies straight only if the centre of pressure is behind the centre of gravity. The gap is measured in body diameters (calibres).

- **Nose (tangent ogive):** C_Nn = 2, X_n = 0.466 × L_n = 58.7 mm.
- **Fins** (N = 3, root a = 70 mm, tip b = 24 mm, semispan S = 75 mm, sweep m = 46 mm, d = 42 mm, at X_b = 339 mm):
  - mid-chord line l_f = √(S² + (m + b/2 − a/2)²)
  - C_Nf = (1 + R/(S + R)) · 4N(S/d)² / (1 + √(1 + (2 l_f/(a + b))²)) = **15.83**
  - X_f = X_b + m(a + 2b)/(3(a + b)) + (1/6)[(a + b) − ab/(a + b)] = **370.9 mm**
- **CP** = (C_Nn·X_n + C_Nf·X_f) / (C_Nn + C_Nf) = **335.9 mm**

**CG** comes from the actual geometry: each part's volume and centroid are computed from its mesh, × 1.24 g/cm³ (PLA), plus the loaded motor, parachute, shock cord and wadding.

![cutaway](renders/03_cutaway.png)

### Mass budget (lift-off)

| Item | Mass (g) | Position from aft end (mm) |
|---|---|---|
| Fin can | 61.7 | 38 |
| Coupler | 13.8 | 122 |
| Body tube | 20.4 | 203 |
| Nose cone with solid tip (printed ballast) | 40.6 | 338 |
| Estes D12-5, loaded | 44.0 | 37 |
| Parachute 30 cm + lines | 8.0 | 233 |
| Shock cord | 4.0 | 273 |
| Wadding | 2.0 | 163 |
| **Total** | **194.5** | CG 138.0 from aft = **271.0 from tip** |

The slicer independently confirms the printed masses: fin can 59.0 g, nose 40.5 g, body 19.4 g, coupler 13.4 g. That is within 0–5 % of the mesh-based values.

### How the design converged

| Iteration | Change | Result |
|---|---|---|
| 1 | 18 mm motor, 1.6 mm walls | 200 g, too heavy for a C6 (maximum lift-off weight about 113 g) |
| 2 | 24 mm D12, 1.2 mm walls, 3 mm fins | margin only 0.40 cal; 60 g ballast needed, T/W 4.6 |
| 3 | parameter search (`optimise.py`) over fin root, tip, span, sweep and thickness, and wall thickness | straight-trailing-edge clipped delta, 75 mm span, 2 mm fins, 0.8 mm walls → margin 0.83 without ballast, **1.50 with 28.6 g**, T/W 6.0 |
| 4 | theme rule "3D-printed geometry alone": glued joints → printed bayonet locks; clay ballast → solid printed nose tip solved for 1.5 cal | 194.5 g, **1.55 cal**, T/W 6.2, all printed |

Only designs whose fins don't extend past the aft end were allowed, so the fin can still prints without supports.

![exploded](renders/02_exploded.png)

## Assembly (no glue, no tools)

1. Print the four parts (nose cone at 100 % infill, as in its .3MF). Lightly sand the nose shoulder until it slides in snugly.
2. Push the coupler into the fin can with its lugs in the entry slots, twist 18° until it clicks. Do the same with the body tube on top.
3. Tie a 1 m shock cord to the nose-cone eyelet and to the body. Attach a 30 cm parachute and add wadding.
4. Slide in the motor until the retention tongue clicks.
5. Check the balance point of the loaded rocket: about 271 mm from the tip.

(The shock cord, parachute and motor are standard flight hardware. The rocket's structure, joints and ballast are all printed.)

## Safety

Fly only with certified commercial motors, under the local model-rocketry rules and the NAR Model Rocket Safety Code: use a launch rod or rail, a remote electrical launcher, a clear field and calm wind. A launch must be supervised by an adult.

## Files

- `stl/` — four print-ready parts (mm)
- `slice/*.3mf` — PrusaSlicer projects with settings and orientation
- `renders/` — lift-off scene, assembly, exploded view, cutaway, slicer preview (`slicer_fin_can.png`) and the CAD feature tree (`feature_tree.png`)
- `livery.py` — the colour bands, also used to compute the colour-change heights
- `render_*.py` — the renders, also scripted
- `build_rocket.py` — parametric generator (Blender, scripted: the entire geometry is code)
- `barrowman.py`, `optimise.py` — the stability calculation and the design search
- `rocket_summary.json` — every number above, as computed
- `zg42_rocket.blend` — the assembled model (Blender 5.2)

G-code is not included because it depends on the printer; open a `.3mf` in PrusaSlicer to re-slice for yours.
