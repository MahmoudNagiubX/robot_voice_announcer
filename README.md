# Robot Voice Announcer

An offline-capable, MQTT-controlled voice announcement system for a Raspberry Pi 5 robot.  
The HTML control panel sends commands over MQTT; the Pi plays pre-recorded English or Arabic WAV files through a USB speaker.

```
HTML Control Panel  →  MQTT Broker (HiveMQ Cloud)  →  Raspberry Pi  →  Speaker
```

No TTS · No speech recognition · No AI at runtime · Audio files are pre-recorded.

---

## Project Structure

```
robot_voice_announcer/
├── assets/
│   ├── scripts/
│   │   ├── english_welcome_script.txt   # English script text
│   │   └── arabic_welcome_script.txt    # Arabic script text
│   └── audio/
│       ├── english_welcome.wav          # English WAV (you provide this)
│       └── arabic_welcome.wav           # Arabic WAV (you provide this)
├── src/
│   ├── main.py                          # Entry point
│   ├── audio_player.py                  # pygame-based player (play/pause/resume/stop)
│   ├── mqtt_controller.py               # MQTT remote control
│   ├── gpio_controller.py               # Physical buttons (optional)
│   ├── keyboard_controller.py           # Local keyboard mode (testing)
│   └── config.py                        # All paths and settings
├── scripts/
│   ├── convert_english_to_wav.sh        # Convert any file → english_welcome.wav
│   ├── convert_arabic_to_wav.sh         # Convert any file → arabic_welcome.wav
│   ├── test_audio.py                    # Test both WAV files with pygame
│   ├── setup_pi_audio.sh                # Diagnose USB speaker on Pi
│   └── generate_audio.py               # DEPRECATED — do not use
├── systemd/
│   └── robot-voice-announcer.service
├── ai_control_panel.html                # Browser-based MQTT control panel
├── .env.example                         # MQTT credentials template
├── requirements.txt
└── README.md
```

---

## Hardware

| Component | Details |
|-----------|---------|
| Board | Raspberry Pi 5 |
| Speaker | Anker PowerConf S330 (USB) |
| Main input | MQTT commands from HTML panel (Wi-Fi) |
| Optional input | Physical buttons on GPIO pins |

### Optional GPIO Button Wiring

```
Play button (GPIO17 / pin 11):
  Leg A -> GPIO 17,  Leg B -> GND (pin 9)

Pause/Resume button (GPIO27 / pin 13):
  Leg A -> GPIO 27,  Leg B -> GND (pin 14)

Stop button (GPIO22 / pin 15):
  Leg A -> GPIO 22,  Leg B -> GND (pin 14)

English button (GPIO23 / pin 16) [optional]:
  Leg A -> GPIO 23,  Leg B -> GND

Arabic button (GPIO24 / pin 18) [optional]:
  Leg A -> GPIO 24,  Leg B -> GND
```

Internal pull-up resistors are enabled in software — no external resistors needed.  
Unwired optional buttons are safe to ignore.

---

## Quick Start

### Step 1 — Prepare audio files

Record or obtain two audio files:
- English welcome message
- Arabic welcome message

The script text is in [assets/scripts/](assets/scripts/).

Convert to WAV format (if needed):

```bash
bash scripts/convert_english_to_wav.sh english.mp3
bash scripts/convert_arabic_to_wav.sh  arabic.mp3
```

Place the files at:
```
assets/audio/english_welcome.wav
assets/audio/arabic_welcome.wav
```

### Step 2 — Configure MQTT credentials

```bash
cp .env.example .env
nano .env          # fill in your HiveMQ Cloud credentials
```

`.env` is git-ignored. Never commit real credentials.

The HTML panel uses the **same broker, username, password, command topic, and status topic** as the Python robot.

### Step 3 — Install dependencies

**Raspberry Pi (Linux):**
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows (testing):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

`gpiozero` and `lgpio` are skipped automatically on Windows.

### Step 4 — Verify the setup

```bash
python3 src/main.py --test    # Linux / Pi
python  src/main.py --test    # Windows
```

Expected output:
```
  [OK]  English WAV: .../assets/audio/english_welcome.wav  (NNN KB)
  [OK]  Arabic  WAV: .../assets/audio/arabic_welcome.wav   (NNN KB)
  [OK]  pygame available and mixer initialized
  [OK]  paho-mqtt available
  [OK]  MQTT_HOST configured: xxxx.hivemq.cloud
  [OK]  gpiozero available
```

### Step 5 — Test local playback

```bash
python3 src/main.py --play-en   # play English once and exit
python3 src/main.py --play-ar   # play Arabic once and exit
```

### Step 6 — Test keyboard mode (no MQTT / no buttons needed)

```bash
python3 src/main.py --mode keyboard
```

| Key | Action |
|-----|--------|
| `e` | Select English |
| `a` | Select Arabic |
| `p` | Play selected language |
| `space` | Pause / Resume |
| `s` | Stop |
| `q` | Quit |

### Step 7 — Run MQTT mode

```bash
python3 src/main.py --mode mqtt
```

The robot connects to your MQTT broker and waits for commands from the HTML panel.

### Step 8 — Open the HTML control panel

Open `ai_control_panel.html` in any browser — no web server needed.

1. Enter your MQTT credentials (host, port, username, password).
2. Click **Connect**.
3. Click **English** or **Arabic** to select the language.
4. Click **Start** → robot plays the selected language.
5. Click **Pause / Resume** to pause or resume.
6. Click **Stop** to stop playback.

The Robot Status panel shows live state updates from the Pi.

### Step 9 — Enable systemd autostart (Pi only)

```bash
sudo cp systemd/robot-voice-announcer.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable robot-voice-announcer
sudo systemctl start robot-voice-announcer
sudo systemctl status robot-voice-announcer
```

View logs:
```bash
journalctl -u robot-voice-announcer -f
```

---

## MQTT Protocol

### Command topic: `ai/model/command`

The HTML panel publishes JSON:

| Payload | Effect |
|---------|--------|
| `{"command":"speak_en"}` | Select English (no playback yet) |
| `{"command":"speak_ar"}` | Select Arabic (no playback yet) |
| `{"command":"start"}` | Play the selected language |
| `{"command":"stop"}` | Stop playback |
| `{"command":"pause"}` | Pause playback |
| `{"command":"resume"}` | Resume playback |
| `{"command":"toggle_pause"}` | Pause if playing / resume if paused |

### Status topic: `ai/model/status`

The robot publishes after every action:

```json
{
  "state": "start",
  "selected_language": "en",
  "playing": true,
  "source": "robot"
}
```

| `state` value | Meaning |
|---------------|---------|
| `online` | Robot connected to broker |
| `speak_en` | Language set to English |
| `speak_ar` | Language set to Arabic |
| `start` | Playback started |
| `stop` | Playback stopped by command |
| `pause` | Playback paused |
| `resume` | Playback resumed |
| `finished` | Audio finished naturally |
| `already_playing` | Start ignored — already playing |
| `error` | Problem occurred (see `message` field) |

---

## Command Reference

| Command | Effect |
|---------|--------|
| `python src/main.py --test` | Check WAV files, pygame, paho-mqtt, MQTT config |
| `python src/main.py --play-en` | Play English once and exit |
| `python src/main.py --play-ar` | Play Arabic once and exit |
| `python src/main.py --mode keyboard` | Local keyboard control |
| `python src/main.py --mode gpio` | Physical button control (Pi only) |
| `python src/main.py --mode mqtt` | MQTT remote control (main festival mode) |
| `python scripts/test_audio.py` | Test pygame play/pause/resume/stop for both files |
| `bash scripts/convert_english_to_wav.sh file.mp3` | Convert to english_welcome.wav |
| `bash scripts/convert_arabic_to_wav.sh file.mp3` | Convert to arabic_welcome.wav |
| `bash scripts/setup_pi_audio.sh` | Diagnose USB speaker on Pi |

Use `python3` instead of `python` on Raspberry Pi.

---

## Behavior Details

- **No overlap** — if audio is already playing and `start` is received, it is ignored. Publishes `already_playing`.
- **Pause / Resume** — audio resumes from the exact position where it was paused.
- **Stop then play** — after `stop`, the next `start` begins from the beginning.
- **Natural finish** — when audio ends on its own, the monitor thread publishes `finished` status.
- **Reconnect** — paho-mqtt reconnects automatically on disconnect (`loop_forever`).
- **Debounce** — GPIO buttons use 250 ms debounce protection.
- **Offline audio** — audio playback works without internet; only MQTT control requires Wi-Fi.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `MQTT_HOST is not configured` | Copy `.env.example` to `.env` and fill in credentials |
| HTML panel can't connect | Check broker host, port (8884), username, password match `.env` |
| No sound on Pi | Run `setup_pi_audio.sh`, check `/etc/asound.conf` default card |
| No sound on Windows | Ensure system default audio output is working; pygame uses it |
| `[MISSING] english_welcome.wav` | Run `bash scripts/convert_english_to_wav.sh input.mp3` |
| `[MISSING] arabic_welcome.wav` | Run `bash scripts/convert_arabic_to_wav.sh input.mp3` |
| `pygame is not installed` | `pip install pygame` |
| `paho-mqtt is not installed` | `pip install paho-mqtt` |
| `lgpio` import error | `pip install lgpio` (Linux only) |
| GPIO mode fails | `sudo usermod -aG gpio pi` then log out and back in |
| `GPIO mode is only available on Raspberry Pi/Linux` | Expected on Windows — use `--mode keyboard` or `--mode mqtt` |
