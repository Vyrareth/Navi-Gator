"""Build Navi-Gator.zip (top of the repo): the download for people who just want to run the app.

    python3 make_release.py

The zip holds one folder, Navi-Gator/, with run.py, HOW TO RUN.txt and everything else the app
needs. Only files committed to git under app/ go in, so private and local files (r2_keys.sh,
.venv, saved trips) can never be included. Commit your app/ changes first, then commit the new
Navi-Gator.zip so the download matches the code.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Navi-Gator.zip"
TOP = "Navi-Gator"
SKIP = {"README_SETUP.txt"}                           # developer notes; HOW TO RUN.txt is the user guide
NEVER = {"r2_keys.sh", ".env", "Route_storage.json"}  # private or per-user; refuse if ever tracked
REQUIRED = {"run.py", "HOW TO RUN.txt", "navigator_app.py", "templates/index.html"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def main() -> None:
    if git("status", "--porcelain", "--", "app"):
        sys.exit("app/ has uncommitted changes. Commit them first so the zip matches the repo.")

    files = [Path(p).relative_to("app") for p in git("ls-files", "-z", "--", "app").split("\0") if p]
    names = {f.as_posix() for f in files}
    if bad := sorted(n for n in names if Path(n).name in NEVER):
        sys.exit(f"Refusing to build: private files are tracked in git: {bad}")
    if missing := REQUIRED - names:
        sys.exit(f"Missing from app/: {sorted(missing)}")

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for rel in sorted(files):
            if rel.as_posix() not in SKIP:
                zf.write(ROOT / "app" / rel, f"{TOP}/{rel.as_posix()}")

    count = len(files) - len(SKIP & names)
    print(f"Built {OUT.relative_to(ROOT)}: {count} files, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
