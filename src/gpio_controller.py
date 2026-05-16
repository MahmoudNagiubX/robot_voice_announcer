import sys
import time

from config import (
    ARABIC_BUTTON_PIN,
    BOUNCE_TIME,
    DEFAULT_LANGUAGE,
    ENGLISH_BUTTON_PIN,
    PAUSE_BUTTON_PIN,
    PLAY_BUTTON_PIN,
    STOP_BUTTON_PIN,
)


class GPIOController:
    """
    Five-button controller using gpiozero + lgpio (Raspberry Pi 5 compatible).

    GPIO17 — Play selected language
    GPIO27 — Pause / Resume
    GPIO22 — Stop
    GPIO23 — Select English  (optional — safe to leave unwired)
    GPIO24 — Select Arabic   (optional — safe to leave unwired)
    """

    def __init__(self, player):
        if sys.platform == "win32":
            raise SystemExit(
                "GPIO mode is only available on Raspberry Pi/Linux.\n"
                "On Windows, use keyboard mode:  python src/main.py --mode keyboard"
            )

        try:
            from gpiozero import Button, Device
            from gpiozero.pins.lgpio import LGPIOFactory
            Device.pin_factory = LGPIOFactory()
        except ImportError as exc:
            raise SystemExit(
                "gpio mode requires gpiozero and lgpio.\n"
                "  pip install gpiozero lgpio\n"
                f"Original error: {exc}"
            )

        self.player = player
        self._selected_language = DEFAULT_LANGUAGE

        self._play_btn  = Button(PLAY_BUTTON_PIN,    pull_up=True, bounce_time=BOUNCE_TIME)
        self._pause_btn = Button(PAUSE_BUTTON_PIN,   pull_up=True, bounce_time=BOUNCE_TIME)
        self._stop_btn  = Button(STOP_BUTTON_PIN,    pull_up=True, bounce_time=BOUNCE_TIME)
        self._en_btn    = Button(ENGLISH_BUTTON_PIN, pull_up=True, bounce_time=BOUNCE_TIME)
        self._ar_btn    = Button(ARABIC_BUTTON_PIN,  pull_up=True, bounce_time=BOUNCE_TIME)

        self._play_btn.when_pressed  = self._play_selected
        self._pause_btn.when_pressed = self.player.toggle_pause
        self._stop_btn.when_pressed  = self.player.stop
        self._en_btn.when_pressed    = self._select_english
        self._ar_btn.when_pressed    = self._select_arabic

        print("GPIO Controller ready.")
        print(f"  GPIO{PLAY_BUTTON_PIN}  (pin 11) — Play selected language")
        print(f"  GPIO{PAUSE_BUTTON_PIN}  (pin 13) — Pause / Resume")
        print(f"  GPIO{STOP_BUTTON_PIN}  (pin 15) — Stop")
        print(f"  GPIO{ENGLISH_BUTTON_PIN}  (pin 16) — Select English  (optional)")
        print(f"  GPIO{ARABIC_BUTTON_PIN}  (pin 18) — Select Arabic   (optional)")
        print(f"  Current language: {self._selected_language}")
        print("Waiting for button presses... (Ctrl+C to quit)")

    def _play_selected(self):
        self.player.play_selected(self._selected_language)

    def _select_english(self):
        self._selected_language = "en"
        print("Language: English")

    def _select_arabic(self):
        self._selected_language = "ar"
        print("Language: Arabic")

    def run(self):
        try:
            while True:
                time.sleep(0.05)
        except KeyboardInterrupt:
            print("\nGPIO controller stopped.")
