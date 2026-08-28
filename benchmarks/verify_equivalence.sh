#!/usr/bin/env bash
# Compile both shipping calculators + the equivalence checker and run it.
# Proves the over-engineered and minimal implementations behave identically.
set -euo pipefail
cd "$(dirname "$0")"

OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

javac -d "$OUT" \
  scenarios/ponytail/over_engineered/ShippingCalculator.java \
  scenarios/ponytail/minimal/ShippingCalculator.java \
  scenarios/ponytail/karpathy/ShippingCalculator.java \
  scenarios/ponytail/Equivalence.java

java -cp "$OUT" scenario.Equivalence
