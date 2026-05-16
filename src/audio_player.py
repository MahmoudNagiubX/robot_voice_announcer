import os
import threading
import time

from config import ARABIC_AUDIO_PATH, ENGLISH_AUDIO_PATH

_STOPPED = "stopped"
_PLAYING = "playing"
_PAUSED  = "paused"

# Grace period (seconds) before the monitor starts polling get_busy().
# Gives pygame time to start the audio stream after play() is called.
_MONITOR_GRACE = 0.3


class AudioPlayer:
    """
    Cross-platform audio player using pygame.mixer.

    Supports play, pause, resume, stop on Windows, Linux, and macOS.
    A background daemon thread detects natural end-of-audio.
    All public methods are thread-safe.
    """

    def __init__(self):
        self._lock = threading.RLock()
        self._state = _STOPPED
        self._play_started_at = 0.0
        self._mixer_ok = False
        self._pygame = None
        self._on_finish_cb = None

        try:
            import pygame
            pygame.mixer.init()
            self._pygame = pygame
            self._mixer_ok = True
        except ImportError:
            print("Error: pygame is not installed.  Run: pip install pygame")
        except Exception as exc:
            print(f"Error: Failed to initialize pygame mixer: {exc}")

        threading.Thread(target=self._monitor, daemon=True).start()

    # ------------------------------------------------------------------
    # State properties
    # ------------------------------------------------------------------

    @property
    def is_playing(self) -> bool:
        with self._lock:
            return self._state == _PLAYING

    @property
    def is_paused(self) -> bool:
        with self._lock:
            return self._state == _PAUSED

    # ------------------------------------------------------------------
    # Public playback interface
    # ------------------------------------------------------------------

    def play_english(self) -> bool:
        print("Playing English welcome message...")
        return self._play(ENGLISH_AUDIO_PATH)

    def play_arabic(self) -> bool:
        print("Playing Arabic welcome message...")
        return self._play(ARABIC_AUDIO_PATH)

    def play_selected(self, language: str) -> bool:
        if language == "ar":
            return self.play_arabic()
        return self.play_english()

    def play_file(self, path: str) -> bool:
        return self._play(path)

    def toggle_pause(self):
        if not self._check_mixer():
            return
        with self._lock:
            if self._state == _PLAYING:
                self._pygame.mixer.music.pause()
                self._state = _PAUSED
                print("Audio paused.")
            elif self._state == _PAUSED:
                self._pygame.mixer.music.unpause()
                self._state = _PLAYING
                print("Audio resumed.")
            else:
                print("No audio is currently playing.")

    def pause(self):
        if not self._check_mixer():
            return
        with self._lock:
            if self._state == _PLAYING:
                self._pygame.mixer.music.pause()
                self._state = _PAUSED
                print("Audio paused.")

    def resume(self):
        if not self._check_mixer():
            return
        with self._lock:
            if self._state == _PAUSED:
                self._pygame.mixer.music.unpause()
                self._state = _PLAYING
                print("Audio resumed.")

    def stop(self):
        if not self._check_mixer():
            return
        with self._lock:
            if self._state in (_PLAYING, _PAUSED):
                self._pygame.mixer.music.stop()
                self._state = _STOPPED
                print("Audio stopped.")
            else:
                print("No audio is currently playing.")

    def set_on_finish(self, callback):
        """Register a callable invoked when audio finishes naturally (not via stop())."""
        with self._lock:
            self._on_finish_cb = callback

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _check_mixer(self) -> bool:
        if not self._mixer_ok:
            print("Error: pygame mixer is not available.")
            return False
        return True

    def _play(self, path: str) -> bool:
        if not self._check_mixer():
            return False
        with self._lock:
            if self._state == _PLAYING:
                print("Audio already playing. Ignoring play trigger.")
                return False
            # If paused on any file, stop it before loading the new one
            if self._state == _PAUSED:
                self._pygame.mixer.music.stop()
                self._state = _STOPPED
            if not os.path.isfile(path):
                print(f"Error: Audio file not found: {path}")
                return False
            self._pygame.mixer.music.load(path)
            self._pygame.mixer.music.play()
            self._state = _PLAYING
            self._play_started_at = time.monotonic()
            return True

    def _monitor(self):
        """Daemon thread — detects when audio finishes naturally."""
        while True:
            time.sleep(0.1)
            if not self._mixer_ok:
                continue
            cb = None
            with self._lock:
                if self._state == _PLAYING:
                    elapsed = time.monotonic() - self._play_started_at
                    if elapsed > _MONITOR_GRACE and not self._pygame.mixer.music.get_busy():
                        self._state = _STOPPED
                        print("Audio finished.")
                        cb = self._on_finish_cb
            # Call outside the lock so the callback can safely call back into the player
            if cb:
                cb()
