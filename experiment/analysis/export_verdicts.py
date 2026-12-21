"""Judge verdicts by sample ID, without the judge exchanges (which quote the
cases and responses).

    python3 analysis/export_verdicts.py <out dir>
"""
import gzip
import json
import sys
from pathlib import Path

KEEP = ("arm", "model", "task", "dataset", "sample_id", "variant", "input_reason", "judge_status", "scores",
        "config_hash", "messages_sha256")
SOURCES = {"main": Path("outputs/judge_protocol/full/records.jsonl"),
           "openbiollm_plain": Path("outputs/judge_protocol/plain/records.jsonl")}


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, src in SOURCES.items():
        n = 0
        with open(out / f"{name}.jsonl.gz", "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            for line in src.open():
                r = json.loads(line)
                gz.write((json.dumps({k: r[k] for k in KEEP if k in r}) + "\n").encode())
                n += 1
        print(f"{name}: {n} verdicts")


if __name__ == "__main__":
    main()
