"""Boat server. Starts with the Pi; open it with the Boat icon on the Mac.

    python3 server.py          real boat
    python3 server.py --sim    pretend boat, for testing without hardware
"""
import json
import math
import os
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = "--sim" in sys.argv
PORT = 8000
MAX_LIMIT = 100       # percent. Highest the speed slider can go
TIMEOUT = 0.7         # seconds without a command before disarming
MAX_LAG = 0.4         # ignore commands delayed more than this
COMPASS_FILE = HERE / ("compass-sim.json" if SIM else "compass.json")
PID_FILE = HERE / "server.pid"
KEY_FILE = HERE / "key"
# The simulation only opens on this computer, so it needs no key
KEY = KEY_FILE.read_text().strip() if KEY_FILE.exists() and not SIM else ""
# Only open to the network when there is a key to keep strangers out
ADDRESS = "0.0.0.0" if KEY else "127.0.0.1"
now = time.monotonic


def background(function):
    threading.Thread(target=function, daemon=True).start()


# ---------------------------------------------------------------- motors
class Motors:
    def __init__(self):
        self.lock = threading.RLock()
        self.token = None
        self.last = 0
        self.lags = {}
        self.left = self.right = 0
        self.fault = None
        self.note = ""
        command = [sys.executable, str(HERE / "motor_guard.py")]
        self.guard = subprocess.Popen(
            command + (["--sim"] if SIM else []), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, text=True, bufsize=1, start_new_session=True)
        background(self.listen)
        background(self.watch)

    def listen(self):
        for line in self.guard.stdout:
            status, left, right = line.split()
            self.left, self.right = int(float(left)), int(float(right))
            self.fault = None if status == "ok" else "Motor signal is off. If this stays, restart the Pi"
            if self.fault:
                self.disarm(self.fault)
            elif self.note.startswith("Motor signal is off"):
                self.note = ""
        self.fault = "Motor program stopped. Restart the boat app"
        self.disarm(self.fault)
        if not SIM:
            subprocess.run(["pigs", "s", "19", "1500", "s", "24", "1500"])

    def watch(self):
        while True:
            time.sleep(0.1)
            with self.lock:
                if self.token and now() - self.last > TIMEOUT:
                    self.disarm("Connection was lost, so the motors stopped")

    def write(self, left, right):
        try:
            self.guard.stdin.write(f"{left:.1f} {right:.1f}\n")
        except (OSError, ValueError):
            self.token = None

    def arm(self):
        with self.lock:
            if self.fault:
                return None
            self.lags.clear()  # the page's clock may have paused while the Mac slept
            self.token, self.last, self.note = secrets.token_hex(8), now(), ""
            self.write(0, 0)
            return self.token

    def disarm(self, note=""):
        with self.lock:
            self.token = None
            self.note = note
            self.write(0, 0)

    def too_late(self, page, sent):
        """True if this command sat in a queue. Compares with the page's best time."""
        delay = now() - sent
        best = min(self.lags.get(page, delay), delay)
        if page not in self.lags and len(self.lags) > 50:
            self.lags.clear()
        self.lags[page] = best
        return delay - best > MAX_LAG

    def control(self, page, sent, token, left, right, limit):
        with self.lock:
            late = self.too_late(page, sent)
            if late or not self.token or token != self.token:
                return
            self.last = now()
            limit = max(0, min(MAX_LIMIT, limit))
            left, right = (max(-1, min(1, v)) * limit for v in (left, right))
            self.write(left, right)

    def state(self):
        return {"armed": bool(self.token), "left": self.left, "right": self.right,
                "fault": self.fault, "note": self.note}


# ---------------------------------------------------------------- bait servo
class Servo:
    PIN = 14          # GPIO number: physical pin 8. The GPS only needs its TX wire
    RANGE = 270       # degrees the servo can turn
    SPEED = 180       # degrees a second
    TICK = 0.04
    FILE = HERE / ("servo-sim.json" if SIM else "servo.json")

    def __init__(self):
        self.lock = threading.Lock()
        self.fault = None
        # Start where it was left, so turning on never drops the bait.
        # Until it is first used the angle is unknown and nothing is sent.
        try:
            self.angle = max(0, min(self.RANGE, float(json.loads(self.FILE.read_text()))))
        except (OSError, ValueError, TypeError):
            self.angle = None
        self.saved = self.angle
        self.targets = []
        background(self.run)

    def send(self, angle):
        if SIM:
            return
        pulse = int(500 + angle / self.RANGE * 2000)
        try:
            subprocess.run(["pigs", "s", str(self.PIN), str(pulse)], check=True, timeout=1,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.fault = None
        except (OSError, subprocess.SubprocessError):
            self.fault = "No servo signal"

    def run(self):
        sent_at = -1e9
        while True:
            time.sleep(self.TICK)
            with self.lock:
                before = self.angle
                if self.targets:
                    target = self.targets[0]
                    if self.angle is None:
                        self.angle = target
                    step = self.SPEED * self.TICK
                    self.angle += max(-step, min(step, target - self.angle))
                    if self.angle == target:
                        self.targets.pop(0)
                angle, moving = self.angle, bool(self.targets)
            if angle is None:
                continue
            if angle != before or now() - sent_at > 1:
                self.send(angle)
                sent_at = now()
            if not moving and angle != self.saved:
                self.saved = angle
                self.FILE.write_text(json.dumps(angle))

    def move(self, angle):
        if not math.isfinite(angle):
            raise ValueError
        with self.lock:
            self.targets = [max(0, min(self.RANGE, angle))]

    def release(self):
        """Swing to the far end, then come back to where it started."""
        with self.lock:
            if self.angle is None or self.targets:
                return
            start = self.angle
            self.targets = [self.RANGE if start <= self.RANGE / 2 else 0, start]

    def state(self):
        return {"angle": None if self.angle is None else round(self.angle),
                "moving": bool(self.targets), "fault": self.fault}


# ---------------------------------------------------------------- GPS
def nmea(raw):
    text = raw.decode("ascii", errors="ignore").strip()
    body, star, checksum = text[1:].partition("*")
    if not text.startswith("$") or not star:
        return None
    total = 0
    for char in body:
        total ^= ord(char)
    try:
        return body.split(",") if total == int(checksum[:2], 16) else None
    except ValueError:
        return None


def degrees(value, direction):
    number = float(value)
    whole = int(number // 100)
    result = whole + (number - whole * 100) / 60
    return -result if direction in ("S", "W") else result


class GPS:
    def __init__(self):
        self.lat = self.lon = None
        self.speed = 0.0
        self.satellites = 0
        self.fixed_at = self.heard_at = -1e9
        self.error = "Starting"
        background(self.simulate if SIM else self.run)

    def handle(self, f):
        self.heard_at = now()
        if f[0].endswith("GGA") and len(f) > 7:
            self.satellites = int(f[7] or 0)
            if f[6] not in ("", "0") and f[2] and f[4]:
                self.lat, self.lon = degrees(f[2], f[3]), degrees(f[4], f[5])
                self.fixed_at = now()
        elif f[0].endswith("RMC") and len(f) > 7:
            self.speed = float(f[7] or 0) * 1.852 if f[2] == "A" else 0.0

    def run(self):
        while True:
            for baud in (38400, 9600, 115200, 57600):
                try:
                    import serial
                    with serial.Serial("/dev/serial0", baud, timeout=1) as port:
                        good = now()
                        while now() - good < 4:
                            fields = nmea(port.readline())
                            if not fields:
                                continue
                            good = now()
                            try:
                                self.handle(fields)
                            except (ValueError, IndexError):
                                pass
                    self.error = "No GPS data"
                except Exception as error:
                    self.error = f"GPS: {error}"
                    time.sleep(2)

    def simulate(self):
        self.lat, self.lon, self.satellites = 40.7812, -73.9665, 12
        while True:
            time.sleep(0.2)
            forward = (motors.left + motors.right) / 2 / 20 * 1.5  # metres a second
            angle = math.radians(compass.sim_heading)
            self.lat += forward * 0.2 * math.cos(angle) / 111320
            self.lon += forward * 0.2 * math.sin(angle) / (
                111320 * math.cos(math.radians(self.lat)))
            self.speed = abs(forward) * 3.6
            self.fixed_at = self.heard_at = now()

    def state(self):
        fix = now() - self.fixed_at < 5
        heard = now() - self.heard_at < 5
        return {"fix": fix, "lat": self.lat, "lon": self.lon,
                "speed": round(self.speed, 1) if fix else None,
                "satellites": self.satellites if heard else 0,
                "note": "" if fix else "Waiting for satellites" if heard else self.error}


# ---------------------------------------------------------------- compass
class Compass:
    ADDRESS = 0x0E  # IST8310
    SPIN_SECONDS = 40

    def __init__(self):
        self.setup = None
        self.samples = None
        self.heading = None
        self.vector = None
        self.raw = None
        self.read_at = -1e9
        self.note = "Starting"
        self.sim_heading = 0.0
        try:
            self.setup = json.loads(COMPASS_FILE.read_text())
        except (OSError, ValueError):
            pass
        background(self.run)

    def read(self, bus):
        if SIM:
            time.sleep(0.05)
            turn = 9 if self.samples is not None else (motors.left - motors.right) / 20 * 2
            self.sim_heading = (self.sim_heading + turn * 0.5) % 360
            angle = math.radians(self.sim_heading)
            return 90 * math.cos(angle) + 35, -80 * math.sin(angle) - 20
        bus.write_byte_data(self.ADDRESS, 0x0A, 0x01)
        time.sleep(0.05)
        data = bytes(bus.read_i2c_block_data(self.ADDRESS, 0x03, 4))
        return (int.from_bytes(data[0:2], "little", signed=True),
                int.from_bytes(data[2:4], "little", signed=True))

    def run(self):
        while True:
            try:
                if SIM:
                    self.loop(None)
                from smbus2 import SMBus
                with SMBus(1) as bus:
                    bus.write_byte_data(self.ADDRESS, 0x41, 0x24)
                    bus.write_byte_data(self.ADDRESS, 0x42, 0xC0)
                    self.loop(bus)
            except Exception as error:
                self.note = f"Compass: {error}"
                time.sleep(2)

    def loop(self, bus):
        while True:
            x, y = self.read(bus)
            self.read_at = now()
            samples = self.samples
            if samples is not None:
                samples.append((x, y))
                if now() - self.started > self.SPIN_SECONDS:
                    self.finish(samples)
            elif self.setup:
                self.update(x, y)
            else:
                self.note = "Needs calibrating"

    @staticmethod
    def angle(x, y, s):
        return math.degrees(math.atan2((y - s["oy"]) / s["sy"], (x - s["ox"]) / s["sx"]))

    def update(self, x, y):
        s = self.setup
        self.raw = self.angle(x, y, s) * s["sign"]
        value = math.radians(self.raw + s["offset"])
        point = (math.cos(value), math.sin(value))
        old = self.vector or point
        self.vector = tuple(0.7 * a + 0.3 * b for a, b in zip(old, point))
        self.heading = math.degrees(math.atan2(self.vector[1], self.vector[0])) % 360
        self.note = "" if s.get("north") else "Point the boat north, then press Set north"

    def start(self):
        self.started = now()
        self.heading = self.vector = None
        self.samples = []

    def finish(self, samples):
        self.samples = None
        xs, ys = zip(*samples)
        s = {"ox": (max(xs) + min(xs)) / 2, "oy": (max(ys) + min(ys)) / 2,
             "sx": max((max(xs) - min(xs)) / 2, 1), "sy": max((max(ys) - min(ys)) / 2, 1),
             "offset": 0, "north": False}
        angles = [self.angle(x, y, s) for x, y in samples]
        turned = sum((b - a + 180) % 360 - 180 for a, b in zip(angles, angles[1:]))
        if min(s["sx"], s["sy"]) < 30 or abs(turned) < 330:
            self.setup = None
            self.note = "Calibration failed. Try again, turning a full circle"
            return
        s["sign"] = 1 if turned > 0 else -1  # the person turned it clockwise
        self.setup = s
        self.save()

    def set_north(self):
        if self.setup and self.raw is not None:
            self.setup.update(offset=-self.raw, north=True)
            self.vector = None
            self.save()

    def save(self):
        COMPASS_FILE.write_text(json.dumps(self.setup))

    def state(self):
        fresh = now() - self.read_at < 2
        ready = bool(fresh and self.setup and self.setup.get("north")
                     and self.heading is not None and self.samples is None)
        left = None
        if self.samples is not None:
            left = max(0, math.ceil(self.SPIN_SECONDS - (now() - self.started)))
        return {"heading": round(self.heading) % 360 if ready else None,
                "calibrating": left, "spun": bool(self.setup), "note": self.note}


# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self):
        self.ready = threading.Condition()
        self.frame, self.number, self.kind = None, 0, "image/jpeg"
        self.at = -1e9
        self.note = "Starting camera"
        self.process = None
        background(self.simulate if SIM else self.run)

    def publish(self, frame):
        with self.ready:
            self.frame, self.at = frame, now()
            self.number += 1
            self.ready.notify_all()

    def command(self):
        """Use a Pi ribbon-cable camera if there is one, else a USB camera."""
        for tool in ("rpicam", "libcamera"):
            if shutil.which(f"{tool}-vid"):
                found = subprocess.run([f"{tool}-hello", "--list-cameras"], text=True,
                                       capture_output=True, timeout=20)
                text = found.stdout + found.stderr
                if "Available cameras" in text and "No cameras" not in text:
                    return [f"{tool}-vid", "-t", "0", "-n", "--codec", "mjpeg",
                            "--width", "640", "--height", "480", "--framerate", "15",
                            "-q", "50", "--flush", "-o", "-"]
        usb = sorted(Path("/dev/v4l/by-id").glob("*index0"))
        if not usb:
            self.note = "No camera found"
            return None
        if not shutil.which("ffmpeg"):
            self.note = "USB camera needs: sudo apt install -y ffmpeg"
            return None
        return ["ffmpeg", "-loglevel", "error", "-f", "v4l2", "-video_size", "640x480",
                "-i", str(usb[0]), "-r", "15", "-q:v", "8", "-f", "mjpeg", "pipe:1"]

    def run(self):
        while True:
            try:
                command = self.command()
                if command:
                    self.process = subprocess.Popen(
                        command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                    self.split(self.process.stdout)
                    self.note = "Camera stopped. Trying again"
            except Exception as error:
                self.note = f"Camera: {error}"
            time.sleep(3)

    def split(self, stream):
        buffer = b""
        while True:
            data = stream.read1(65536)
            if not data:
                return
            buffer += data
            while True:
                start = buffer.find(b"\xff\xd8")
                end = buffer.find(b"\xff\xd9", start + 2) if start >= 0 else -1
                if end < 0:
                    break
                self.publish(buffer[start:end + 2])
                buffer = buffer[end + 2:]
            if len(buffer) > 4_000_000:
                buffer = b""

    def simulate(self):
        self.kind = "image/svg+xml"
        while True:
            time.sleep(1 / 15)
            shift = -compass.sim_heading * 6
            hills = "".join(
                f'<circle cx="{(i * 180 + shift) % 2160 - 200}" cy="270" r="{60 + i % 3 * 25}"/>'
                for i in range(12))
            self.publish((
                '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480">'
                '<rect width="640" height="480" fill="#b9d3de"/>'
                f'<g fill="#58705f">{hills}</g>'
                '<rect y="260" width="640" height="220" fill="#3f6a7d"/>'
                '<text x="320" y="440" font-family="sans-serif" font-size="22" fill="#fff" '
                'text-anchor="middle">Simulated camera</text></svg>').encode())

    def next(self, after):
        with self.ready:
            self.ready.wait_for(lambda: self.number > after, timeout=1)
            return (self.frame, self.number) if self.number > after else (None, after)

    def state(self):
        live = now() - self.at < 2
        return {"live": live, "note": "" if live else self.note}


# ---------------------------------------------------------------- web server
def full_state():
    return {"sim": SIM, "max": MAX_LIMIT, "motors": motors.state(), "gps": gps.state(),
            "compass": compass.state(), "servo": servo.state(), "camera": camera.state()}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True
    timeout = 30

    def log_message(self, *_):
        pass

    def reply(self, body, kind="application/json", code=200, headers=()):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        """Only a page that has the key may use the boat. The page itself is public."""
        if KEY:
            given = self.headers.get("X-Boat-Key", "")
            if self.path == "/" or secrets.compare_digest(given.encode(), KEY.encode()):
                return True
        elif self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}"):
            return True
        self.close_connection = True
        self.reply({"error": "forbidden"}, code=403)
        return False

    def do_GET(self):
        if not self.allowed():
            return
        path, _, query = self.path.partition("?")
        if path == "/":
            self.reply((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "/state":
            self.reply(full_state())
        elif path == "/frame":
            frame, number = camera.next(int(query) if query.isdigit() else 0)
            if frame:
                self.reply(frame, camera.kind, headers=[("X-Frame", str(number))])
            else:
                self.reply(b"", code=503)
        else:
            self.reply({"error": "not found"}, code=404)

    def do_POST(self):
        if not self.allowed():
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if self.headers.get("Content-Type") != "application/json" or size > 4096:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if self.path == "/control":
                numbers = [float(data[k]) for k in ("sent", "left", "right", "limit")]
                if not all(map(math.isfinite, numbers)):
                    raise ValueError
                sent, left, right, limit = numbers
                motors.control(str(data["page"]), sent, data.get("token"), left, right, limit)
                self.reply(full_state())
            elif self.path == "/arm":
                self.reply({"token": motors.arm()})
            elif self.path == "/stop":
                motors.disarm()
                self.reply({})
            elif self.path == "/servo/angle":
                servo.move(float(data["angle"]))
                self.reply({})
            elif self.path == "/servo/release":
                servo.release()
                self.reply({})
            elif self.path == "/compass/spin":
                compass.start()
                self.reply({})
            elif self.path == "/compass/north":
                compass.set_north()
                self.reply({})
            else:
                self.reply({"error": "not found"}, code=404)
        except (ValueError, KeyError, TypeError, AttributeError):
            self.close_connection = True
            self.reply({"error": "bad request"}, code=400)


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, *_):
        pass  # a dropped browser connection is normal


def replace_old_server():
    """After a dropped connection an old copy may still be running."""
    try:
        old = int(PID_FILE.read_text())
        if old != os.getpid() and b"server.py" in Path(f"/proc/{old}/cmdline").read_bytes():
            os.kill(old, signal.SIGTERM)
            time.sleep(2)
    except (OSError, ValueError):
        pass
    PID_FILE.write_text(str(os.getpid()))


def quit_cleanly(*_):
    raise KeyboardInterrupt


if __name__ == "__main__":
    replace_old_server()
    server = Server((ADDRESS, PORT), Handler)
    motors = Motors()
    servo = Servo()
    compass = Compass()
    gps = GPS()
    camera = Camera()
    signal.signal(signal.SIGTERM, quit_cleanly)
    signal.signal(signal.SIGHUP, quit_cleanly)
    try:
        print(f"Boat is ready on {ADDRESS}:{PORT}", flush=True)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        motors.disarm()
        motors.guard.stdin.close()  # tells the motor program to stop and exit
        motors.guard.wait(timeout=5)
        if camera.process:
            camera.process.terminate()
