#!/usr/bin/env bash
# convert_to_wav.sh — Convert any audio file (MP3, M4A, etc.) to the project WAV format.
#
# Usage:
#   bash scripts/convert_to_wav.sh input.mp3
#   bash scripts/convert_to_wav.sh recording.m4a
#
# Output:
#   assets/audio/final_welcome_message.wav

set -euo pipefail

INPUT_FILE="${1:-}"

if [[ -z "$INPUT_FILE" ]]; then
    echo "Usage: bash scripts/convert_to_wav.sh <input_file>"
    echo "Example: bash scripts/convert_to_wav.sh recording.mp3"
    exit 1
fi

if [[ ! -f "$INPUT_FILE" ]]; then
    echo "Error: File not found: $INPUT_FILE"
    exit 1
fi

if ! command -v ffmpeg &>/dev/null; then
    echo "Error: ffmpeg not found."
    echo "Install it with:  sudo apt install ffmpeg"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
OUTPUT="$PROJECT_ROOT/assets/audio/final_welcome_message.wav"

mkdir -p "$PROJECT_ROOT/assets/audio"

echo "Converting: $INPUT_FILE"
echo "Output:     $OUTPUT"

ffmpeg -y -i "$INPUT_FILE" -ar 44100 -ac 2 -sample_fmt s16 "$OUTPUT"

SIZE_KB=$(du -k "$OUTPUT" | cut -f1)
echo ""
echo "Done. Output file: $OUTPUT  (${SIZE_KB} KB)"
echo "Test with:  python3 src/main.py --test"
echo "Play with:  python3 src/main.py --play"
