"""Screenshot a live Frontly page as the editor user. Thin wrapper around frontly.screenshot.

Usage: python tools/screenshot.py <subdomain> <route> <out.png> [--width 1440] [--height 1000] [--wait 20]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from frontly.screenshot import take  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("subdomain"); ap.add_argument("route"); ap.add_argument("out")
ap.add_argument("--width", type=int, default=1440); ap.add_argument("--height", type=int, default=1000)
ap.add_argument("--wait", type=float, default=20.0, help="seconds to wait for data to load")
a = ap.parse_args()
print(take(a.subdomain, a.route, a.out, a.width, a.height, a.wait))
