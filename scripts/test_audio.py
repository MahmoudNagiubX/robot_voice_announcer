#!/usr/bin/env python3
"""
Audio playback test using pygame — tests English and Arabic files.

Usage:
  python scripts/test_audio.py
"""

import os
import sys
import time

SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
AUDIO_DIR    = os.path.join(PROJECT_ROOT, "assets", "audio")

ENGLISH_PATH = os.path.join(AUDIO_DIR, "english_welcome.wav")
ARABIC_PATH  = os.path.join(AUDIO_DIR, "arabic_welcome.wav")


def separator(label: str):
    print(f"\n--- {label} ---")


def check_files() -> bool:
    ok = True
    for label, path in [("English WAV", ENGLISH_PATH), ("Arabic WAV", ARABIC_PATH)]:
        if os.path.isfile(path):
            size_kb = os.path.getsize(path) // 1024
            print(f"[FOUND]   {label}: {path}  ({size_kb} KB)")
        else:
            print(f"[MISSING] {label}: {path}")
            ok = False
    return ok


def test_playback(pygame, path: str, label: str):
    separator(f"Play: {label}")
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()
    print("Playing...")
    time.sleep(2)
    assert pygame.mixer.music.get_busy(), f"FAIL: expected audio to be playing after 2 s ({label})"
    print("PASS: audio is playing")

    separator(f"Pause: {label}")
    pygame.mixer.music.pause()
    time.sleep(0.3)
    assert not pygame.mixer.music.get_busy(), "FAIL: expected get_busy() == False when paused"
    print("PASS: paused correctly")

    separator(f"Resume: {label}")
    pygame.mixer.music.unpause()
    time.sleep(1)
    assert pygame.mixer.music.get_busy(), "FAIL: expected audio to be playing after resume"
    print("PASS: resumed correctly")

    separator(f"Stop: {label}")
    pygame.mixer.music.stop()
    time.sleep(0.2)
    assert not pygame.mixer.music.get_busy(), "FAIL: expected get_busy() == False after stop"
    print("PASS: stopped correctly")


def main():
    print("=" * 55)
    print("  Audio File Test — pygame mixer")
    print("=" * 55)

    if not check_files():
        print("\nSome audio files are missing. See above for details.")
        sys.exit(1)

    try:
        import pygame
    except ImportError:
        print("\n[ERROR] pygame is not installed.  Run: pip install pygame")
        sys.exit(1)

    try:
        pygame.mixer.init()
        print("\n[OK]  pygame.mixer initialized")
    except Exception as exc:
        print(f"\n[ERROR] pygame.mixer.init() failed: {exc}")
        sys.exit(1)

    try:
        test_playback(pygame, ENGLISH_PATH, "English")
        test_playback(pygame, ARABIC_PATH,  "Arabic")
    finally:
        pygame.mixer.quit()

    print("\n" + "=" * 55)
    print("All tests passed. English and Arabic playback working.")
    sys.exit(0)


if __name__ == "__main__":
    main()
