"""Join a video's rendered scenes into one file with a continuous, correctly aligned audio track.

Usage (from the repo root or anywhere):
    .venv/bin/python -m common.join <video-dir> <quality-dir> <output-name>
e.g.
    .venv/bin/python -m common.join bias-variance-spotlight 1080p60 bias_variance_draft

Scene order comes from SCENE_ORDER in <video-dir>/scenes.py. The video is stream-copied, but
each scene's audio is padded with silence to its exact video length and re-encoded as one
track. (Stream-copying scene MP4s together misaligned narration and caused dropouts.)

It also merges the per-scene caption files that manim-voiceover writes (exact narration text)
into <output-name>_<quality>.srt, for uploading to YouTube, and embeds them as a subtitle
track. Without them, players and YouTube fall back to speech recognition, which mishears
words (for example "variance" as "variants").
"""
import re
import importlib.util
import subprocess
import sys
from pathlib import Path


def duration(path, stream):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration",
        "-of", "csv=p=0", str(path)])
    return float(out)


def srt_time(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def merge_captions(files, out_path):
    """Concatenate per-scene .srt files, shifting each by the running video duration."""
    stamp = re.compile(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)")
    blocks, offset = [], 0.0
    for f in files:
        srt = f.with_suffix(".srt")
        if srt.exists():
            for block in srt.read_text().strip().split("\n\n"):
                lines = block.splitlines()
                m = stamp.match(lines[1]) if len(lines) > 2 else None
                if not m:
                    continue
                v = [int(x) for x in m.groups()]
                start = v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000 + offset
                end = v[4] * 3600 + v[5] * 60 + v[6] + v[7] / 1000 + offset
                blocks.append(f"{srt_time(start)} --> {srt_time(end)}\n" + "\n".join(lines[2:]))
        offset += duration(f, "v:0")
    out_path.write_text("".join(f"{i}\n{b}\n\n" for i, b in enumerate(blocks, 1)))


def scene_names(video_dir):
    """SCENE_ORDER from <video-dir>/scenes.py, or the comma-separated JOIN_SCENES env var (for previews)."""
    import os
    if os.environ.get("JOIN_SCENES"):
        return os.environ["JOIN_SCENES"].split(",")
    sys.path.insert(0, str(video_dir.parent))
    spec = importlib.util.spec_from_file_location("scenes", video_dir / "scenes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return [cls.__name__ for cls in module.SCENE_ORDER]


def main(video_dir, quality, name):
    video_dir = Path(video_dir).resolve()
    scene_dir = video_dir / "media" / "videos" / "scenes" / quality
    files = [scene_dir / f"{s}.mp4" for s in scene_names(video_dir)]
    work = video_dir / "media" / "join"
    work.mkdir(parents=True, exist_ok=True)

    listing = work / "list.txt"
    listing.write_text("".join(f"file '{f}'\n" for f in files))
    video = work / f"video_{quality}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-an", "-c:v", "copy", str(video)], check=True)

    inputs, filters = [], []
    for i, f in enumerate(files):
        inputs += ["-i", str(f)]
        filters.append(f"[{i}:a]aresample=48000,apad=whole_dur={duration(f, 'v:0'):.6f}[a{i}]")
    filters.append("".join(f"[a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[a]")
    audio = work / f"audio_{quality}.m4a"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filters),
                    "-map", "[a]", "-c:a", "aac", "-b:a", "192k", str(audio)], check=True)

    captions = video_dir / "media" / f"{name}_{quality}.srt"
    merge_captions(files, captions)

    out = video_dir / "media" / f"{name}_{quality}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio),
                    "-i", str(captions), "-map", "0:v", "-map", "1:a", "-map", "2:s",
                    "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng", "-movflags", "+faststart", str(out)],
                   check=True)
    print(f"Wrote {out.relative_to(video_dir.parent)} and {captions.name}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
