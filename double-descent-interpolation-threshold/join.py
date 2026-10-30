"""Join rendered scenes into one video with a continuous, correctly aligned audio track.

Usage: ../.venv/bin/python join.py 1080p60

Stream-copying the scene MP4s together (ffmpeg concat -c copy) misaligned the narration: each
scene's audio is ~0.5 s shorter than its video, and the joined track caused audible dropouts in
some players. Here the video is still stream-copied, but each scene's audio is padded with
silence to its exact video length and re-encoded as one track.
"""
import subprocess
import sys
from pathlib import Path

import scenes

HERE = Path(__file__).parent


def duration(path, stream):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration",
        "-of", "csv=p=0", str(path)])
    return float(out)


def main(quality):
    scene_dir = HERE / "media" / "videos" / "scenes" / quality
    files = [scene_dir / f"{cls.__name__}.mp4" for cls in scenes.SCENE_ORDER]
    work = HERE / "media" / "join"
    work.mkdir(parents=True, exist_ok=True)

    listing = work / "list.txt"
    listing.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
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

    out = HERE / "media" / f"double_descent_draft_{quality}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", str(out)],
                   check=True)
    print(f"Wrote {out.relative_to(HERE)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "480p15")
