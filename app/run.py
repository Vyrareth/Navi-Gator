"""Navi-Gator one-command start (S4-7).

    Mac:      python3 run.py
    Windows:  py run.py

First run: creates the app's virtual environment (.venv) and installs Flask, geopy and boto3.
Every run: loads your Cloudflare R2 keys from r2_keys.sh (never committed), picks a free port,
starts the app and opens it in your browser. Press Ctrl+C to stop.

Rating road conditions also needs the CNN environment (.venv-classifier, Python 3.12 + TensorFlow).
Set it up once with:

    python3 run.py --setup-cnn        (Windows: py run.py --setup-cnn)

Other options:  --port 5050   use a specific port
                --no-browser  don't open the browser automatically

Uses only Python's standard library, so it runs before anything is installed.
Written by Vy (PO) with Claude, Nov 29 2026.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP_FILE = ROOT / "navigator_app.py"
APP_VENV = ROOT / ".venv"
CNN_VENV = ROOT / ".venv-classifier"
KEYS_FILE = ROOT / "r2_keys.sh"
APP_REQUIREMENTS = [ROOT / "requirements-app.txt", ROOT / "requirements-r2.txt"]
CNN_REQUIREMENTS = [ROOT / "requirements-road-classifier.txt"]
REQUIRED_FILES = [APP_FILE, ROOT / "route_rating.py", ROOT / "road_classifier.py",
                  ROOT / "road_cnn.keras", ROOT / "naviGator_camcountyUpdated_db.db",
                  ROOT / "test_navigation.db", ROOT / "templates"]
WINDOWS = os.name == "nt"
KEYS_TEMPLATE = """# Cloudflare R2 keys for Rate road conditions (downloading road photos).
# Paste your keys between the quotes below and save the file.
# KEEP THIS FILE PRIVATE: never commit it to GitHub or send it in Discord.

export CLOUDFLARE_R2_ACCESS_KEY_ID=""
export CLOUDFLARE_R2_SECRET_ACCESS_KEY=""

# Account ID is already built into the code; only change this if the team's account changes.
export CLOUDFLARE_ACCOUNT_ID="7e641eadc881f6ff1bed3efd05a3fc2f"
"""


def say(message: str) -> None:
    print(f"[navi-gator] {message}", flush=True)


def stop(message: str) -> None:
    say(message)
    sys.exit(1)


def venv_python(env_dir: Path) -> Path:
    return env_dir / ("Scripts/python.exe" if WINDOWS else "bin/python")


def requirements_stamp(files: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.read_bytes())
    return digest.hexdigest()


def ensure_env(env_dir: Path, requirements: list[Path], base_python: str | None, label: str) -> Path:
    """Create the virtual environment if needed and (re)install requirements when they changed."""
    python = venv_python(env_dir)
    if not python.exists():
        say(f"Creating the {label} environment in {env_dir.name}/ (first run only)…")
        if base_python is None:
            venv.EnvBuilder(with_pip=True).create(env_dir)
        else:
            subprocess.run([*base_python.split("|"), "-m", "venv", str(env_dir)], check=True)
    stamp_file = env_dir / ".navigator-requirements"
    stamp = requirements_stamp(requirements)
    if not stamp_file.exists() or stamp_file.read_text().strip() != stamp:
        say(f"Installing {label} packages (this can take a few minutes the first time)…")
        cmd = [str(python), "-m", "pip", "install", "--disable-pip-version-check", "-q"]
        for path in requirements:
            cmd += ["-r", str(path)]
        if subprocess.run(cmd).returncode != 0:
            stop(f"Installing the {label} packages failed. Check your internet connection and try again.")
        stamp_file.write_text(stamp)
    return python


def find_python_312() -> str | None:
    """A Python 3.12 interpreter for TensorFlow, as a command (parts joined by '|')."""
    candidates = [sys.executable] if sys.version_info[:2] == (3, 12) else []
    candidates += ["py|-3.12"] if WINDOWS else ["python3.12", "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12"]
    for candidate in candidates:
        parts = candidate.split("|")
        if len(parts) == 1 and not (Path(parts[0]).exists() or shutil.which(parts[0])):
            continue
        try:
            out = subprocess.run([*parts, "-c", "import sys; print(sys.version_info[:2] == (3, 12))"],
                                 capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if out.stdout.strip() == "True":
            return candidate
    return None


def load_keys() -> dict[str, str]:
    """Read NAME="value" lines from r2_keys.sh (works on Mac and Windows; nothing is executed)."""
    if not KEYS_FILE.exists():
        KEYS_FILE.write_text(KEYS_TEMPLATE)
        say(f"Created {KEYS_FILE.name}. Paste your R2 keys into it to enable Rate road conditions.")
        return {}
    keys = {}
    for line in KEYS_FILE.read_text(encoding="utf-8").splitlines():
        match = re.match(r'^\s*(?:export\s+)?(CLOUDFLARE_[A-Z0-9_]+)\s*=\s*"?([^"]*)"?\s*$', line)
        if match and match.group(2).strip():
            keys[match.group(1)] = match.group(2).strip()
    return keys


def port_is_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def pick_port(preferred: int | None) -> int:
    if preferred:
        if not port_is_free(preferred):
            stop(f"Port {preferred} is already in use. Pick another with --port, or stop what's using it.")
        return preferred
    for port in range(5000, 5011):  # 5000 is often taken on Macs by AirPlay Receiver
        if port_is_free(port):
            return port
    stop("Ports 5000-5010 are all in use. Use --port to pick another one.")
    return 0


def wait_until_up(url: str, process: subprocess.Popen, seconds: int = 45) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return True
        except OSError:
            time.sleep(0.5)
    return False


def start_app(app_python: Path, env: dict[str, str]) -> subprocess.Popen:
    # Own process group, so stopping it also stops Flask's reloader child that holds the port.
    if WINDOWS:
        return subprocess.Popen([str(app_python), "-u", str(APP_FILE)], cwd=ROOT, env=env,
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    return subprocess.Popen([str(app_python), "-u", str(APP_FILE)], cwd=ROOT, env=env, start_new_session=True)


def stop_app(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if WINDOWS:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        return
    # Ask politely first (like pressing Ctrl+C in Flask), then insist.
    for sig, wait in ((signal.SIGINT, 5), (signal.SIGTERM, 5), (signal.SIGKILL, 2)):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            return
        try:
            process.wait(timeout=wait)
            return
        except subprocess.TimeoutExpired:
            continue


def main() -> None:
    parser = argparse.ArgumentParser(description="Start Navi-Gator with one command.")
    parser.add_argument("--setup-cnn", action="store_true", help="also set up the CNN environment (Python 3.12 + TensorFlow)")
    parser.add_argument("--port", type=int, help="use this port instead of the first free one from 5000")
    parser.add_argument("--no-browser", action="store_true", help="don't open the browser")
    args = parser.parse_args()

    if sys.version_info < (3, 10):
        stop(f"Navi-Gator needs Python 3.10 or newer (this is {sys.version.split()[0]}). Install Python 3.12 from python.org.")
    missing = [path.name for path in REQUIRED_FILES if not path.exists()]
    if missing:
        stop("Missing project files: " + ", ".join(missing) + ". Run this from the Navi-Gator folder.")

    app_python = ensure_env(APP_VENV, APP_REQUIREMENTS, None, "app")

    if args.setup_cnn:
        base = find_python_312()
        if base is None:
            stop("The CNN needs Python 3.12 (TensorFlow has no build for newer versions). "
                 "Install Python 3.12 from python.org, then run this again with --setup-cnn.")
        cnn_python = ensure_env(CNN_VENV, CNN_REQUIREMENTS, base, "CNN")
        check = subprocess.run([str(cnn_python), "-c", "import tensorflow, numpy, PIL"], capture_output=True)
        if check.returncode != 0:
            stop("The CNN environment was created but TensorFlow didn't load. Delete .venv-classifier and try again.")
        say("CNN environment ready.")

    keys = load_keys()
    env = dict(os.environ, **keys)
    port = pick_port(args.port)
    env["PORT"] = str(port)
    if not venv_python(CNN_VENV).exists():
        say("Note: Rate road conditions needs the CNN environment. Set it up once with: "
            + ("py run.py --setup-cnn" if WINDOWS else "python3 run.py --setup-cnn"))
    if not {"CLOUDFLARE_R2_ACCESS_KEY_ID", "CLOUDFLARE_R2_SECRET_ACCESS_KEY"} <= keys.keys():
        say(f"Note: no R2 keys in {KEYS_FILE.name}, so Rate road conditions can't download road photos yet.")

    url = f"http://127.0.0.1:{port}/"
    say(f"Starting Navi-Gator on {url}")
    process = start_app(app_python, env)
    try:
        if wait_until_up(url, process):
            say(f"Navi-Gator is running at {url}  (press Ctrl+C to stop)")
            if not args.no_browser:
                webbrowser.open(url)
        elif process.poll() is not None:
            stop("The app stopped while starting. The error is printed above.")
        else:
            say("The app is taking longer than usual to start; it may still come up at " + url)
        process.wait()
    except KeyboardInterrupt:
        say("Stopping Navi-Gator…")
    finally:
        stop_app(process)
    say("Stopped.")


if __name__ == "__main__":
    main()
