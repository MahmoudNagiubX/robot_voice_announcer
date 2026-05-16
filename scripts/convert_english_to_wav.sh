#!/usr/bin/env bash
# convert_english_to_wav.sh — Convert any audio file to the English welcome WAV.
#
# Usage:
#   bash scripts/convert_english_to_wav.sh english.mp3
#   bash scripts/convert_english_to_wav.sh recording.m4a
#
# Output:
#   assets/audio/english_welcome.wav

set -euo pipefail

INPUT_FILE="${1:-}"

if [[ -z "$INPUT_FILE" ]]; then
    echo "Usage: bash scripts/convert_english_to_wav.sh <input_file>"
    echo "Example: bash scripts/convert_english_to_wav.sh english.mp3"
    exit 1
fi

if [[ ! -f "$INPUT_FILE" ]]; then
    echo "Error: File not found: $INPUT_FILE"
    exit 1
fi

if ! command -v ffmpeg &>/dev/null; then
    echo "Error: ffmpeg not found.  sudo apt install ffmpeg"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
OUTPUT="$PROJECT_ROOT/assets/audio/english_welcome.wav"

mkdir -p "$PROJECT_ROOT/assets/audio"

echo "Input:  $INPUT_FILE"
echo "Output: $OUTPUT"

ffmpeg -y -i "$INPUT_FILE" -ar 44100 -ac 2 -sample_fmt s16 "$OUTPUT"

SIZE_KB=$(du -k "$OUTPUT" | cut -f1)
echo ""
echo "Done.  english_welcome.wav  (${SIZE_KB} KB)"
echo "Test:  python3 src/main.py --test"
echo "Play:  python3 src/main.py --play-en"
