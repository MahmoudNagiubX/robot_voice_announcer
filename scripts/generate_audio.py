#!/usr/bin/env python3
"""
DEPRECATED — This script is no longer used by this project.

The project now uses a single pre-recorded WAV file:
  assets/audio/final_welcome_message.wav

To convert an existing MP3 or M4A recording to the required WAV format, use:
  bash scripts/convert_to_wav.sh input.mp3

This file is kept for historical reference only.
Do not run it; edge-tts is not listed in requirements.txt.
"""

raise SystemExit(
    "generate_audio.py is deprecated.\n"
    "Place your pre-recorded file at assets/audio/final_welcome_message.wav\n"
    "or convert it with:  bash scripts/convert_to_wav.sh input.mp3"
)
