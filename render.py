"""Render the Lunaria performance in the standalone OpenGL pipeline."""

import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "renderer" / "engine"))
FPS, LAST = 60, 13116


def options():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--frame", type=int, help="Blender frame number (1 to 13116), output PNG")
    mode.add_argument("--start", type=int, help="First frame of an inclusive MP4 range")
    mode.add_argument("--all", action="store_true", help="Render all 13,116 frames to MP4")
    mode.add_argument(
        "--verify",
        action="store_true",
        help="Verify assets and compile the scene without rendering a film",
    )
    p.add_argument("--end", type=int, help="Last frame, required with --start")
    p.add_argument("--height", type=int, choices=(360, 540, 720, 900, 1080, 1440, 2160), default=540)
    p.add_argument("--ss", type=float, default=2.0, help="Character supersampling per axis, 1 to 3")
    p.add_argument("--out", type=Path, help="Output PNG or MP4, defaults to renders/")
    p.add_argument(
        "--force", action="store_true", help="Replace an existing output after a successful render"
    )
    p.add_argument("--no-titles", action="store_true", help="Skip opening, credits and their fades")
    p.add_argument(
        "--reflection",
        choices=("original", "clear", "off"),
        default="original",
        help="Character reflection only. The environment and contact shadow remain.",
    )
    p.add_argument(
        "--overlay", type=Path, help="With --frame, composite titles on an existing 16:9 RGB PNG"
    )
    p.add_argument("--music", type=Path, help="Optional local audio with its start aligned to frame 1")
    p.add_argument("--cache", type=Path, default=Path(os.environ.get("LUNARIA_CACHE", ROOT / "cache")))
    a = p.parse_args()
    if (a.start is None) != (a.end is None):
        p.error("Use --start and --end together.")
    if a.frame is not None:
        a.start = a.end = a.frame
    elif a.all:
        a.start, a.end = 1, LAST
    if a.start is not None and not 1 <= a.start <= a.end <= LAST:
        p.error(f"Expected 1 <= first <= last <= {LAST}.")
    if not 1 <= a.ss <= 3:
        p.error("--ss must be between 1 and 3.")
    if a.verify:
        if a.out or a.music or a.overlay:
            p.error("--verify does not take input or output media.")
        return a
    if a.overlay:
        if a.frame is None or a.no_titles or a.reflection != "original":
            p.error("--overlay requires --frame and cannot change 3D settings.")
        if not a.overlay.is_file():
            p.error(f"No input image at {a.overlay}")
    if a.frame is not None and a.music:
        p.error("--music is for MP4 output.")
    if a.music and not a.music.is_file():
        p.error(f"No audio file at {a.music}")
    ext = ".png" if a.frame is not None else ".mp4"
    if ext == ".mp4" and not shutil.which("ffmpeg"):
        p.error("MP4 output requires FFmpeg with libx264 on PATH.")
    if a.out is None:
        label = f"{a.frame:05d}" if ext == ".png" else f"{a.start:05d}-{a.end:05d}"
        a.out = ROOT / "renders" / (("Titled_" if a.overlay else "GLSL_") + label + ext)
    if a.out.suffix.lower() != ext:
        p.error(f"Expected {ext} output.")
    if a.out.exists() and not a.force:
        p.error(f"{a.out} already exists. Pick another path or use --force.")
    if a.overlay and a.out.resolve() == a.overlay.resolve():
        p.error("Keep the input image and the composited output separate.")
    return a


def add_titles(path, index):
    from PIL import Image
    from world import context, pixels, Target
    from plates import Plates

    with Image.open(path) as src:
        if src.format != "PNG" or src.width * 9 != src.height * 16:
            raise ValueError("Expected a 16:9 PNG.")
        image = src.convert("RGBA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    ctx = context()
    target = Target(ctx, *image.size)
    target.color.write(image.tobytes())
    plates = Plates(ctx, image.size)
    return pixels(plates.finish(target, index / FPS))


def run(a, output):
    from PIL import Image

    if a.overlay:
        Image.fromarray(add_titles(a.overlay, a.frame - 1)).save(output)
        return
    import numpy as np
    from renderer.assets import prepare
    from film import Film
    from edit import lens
    from world import pixels

    folder = prepare(a.cache, verify=a.verify)
    size = (a.height * 16 // 9, a.height)
    film = Film(folder, size=size, ss=a.ss, shadow=4096, reflection=a.reflection)
    # Fixed view buffers make UV sampling independent of earlier shots.
    film.actor.ensure(*(round(n * a.ss) for n in size))
    with np.load(folder / "camera.npz") as camera:
        path, first = camera["path"], camera["first"]
    if len(path) != LAST or first[0] != 0 or first[-1] != LAST:
        raise ValueError("Camera track and playback range do not agree.")
    if film.take.names != film.actor.mesh.bone_order:
        raise ValueError("Bone order does not match the baked animation.")
    print(
        f"{film.ctx.info['GL_RENDERER']} | {len(first) - 1} shots | {len(path)} frames | {FPS} fps",
        flush=True,
    )
    if a.verify:
        print(f"Verified assets, character, animation and shaders in {folder}")
        return

    def render(index):
        cam = lens(path[index], size)
        if a.no_titles:
            return pixels(film.expose(cam, index / FPS, index=index))
        return film.scripted(index, cam)

    if a.frame is not None:
        Image.fromarray(render(a.frame - 1)).save(output)
    else:
        from renderer.video import movie

        movie(output, size, FPS, range(a.start - 1, a.end), render, a.music)


def main():
    a = options()
    t = time.monotonic()
    if a.verify:
        run(a, None)
        return
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".lunaria-", dir=a.out.parent) as tmp:
        target = Path(tmp) / a.out.name
        run(a, target)
        if a.out.exists() and not a.force:
            raise FileExistsError(a.out)
        target.replace(a.out)
    print(f"Saved {a.out} in {time.monotonic() - t:.1f}s")


if __name__ == "__main__":
    main()
