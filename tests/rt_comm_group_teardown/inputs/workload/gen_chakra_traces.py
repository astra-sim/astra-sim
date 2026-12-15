"""Write the Chakra traces of the communicator group teardown test.

Every rank runs one All-Reduce in its group of four ranks, then one All-Reduce
in its group of two ranks (inputs/comm_group.json).
"""

import argparse
from pathlib import Path

from chakra.schema.protobuf.et_def_pb2 import (
    ALL_REDUCE,
    COMM_COLL_NODE,
    AttributeProto as ChakraAttr,
    GlobalMetadata,
    Node as ChakraNode,
)
from chakra.src.third_party.utils.protolib import encodeMessage as encode_message

NPUS_COUNT = 8
COLL_SIZE = 1_048_576  # 1 MiB


def make_all_reduce(node_id: int, comm_group: int) -> ChakraNode:
    node = ChakraNode(
        id=node_id,
        name=f"all-reduce-group-{comm_group}",
        type=COMM_COLL_NODE,
    )
    node.attr.extend(
        [
            ChakraAttr(name="is_cpu_op", bool_val=False),
            ChakraAttr(name="comm_type", int64_val=ALL_REDUCE),
            ChakraAttr(name="comm_size", int64_val=COLL_SIZE),
            ChakraAttr(name="pg_name", string_val=str(comm_group)),
        ]
    )
    return node


def generate_trace(output_dir: Path, rank: int) -> None:
    # Groups 1 and 2 hold ranks 0-3 and 4-7. Groups 3-6 hold {r, r + 4}.
    group_of_four = 1 if rank < 4 else 2
    group_of_two = 3 + rank % 4
    trace_path = output_dir / f"comm_group_teardown.{rank}.et"

    with trace_path.open("wb") as trace:
        encode_message(trace, GlobalMetadata(version="0.0.4"))
        encode_message(trace, make_all_reduce(1, group_of_four))
        second = make_all_reduce(2, group_of_two)
        second.data_deps.append(1)
        encode_message(trace, second)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for rank in range(NPUS_COUNT):
        generate_trace(args.output_dir, rank)


if __name__ == "__main__":
    main()
