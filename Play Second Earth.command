#!/bin/bash
# Double-click to play. Close this window to stop.
cd "$(dirname "$0")"
PORT=8881
if ! curl -s -o /dev/null "http://127.0.0.1:$PORT/"; then python3 tools/serve.py $PORT game & PID=$!; trap "kill $PID" EXIT; sleep 1; fi
open "http://localhost:$PORT/"
echo "Second Earth is running at http://localhost:$PORT/"
[ -n "$PID" ] && wait $PID
