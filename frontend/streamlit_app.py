import os
import sys
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

runpy.run_path(
    str(ROOT / "app.py"),
    run_name="__main__"
)
