# DLKcat Inference Skill

Use when the user asks to run DLKcat kcat prediction, predict enzyme turnover numbers, set up DLKcat baselines, or prepare DLKcat input/output for enzyme engineering projects.

## Quick Start

```powershell
D:\python3.10\python.exe run_dlkcat_baseline.py
```

## Prerequisites

- Python 3.10 at `D:\python3.10\python.exe`
- Key dependencies: PyTorch (>=1.4), RDKit, scikit-learn, NumPy (<2!), pandas
- NumPy must be <2.0 (downgrade if needed: `pip install "numpy<2"`)

## DLKcat Source

Official repo: `https://github.com/SysBioChalmers/DLKcat`

The model checkpoint and dictionaries are in:
```
tools/DLKcat/DeeplearningApproach/
├── Code/example/model.py          # Model architecture
├── Code/example/prediction_for_input.py  # Original prediction script
├── Data/input/*.pickle            # Fingerprint/atom/bond/word dicts
└── Results/output/all--radius2... # Pre-trained model weights
```

## Input Format

Two files required:

**1. FASTA file** — single enzyme sequence:
```fasta
>enzyme_id
MSEPIRVLVTGAAGQIAYS...
```

**2. Substrates file** — CSV or XLSX with columns:
| substrate_id | smiles |
|---|---|
| DHPP | C(O)(=O)C(CC1=CC=C(O)C(O)=C1)=O |

The script auto-detects xlsx vs csv format.

## Output Format

CSV with columns: `enzyme_id, substrate_id, smiles, predicted_kcat, model_checkpoint, timestamp, status`

- `predicted_kcat` units: s⁻¹
- Model uses log2 transform internally: `kcat = 2^(model_output)`

## Reproducibility Notes

- **NumPy compatibility**: DLKcat's RDKit wheel was compiled against NumPy 1.x. NumPy 2.x causes `_ARRAY_API not found`. Always `pip install "numpy<2"` before running.
- **Excel disguised as CSV**: The input substrates file may be `.xlsx` with `.csv` extension. Use `pd.read_excel(engine='openpyxl')` as primary loader.
- **Model checkpoint**: The checkpoint filename encodes all hyperparameters (radius=2, ngram=3, dim=20, layer_gnn=3, window=11, layer_cnn=3).
- **CPU inference OK**: No GPU required; runs in ~6 seconds for a single prediction.

## Known Limitations for Enzyme Engineering

- DLKcat predicts kcat from sequence+substrate SMILES only — it does NOT model the cofactor (NADH vs NMNH)
- Predictions for non-natural cofactors (like NMNH) will be identical to NADH predictions since cofactor identity is not an input
- Use DLKcat results only for **ranking/comparison** between variants, not as absolute kinetic values
