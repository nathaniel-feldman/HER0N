# Assembly

You need the [printed parts](../cad/), the [electronics](../electronics/), a soldering iron, M3 heat-set inserts and M3 screws.

## 1. Frame

1. Press heat-set inserts into the 4.0 mm holes in the hulls, bows, decks and motor mounts.
2. Join three hull sections per side. Add a bow to one end and a cap to the other.
3. **Leak test:** float each hull for 30 minutes with a paper towel inside. Seal any wet seams with epoxy and test again.
4. Build four crossbars, each one deck between two short arms.
5. Screw the crossbars across the two hulls. Use the [photo of the finished boat](images/boat.jpg) for spacing: one near the motors, two under the electronics box and one at the far end for the bait servo.

## 2. Motors

1. Screw one motor mount onto each hull, then bolt a motor to each mount.
2. Leave the propellers **off** for now.

![Motor and propeller on its mount](images/motor.jpg)

## 3. Bait release

Set the servo on the end crossbar and hold it down with a rubber band looped between two screws. Hang the hook on the servo arm. **Release bait** swings the arm to its far end and back, so the hook slides off.

![Servo held by a rubber band](images/bait-release.jpg)

## 4. Electronics box

The box is an ordinary clip-lid food container. Cut small holes in it for the motor, servo and camera wires.

1. Follow the [wiring table](../electronics/#wiring).
2. Keep the GPS near the lid with a clear view of the sky, and away from the thick battery wires, which disturb the compass.
3. Place the box on the two middle crossbars and secure it.
4. **Seal every hole where a wire goes through.** The lid is not waterproof once it has holes in it.

## 5. First tests

Do these in order, after [setting up the software](../software/).

1. **Propellers off:** press the up arrow at low power. Both motors should spin up, and stop when you let go.
2. **Connection loss:** while the motors spin, turn off your laptop's Wi-Fi. They should stop within about a second.
3. **Propellers on, boat clamped down:** at 20% power, check that both push the boat forward. If one pushes backward, change its direction as described in the [software guide](../software/#settings).
4. **Shallow, calm water, on a line:** check for leaks and balance before driving away.
