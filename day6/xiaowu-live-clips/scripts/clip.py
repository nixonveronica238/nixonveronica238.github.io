"""Inspect a livestream recording and render an editorially selected segment."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path


def duration(path):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration", "-of", "csv=p=0", str(path)])
    return float(raw.strip())


def ffmpeg(args, cwd=None):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                    "-y", *map(str, args)], cwd=cwd, check=True)


def scan(source, folder, length):
    folder.mkdir(parents=True, exist_ok=True)
    pages = []
    for hour in range(math.ceil(length / 3600)):
        start = 3600 * hour
        span = min(length - start, 3600)
        step = span / 12
        # A frame is sought independently to retain meaningful timestamps with VFR/TS.
        times = [round(start + (i + 0.5) * step, 3) for i in range(12)]
        with tempfile.TemporaryDirectory() as tmp:
            for i, at in enumerate(times):
                ffmpeg(["-ss", at, "-i", source, "-frames:v", 1, "-vf",
                        "scale=240:240:force_original_aspect_ratio=decrease,pad=240:240:(ow-iw)/2:(oh-ih)/2",
                        Path(tmp) / f"f{i:02}.jpg"])
            page = folder / f"sheet-{hour+1}.jpg"
            ffmpeg(["-i", Path(tmp) / "f%02d.jpg", "-vf", "tile=4x3", "-frames:v", 1, page])
        pages.append({"image": page.name, "seconds": times})
    ffmpeg(["-i", source, "-vn", "-ac", 1, "-ar", 24000, "-b:a", "48k", folder / "listen.mp3"])
    (folder / "index.json").write_text(json.dumps({"duration": length, "sheets": pages}, indent=2))


def cut(args, length):
    if not 0 <= args.start < args.end <= length + 0.01:
        raise ValueError(f"选段必须在 0 至 {length:.3f} 秒内")
    target = args.output.resolve()
    if target == args.input.resolve() or target.exists():
        raise ValueError("请使用尚未存在的新输出文件")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        filters = ["scale=trunc(iw/2)*2:trunc(ih/2)*2", "setsar=1"]
        if args.srt:
            shutil.copyfile(args.srt, Path(tmp) / "captions.srt")
            filters.append("subtitles=captions.srt:force_style='Fontname=PingFang SC,FontSize=11,Outline=1,MarginV=31'")
        out = Path(tmp) / "clip.mp4"
        ffmpeg(["-ss", args.start, "-i", args.input.resolve(), "-t", args.end - args.start,
                "-map", "0:v:0", "-map", "0:a:0", "-vf", ",".join(filters),
                "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", 18,
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], tmp)
        if abs(duration(out) - (args.end - args.start)) > 0.25:
            raise ValueError("导出时长与选段不符，请检查输入文件")
        out.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("scan")
    inspect.add_argument("input", type=Path)
    inspect.add_argument("folder", type=Path)
    render = commands.add_parser("cut")
    render.add_argument("input", type=Path)
    render.add_argument("start", type=float)
    render.add_argument("end", type=float)
    render.add_argument("output", type=Path)
    render.add_argument("--srt", type=Path)
    args = parser.parse_args()
    length = duration(args.input)
    if args.command == "scan":
        scan(args.input.resolve(), args.folder.resolve(), length)
    else:
        cut(args, length)
