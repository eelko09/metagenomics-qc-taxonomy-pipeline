# Metagenomics Snakemake Pipeline

End-to-end workflow for paired-end metagenomics reads:
1. Input validation
2. QC (`fastqc`, `multiqc`)
3. Trimming (`fastp`)
4. Host read removal (`bowtie2`)
5. Taxonomic profiling (`kraken2`, `bracken`)
6. Abundance aggregation and report generation

## Repository Layout

- `workflow/Snakefile`: main workflow
- `workflow/config.yaml`: default production config
- `workflow/samples.tsv`: sample sheet (`sample`, `r1`, `r2`)
- `tests/config.test.yaml`: test-mode config
- `envs/*.yaml`: conda environments per step
- `scripts/`: helper Python scripts

## Requirements

- [Snakemake](https://snakemake.readthedocs.io/) (v8+ recommended)
- Conda or Mamba

## Quick Start

Run with the wrapper script:

```bash
./run_snakemake.sh --cores 4
```

Equivalent direct command:

```bash
snakemake --snakefile workflow/Snakefile --use-conda --cores 4
```

Apple Silicon note (`arm64` Macs): `bracken` may be unavailable for `osx-arm64`.
If running `snakemake` directly (instead of `run_snakemake.sh`), set:

```bash
CONDA_SUBDIR=osx-64 snakemake --snakefile workflow/Snakefile --use-conda --cores 4
```

Path note:Some tools in older bioinformatics wrappers (notably `bracken`)
can fail when conda env paths contain spaces. The provided laptop profile sets:

- `conda-prefix: /tmp/snakemake-conda`

to avoid that issue.

## Test Mode

Use the small bundled test dataset:

```bash
snakemake \
  --snakefile workflow/Snakefile \
  --configfile tests/config.test.yaml \
  --use-conda \
  --cores 2
```

Dry-run only:

```bash
snakemake \
  --snakefile workflow/Snakefile \
  --configfile tests/config.test.yaml \
  -n --cores 1
```

## Profiles

This repository includes two Snakemake profiles:

- `profiles/laptop`: local execution defaults for workstation/laptop use
- `profiles/hpc-slurm`: SLURM executor defaults for HPC

Laptop run:

```bash
CONDA_SUBDIR=osx-64 snakemake --snakefile workflow/Snakefile --profile profiles/laptop
```

Laptop test config:

```bash
CONDA_SUBDIR=osx-64 snakemake \
  --snakefile workflow/Snakefile \
  --configfile tests/config.test.yaml \
  --profile profiles/laptop
```

SLURM run:

```bash
snakemake --snakefile workflow/Snakefile --profile profiles/hpc-slurm
```

Before using SLURM profile, edit:

- `slurm_account`
- `slurm_partition`

## Production Notes

- `workflow/config.yaml` is the canonical config file.
- Large inputs/references/results are intentionally gitignored.
- Benchmark files are written under `results/benchmarks/`.

## Kraken2 Database Options

You can use a prebuilt Kraken2 database instead of building locally.
Prebuilt Kraken2 indexes are available here:

- [Kraken2 prebuilt indexes](https://benlangmead.github.io/aws-indexes/k2)

If you do not provide a prebuilt database, this pipeline can download and build
the database itself, but that step can take a long time (and substantial disk
space/network).

## Suggested Release Workflow

1. Run `snakemake --snakefile workflow/Snakefile --lint`
2. Run test dry-run with `tests/config.test.yaml`
3. Run test execution with `--cores 2`
4. Tag release after CI passes
