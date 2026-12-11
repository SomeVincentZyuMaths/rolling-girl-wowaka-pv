"""The two editions share the vocal edit and the film clock, not their staging."""
import argparse
from bisect import bisect_right
from contextlib import ExitStack
import math
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

import numpy as np
import skia as sk

SRC = Path(__file__).resolve().parents[1]
ROOT = SRC.parent
sys.path.append(str(SRC / "v3"))  # The score reader, punctuation metrics and three OFL subsets.
from ink import PAPER
from lyrics import read_score


def gl_surface(info, resources):
    import glfw
    if not glfw.init():
        raise RuntimeError("GLFW display unavailable")
    resources.callback(glfw.terminate)
    glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
    window = glfw.create_window(32, 32, "Offscreen PV", None, None)
    if not window:
        raise RuntimeError("No OpenGL window")
    resources.callback(glfw.destroy_window, window)
    glfw.make_context_current(window)
    ctx = sk.GrDirectContext.MakeGL()
    if ctx is None:
        raise RuntimeError("No Skia GL context")
    resources.callback(ctx.releaseResourcesAndAbandonContext)
    surface = sk.Surface.MakeRenderTarget(ctx, sk.Budgeted.kNo, info, 0)
    if surface is None:
        raise RuntimeError("No offscreen framebuffer")
    return surface


class Clock:
    def __init__(self):
        self.rows = read_score()
        self.starts = [r.enter for r in self.rows]
        self.gaps = {i: self.rows[i].spans[-1][1] + .18 for i in (1, 10)}

    def at(self, t):
        i = bisect_right(self.starts, t) - 1
        if i < 0:
            return None, "overture"
        if i in self.gaps and t >= self.gaps[i]:
            return None, "interlude1" if i == 1 else "interlude2"
        row = self.rows[i]
        if t >= self.rows[-1].spans[-1][1] + .52:
            return None, "tail"
        return row, ("release" if i >= 26 else "chorus" if 5 <= i <= 10 or 16 <= i <= 25 else "verse")


class Film:
    def __init__(self, scene, w, h, engine, stack):
        self.w, self.h = w, h
        self.buf = np.empty((h, w, 4), np.uint8)
        self.view = memoryview(self.buf).cast("B")
        self.info = sk.ImageInfo.Make(w, h, sk.ColorType.kBGRA_8888_ColorType, sk.AlphaType.kPremul_AlphaType)
        surface = None
        if engine != "cpu":
            try:
                surface = gl_surface(self.info, stack)
            except (RuntimeError, OSError, ImportError) as exc:
                if engine == "gpu":
                    raise
                print(f"Software drawing: {exc}", flush=True)
        self.gpu = surface is not None
        self.surface = surface if self.gpu else sk.Surface.MakeRasterDirect(self.info, self.buf)
        self.canvas = self.surface.getCanvas()
        self.clock = Clock()
        self.scene = scene(self.clock)
        print(f"{scene.__name__}: {w}x{h} / {'OpenGL' if self.gpu else 'CPU'}", flush=True)

    def draw(self, t):
        c = self.canvas
        c.clear(0xff000000 | PAPER)
        c.save()
        c.scale(self.w / 1280, self.h / 720)
        self.scene.draw(c, t, *self.clock.at(t))
        c.restore()

    def frame(self, t):
        self.draw(t)
        if self.gpu and not self.surface.readPixels(self.info, self.buf, self.buf.strides[0], 0, 0):
            raise RuntimeError("Failed to read frame")
        return self.view

    def still(self, t, dest):
        self.draw(t)
        data = self.surface.makeImageSnapshot().encodeToData(sk.EncodedImageFormat.kPNG, 100)
        dest.write_bytes(bytes(data))


def song():
    files = sorted((ROOT / "music").glob("*.mp3"))
    if len(files) != 1:
        raise ValueError("Expected one track in music/")
    dur = float(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=duration", "-of", "csv=p=0", str(files[0])], text=True).strip())
    return files[0], dur


def encoder(choice):
    if choice == "auto":
        ok = sp.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
            "color=s=320x180", "-frames:v", "1", "-c:v", "h264_nvenc", "-f", "null", "-"],
            stdout=sp.DEVNULL, stderr=sp.DEVNULL).returncode == 0
        choice = "h264_nvenc" if ok else "libx264"
    if choice == "h264_nvenc":
        return ["-c:v", choice, "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "18", "-b:v", "0"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"]


def scratchdir():
    base = Path("D:/temp/codex") if os.name == "nt" and Path("D:/temp/codex").is_dir() else Path(tempfile.gettempdir())
    return base / ROOT.name


def publish(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.stat().st_dev == dest.parent.stat().st_dev:
        os.replace(src, dest)
    else:
        with tempfile.NamedTemporaryFile(dir=dest.parent, prefix=".partial-", delete=False) as f:
            stage = Path(f.name)
        try:
            shutil.copyfile(src, stage)
            os.replace(stage, dest)
        finally:
            stage.unlink(missing_ok=True)


def encode(film, audio, a, b, fps, dest, scratch, enc):
    count = math.ceil((b-a)*fps - .0001)
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch, prefix="encode-") as d:
        intermediate = Path(d) / "video.mp4"
        cmd = ["ffmpeg", "-y", "-hide_banner", "-nostdin", "-loglevel", "error",
            "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", f"{film.w}x{film.h}",
            "-framerate", str(fps), "-i", "pipe:0", "-ss", f"{a:.9f}", "-i", str(audio),
            "-map", "0:v:0", "-map", "1:a:0", "-t", f"{b-a:.9f}", *encoder(enc),
            "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(intermediate)]
        proc = sp.Popen(cmd, stdin=sp.PIPE, bufsize=2**20)
        try:
            for n in range(count):
                proc.stdin.write(film.frame(a+n/fps))
                if n % (fps*12) == 0:
                    print(f"{n}/{count}   {a+n/fps:.2f}s", flush=True)
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("FFmpeg did not finish the video")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        publish(intermediate, dest)
    print(dest, flush=True)


def run(key, scene, default_fps=30):
    master = ROOT / "output" / key / f"rolling-girl-{key}.mp4"
    parser = argparse.ArgumentParser(description=scene.__doc__)
    parser.add_argument("--start", type=float, default=0.)
    parser.add_argument("--end", type=float)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=default_fps)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--scratch", type=Path)
    parser.add_argument("--renderer", choices=("auto","gpu","cpu"), default="auto")
    parser.add_argument("--encoder", choices=("auto","h264_nvenc","libx264"), default="auto")
    parser.add_argument("--stills", type=Path)
    parser.add_argument("--at", default="5,33,46.7,79.9,104,153,183.3")
    q = parser.parse_args()
    if q.width < 320 or q.width % 32 or q.fps <= 0:
        parser.error("Width must be a multiple of 32, fps must be positive")
    audio, duration = song()
    end = duration if q.end is None else q.end
    dest = (q.out or master).resolve()
    if not 0 <= q.start < end <= duration + .001:
        parser.error("Invalid time range")
    if not q.stills and (q.start or q.end is not None) and dest == master:
        parser.error("Please give the excerpt a separate --out path")
    with ExitStack() as stack:
        film = Film(scene, q.width, q.width*9//16, q.renderer, stack)
        if q.stills:
            q.stills.mkdir(parents=True, exist_ok=True)
            for t in map(float, q.at.split(",")):
                if not 0 <= t < duration:
                    parser.error("Still outside track")
                film.still(t, q.stills / f"{key}-{t:07.3f}.png")
        else:
            encode(film, audio, q.start, end, q.fps, dest, q.scratch or scratchdir(), q.encoder)
