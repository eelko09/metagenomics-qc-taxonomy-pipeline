from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TRUTH = ROOT / "tests/truth/synthetic_truth.tsv"
PRED = ROOT / "tests/truth/synthetic_predictions.tsv"


def test_sensitivity_bins_from_synthetic_truth_set():
    truth = pd.read_csv(TRUTH, sep="\t")
    pred = pd.read_csv(PRED, sep="\t")

    merged = truth.merge(pred, on="taxon", how="left")
    merged["detected"] = merged["detected"].fillna(0).astype(int)

    by_bin = merged.groupby("expected_bin")["detected"].mean().to_dict()

    expected = {
        "high": 1.0,
        "medium": 0.5,
        "low": 0.0,
    }
    assert by_bin == expected, f"Unexpected sensitivity bins: {by_bin}"
