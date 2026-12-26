set -eu
python app.py &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 1
kill -0 "$pid"
for t in "$@"; do python "$t"; done
