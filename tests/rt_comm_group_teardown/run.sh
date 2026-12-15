#!/bin/bash
set -euo pipefail

SCRIPT_DIR=$(dirname "$(realpath "$0")")
ASTRA_SIM_DIR="${SCRIPT_DIR}/../.."
ASTRA_SIM_BIN="${ASTRA_SIM_DIR}/build/astra_analytical/build/bin/AstraSim_Analytical_Congestion_Aware"

mkdir -p "${SCRIPT_DIR}/outputs"
rm -f "${SCRIPT_DIR}/outputs/"*.et "${SCRIPT_DIR}/outputs/stdout.txt"

echo "[$0] Generating inputs..."
python3 "${SCRIPT_DIR}/inputs/workload/gen_chakra_traces.py" \
    --output-dir "${SCRIPT_DIR}/outputs"

echo "[$0] Running ASTRA-sim..."
# With its default settings, glibc's malloc detects a double free of a small
# block only in some heap states. Without its per-thread cache and fast bins,
# every free goes through the checks of the general path, so the double free
# that this test guards against aborts the run. Other C libraries ignore this
# variable.
MALLOC_TUNABLES="glibc.malloc.tcache_count=0:glibc.malloc.mxfast=0"
GLIBC_TUNABLES="${GLIBC_TUNABLES:+${GLIBC_TUNABLES}:}${MALLOC_TUNABLES}" \
    "${ASTRA_SIM_BIN}" \
    --workload-configuration="${SCRIPT_DIR}/outputs/comm_group_teardown" \
    --system-configuration="${SCRIPT_DIR}/inputs/system_cfg.json" \
    --network-configuration="${SCRIPT_DIR}/inputs/network_cfg.yml" \
    --remote-memory-configuration="${SCRIPT_DIR}/inputs/remote_memory_cfg.json" \
    --comm-group-configuration="${SCRIPT_DIR}/inputs/comm_group.json" \
    | tee "${SCRIPT_DIR}/outputs/stdout.txt"

for rank in 0 1 2 3 4 5 6 7; do
    grep -q "sys\[${rank}\] finished" "${SCRIPT_DIR}/outputs/stdout.txt"
done

echo "[$0] Ok. All ranks finished and the simulator exited cleanly."
