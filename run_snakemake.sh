#!/usr/bin/env bash
set -euo pipefail

export CONDA_SUBDIR=osx-64

snakemake --snakefile workflow/Snakefile --use-conda "$@"
