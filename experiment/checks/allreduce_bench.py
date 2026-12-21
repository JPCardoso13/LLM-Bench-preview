"""All-reduce latency between the two GPU nodes, the way vLLM's TP=2 runs
used them: torch.distributed with the NCCL backend, one GPU per node, NCCL
over TCP sockets (custom all-reduce is off across nodes), bf16 tensors.

Message sizes: one decoded token (hidden_size x 2 bytes) and prefills of 512
and 2048 tokens, for hidden sizes 2048 (Qwen3.6-35B-A3B), 4096 (Llama-3-8B)
and 5120 (Qwen3.6-27B). Per size: 50 warm-up calls, then 500 timed calls,
each timed with torch.cuda.synchronize() (latency of one blocking call, as in
a decode step). Rank 0 writes JSON with median, p10, p90 per size.

Launched by allreduce_bench.sbatch (2 nodes, 1 GPU each).
"""
from __future__ import annotations

import json
import os
import socket
import statistics
import sys
import time

import torch
import torch.distributed as dist

HIDDEN = {"qwen35b_moe": 2048, "llama8b": 4096, "qwen27b": 5120}
TOKENS = [1, 512, 2048]


def main() -> None:
    dist.init_process_group("nccl")
    rank = dist.get_rank()
    torch.cuda.set_device(0)
    res = {"hosts": None, "nccl_version": ".".join(map(str, torch.cuda.nccl.version())), "torch": torch.__version__,
           "env": {k: v for k, v in os.environ.items() if k.startswith("NCCL_")}, "results": []}
    hosts = [None] * dist.get_world_size()
    dist.all_gather_object(hosts, socket.gethostname())
    res["hosts"] = hosts
    for model, h in HIDDEN.items():
        for n in TOKENS:
            x = torch.ones(n, h, dtype=torch.bfloat16, device="cuda")
            for _ in range(50):
                dist.all_reduce(x)
            torch.cuda.synchronize()
            t = []
            for _ in range(500):
                t0 = time.perf_counter()
                dist.all_reduce(x)
                torch.cuda.synchronize()
                t.append((time.perf_counter() - t0) * 1e3)
            t.sort()
            res["results"].append({"model": model, "hidden_size": h, "tokens": n, "bytes": n * h * 2,
                                   "median_ms": statistics.median(t), "p10_ms": t[len(t) // 10], "p90_ms": t[9 * len(t) // 10]})
            if rank == 0:
                print(res["results"][-1], flush=True)
    if rank == 0:
        out = sys.argv[1] if len(sys.argv) > 1 else "allreduce_bench.json"
        with open(out, "w") as f:
            json.dump(res, f, indent=1)
    dist.destroy_process_group()


if __name__ == "__main__":
    main()
