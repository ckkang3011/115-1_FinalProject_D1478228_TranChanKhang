"""Check the demo video before hand-in.

Run from the project folder:
    uv run --with av --with numpy tools/check_video.py
    uv run --with av --with numpy tools/check_video.py path/to/other.mp4

Rules of the assignment that are checked here:
    - the file is video/demo.mp4
    - video codec is H.264
    - picture size is 1080p or larger (1920 x 1080)
    - length is 5 to 10 minutes
    - there is an audio track and it is not silent (own voice)
The script only reads the file. It never changes it.
"""
import os
import sys

import av
import numpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PATH = os.path.join(ROOT, "video", "demo.mp4")
MIN_SECONDS = 5 * 60
MAX_SECONDS = 10 * 60
MIN_WIDTH = 1920
MIN_HEIGHT = 1080
SAFE_MARGIN = 15          # seconds: warn when the length is this close to a limit
SILENT_LEVEL = 0.01       # loudest sample below 1% of full scale = probably silent


def format_time(seconds):
    """Turn a number of seconds into text like 8:05."""
    whole = int(seconds)
    return str(whole // 60) + ":" + str(whole % 60).zfill(2)


def loudest_sample(container):
    """Decode the audio and return the loudest sample (0.0 to 1.0).

    Returns None when the file has no audio track.
    """
    if not container.streams.audio:
        return None
    loudest = 0.0
    for frame in container.decode(audio=0):
        data = frame.to_ndarray()
        if numpy.issubdtype(data.dtype, numpy.integer):
            data = data / float(numpy.iinfo(data.dtype).max)   # scale to -1.0 .. 1.0
        if data.size:
            loudest = max(loudest, float(numpy.abs(data).max()))
    return loudest


def read_info(path):
    """Open the file and return a dict with the facts we need to check."""
    with av.open(path) as container:
        info = {"size_mb": os.path.getsize(path) / (1024 * 1024)}
        info["seconds"] = container.duration / av.time_base if container.duration else 0
        info["has_video"] = len(container.streams.video) > 0
        if info["has_video"]:
            video = container.streams.video[0]
            info["codec"] = video.codec_context.name
            info["width"] = video.codec_context.width
            info["height"] = video.codec_context.height
        info["audio_level"] = loudest_sample(container)
    return info


def judge(info):
    """Compare the facts with the rules. Return a list of (status, text)."""
    results = []
    seconds = info["seconds"]
    length_text = format_time(seconds) + " (" + str(int(seconds)) + " s)"
    if seconds < MIN_SECONDS or seconds > MAX_SECONDS:
        results.append(("FAIL", "length " + length_text + " - must be 5:00 to 10:00 (otherwise -3 points)"))
    elif seconds < MIN_SECONDS + SAFE_MARGIN or seconds > MAX_SECONDS - SAFE_MARGIN:
        results.append(("WARN", "length " + length_text + " - inside the limit but very close to it"))
    else:
        results.append(("OK", "length " + length_text))

    if not info["has_video"]:
        results.append(("FAIL", "no video track in the file"))
        return results
    if info["codec"] == "h264":
        results.append(("OK", "video codec H.264"))
    else:
        results.append(("FAIL", "video codec is " + info["codec"] + " - must be H.264"))
    size_text = str(info["width"]) + " x " + str(info["height"])
    if info["width"] >= MIN_WIDTH and info["height"] >= MIN_HEIGHT:
        results.append(("OK", "picture size " + size_text))
    else:
        results.append(("FAIL", "picture size " + size_text + " - must be at least 1920 x 1080"))

    level = info["audio_level"]
    if level is None:
        results.append(("FAIL", "no audio track - the video needs your own voice"))
    elif level < SILENT_LEVEL:
        results.append(("FAIL", "audio is silent (loudest level " + f"{level:.4f}" + ") - is the microphone on?"))
    else:
        results.append(("OK", "audio track with sound (loudest level " + f"{level:.2f}" + ")"))
    return results


def main():
    """Check the video given on the command line, or video/demo.mp4."""
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    if not os.path.isfile(path):
        print("FAIL: file not found:", path)
        return 1
    if os.path.basename(path) != "demo.mp4":
        print("NOTE: the hand-in file must be named video/demo.mp4 (this file is", os.path.basename(path) + ")")
    try:
        info = read_info(path)
    except (av.error.FFmpegError, OSError) as error:
        print("FAIL: cannot open the file as a video:", error)
        return 1
    print("file:", path, "|", f"{info['size_mb']:.0f}", "MB")
    results = judge(info)
    for status, text in results:
        print(status.ljust(5), text)
    failed = [text for status, text in results if status == "FAIL"]
    print("RESULT:", "NOT ready - fix the FAIL lines" if failed else "all required checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
