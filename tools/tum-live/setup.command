#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")/../.."
repo="$PWD"
state="$repo/.lecture-data"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p "$state"
original="$HOME/Downloads/I2DL-2026-11-24.m4a"
if [[ -f "$original" && ! -f "$state/76593/audio.m4a" ]] && ffprobe -v error -select_streams a:0 -show_entries stream=duration -of csv=p=0 "$original" | awk '($1 > 7794 && $1 < 7805) { ok=1 } END { exit !ok }'; then
    mkdir -p "$state/76593"
    cp "$original" "$state/76593/audio.partial"
    mv "$state/76593/audio.partial" "$state/76593/audio.m4a"
fi
python3.11 -m venv "$state/venv"
"$state/venv/bin/python" -m pip install mlx-whisper playwright
"$state/venv/bin/python" "$repo/tools/tum-live/lectures.py" --test-existing "$@"
