"""Run a one-time transcription test on the seven existing I2DL recordings."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import traceback
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".lecture-data"
SITE = "https://live.rbg.tum.de"
COURSE = "950942542"
COURSE_URL = f"{SITE}/course/2026/W/{COURSE}"
# Snapshot of published recordings on 24 November 2026.
PILOT = {"76581", "76583", "76585", "76587", "76589", "76591", "76593"}
MODEL = "mlx-community/whisper-large-v3-turbo"


def duration(path):
    value = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
        "stream=duration", "-of", "csv=p=0", str(path)
    ], text=True)
    return float(value.strip())


def recordings(page):
    page.goto(COURSE_URL, wait_until="domcontentloaded")
    links = page.locator(f'a[href*="/w/{COURSE}/"]')
    links.first.wait_for(state="attached", timeout=25000)
    rows = links.evaluate_all("(links) => links.map(a => [a.href, a.innerText.trim()])")
    found = {}
    for url, label in rows:
        match = re.fullmatch(re.escape(SITE) + rf"/w/{COURSE}/(\d+)/?", url)
        if match and match[1] in PILOT:
            labels = found.setdefault(match[1], [])
            if label and label not in labels:
                labels.append(label)
    return found


def acquire(page, stream, watch, directory):
    # The player obtains a fresh signed playlist when the watch page opens.
    def is_playlist(request):
        u = urlsplit(request.url)
        return (u.scheme == "https" and u.hostname == "edge.live.rbg.tum.de"
                and u.path.startswith(f"/vod/{stream}/") and u.path.endswith("/playlist.m3u8"))

    with page.expect_request(is_playlist, timeout=45000) as playback:
        page.goto(watch, wait_until="domcontentloaded")
    media = page.locator("video").first
    media.wait_for(state="attached")
    page.wait_for_function(
        "() => Number.isFinite(document.querySelector('video')?.duration)"
        " && document.querySelector('video').duration > 0", timeout=45000)
    expected = media.evaluate("v => v.duration")
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        partial = Path(tmp) / "audio.m4a"
        result = subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-rw_timeout", "30000000",
            "-i", playback.value.url, "-map", "0:a:0", "-vn", "-c:a", "aac",
            "-b:a", "48k", str(partial)
        ], stderr=subprocess.DEVNULL)
        if result.returncode or abs(duration(partial) - expected) > 5:
            raise RuntimeError("Audio download incomplete")
        return partial.replace(directory / "audio.m4a")


def audible_bounds(audio, seconds):
    """Keep internal pauses; trim only long, very quiet recording margins."""
    scan = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(audio),
        "-map", "0:a:0", "-af", "silencedetect=noise=-54dB:d=20", "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    starts = [float(t) for t in re.findall(r"silence_start: ([\d.]+)", scan.stderr)]
    ends = [float(t) for t in re.findall(r"silence_end: ([\d.]+)", scan.stderr)]
    left, right = 0.0, seconds
    for start, end in zip(starts, ends, strict=True):
        if start <= 0.1:
            left = end
        if seconds - end <= 0.1:
            right = start
    if right <= left:
        raise ValueError("No audible material detected; check the original audio")
    return left, right


def listening_copy(audio, directory, seconds, left, right):
    if left == 0 and right == seconds:
        return
    target = directory / "audio-trimmed.m4a"
    if target.exists() and abs(duration(target) - (right - left)) < 0.15:
        return
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        output = Path(tmp) / target.name
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(left),
                        "-i", str(audio), "-t", str(right - left), "-map", "0:a:0",
                        "-c:a", "copy", str(output)], check=True)
        if abs(duration(output) - (right - left)) > 0.15:
            raise ValueError("Unexpected duration of trimmed listening copy")
        output.replace(target)


def reviewed_edges(directory):
    path = directory / "transcript.json"
    return path.is_file() and "audible_range_seconds" in json.loads(path.read_text())


def publish(stream, labels, audio, directory):
    print(f"Transcribing I2DL recording {stream} ...", flush=True)
    seconds = duration(audio)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Invalid audio duration")
    left, right = audible_bounds(audio, seconds)
    # Half a second of context at each cut protects speech onsets and endings.
    clip_start, clip_end = max(0, left - 0.5), min(seconds, right + 0.5)
    listening_copy(audio, directory, seconds, clip_start, clip_end)
    # Limit the size of Whisper's spectrogram and retain completed inference
    # if a later part of a two-hour lecture fails.
    chunk_seconds = 300
    with audio.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    cache = directory / "chunks" / f"{MODEL.split('/')[-1]}-{chunk_seconds}-{digest}"
    cache.mkdir(parents=True, exist_ok=True)
    # Attach a subsecond encoder tail to the preceding block.
    total = max(1, math.ceil((seconds - 0.5) / chunk_seconds))
    segments = []
    for index in range(total):
        start = index * chunk_seconds
        length = seconds - start if index == total - 1 else chunk_seconds
        block_end = min(start + length, clip_end)
        cut_start = max(start, clip_start)
        if block_end <= cut_start:
            continue
        checkpoint = cache / f"{index:04}.json"
        if cut_start != start or block_end < start + length:
            checkpoint = cache / f"{index:04}-{cut_start:.3f}-{block_end:.3f}.json"
        start = cut_start
        length = block_end - start
        if checkpoint.exists():
            segments.extend(json.loads(checkpoint.read_text()))
            continue
        print(f"Audio block {index + 1}/{total} (from {start // 60} min)", flush=True)
        with tempfile.TemporaryDirectory(dir=directory) as tmp:
            clip = Path(tmp) / "clip.wav"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(start),
                            "-i", str(audio), "-t", str(length), "-map", "0:a:0",
                            "-ac", "1", "-ar", "16000", str(clip)], check=True)
            import mlx_whisper
            result = mlx_whisper.transcribe(str(clip), path_or_hf_repo=MODEL, language="en",
                                            verbose=None, condition_on_previous_text=False)
        block = []
        for segment in result["segments"]:
            text = segment["text"].strip()
            left, right = float(segment["start"]), float(segment["end"])
            if not all(map(math.isfinite, (left, right))) or not 0 <= left <= right:
                raise ValueError(f"Invalid timestamps in block {index + 1}: {left}, {right}")
            # Whisper internally pads its final window with silence.
            if text and left < length and right > left:
                block.append(dict(start=start + left, end=start + min(right, length), text=text))
        partial = checkpoint.with_suffix(".partial")
        partial.write_text(json.dumps(block, ensure_ascii=False))
        partial.replace(checkpoint)
        segments.extend(block)
    if not segments:
        raise ValueError("No speech segments returned for this recording")
    record = dict(course="IN2346", stream_id=stream, labels=labels,
                  source=f"{SITE}/w/{COURSE}/{stream}", duration_seconds=seconds,
                  audible_range_seconds=[left, right], listening_range_seconds=[clip_start, clip_end],
                  language="en", model=MODEL, segments=segments)
    temp = directory / "transcript.partial"
    temp.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    temp.replace(directory / "transcript.json")
    print(f"Saved {stream}: {len(segments)} segments.", flush=True)


def diagnostic(exc):
    location = traceback.extract_tb(exc.__traceback__)[-1]
    message = re.sub(r"https?://[^\s]+", "[URL]", str(exc))
    message = re.sub(r"(?i)(jwt|token|authorization)=\S+", r"\1=[redacted]", message)
    return f"{type(exc).__name__} in {Path(location.filename).name}:{location.lineno}: {message}"


def run(login):
    from playwright.sync_api import sync_playwright
    seed = DATA / "76593"
    seed.mkdir(exist_ok=True)
    original = seed / "audio.m4a"
    if not login and not reviewed_edges(seed) and original.is_file():
        if abs(duration(original) - 7799.1) <= 5:
            publish("76593", ["2026-11-24"], original, seed)
    failed = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch_persistent_context(
            str(DATA / "browser"), channel="chrome", headless=not login,
            args=["--autoplay-policy=no-user-gesture-required"])
        page = browser.new_page()
        if login:
            page.goto(COURSE_URL)
            input("Sign in to TUM Live in the opened window, then press Return here. ")
        found = recordings(page)
        missing = [s for s in sorted(PILOT - found.keys())
                   if not (DATA / s / "transcript.json").is_file()]
        failed.extend(f"{s}: not visible on course page" for s in missing)
        for stream, labels in found.items():
            directory = DATA / stream
            directory.mkdir(exist_ok=True)
            if reviewed_edges(directory):
                continue
            try:
                audio = directory / "audio.m4a"
                if not audio.exists():
                    audio = acquire(page, stream, f"{SITE}/w/{COURSE}/{stream}", directory)
                publish(stream, labels, audio, directory)
            except Exception as exc:
                # Exceptions from the media player can contain signed URLs.
                failed.append(f"{stream}: {diagnostic(exc)}")
    if failed:
        raise RuntimeError("Recordings to retry: " + ", ".join(failed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login", action="store_true")
    parser.add_argument("--test-existing", action="store_true", help="Process the fixed pilot once")
    args = parser.parse_args()
    if not args.test_existing:
        sys.exit("Scheduled imports are paused. Use --test-existing for the one-time pilot.")
    os.umask(0o077)
    DATA.mkdir(exist_ok=True)
    with (DATA / "worker.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("Another lecture import is running.")
        try:
            run(args.login)
        except Exception as error:
            sys.exit("Lecture import failed: " + diagnostic(error))
