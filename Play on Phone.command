#!/bin/bash
# Lets a phone on the same Wi-Fi open the game from this Mac. Only the game folder is shared, and only while this window is open.
cd "$(dirname "$0")"
IP=$(ipconfig getifaddr en0 || ipconfig getifaddr en1)
if [ -z "$IP" ]; then echo "This Mac is not on Wi-Fi. Connect it, then open this again."; read -r; exit 1; fi
echo; echo "  On your phone, on the same Wi-Fi, open this in Safari or Chrome:"; echo; echo "      http://$IP:8883"; echo
echo "  If the Mac asks whether Python may accept connections, choose Allow."; echo "  Keep this window open while you play. Close it to stop sharing."; echo
exec python3 tools/serve.py 8883 game "$IP"
