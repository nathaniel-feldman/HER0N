# Electronics

## Parts

| Part | Quantity | Used on this boat |
|---|---|---|
| Computer | 1 | Raspberry Pi 3 Model B+ and microSD card |
| Power for the Pi | 1 | USB power bank, 5 V and at least 2.5 A (this one is 26,800 mAh) |
| Motor | 2 | DYS D2836 750KV brushless |
| Motor controller (ESC) | 2 | ZMR 40A **bidirectional** |
| Propeller | 2 | uxcell 1045 (10 × 4.5 in), one CW and one CCW |
| Motor battery | 1 | EMEPOVGY 3S 11.1 V 5200 mAh 80C LiPo, XT60 |
| Battery splitter | 1 | XT60 parallel Y cable, one battery to two ESCs |
| GPS and compass | 1 | Deegoo-FPV NEO-M8N with IST8310 compass |
| Bait servo | 1 | Miuzei 20 kg digital servo, 270° |
| Camera | 1 | Any USB webcam, or a Pi ribbon-cable camera |
| Box | 1 | Clip-lid food container (Tupperware style), big enough for both batteries and the Pi |
| Wire and connectors | - | 14 AWG wire, XT60 connectors, jumper wires, heat shrink, micro-USB cable for the Pi |
| Propeller adapters | 2 | To fit the propellers to the motor shafts. Often included with the motors |
| Charger | 1 | 80 W LiPo balance charger |

The ESCs must be bidirectional, because the code uses 1500 µs as stop and drives both ways from there.

## Wiring

![Wiring diagram](wiring.svg)

There are two separate power sources. **The LiPo runs only the motors. The power bank runs the Pi**, and the Pi powers the servo, GPS, compass and camera.

| Part | Wire | Pi pin |
|---|---|---|
| Left ESC | Signal (yellow or white) | 35 (GPIO 19) |
| Left ESC | Ground (black or brown) | 39 |
| Right ESC | Signal (yellow or white) | 18 (GPIO 24) |
| Right ESC | Ground (black or brown) | 14 |
| Bait servo | Power (red) | 4 (5 V) |
| Bait servo | Ground (black or brown) | 6 |
| Bait servo | Signal (white or orange) | 8 (GPIO 14) |
| GPS and compass | VCC | 2 (5 V) |
| GPS and compass | GND | 9 |
| GPS | TX | 10 (GPIO 15) |
| GPS | RX | Not connected |
| Compass | SDA | 3 (GPIO 2) |
| Compass | SCL | 5 (GPIO 3) |
| Camera | USB | Any USB port |

These are physical pin numbers. Run `pinout` on the Pi to see where they are.

**ESC plugs:** slide the 5 V wire (red or orange) out of each plug and tape its metal end. The left plug then covers pins 35-37-39 and the right one covers 14-16-18, with the middle slot empty.

**Servo plug:** swap the power and ground wires inside it, so the order is power, ground, signal. It then fits straight onto pins 4-6-8. Check that the signal wire is on 8 before turning on the Pi, because a backward plug can damage it.

**GPS and compass:** go by the labels on the module, not the wire colors, which vary. Check that yours accepts 5 V, and that SDA and SCL read 3.3 V or less before connecting them.

## Before you plug in

- **Do not connect the red or orange 5 V wire from either ESC to the Pi.** Left in the plug, it puts 5 V into a pin made for 3.3 V, which can damage the Pi.
- Swapped battery wires will destroy an ESC. Check polarity at every XT60 connector.
- Add a fuse close to the LiPo if you can. This boat does not have one.
- If the Pi restarts when the servo moves, the servo is pulling too much current. Give it its own 5-6 V supply and connect that supply's ground to the Pi's ground.

![Inside the electronics box](../docs/images/electronics-box.jpg)
