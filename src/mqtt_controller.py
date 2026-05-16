import json
import ssl
import time

import paho.mqtt.client as mqtt

from config import (
    DEFAULT_LANGUAGE,
    MQTT_COMMAND_TOPIC,
    MQTT_HOST,
    MQTT_PASSWORD,
    MQTT_PORT,
    MQTT_STATUS_TOPIC,
    MQTT_USE_TLS,
    MQTT_USERNAME,
    MQTT_WS_PATH,
)


class MQTTController:
    """
    Controls the AudioPlayer via MQTT commands from the HTML control panel.

    Subscribes to: MQTT_COMMAND_TOPIC  (ai/model/command)
    Publishes to:  MQTT_STATUS_TOPIC   (ai/model/status)

    Commands: speak_en, speak_ar, start, stop, pause, resume, toggle_pause
    """

    def __init__(self, player):
        self.player = player
        self._selected_language = DEFAULT_LANGUAGE
        self._client = None
        self._connected = False

        player.set_on_finish(self._on_audio_finished)

    # ------------------------------------------------------------------
    # Status publishing
    # ------------------------------------------------------------------

    def _publish(self, state: str, **extra):
        if not (self._client and self._connected):
            return
        payload = {
            "state": state,
            "selected_language": self._selected_language,
            "playing": self.player.is_playing,
            "source": "robot",
            **extra,
        }
        msg = json.dumps(payload)
        self._client.publish(MQTT_STATUS_TOPIC, msg, qos=1)
        print(f"Published: {msg}")

    def _on_audio_finished(self):
        self._publish("finished")

    # ------------------------------------------------------------------
    # MQTT callbacks
    # ------------------------------------------------------------------

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            print(f"Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
            client.subscribe(MQTT_COMMAND_TOPIC, qos=1)
            print(f"Subscribed to: {MQTT_COMMAND_TOPIC}")
            self._publish("online")
        else:
            codes = {
                1: "wrong protocol version",
                2: "bad client id",
                3: "server unavailable",
                4: "bad credentials",
                5: "not authorised",
            }
            print(f"MQTT connection refused: {codes.get(rc, f'rc={rc}')}")

    def _on_disconnect(self, client, userdata, rc):
        self._connected = False
        if rc != 0:
            print(f"Unexpected disconnect (rc={rc}). Will reconnect automatically.")
        else:
            print("Disconnected from MQTT broker.")

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            print(f"Malformed MQTT message: {msg.payload!r}")
            return
        command = payload.get("command", "")
        print(f"Received command: {command!r}")
        self._dispatch(command)

    # ------------------------------------------------------------------
    # Command dispatch
    # ------------------------------------------------------------------

    def _dispatch(self, command: str):
        if command == "speak_en":
            self._selected_language = "en"
            self._publish("speak_en")

        elif command == "speak_ar":
            self._selected_language = "ar"
            self._publish("speak_ar")

        elif command == "start":
            if self.player.is_playing:
                print("Already playing — ignoring start command.")
                self._publish("already_playing")
                return
            ok = self.player.play_selected(self._selected_language)
            if ok:
                self._publish("start")
            else:
                self._publish("error", message="Playback failed — check audio file path.")

        elif command == "stop":
            self.player.stop()
            self._publish("stop")

        elif command == "pause":
            self.player.pause()
            self._publish("pause")

        elif command == "resume":
            self.player.resume()
            self._publish("resume")

        elif command == "toggle_pause":
            was_playing = self.player.is_playing
            was_paused  = self.player.is_paused
            if not was_playing and not was_paused:
                self._publish("error", message="No audio is currently playing.")
                return
            self.player.toggle_pause()
            self._publish("pause" if was_playing else "resume")

        else:
            print(f"Unknown command: {command!r}")
            self._publish("error", message=f"Unknown command: {command}")

    # ------------------------------------------------------------------
    # Connection lifecycle
    # ------------------------------------------------------------------

    def _build_client(self) -> mqtt.Client:
        client_id = f"robot-voice-{int(time.time())}"
        try:
            # paho-mqtt 2.x
            client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION1,
                client_id=client_id,
                transport="websockets",
            )
        except AttributeError:
            # paho-mqtt 1.x
            client = mqtt.Client(client_id=client_id, transport="websockets")

        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
        client.ws_set_options(path=MQTT_WS_PATH)

        if MQTT_USE_TLS:
            client.tls_set(cert_reqs=ssl.CERT_REQUIRED, tls_version=ssl.PROTOCOL_TLS)

        client.on_connect    = self._on_connect
        client.on_disconnect = self._on_disconnect
        client.on_message    = self._on_message
        return client

    def run(self):
        if not MQTT_HOST:
            raise SystemExit(
                "MQTT_HOST is not configured.\n"
                "Copy .env.example to .env and fill in your MQTT credentials.\n"
                "Then run:  python src/main.py --mode mqtt"
            )

        self._client = self._build_client()

        print(f"Connecting to {MQTT_HOST}:{MQTT_PORT} via WebSocket TLS ...")
        self._client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)

        try:
            self._client.loop_forever(retry_first_connection=True)
        except KeyboardInterrupt:
            print("\nMQTT controller stopped.")
            if self._connected:
                self._client.disconnect()
