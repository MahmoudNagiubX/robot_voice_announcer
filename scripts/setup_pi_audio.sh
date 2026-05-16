#!/usr/bin/env bash
# setup_pi_audio.sh — Diagnose and test the Anker USB speaker on Raspberry Pi.
# Run with:  bash scripts/setup_pi_audio.sh
# No destructive system changes are made.

set -euo pipefail

echo "============================================================"
echo "  Robot Voice Announcer — Audio Setup Helper"
echo "============================================================"
echo ""

# 1. USB devices
echo "--- USB Devices (lsusb) ---"
lsusb 2>/dev/null || echo "lsusb not found (install usbutils: sudo apt install usbutils)"
echo ""

# 2. ALSA playback devices
echo "--- ALSA Playback Devices (aplay -l) ---"
aplay -l 2>/dev/null || echo "aplay not found (install alsa-utils: sudo apt install alsa-utils)"
echo ""

# 3. Current default sink (PulseAudio / PipeWire)
echo "--- Default Audio Sink ---"
if command -v pactl &>/dev/null; then
    pactl info | grep "Default Sink" || true
    echo ""
    echo "All available sinks:"
    pactl list short sinks 2>/dev/null || true
elif command -v pw-cli &>/dev/null; then
    echo "PipeWire detected.  List output nodes:"
    pw-cli list-objects Node 2>/dev/null | grep -i audio || true
else
    echo "Neither pactl nor pw-cli found — using ALSA directly."
fi
echo ""

# 4. Speaker test (short burst)
echo "--- Speaker Test ---"
echo "Running a 2-second speaker test on the default device..."
echo "You should hear a tone or white noise from your speaker."
echo ""

if command -v speaker-test &>/dev/null; then
    timeout 2 speaker-test -t sine -f 440 -l 1 &>/dev/null && echo "speaker-test OK" || true
else
    echo "speaker-test not found — skipping tone test."
    echo "Install with:  sudo apt install alsa-utils"
fi
echo ""

# 5. Guidance for selecting the Anker USB speaker
echo "============================================================"
echo "  How to set the Anker USB speaker as the default device"
echo "============================================================"
echo ""
echo "Find the Anker card number from 'aplay -l' output above."
echo "It will appear as something like:"
echo "  card 1: S330 [Anker PowerConf S330], device 0: USB Audio [USB Audio]"
echo ""
echo "Option A — Set default for the current session only:"
echo "  export ALSA_DEFAULT=hw:1,0          # replace 1 with the Anker card number"
echo ""
echo "Option B — Set system default permanently in /etc/asound.conf:"
echo "  sudo tee /etc/asound.conf <<'EOF'"
echo "  defaults.pcm.card 1"
echo "  defaults.ctl.card 1"
echo "  EOF"
echo "  (Replace 1 with the actual Anker card number.)"
echo ""
echo "Option C — Test aplay directly on the Anker card:"
echo "  aplay -D hw:1,0 assets/audio/final_welcome_message.wav"
echo ""
echo "Option D — If using PulseAudio, set the default sink:"
echo "  pactl set-default-sink <sink-name>"
echo "  (Use the sink name shown in 'pactl list short sinks' above.)"
echo ""
echo "After configuring, test with:"
echo "  python3 src/main.py --test"
echo "  python3 src/main.py --play"
echo ""
echo "Done."
