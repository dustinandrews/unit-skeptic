#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY_BIN="${ROOT_DIR}/adversary/.venv/bin/python"
if [[ ! -x "${PY_BIN}" ]]; then
  PY_BIN="$(command -v python3)"
fi

OUT_DIR="$(mktemp -d "${TMPDIR:-/tmp}/unit-skeptic-demo.XXXXXX")"
trap 'rm -rf "${OUT_DIR}"' EXIT

export PYTHONPATH="${ROOT_DIR}/adversary${PYTHONPATH:+:${PYTHONPATH}}"

echo "Running unit-skeptic demo against ./guineapig"
echo "1) Scoring guineapig test suite (deterministic mutator)"
"${PY_BIN}" -m adversary.cli score \
  --subject "${ROOT_DIR}/guineapig" \
  --out "${OUT_DIR}/survivors.json"

echo
echo "2) Detecting bad tests that catch zero faults"
"${PY_BIN}" -m adversary.cli deadtests \
  --subject "${ROOT_DIR}/guineapig" \
  --out "${OUT_DIR}/dead-tests.json"

echo
"${PY_BIN}" - "${OUT_DIR}/dead-tests.json" <<'PY'
import json
import sys

doc = json.load(open(sys.argv[1]))
dead = [t for t in doc["tests"] if t["status"] == "dead"]
weak = [t for t in dead if "test_weak" in t["test_id"]]
print(f"Bad tests flagged ({len(dead)} of {doc['total']}, including all {len(weak)} deliberate weak tests):")
for item in weak:
    print(f"  - {item['test_id']} ({item['reason']})")
PY

echo
echo "Want a human expert review of a vibe-coded app? Email dustin@madeforowners.com"
