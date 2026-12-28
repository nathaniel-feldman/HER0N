# Printed parts

Files are in [`stl/`](stl/), in millimeters. The longest part is 210 mm.

| Part | Quantity | Size (mm) | What it is |
|---|---|---|---|
| [Hull](stl/Hull.stl) | 6 | 80 × 210 × 80 | Hollow hull section, 3 per side |
| [HullBow](stl/HullBow.stl) | 2 | 80 × 120 × 80 | Pointed end of each hull |
| [HullCap](stl/HullCap.stl) | 2 | 80 × 14 × 80 | Closes the other end |
| [Deck](stl/Deck.stl) | 4 | 180 × 40 × 30 | Middle of each crossbar |
| [ShortArm](stl/ShortArm.stl) | 8 | 40 × 157 × 96 | Joins a deck to a hull, 2 per crossbar |
| [MotorMount](stl/MotorMount.stl) | 2 | 120 × 80 × 188 | Holds a motor above the hull |

**Print settings used:** PETG, 25% gyroid infill, supports on. The hull has to be watertight, so check it for leaks and seal it before adding electronics.

**Hardware:** about 50 M3 heat-set inserts for the 4.0 mm holes, and about 50 M3 screws through the 3.4-3.6 mm holes. The hulls have spare holes, so only fill the ones you use.

## CAD files

STEP files open in almost any CAD program.

- [`HER0N_V3.step`](HER0N_V3.step): the current design, with every printed part in place. It shows nine crossbars and the finished boat uses four, because the crossbars bolt on wherever you need them. The motors also sit closer to the pointed end on the finished boat. Use the table above for quantities and the [photo](../docs/images/boat.jpg) for positions.
- [`archive/`](archive/): V1 and V2, the earlier designs. Not recommended to build.

The motors, propellers and electronics box are not included. The box is a clip-lid food container, so there is nothing to print.
