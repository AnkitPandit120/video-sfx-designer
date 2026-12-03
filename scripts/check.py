"""Run the test suite and exercise the actual CLI entry point."""
import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
env = {**os.environ, "PYTHONPATH": str(root / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
for args in [
    ["-m", "unittest", "discover", "-s", "tests"],
    ["-m", "video_sfx_designer", "validate", "examples/motion-demo.json"],
    ["-m", "video_sfx_designer", "export", "examples/motion-demo.json", "--format", "tsv"],
]:
    subprocess.run([sys.executable, *args], cwd=root, env=env, check=True)
