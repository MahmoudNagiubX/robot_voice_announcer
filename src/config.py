import os

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AUDIO_DIR   = os.path.join(PROJECT_ROOT, "assets", "audio")
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "assets", "scripts")

ENGLISH_AUDIO_PATH = os.path.join(AUDIO_DIR, "english_welcome.wav")
ARABIC_AUDIO_PATH  = os.path.join(AUDIO_DIR, "arabic_welcome.wav")

ENGLISH_SCRIPT_PATH = os.path.join(SCRIPTS_DIR, "english_welcome_script.txt")
ARABIC_SCRIPT_PATH  = os.path.join(SCRIPTS_DIR, "arabic_welcome_script.txt")

DEFAULT_LANGUAGE = "en"

# GPIO pins
PLAY_BUTTON_PIN    = 17
PAUSE_BUTTON_PIN   = 27
STOP_BUTTON_PIN    = 22
ENGLISH_BUTTON_PIN = 23
ARABIC_BUTTON_PIN  = 24
BOUNCE_TIME        = 0.25

# MQTT — read from .env or environment variables
MQTT_HOST     = os.getenv("MQTT_HOST", "")
MQTT_PORT     = int(os.getenv("MQTT_PORT", "8884"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_WS_PATH  = "/mqtt"
MQTT_USE_TLS  = True

MQTT_COMMAND_TOPIC = os.getenv("MQTT_COMMAND_TOPIC", "ai/model/command")
MQTT_STATUS_TOPIC  = os.getenv("MQTT_STATUS_TOPIC",  "ai/model/status")
