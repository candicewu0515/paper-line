#!/usr/bin/env bash
set -euo pipefail
unset PUBLIC_HOST TWILIO_AUTH_TOKEN INBOUND_NUMBER
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
{
  python measure.py 3
  python adapter.py
  python next.py 8
  python voice_cases.py
  python intent_test.py
  python check.py --audio
  bash test_session.sh access.py stop_test.py browser_test.py
} | tee "$tmp"
awk '/^Score / { total+=$5; if ($3 != $5) bad=1 }
     END { if (bad || total != 70) exit 1; print total " targeted checks passed" }' "$tmp"
