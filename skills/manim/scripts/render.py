"""Render a reviewed Manim CE scene in a private media directory."""
from argparse import ArgumentParser
import json
import os
import sys
from pathlib import Path
import shutil
import subprocess
import tempfile

def main():
    ap = ArgumentParser(description="Render a Manim Community scene as MP4")
    ap.add_argument("script", type=Path)
    ap.add_argument("scene")
    ap.add_argument("out", type=Path)
    ap.add_argument("--preview", action="store_true", help="854x480 at 15 fps")
    args = ap.parse_args()
    src = args.script.resolve(strict=True)
    dst = args.out.absolute()
    py = Path(os.environ.get('MANIM_PYTHON') or sys.executable).expanduser().resolve()
    if not py.is_file():
        ap.error(f"Missing Manim Python: {py}")
    if not src.is_file() or src.suffix.lower() != ".py" or not args.scene.isidentifier():
        ap.error("Expected a .py file and a Python scene class name")
    if dst.suffix.lower() != ".mp4" or dst.exists():
        ap.error(f"Choose a new .mp4 path: {dst}")
    probe = shutil.which('ffprobe')
    if not probe:
        ap.error("ffprobe must be available on PATH")
    dims, fps = ((854, 480), 15) if args.preview else ((1920, 1080), 30)
    env = dict(os.environ, PYTHONUTF8="1")
    with tempfile.TemporaryDirectory(prefix="manim-ce-") as tmp:
        cmd = [str(py), "-B", "-m", "manim", "--renderer", "cairo", "--format", "mp4",
               "--media_dir", tmp, "--disable_caching", "--progress_bar", "none",
               "-v", "WARNING", "-r", f"{dims[0]},{dims[1]}", "--fps", str(fps),
               "-o", "lesson.mp4", str(src), args.scene]
        subprocess.run(cmd, env=env, cwd=src.parent, check=True)
        found = list(Path(tmp).rglob("lesson.mp4"))
        if len(found) != 1:
            raise RuntimeError(f"Expected one MP4, got {len(found)}")
        info = json.loads(subprocess.check_output([probe, "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=codec_name,width,height,avg_frame_rate:format=duration",
                 "-of", "json", str(found[0])]))
        v = info["streams"][0]
        if (v["width"],v["height"]) != dims or float(info["format"]["duration"]) <= 0:
            raise RuntimeError(info)
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as output, found[0].open("rb") as inp:
            shutil.copyfileobj(inp,output)
        print(dst, json.dumps(info,ensure_ascii=False))

if __name__ == "__main__":
    main()

