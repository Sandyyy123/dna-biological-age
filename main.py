"""DNA biological-age pipeline -- runnable end-to-end demo.

Input:  a CSV of methylation beta values (cpg,beta) from the lab, plus the
        donor's chronological age.
Output: a biological-age score, age acceleration, and a plain-language summary.

Usage:
    python main.py --betas sample_data.csv --age 42
    python main.py            # runs on bundled sample_data.csv, age 42
"""

from __future__ import annotations

import argparse
import csv
import json
import os

from biological_age import load_clock, build_result


def read_betas(path: str) -> dict[str, float]:
    betas: dict[str, float] = {}
    with open(path, newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        # tolerate a header row (cpg,beta) or raw rows
        if header and header[0].strip().lower() not in {"cpg", "cg", "probe"}:
            if _is_row(header):
                betas[header[0].strip()] = float(header[1])
        for row in reader:
            if _is_row(row):
                betas[row[0].strip()] = float(row[1])
    return betas


def _is_row(row: list[str]) -> bool:
    if len(row) < 2:
        return False
    try:
        float(row[1])
        return True
    except ValueError:
        return False


def run(betas_path: str, age: float, clock_name: str = "horvath2013") -> dict:
    clock = load_clock(clock_name)
    betas = read_betas(betas_path)
    bio_age = clock.predict(betas)
    result = build_result(
        chronological_age=age,
        biological_age=bio_age,
        clock_name=clock.name,
        coverage=clock.coverage(betas),
    )
    return {
        "chronological_age": round(result.chronological_age, 1),
        "biological_age": round(result.biological_age, 1),
        "age_acceleration": round(result.age_acceleration, 1),
        "band": result.band,
        "coverage": round(result.coverage, 3),
        "summary": result.summary(),
    }


def main() -> None:
    here = os.path.dirname(__file__)
    p = argparse.ArgumentParser(description="DNA biological-age demo")
    p.add_argument("--betas", default=os.path.join(here, "sample_data.csv"))
    p.add_argument("--age", type=float, default=42.0)
    p.add_argument("--clock", default="horvath2013")
    args = p.parse_args()

    out = run(args.betas, args.age, args.clock)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
