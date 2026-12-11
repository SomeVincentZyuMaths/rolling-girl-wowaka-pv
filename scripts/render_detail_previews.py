# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy>=2,<3","Pillow>=11,<13","moderngl==5.12.0","skia-python==138.0"]
# ///
"""Print detail plates from the V7.8 scene, without opening an encoded video."""
import gc
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/preview"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "src/v7/v7.8"))
from edition78 import io
from film78 import Film, METER

# Bounds are in the typesetter's 1280 x 720 page coordinates. Render at
# double density before reading each panel so individual glyphs remain sharp.
SCALE = 2
PLATES = {
    "white": [
        (36.75, "lyrics-yume", (18, 7, 664, 263)),
        (38.05, "lyrics-mite", (18, 7, 664, 263)),
        (79.25, "arrangement", (12, 249, 1266, 552)),
    ],
    "black": [
        (36.75, "vocal", (652, 7, 1256, 234)),
        (79.25, "spectrum", (10, 552, 495, 715)),
        (79.25, "keys", (495, 552, 1280, 715)),
    ],
}

def panel(frame, bounds):
    return frame.crop(tuple(int(x * SCALE) for x in bounds))

def save(image, name):
    image.save(OUT / (name + ".webp"), lossless=True, method=5)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    song, _ = io.audio()
    for theme, plates in PLATES.items():
        scene = Film(1280 * SCALE, 720 * SCALE, song, theme)
        try:
            last = None
            for t, name, bounds in plates:
                if t != last:
                    frame = scene.frame(t)
                    last = t
                save(panel(frame, bounds), name)
            if theme == "white":
                period, origin = scene.action.beat, scene.action.beat_phase
                x, y, w, h = METER
                tiles = [panel(scene.frame(origin + (4+i+.04)*period),
                               (x-5, y-3, x+w+5, y+h+4)) for i in range(4)]
                strip = Image.new("RGB", (4*tiles[0].width+3*12, tiles[0].height), "#cdd2cf")
                for i, tile in enumerate(tiles):
                    strip.paste(tile, (i*(tile.width+12), 0))
                save(strip, "four-beats")
        finally:
            scene.ctx.release()
            del scene
            gc.collect()

if __name__ == "__main__":
    main()
