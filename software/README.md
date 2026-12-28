# Software

The Pi runs a small web server. You open its page on your laptop to drive.

| File | What it does |
|---|---|
| [`pi/server.py`](pi/server.py) | Web server, GPS, compass, camera and bait servo |
| [`pi/motor_guard.py`](pi/motor_guard.py) | Runs the motors, and stops them if commands stop arriving |
| [`pi/index.html`](pi/index.html) | The control page |
| [`pi/setup.sh`](pi/setup.sh) | Makes the boat start whenever the Pi turns on |
| [`install.sh`](install.sh) | Copies everything to the Pi and runs the setup |
| [`make-icon.sh`](make-icon.sh) | Makes the Boat icon on a Mac. `install.sh` runs it for you |

## Get the code

On your laptop:

```bash
git clone https://github.com/nathaniel-feldman/HER0N.git && cd HER0N
```

Run the laptop commands below from this `HER0N` folder.

## Try it without a boat

```bash
python3 software/pi/server.py --sim
```

Then open <http://localhost:8000>. Press **Ctrl+C** to stop it.

## Set up the Pi

**1. Install the system.** Use [Raspberry Pi Imager](https://www.raspberrypi.com/software/) to install **Raspberry Pi OS Lite**. In its settings, choose a username and password, add your Wi-Fi and turn on SSH. A Raspberry Pi 5 will not work, because pigpio does not support it.

**2. Connect to the Pi and install what the boat needs.** Replace the username and address with yours.

```bash
ssh pi@raspberrypi.local
```

```bash
sudo apt update && sudo apt install -y git build-essential python3-setuptools python3-serial python3-smbus2 ffmpeg curl
```

Then build [pigpio](https://github.com/joan2937/pigpio), which sends the motor signals. This takes a few minutes.

```bash
git clone https://github.com/joan2937/pigpio ~/pigpio-src && cd ~/pigpio-src && make && sudo make install && sudo ldconfig; cd ~
```

**3. Turn on the GPS and compass connections, then restart.**

```bash
sudo raspi-config nonint do_serial_hw 0 && sudo raspi-config nonint do_serial_cons 1 && sudo raspi-config nonint do_i2c 0 && sudo reboot
```

**4. Install the boat.** Run this on your laptop, from the `HER0N` folder. It works on macOS and Linux; on Windows, use WSL.

```bash
./software/install.sh pi@raspberrypi.local
```

On a Mac this puts a **Boat** icon on your Desktop. On Linux it prints a private address to open once.

The installer creates a file called `pi/key`. Anyone with that key on your network can drive your boat, so **never share or commit it**. The Mac icon contains it too.

## Drive

1. Turn on the Pi, then connect the LiPo.
2. Put the laptop on the same Wi-Fi as the Pi and open the page. The map also needs internet; driving does not. Away from home, use a phone hotspot, and add it to the Pi with `sudo nmtui` before you leave.
3. First time only: press **Calibrate compass**, turn the boat clockwise through two full circles, point it north, then press **Set north**.
4. Press **Start motors** and hold the arrow keys. **Space stops the motors.**
5. Set a bait angle once, then use **Release bait**.

The motors stop by themselves if you let go, leave the page or lose the connection for 0.7 seconds.

## Settings

| Setting | Where |
|---|---|
| Motor direction | `LEFT_DIRECTION` and `RIGHT_DIRECTION` in `motor_guard.py` (1 or -1) |
| Motor pins | `LEFT, RIGHT` in `motor_guard.py`, and the `pigs` line in `server.py` |
| Highest power allowed | `HARD_MAX` in `motor_guard.py` |
| Servo pin and range | `PIN` and `RANGE` in `server.py` |

Run `install.sh` again after any change.
