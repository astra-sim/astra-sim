#!/bin/bash
set -e

# Path
SCRIPT_DIR=$(dirname "$(realpath $0)")

echo "[$0] Running all regression tests..."

echo "[$0] Running rt_template..."
${SCRIPT_DIR}/rt_template/run.sh || (echo "Failed." ; exit 1)

echo "[$0] Running rt_allgather..."
PYTHONPATH="${SCRIPT_DIR}/../extern/graph_frontend${PYTHONPATH:+:${PYTHONPATH}}" \
    python3 "${SCRIPT_DIR}/rt_allgather/run.py"

echo "[$0] Running rt_ns3_recv_queue..."
${SCRIPT_DIR}/rt_ns3_recv_queue/run.sh || (echo "Failed." ; exit 1)

echo "[$0] Finished all regression tests."
