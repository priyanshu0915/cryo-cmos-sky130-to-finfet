#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
NET_DIR="${PROJECT_ROOT}/phase5_analog/netlists"
RES_DIR="${PROJECT_ROOT}/phase5_analog/results"

export SPICE_USERINIT_DIR="${NET_DIR}"

mkdir -p "${RES_DIR}"
cd "${NET_DIR}"

echo "=== [1/5] Running Exp 5.0: L=0.5u Bin Check ==="
ngspice -b 00_bin_check_0p5u.spice -o "${RES_DIR}/00_bin_check.log"

echo "=== [2/5] Running Exp 5.1+5.3: 5T-OTA OP, AC & Noise ==="
ngspice -b 01_ota5t_ac_noise.spice -o "${RES_DIR}/01_ota5t_ac_noise.log"

echo "=== [3/5] Running Exp 5.1B: 5T-OTA ICMR Sweep ==="
ngspice -b 02_ota5t_icmr.spice -o "${RES_DIR}/02_ota5t_icmr.log"

echo "=== [4/5] Running Exp 5.2: Fixed-RT-Bias Stress ==="
ngspice -b 03_ota5t_bias_stress.spice -o "${RES_DIR}/03_ota5t_bias_stress.log"

cd "${PROJECT_ROOT}"
echo "=== [5/5] Running Phase 5 Analysis & Figure Generation ==="
python3 phase5_analog/scripts/analyze_phase5.py

echo "=== Phase 5 batch pipeline complete ==="
