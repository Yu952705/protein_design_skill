#!/bin/bash
set -e

CONDA_BASE="$HOME/miniconda3"
if [ ! -d "$CONDA_BASE" ]; then
    CONDA_BASE="$HOME/anaconda3"
fi

source "$CONDA_BASE/etc/profile.d/conda.sh"
conda activate pyrosetta

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python "$@"
