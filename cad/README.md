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

**Hardware:** about 60 M3 heat-set inserts, no longer than 6 mm (4 mm for the motor mounts), and about 60 M3 screws. The hulls have spare holes, so only fill the ones you use.

| Joint | Longest screw that fits |
|---|---|
| Arm or motor mount to hull | M3 × 12 |
| Arm to deck | M3 × 16 |
| Motor to mount | Depends on your motor. Make sure the screws do not touch its windings |

These lengths are measured from the CAD. A longer screw can hit the bottom of the hole and push through the hull.

## CAD files

STEP files open in almost any CAD program.

- [`HER0N_V3.step`](HER0N_V3.step): the current design, with every printed part in place. The design is modular, so the layout is up to you. This file shows nine crossbars; the finished boat uses four and has its motors closer to the pointed end. The table above has the quantities for that layout, shown in the [photo](../docs/images/boat.jpg).
- [`archive/`](archive/): V1 and V2, the earlier designs. Not recommended to build.

The motors, propellers and electronics box are not included. The box is a clip-lid food container, so there is nothing to print.
