# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=1.26,<3", "skia-python==138.0", "glfw>=2.7,<3"]
# ///
"""Render the full film, an excerpt, or art-direction stills from the same clock."""

import argparse
from bisect import bisect_right
from contextlib import ExitStack
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

# Keep ordinary runs from leaving Python bytecode in the repository.
sys.dont_write_bytecode = True
import numpy as np
import skia as sk
from ink import ROOT, PAPER, block, smooth
from artwork import Artwork
from lyrics import read_score, type_scene
from stage import title, instrumental, verse_world, refrain_world, release

MASTER = ROOT / "output/v3/rolling-girl-v3.mp4"


def gpu_surface(info, resources):
    import glfw

    if not glfw.init():
        raise RuntimeError("GLFW could not initialize a display connection")
    resources.callback(glfw.terminate)
    glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
    window = glfw.create_window(64, 64, "PV offscreen", None, None)
    if not window:
        raise RuntimeError("Offscreen OpenGL context unavailable")
    resources.callback(glfw.destroy_window, window)
    glfw.make_context_current(window)
    context = sk.GrDirectContext.MakeGL()
    if context is None:
        raise RuntimeError("Skia OpenGL unavailable")
    resources.callback(context.releaseResourcesAndAbandonContext)
    surface = sk.Surface.MakeRenderTarget(context, sk.Budgeted.kNo, info, 4)
    if surface is None:
        raise RuntimeError("Unable to allocate offscreen render target")
    return surface


class Film:
    def __init__(self, width, height, backend="cpu", resources=None):
        self.width, self.height = width, height
        self.pixels = np.empty((height, width, 4), dtype=np.uint8)
        self.info = sk.ImageInfo.Make(
            width,
            height,
            sk.ColorType.kBGRA_8888_ColorType,
            sk.AlphaType.kPremul_AlphaType,
        )
        self.surface = None
        if backend != "cpu":
            try:
                self.surface = gpu_surface(self.info, resources)
            except (ImportError, RuntimeError, OSError) as exc:
                if backend == "gpu":
                    raise
                print(f"Using CPU rasterizer: {exc}", flush=True)
        self.gpu = self.surface is not None
        if not self.gpu:
            self.surface = sk.Surface.MakeRasterDirect(self.info, self.pixels)
        self.canvas = self.surface.getCanvas()
        self.art = Artwork()
        self.lines = read_score()
        self.starts = [row.enter for row in self.lines]
        self.section_one = self.lines[1].spans[-1][1] + 0.17
        self.section_two = self.lines[10].spans[-1][1] + 0.17

    def frame(self, t):
        c = self.canvas
        c.clear(0xFF000000 | PAPER)
        c.save()
        c.scale(self.width / 1280, self.height / 720)
        index = bisect_right(self.starts, t) - 1
        if index < 0:
            title(c, self.art, t)
        elif index == 1 and t >= self.section_one:
            instrumental(c, self.art, t, 0)
        elif index == 10 and t >= self.section_two:
            instrumental(c, self.art, t, 1)
        else:
            row = self.lines[index]
            if index >= 26:
                release(c, self.art, t, index == 27)
            elif 5 <= index <= 10 or 16 <= index <= 25:
                refrain_world(c, self.art, t, index)
            else:
                verse_world(c, self.art, t, index)
            type_scene(c, row, t)
        c.drawPaint(self.art.grain)
        if t > 189.12:
            block(c, 0, 0, 1280, 720, PAPER, round(255 * smooth((t - 189.12) / 0.7)))
        c.restore()
        if self.gpu and not self.surface.readPixels(
            self.info, self.pixels, self.pixels.strides[0], 0, 0
        ):
            raise RuntimeError("Cannot read the finished OpenGL frame")
        return memoryview(self.pixels).cast("B")

    def still(self, t, path):
        self.frame(t)
        image = self.surface.makeImageSnapshot()
        data = image.encodeToData(sk.EncodedImageFormat.kPNG, 100)
        path.write_bytes(bytes(data))


def encoder_options(requested):
    if requested == "auto":
        probe = [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=s=320x180",
            "-frames:v",
            "1",
            "-c:v",
            "h264_nvenc",
            "-f",
            "null",
            "-",
        ]
        requested = (
            "h264_nvenc"
            if subprocess.run(
                probe, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            ).returncode
            == 0
            else "libx264"
        )
    if requested == "h264_nvenc":
        return [
            "-c:v",
            requested,
            "-preset",
            "p5",
            "-tune",
            "hq",
            "-rc",
            "vbr",
            "-cq",
            "18",
            "-b:v",
            "0",
        ]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"]


def encode(film, audio, start, end, fps, out, scratch, encoder):
    out.parent.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    count = math.ceil((end - start) * fps - 1e-4)
    with tempfile.TemporaryDirectory(prefix="render-", dir=scratch) as temp:
        intermediate = Path(temp) / "rolling.mp4"
        args = [
            "ffmpeg",
            "-y",
            "-nostdin",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgra",
            "-video_size",
            f"{film.width}x{film.height}",
            "-framerate",
            str(fps),
            "-i",
            "pipe:0",
            "-ss",
            f"{start:.6f}",
            "-i",
            str(audio),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-t",
            f"{end - start:.6f}",
            *encoder_options(encoder),
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(intermediate),
        ]
        proc = subprocess.Popen(args, stdin=subprocess.PIPE, bufsize=2**20)
        try:
            for frame in range(count):
                proc.stdin.write(film.frame(start + frame / fps))
                if frame % (fps * 10) == 0:
                    print(f"{frame}/{count}  {start + frame / fps:.1f} s", flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg encoding failed")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        if intermediate.stat().st_dev == out.parent.stat().st_dev:
            os.replace(intermediate, out)
        else:
            with tempfile.NamedTemporaryFile(
                dir=out.parent, prefix=".render-", suffix=".mp4", delete=False
            ) as target:
                staged = Path(target.name)
            try:
                shutil.copyfile(intermediate, staged)
                os.replace(staged, out)
            finally:
                staged.unlink(missing_ok=True)
    print(out, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--end", type=float)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument(
        "--encoder", choices=["auto", "h264_nvenc", "libx264"], default="auto"
    )
    parser.add_argument("--scratch", type=Path)
    parser.add_argument("--renderer", choices=["auto", "gpu", "cpu"], default="auto")
    parser.add_argument("--stills", type=Path)
    parser.add_argument("--at", default="7,32.3,79.9,155.1,183.1")
    args = parser.parse_args()
    with ExitStack() as resources:
        render(args, parser, resources)


def render(args, parser, resources):
    if args.width < 320 or args.width % 32 or args.fps <= 0:
        parser.error("Width must be a multiple of 32 and fps must be positive")
    audio = next((ROOT / "music").glob("*.mp3"))
    duration = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=duration",
                "-select_streams",
                "a:0",
                "-of",
                "default=nw=1:nk=1",
                str(audio),
            ],
            text=True,
        ).strip()
    )
    film = Film(args.width, args.width * 9 // 16, args.renderer, resources)
    if args.stills:
        args.stills.mkdir(parents=True, exist_ok=True)
        for value in map(float, args.at.split(",")):
            if not 0 <= value < duration:
                parser.error("Still outside the song")
            film.still(value, args.stills / f"frame-{value:07.3f}.png")
        return
    end = duration if args.end is None else args.end
    if not 0 <= args.start < end <= duration + 0.001:
        parser.error("Excerpt outside the song")
    if (args.start or args.end is not None) and (
        args.out is None or args.out.resolve() == MASTER
    ):
        parser.error("Use a separate --out for an excerpt")
    scratch = args.scratch or (
        (
            Path("D:/temp/codex")
            if os.name == "nt" and Path("D:/temp/codex").is_dir()
            else Path(tempfile.gettempdir())
        )
        / ROOT.name
    )
    encode(
        film,
        audio,
        args.start,
        end,
        args.fps,
        (args.out or MASTER).resolve(),
        scratch,
        args.encoder,
    )


if __name__ == "__main__":
    main()
