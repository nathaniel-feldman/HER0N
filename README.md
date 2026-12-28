# HER0N

A 3D-printed, twin-hull fishing boat you drive from your laptop, with a live camera, a GPS map and a bait release.

![HER0N on a workbench](docs/images/boat.jpg)

**Status:** remote-controlled over Wi-Fi. It does not steer itself yet; autonomous navigation is a goal, not a feature.

## Build it

1. **[Print the parts](cad/)**: STL files, quantities and settings
2. **[Wire the electronics](electronics/)**: parts list, pin table and diagram
3. **[Put it together](docs/assembly.md)**: assembly steps and first tests
4. **[Set up the software](software/)**: install the code on the Pi and drive

No boat yet? You can [try the control page in simulation](software/#try-it-without-a-boat) with only Python.

![Control page in simulation, showing the camera, map and motor controls](docs/images/control-page.jpg)

## Safety

- **The propellers are exposed and can cut you badly.** Take them off for all bench testing. Keep hands, hair and people clear.
- **Unplug the LiPo battery** before touching the wiring. Charge it with a LiPo charger, never unattended.
- **Keep the boat on a line.** It only works within Wi-Fi range. The motors stop if the connection drops, so it will drift.
- Never swim or walk on ice to get it back.

## Credits

Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, displayed with [Leaflet](https://leafletjs.com). Motor signals use [pigpio](https://github.com/joan2937/pigpio).

Made by Nathaniel Feldman: [website](https://www.nfeldman.dev) · [X](https://x.com/nf3ldman). Released under the [MIT License](LICENSE).
