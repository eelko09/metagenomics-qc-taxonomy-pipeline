#!/usr/bin/env python3

import os
import subprocess
import sys


def main():
    report = snakemake.input.report
    output_file = snakemake.output[0]
    log_file = snakemake.log[0]

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    if snakemake.params.testing:
        with open(output_file, "w", encoding="utf-8") as out:
            out.write("name\tfraction_total_reads\nFakeSpecies\t0.5\n")
        with open(log_file, "w", encoding="utf-8") as log:
            log.write("[INFO] TESTING mode: wrote synthetic bracken result\n")
        return

    cmd = [
        "bracken",
        "-d",
        snakemake.params.kraken_db,
        "-i",
        report,
        "-o",
        output_file,
        "-l",
        str(snakemake.params.level),
        "-r",
        str(snakemake.params.read_length),
        "-t",
        str(snakemake.params.threshold),
    ]

    with open(log_file, "w", encoding="utf-8") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] bracken step failed: {exc}", file=sys.stderr)
        raise
