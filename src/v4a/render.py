# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "skia-python==138.0", "glfw>=2.7,<3"]
# ///
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v4_common"))
from film import run
from press import InRegister

if __name__ == "__main__":
    run("v4a", InRegister)
