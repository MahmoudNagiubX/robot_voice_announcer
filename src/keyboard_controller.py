import sys

from config import DEFAULT_LANGUAGE


class KeyboardController:
    """
    Single-keypress controller — works on Windows (msvcrt) and Linux/macOS (tty/termios).

    Keys:
      e     -> select English
      a     -> select Arabic
      p     -> play selected language
      space -> pause / resume
      s     -> stop
      q     -> quit
    """

    def __init__(self, player):
        self.player = player
        self._selected_language = DEFAULT_LANGUAGE

    def run(self):
        print("Robot Voice Announcer — Keyboard Mode")
        print(f"  e      select English")
        print(f"  a      select Arabic")
        print(f"  p      play selected language  (current: {self._selected_language})")
        print(f"  space  pause / resume")
        print(f"  s      stop")
        print(f"  q      quit")
        print()

        if sys.platform == "win32":
            self._run_windows()
        else:
            self._run_unix()

    def _handle(self, key: str) -> bool:
        """Process one keypress. Returns False to exit."""
        if key == "e":
            self._selected_language = "en"
            print("Language: English")
        elif key == "a":
            self._selected_language = "ar"
            print("Language: Arabic")
        elif key == "p":
            self.player.play_selected(self._selected_language)
        elif key == " ":
            self.player.toggle_pause()
        elif key == "s":
            self.player.stop()
        elif key in ("q", "\x03"):   # q or Ctrl+C
            print("\nQuitting...")
            return False
        return True

    def _run_windows(self):
        import msvcrt
        while True:
            key = msvcrt.getwch()
            if not self._handle(key):
                break

    def _run_unix(self):
        import tty
        import termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while True:
                key = sys.stdin.read(1)
                if not self._handle(key):
                    break
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
