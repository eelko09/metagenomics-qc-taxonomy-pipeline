from pathlib import Path

import csv
import yaml


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_TOP_LEVEL = {"samples_tsv", "testing", "references", "bracken", "resources"}
REQUIRED_REFERENCE_KEYS = {"human_fasta", "kraken_db"}
REQUIRED_BRACKEN_KEYS = {"kmer_size", "read_length", "level", "threshold"}
REQUIRED_RESOURCE_BLOCKS = {
    "fastqc",
    "fastp",
    "bowtie2_build",
    "remove_host",
    "kraken2-build",
    "kraken2",
    "bracken",
    "aggregate",
    "multiqc",
}
REQUIRED_RESOURCE_KEYS = {"threads", "mem_mb"}


def load_yaml(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def assert_config_schema(config: dict, path: Path):
    missing = REQUIRED_TOP_LEVEL - set(config)
    assert not missing, f"{path} missing top-level keys: {sorted(missing)}"

    refs = config["references"]
    assert isinstance(refs, dict), f"{path} references must be a mapping"
    assert REQUIRED_REFERENCE_KEYS <= set(refs), f"{path} references keys incomplete"
    assert all(isinstance(refs[k], str) and refs[k] for k in REQUIRED_REFERENCE_KEYS)

    bracken = config["bracken"]
    assert isinstance(bracken, dict), f"{path} bracken must be a mapping"
    assert REQUIRED_BRACKEN_KEYS <= set(bracken), f"{path} bracken keys incomplete"

    # Value range checks
    assert 21 <= int(bracken["kmer_size"]) <= 100, "kmer_size out of expected range"
    assert 35 <= int(bracken["read_length"]) <= 300, "read_length out of expected range"
    assert str(bracken["level"]) in {"S", "G", "F", "O", "C", "P", "K", "D"}
    assert 1 <= int(bracken["threshold"]) <= 100000, "threshold out of expected range"

    resources = config["resources"]
    assert isinstance(resources, dict), f"{path} resources must be a mapping"
    assert REQUIRED_RESOURCE_BLOCKS <= set(resources), f"{path} resource blocks incomplete"
    for block in REQUIRED_RESOURCE_BLOCKS:
        vals = resources[block]
        assert REQUIRED_RESOURCE_KEYS <= set(vals), f"{path} resources.{block} missing keys"
        threads = int(vals["threads"])
        mem_mb = int(vals["mem_mb"])
        assert 1 <= threads <= 128, f"{path} resources.{block}.threads out of range: {threads}"
        assert 256 <= mem_mb <= 1_000_000, (
            f"{path} resources.{block}.mem_mb out of range: {mem_mb}"
        )

    samples_tsv = ROOT / config["samples_tsv"]
    assert samples_tsv.exists(), f"{path} samples_tsv does not exist: {samples_tsv}"
    with samples_tsv.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames is not None, f"{samples_tsv} is empty"
        assert {"sample", "r1", "r2"} <= set(reader.fieldnames), (
            f"{samples_tsv} missing required columns"
        )


def test_workflow_config_schema_and_ranges():
    cfg = load_yaml(ROOT / "workflow/config.yaml")
    assert_config_schema(cfg, ROOT / "workflow/config.yaml")
    assert cfg["testing"] is False


def test_test_config_schema_and_ranges():
    cfg = load_yaml(ROOT / "tests/config.test.yaml")
    assert_config_schema(cfg, ROOT / "tests/config.test.yaml")
    assert cfg["testing"] is True
