#!/usr/bin/env python3

import argparse
import csv
import sys
from pathlib import Path

REQUIRED_COLUMNS = ["sample", "r1", "r2"]


def die(msg):
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(1)


def validate_samples_tsv(samples_tsv: Path, data_dir: Path):
    if not samples_tsv.exists():
        die(f"samples.tsv not found: {samples_tsv}")

    samples = []
    seen_samples = set()

    with samples_tsv.open() as fh:
        reader = csv.DictReader(fh, delimiter="\t")

        if reader.fieldnames is None:
            die("samples.tsv appears to be empty or not tab-delimited")

        missing_cols = set(REQUIRED_COLUMNS) - set(reader.fieldnames)
        if missing_cols:
            die(f"samples.tsv missing required columns: {', '.join(missing_cols)}")

        for line_num, row in enumerate(reader, start=2):
            sample = row["sample"].strip()
            r1 = row["r1"].strip()
            r2 = row["r2"].strip()

            if not sample:
                die(f"Empty sample name at line {line_num}")

            if sample in seen_samples:
                die(f"Duplicate sample name '{sample}' at line {line_num}")
            seen_samples.add(sample)

            if not r1 or not r2:
                die(f"Missing FASTQ path for sample '{sample}' at line {line_num}")

            r1_path = data_dir / r1
            r2_path = data_dir / r2

            if not r1_path.exists():
                die(f"R1 FASTQ not found for sample '{sample}': {r1_path}")

            if not r2_path.exists():
                die(f"R2 FASTQ not found for sample '{sample}': {r2_path}")

            if not r1.endswith(".fastq.gz") or not r2.endswith(".fastq.gz"):
                die(
                    f"FASTQ files must end in .fastq.gz for sample '{sample}' "
                    f"(got '{r1}', '{r2}')"
                )

            samples.append(sample)

    if not samples:
        die("samples.tsv contains no samples")

    print(f"[OK] samples.tsv validated successfully ({len(samples)} samples)")


def main():
    parser = argparse.ArgumentParser(
        description="Validate inputs for metagenomics Snakemake pipeline"
    )
    parser.add_argument(
        "--samples",
        required=True,
        type=Path,
        help="Path to samples.tsv",
    )
    parser.add_argument(
        "--data-dir",
        required=True,
        type=Path,
        help="Directory containing FASTQ files",
    )

    args = parser.parse_args()

    validate_samples_tsv(args.samples, args.data_dir)


if __name__ == "__main__":
    main()