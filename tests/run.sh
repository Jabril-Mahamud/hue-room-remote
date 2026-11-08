#!/usr/bin/env bash
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

status=0

echo "== Python (hue_api.py) =="
python3 -m unittest tests.test_hue_api -v || status=1

echo
echo "== Python (hue_ble.py) =="
python3 -m unittest tests.test_hue_ble -v || status=1

echo
echo "== Python (hue_ble_daemon.py) =="
# Needs HueBLE, which often lives in a different interpreter (ble_setup.sh's
# HUE_BLE_PYTHON); skipped rather than failed when it isn't importable.
BLE_PY="${HUE_BLE_PYTHON:-python3}"
if "$BLE_PY" -c 'import HueBLE' 2>/dev/null; then
  "$BLE_PY" tests/test_hue_ble_daemon.py -v || status=1
else
  echo "skipped: HueBLE not importable by $BLE_PY (set HUE_BLE_PYTHON)"
fi

echo
echo "== JS (hue_api.js) =="
node --test tests/hue_api.test.js || status=1

echo
echo "== Bash (pair.sh valid_ip) =="
bash tests/test_pair_sh.sh || status=1

echo
echo "== Bash (ble_setup.sh valid_mac) =="
bash tests/test_ble_setup_sh.sh || status=1

echo
echo "== Bash (cleanup.sh secure_remove) =="
bash tests/test_cleanup_sh.sh || status=1

exit $status
