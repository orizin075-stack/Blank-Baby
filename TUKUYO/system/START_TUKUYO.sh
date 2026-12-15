#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
DATA_DIR="${TUKUYO_DATA_DIR:-${HOME}/.tukuyo/v999_data}"
TRUST="${TUKUYO_RUNTIME_TRUST_FILE:-$ROOT/../deliverables/TUKUYO_TRUST_ANCHOR.txt}"
mkdir -p "$DATA_DIR"
cd "$ROOT"
python3 -B tools/verify_release.py . --trusted-pubkey-file "$TRUST"
if [ ! -f "$DATA_DIR/state/integration_state.json" ]; then
  python3 -B run_tukuyo.py --runtime-trust-file "$TRUST" --data "$DATA_DIR" init --individual-id TUKUYO-v1012-1-001
fi
exec python3 -B run_tukuyo.py --runtime-trust-file "$TRUST" --data "$DATA_DIR" chat
