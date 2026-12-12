#!/bin/bash
set -eu
cd "$(dirname "$0")"
export GOLOS_HOME="${GOLOS_HOME:-$PWD}"
if [ -L .golos-home ] && [ ! -f "$GOLOS_HOME/golos.py" ]; then
  export GOLOS_HOME="$PWD/.golos-home"
fi
if [ ! -f "$GOLOS_HOME/golos.py" ]; then
  echo 'Укажите каталог «Голоса» в GOLOS_HOME.'
  exit 1
fi
PYTHON=.venv/bin/python
if [ ! -x "$PYTHON" ]; then PYTHON="$HOME/Projects/direktor-gpt/.venv/bin/python"; fi
"$PYTHON" -m uvicorn app.main:app --host 127.0.0.1 --port 8015 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
until curl -fsS http://127.0.0.1:8015/health >/dev/null 2>&1; do
  kill -0 "$server" || exit 1
  sleep 0.5
done
open 'http://127.0.0.1:8015/#golos'
wait "$server"
