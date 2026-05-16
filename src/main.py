#!/usr/bin/env python3
"""
Robot Voice Announcer — entry point.

Usage:
  python src/main.py --test
  python src/main.py --play-en
  python src/main.py --play-ar
  python src/main.py --mode keyboard
  python src/main.py --mode gpio    (Raspberry Pi only)
  python src/main.py --mode mqtt    (requires .env with MQTT credentials)
"""

import argparse
import os
import platform
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from audio_player import AudioPlayer
from config import (
    ARABIC_AUDIO_PATH,
    ENGLISH_AUDIO_PATH,
    MQTT_HOST,
    PROJECT_ROOT,
)


def run_test():
    system = platform.system()

    print("=" * 55)
    print("  Robot Voice Announcer — System Test")
    print("=" * 55)
    print(f"Project root : {PROJECT_ROOT}")
    print(f"Platform     : {system}")
    print(f"Playback     : pygame.mixer")
    print()

    # Audio files
    for label, path in [
        ("English WAV", ENGLISH_AUDIO_PATH),
        ("Arabic  WAV", ARABIC_AUDIO_PATH),
    ]:
        if os.path.isfile(path):
            size_kb = os.path.getsize(path) // 1024
            print(f"  [OK]      {label}: {path}  ({size_kb} KB)")
        else:
            print(f"  [MISSING] {label}: {path}")
            if system == "Windows":
                print(f"            -> Convert with ffmpeg manually.")
            else:
                name = "english" if "english" in path else "arabic"
                print(f"            -> bash scripts/convert_{name}_to_wav.sh input.mp3")

    print()

    # pygame
    try:
        import pygame
        pygame.mixer.init()
        print("  [OK]      pygame available and mixer initialized")
        pygame.mixer.quit()
    except ImportError:
        print("  [MISSING] pygame not installed — run: pip install pygame")
    except Exception as exc:
        print(f"  [ERROR]   pygame mixer init failed: {exc}")

    # paho-mqtt
    try:
        import paho.mqtt.client  # noqa: F401
        print("  [OK]      paho-mqtt available")
    except ImportError:
        print("  [MISSING] paho-mqtt not installed — run: pip install paho-mqtt")

    # MQTT configuration
    if MQTT_HOST:
        print(f"  [OK]      MQTT_HOST configured: {MQTT_HOST}")
    else:
        print("  [INFO]    MQTT_HOST not set — needed only for --mode mqtt")
        print("            Copy .env.example to .env and fill in your credentials.")

    # gpiozero — Linux only
    if system == "Linux":
        try:
            import gpiozero  # noqa: F401
            print("  [OK]      gpiozero available")
        except ImportError:
            print("  [INFO]    gpiozero not installed (needed only for --mode gpio)")
    else:
        print("  [INFO]    gpiozero — skipped (GPIO mode requires Raspberry Pi/Linux)")

    print()
    print("=" * 55)
    print("Test complete.")


def play_once(player: AudioPlayer, language: str):
    if language == "ar":
        player.play_arabic()
    else:
        player.play_english()
    time.sleep(0.5)   # wait past the monitor grace period
    while player.is_playing:
        time.sleep(0.1)


def main():
    parser = argparse.ArgumentParser(
        description="Robot Voice Announcer",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--mode", choices=["keyboard", "gpio", "mqtt"],
        help=(
            "keyboard — interactive terminal mode\n"
            "gpio     — physical button mode (Raspberry Pi only)\n"
            "mqtt     — MQTT remote control mode (requires .env)"
        ),
    )
    parser.add_argument(
        "--play-en", action="store_true",
        help="Play the English welcome message once and exit",
    )
    parser.add_argument(
        "--play-ar", action="store_true",
        help="Play the Arabic welcome message once and exit",
    )
    parser.add_argument(
        "--test", action="store_true",
        help="Check audio files and system dependencies",
    )
    parser.add_argument(
        "--language", choices=["ar", "en"],
        help=argparse.SUPPRESS,   # deprecated
    )
    args = parser.parse_args()

    if args.test:
        run_test()
        return

    player = AudioPlayer()

    if args.language:
        print("WARNING: --language is deprecated. Use --play-en or --play-ar.")
        play_once(player, args.language)
        return

    if args.play_en:
        play_once(player, "en")
        return

    if args.play_ar:
        play_once(player, "ar")
        return

    if args.mode == "keyboard":
        from keyboard_controller import KeyboardController
        KeyboardController(player).run()
        return

    if args.mode == "gpio":
        from gpio_controller import GPIOController
        GPIOController(player).run()
        return

    if args.mode == "mqtt":
        from mqtt_controller import MQTTController
        MQTTController(player).run()
        return

    parser.print_help()


if __name__ == "__main__":
    main()
