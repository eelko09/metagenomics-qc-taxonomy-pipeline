#!/usr/bin/env python3

import os
import pandas as pd


def main():
    dfs = []
    for bracken_file in snakemake.input:
        sample = os.path.basename(bracken_file).replace(".bracken", "")
        df = pd.read_csv(bracken_file, sep="\t")[["name", "fraction_total_reads"]]
        df.columns = ["taxon", sample]
        dfs.append(df.set_index("taxon"))

    merged = pd.concat(dfs, axis=1).fillna(0)
    merged.to_csv(snakemake.output[0], sep="\t")

    if snakemake.log:
        with open(snakemake.log[0], "w", encoding="utf-8") as log:
            log.write(
                f"[INFO] Aggregated {len(snakemake.input)} files into {snakemake.output[0]}\n"
            )


if __name__ == "__main__":
    main()
