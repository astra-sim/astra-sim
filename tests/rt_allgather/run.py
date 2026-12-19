"""Check native Ring AllGather chunk sizes on the analytical backend."""

import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from chakra.schema.protobuf.et_def_pb2 import (
    ALL_GATHER,
    COMM_COLL_NODE,
    AttributeProto,
    GlobalMetadata,
    Node,
)
from chakra.src.third_party.utils.protolib import encodeMessage

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "tests/rt_template/inputs"
BIN = ROOT / "build/astra_analytical/build/bin/AstraSim_Analytical_Congestion_Aware"
RANKS = 8


def cycles(size: int, splits: int) -> int:
    config = json.loads((INPUTS / "system_cfg.json").read_text())
    config["preferred-dataset-splits"] = splits
    config["active-chunks-per-dimension"] = 1
    node = Node(id=1, name="AllGather", type=COMM_COLL_NODE)
    node.attr.extend([
        AttributeProto(name="is_cpu_op", bool_val=False),
        AttributeProto(name="comm_type", int64_val=ALL_GATHER),
        AttributeProto(name="comm_size", int64_val=size),
    ])

    with TemporaryDirectory() as tmp:
        (Path(tmp) / "system.json").write_text(json.dumps(config))
        for rank in range(RANKS):
            with (Path(tmp) / f"trace.{rank}.et").open("wb") as trace:
                encodeMessage(trace, GlobalMetadata(version="0.0.4"))
                encodeMessage(trace, node)
        output = subprocess.check_output(
            [
                str(BIN),
                "--workload-configuration=./trace",
                "--system-configuration=./system.json",
                "--num-queues-per-dim=1",
                f"--network-configuration={INPUTS / 'network_cfg.yml'}",
                f"--remote-memory-configuration={INPUTS / 'remote_memory_cfg.json'}",
            ],
            cwd=tmp, text=True, timeout=10,
        )
    times = re.findall(r"sys\[(\d+)\] finished, (\d+) cycles", output)
    if sorted(int(rank) for rank, _ in times) != list(range(RANKS)):
        raise AssertionError(f"Incomplete AllGather for {size} bytes\n{output}")
    return max(int(t) for _, t in times)


if __name__ == "__main__":
    # One queue and one active chunk serialize the transfers. Use single
    # chunks as references so the test does not hardcode a latency model.
    one = cycles(1, 1)
    full = cycles(256, 1)
    for size, expected in [(1024, 4 * full), (1025, 4 * full + one), (3, 3 * one)]:
        actual = cycles(size, 4)
        if actual != expected:
            raise AssertionError(f"{size} bytes: expected {expected} cycles, got {actual}")
        print(f"AllGather {size} bytes: {actual} cycles")
