#!/usr/bin/env python3

"""Generate metagenomics summary tables and figures from Bracken abundance."""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.spatial.distance import pdist, squareform
from sklearn.decomposition import PCA


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create metagenomics report outputs from abundance matrix."
    )
    parser.add_argument("input_matrix", type=Path, help="TSV matrix with taxa as rows")
    parser.add_argument("outdir", type=Path, help="Output directory for report artifacts")
    return parser.parse_args()


def die(message: str):
    print(f"[ERROR] {message}", file=sys.stderr)
    sys.exit(1)


def main():
    args = parse_args()
    input_matrix = args.input_matrix
    outdir = args.outdir

    if not input_matrix.exists():
        die(f"Missing input matrix: {input_matrix}")

    outdir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_matrix, sep="\t", index_col=0).fillna(0)
    if df.empty:
        die("Input matrix is empty")

    # Remove taxa never observed in any sample.
    df = df.loc[df.sum(axis=1) > 0]
    if df.empty:
        die("No taxa with non-zero abundance after filtering")

    df.to_csv(outdir / "raw_abundance.tsv", sep="\t")

    # Normalize to relative abundance and avoid divide-by-zero sample columns.
    col_sums = df.sum(axis=0).replace(0, np.nan)
    rel_abund = df.div(col_sums, axis=1).fillna(0)
    rel_abund.to_csv(outdir / "normalized_abundance.tsv", sep="\t")

    min_abund = 0.01
    filtered = rel_abund.loc[rel_abund.max(axis=1) >= min_abund]
    if filtered.empty:
        filtered = rel_abund
        print("[WARN] No taxa passed MIN_ABUND=0.01; using full matrix for plots")
    filtered.to_csv(outdir / "filtered_abundance.tsv", sep="\t")

    def shannon(p):
        p = p[p > 0]
        return -(p * np.log(p)).sum()

    def simpson(p):
        return 1 - np.sum(p**2)

    alpha = pd.DataFrame(
        {
            "Shannon": rel_abund.apply(shannon),
            "Simpson": rel_abund.apply(simpson),
            "Observed_taxa": (df > 0).sum(axis=0),
        }
    )
    alpha.to_csv(outdir / "alpha_diversity.tsv", sep="\t")

    plt.figure(figsize=(8, 4))
    alpha.plot(kind="bar")
    plt.ylabel("Diversity")
    plt.title("Alpha diversity per sample")
    plt.tight_layout()
    plt.savefig(outdir / "alpha_diversity.png")
    plt.close()

    n_samples = rel_abund.shape[1]
    if n_samples >= 2:
        bray = squareform(pdist(rel_abund.T, metric="braycurtis"))
        beta = pd.DataFrame(bray, index=rel_abund.columns, columns=rel_abund.columns)
        beta.to_csv(outdir / "beta_diversity_braycurtis.tsv", sep="\t")

        plt.figure(figsize=(6, 5))
        sns.heatmap(beta, cmap="viridis", square=True)
        plt.title("Bray-Curtis dissimilarity")
        plt.tight_layout()
        plt.savefig(outdir / "beta_diversity_heatmap.png")
        plt.close()

        n_components = min(2, n_samples - 1)
        if n_components > 0:
            pca = PCA(n_components=n_components)
            coords = pca.fit_transform(bray)
            ordination = pd.DataFrame(
                coords,
                index=rel_abund.columns,
                columns=[f"PC{i + 1}" for i in range(n_components)],
            )
            ordination.to_csv(outdir / "ordination_pca.tsv", sep="\t")

            if n_components >= 2:
                plt.figure(figsize=(6, 5))
                sns.scatterplot(x="PC1", y="PC2", data=ordination, s=100)
                for sample in ordination.index:
                    plt.text(
                        ordination.loc[sample, "PC1"],
                        ordination.loc[sample, "PC2"],
                        sample,
                        fontsize=9,
                    )
                plt.title("PCA of Bray-Curtis distances")
                plt.tight_layout()
                plt.savefig(outdir / "ordination_pca.png")
                plt.close()
    else:
        print("[INFO] Single sample detected; skipping beta diversity and ordination")

    plt.figure(figsize=(12, 6))
    filtered.T.plot(kind="bar", stacked=True, width=0.9, legend=False)
    plt.ylabel("Relative abundance")
    plt.xlabel("Sample")
    plt.title("Species-level taxonomic composition")
    plt.tight_layout()
    plt.savefig(outdir / "composition_stacked_bar.png")
    plt.close()

    top_n = min(20, filtered.shape[0])
    top_taxa = filtered.mean(axis=1).sort_values(ascending=False).head(top_n).index

    plt.figure(figsize=(10, 8))
    sns.heatmap(filtered.loc[top_taxa], cmap="viridis", linewidths=0.3)
    plt.title("Top species abundance")
    plt.xlabel("Sample")
    plt.ylabel("Species")
    plt.tight_layout()
    plt.savefig(outdir / "top_taxa_heatmap.png")
    plt.close()

    print("[OK] Metagenomics report completed successfully")


if __name__ == "__main__":
    main()
