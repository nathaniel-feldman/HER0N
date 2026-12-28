# Assembly

You need the [printed parts](../cad/), the [electronics](../electronics/), a soldering iron, M3 heat-set inserts, M3 screws, super glue, and epoxy for sealing leaks.

## 1. Frame

1. Use the soldering iron to press heat-set inserts into the 4.0 mm holes you need in the hulls, bows, decks and motor mounts.
2. Super glue three hull sections end to end for each side, with a bow on one end and a cap on the other. These joints have no screw holes.
3. **Leak test:** float each hull for 30 minutes with a paper towel inside. Seal any wet seams with epoxy and test again.
4. Build four crossbars, each one deck between two short arms.
5. Screw the crossbars across the two hulls. The design is modular, so you can put them wherever the holes line up. [This boat](images/boat.jpg) has one near the motors, two under the electronics box and one at the far end for the bait servo. See the [screw lengths](../cad/README.md#printed-parts).

## 2. Motors

1. Screw one motor mount onto each hull, at the same spot on both sides. This boat has them near the pointed end, which keeps the wiring simple, but any spot where the holes line up works.
2. Bolt a motor to each mount, both facing the same way.
3. Leave the propellers **off** for now. When you fit them later, turn each one by hand to check that it clears the frame, box and wires.

![Motor and propeller on its mount](images/motor.jpg)

## 3. Bait release

Set the servo on the end crossbar and hold it down with a rubber band looped between two screws. Hang the hook on the servo arm. **Release bait** swings the arm to its far end and back, so the hook slides off.

![Servo held by a rubber band](images/bait-release.jpg)

## 4. Electronics box

The box is an ordinary clip-lid food container. Cut small holes in it for the motor, servo and camera wires.

1. Follow the [wiring table](../electronics/README.md#wiring).
2. Keep the GPS near the lid with a clear view of the sky, and away from the thick battery wires, which disturb the compass.
3. Place the box on the two middle crossbars and secure it.
4. **Seal every hole where a wire goes through.** The lid is not waterproof once it has holes in it.

## 5. First tests

Do these in order, after [setting up the software](../software/).

1. **Propellers off:** press the up arrow at low power. Both motors should spin up, and stop when you let go.
2. **Connection loss:** while the motors spin, turn off your laptop's Wi-Fi. They should stop within about a second.
3. **Propellers on, boat clamped down:** at 20% power, check that both push the boat forward. If one pushes backward, change its direction as described in the [software guide](../software/README.md#settings). Then hold the right arrow: the boat should try to turn right. If it turns left, swap the two ESC plugs on the Pi and repeat this check.
4. **Shallow, calm water, on a line:** check for leaks and balance before driving away.
