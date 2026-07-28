---
name: metal-protein-md
description: Use ONLY when user asks to do metal-protein MD simulation, metal center parameterization (MCPB.py), Amber metal protein preparation, Gaussian QM calculation for metal force field, or post-MD metal coordination analysis, MM/PBSA, RMSD/RMSF, H-bond analysis. Handles full pipeline: PDB clean -> ligand param (GAFF2) -> MCPB.py (Gaussian inputs) -> MD setup (tleap) -> production MD -> trajectory analysis. Use for 金属蛋白, MCPB, Amber金属力场, 辅酶, Zn²⁺, Fe-S, 金属酶MD and related requests.
---

# Metal-Protein MD Simulation Skill

Complete pipeline for metal-protein complex MD: from raw PDB → MCPB metal force field → Amber MD → trajectory analysis.

## Environment

```bash
# WSL Linux (tools run in WSL, scripts at Windows E:\)
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate amber_env
```

For GROMACS simulations, activate the gmx environment instead:
```bash
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate gmx
```

Required tools: `python`, `antechamber`, `parmchk2`, `MCPB.py`, `pdb4amber`, `reduce`, `obabel`, `cpptraj`

## Phase 1: MCPB Pre-processing

### 1.1 Directory Structure & PDB Analysis

```bash
mkdir -p 00_raw 01_fix 02_ligand 03_mcpb scripts logs
```

Analyze residue composition:
```bash
awk '/^(ATOM|HETATM)/{print substr($0,18,3)}' 00_raw/complex.pdb | sort | uniq -c
grep -i "^HETATM.*ZN" 00_raw/complex.pdb  # metal check
```

### 1.2 Clean Complex PDB

Key steps (use `scripts/01_clean_complex.py`):
1. Handle altloc — deduplicate by `(chain, resid, resname, name)`
2. Remove H atoms (Schrödinger H may have wrong protonation)
3. Unify metal naming (ZINC→ZN, ZN2→ZN)
4. Extract components: protein, metals, ligands
5. **IMPORTANT**: Keep Schrödinger hydrogens in ligand PDBs (they're needed for MCPB)

```python
# Ligand PDB should include both heavy atoms and hydrogens from docking
# Dedup key: (atom_name, resname, resid) NOT including chain
for l in ligand_lines:
    key = (l[12:16].strip(), l[17:20].strip(), l[22:26].strip())
    if key not in seen:
        seen.add(key); uniq.append(l)
```

### 1.3 Fix Protein (HID Protonation + Add H)

**CRITICAL**: `reduce -NOFLIP` (NOT `-H` which prints help).

```bash
reduce -NOFLIP protein_metal.pdb > protein_metal_H.pdb
```

HIS protonation: For each HIS, compute ND1/NE2 distance to metal.
- NE2 closer to Zn²⁺ → HID (proton on ND1)
- ND1 closer → HIE (proton on NE2)

Then `pdb4amber` to clean:
```bash
pdb4amber -i protein_metal_fixed.pdb -o protein_metal_final.pdb
```

### 1.4 Ligand Parameterization (GAFF2)

**Step A**: If ligand PDB has H atoms from docking, use directly:
```bash
antechamber -i ligand_LIG.pdb -fi pdb -o LIG.mol2 -fo mol2 \
  -c bcc -at gaff2 -nc 0 -rn LIG -j 5 -pf y
```

**Step B**: If ligand PDB has NO H, use OpenBabel to add them while preserving coordinates:
```bash
# Preserve original coordinates: use -h without --gen3d
obabel ligand_heavy.pdb -O ligand_H.pdb -h
# Fix residue name (obabel changes it to UNL)
sed -i 's/UNL/LIG/g' ligand_H.pdb
# Then run antechamber
antechamber -i ligand_H.pdb -fi pdb -o LIG.mol2 -fo mol2 \
  -c bcc -at gaff2 -nc 0 -rn LIG -j 5 -pf y
```

**Step C**: Generate missing force field params:
```bash
parmchk2 -i LIG.mol2 -f mol2 -o LIG.frcmod -s gaff2
```

**Charge assignment**:
- LIG (benzaldehyde/benzyl alcohol): 0
- LGC (BNA+ oxidized): +1 / LGC (BNAH reduced): 0
- Cofactors (NAD+/NADH): -1/-2 or -2/-3 respectively

### 1.5 Metal Ion Parameterization

```bash
# Create ZN.mol2 with point charge +2.0
cat > ZN.mol2 << 'EOF'
@<TRIPOS>MOLECULE
ZN
1 0 1 0 0
SMALL
USER_CHARGES

@<TRIPOS>ATOM
      1 ZN           0.0000     0.0000     0.0000 ZN         1 ZN       2.0000
@<TRIPOS>BOND
@<TRIPOS>SUBSTRUCTURE
     1 ZN           1 TEMP              0 ****  ****    0 ROOT
EOF
```

For nonbonded metal model (12-6 LJ), `ZN.frcmod`:
```
NONB
ZN          1.240
```

### 1.6 Merge & Run MCPB.py

**CRITICAL MCPB.py quirks found in practice**:
1. **mol2/frcmod files must be bare filenames** in `mcpb.in` (e.g., `LIG.mol2`, NOT `02_ligand/LIG.mol2`). Copy all to `03_mcpb/` directory.
2. **Run from `03_mcpb/` directory** with `cwd='03_mcpb'`, reference PDB as `../01_fix/complex_combined.pdb`
3. **MCPB.py checks** `'LIG.mol2' in naamol2fs` — exact string match against filenames

```bash
# mcpb.in (in 03_mcpb/)
original_pdb ../01_fix/complex_combined.pdb
group_name SpADH_Zn
cut_off 2.8
ion_ids 2810 2811
ion_mol2files ZN.mol2
naa_mol2files LIG.mol2 LGC.mol2
frcmod_files LIG.frcmod LGC.frcmod
software_version g16
large_opt 1
smmodel_chg 0
smmodel_spin 1      # Zn²⁺ (d¹⁰) → singlet
lgmodel_chg 0
lgmodel_spin 1
```

Run:
```bash
cd 03_mcpb
MCPB.py -i mcpb.in -s 1   # Build models, identify metal site
MCPB.py -i mcpb.in -s 2   # Generate Gaussian inputs + pre-frcmod
# Step 2 will fail at fchk read — expected, .com files already generated
```

### 1.7 Customize Gaussian Inputs

```bash
sed -i 's/%Mem=3000MB/%Mem=200GB/' 03_mcpb/*.com
sed -i 's/%NProcShared=2/%NProcShared=48/' 03_mcpb/*.com
```

Output files:
| File | Method | System | Atoms | Electrons |
|------|--------|--------|-------|-----------|
| `*_small_opt.com` | B3LYP/6-31G* Opt | Metal site residues | ~60-100 | 350-600 |
| `*_small_fc.com` | B3LYP/6-31G* Freq | Read from opt chk | — | — |
| `*_large_mk.com` | B3LYP/6-31G* Opt Pop(MK) | Extended site | ~120-200 | 700-1200 |

### 1.8 Gaussian Submission Order

```bash
# 1. Small model optimization
g16 < *_small_opt.com > *_small_opt.log
# 2. Force constant (needs step 1 .chk)
g16 < *_small_fc.com > *_small_fc.log
# 3. Convert checkpoint (needed by MCPB step 2)
formchk *_small_opt.chk *_small_opt.fchk
# 4. Large model MK charges
g16 < *_large_mk.com > *_large_mk.log
```

After Gaussian: run `MCPB.py -i mcpb.in -s 2` then `-s 3` in `03_mcpb/`.

### 1.9 Common Fixes Applied During Development

| Issue | Fix |
|-------|-----|
| reduce -H outputs help, empty file | Use `reduce -NOFLIP` |
| reduce can't add H to HETATM residues | Use `obabel -h` for ligands |
| pdb4amber crashes on empty input | Check reduce output is non-empty |
| MCPB "LIG required but not provided" | mol2 filename must be bare, no path |
| MCPB "File does not exist" | Run from `03_mcpb/` with `../` PDB path |
| merge adds only 1 atom per residue | Dedup key too broad — use per-line key |
| Small model missing ligand hydrogens | Ensure ligand PDB files include H |
| OpenBabel changes coordinates | Never use `--gen3d`; `-h` alone preserves coords |
| OpenBabel changes residue name to UNL | `sed -i 's/UNL/LIG/g'` |

---

## Phase 2: Amber MD Simulation

### 2.1 System Setup (tleap)

```tcl
# tleap.in
source leaprc.protein.ff19SB
source leaprc.gaff2
source leaprc.water.opc
loadAmberParams frcmod.ions1_tip3p

# Load metal parameters from MCPB step 3 output
loadAmberParams MCPB_Zn.frcmod
loadAmberParams LIG.frcmod
loadAmberParams LGC.frcmod

# Load metal center mol2 (generated by MCPB.py step 3)
mol = loadpdb complex_renamed.pdb
MZ = loadMol2 MCPB_Zn.mol2
LIG = loadMol2 LIG.mol2
LGC = loadMol2 LGC.mol2

# Bond metal to coordinating residues
bond mol.<resid>.<atom> mol.<resid>.ZN

solvateBox mol OPCBOX 12.0
addIonsRand mol Na+ 0
addIonsRand mol Cl- 0

saveAmberParm mol system.prmtop system.inpcrd
savepdb mol system.pdb
quit
```

### 2.2 Minimization & Equilibration

```bash
# Minimization
pmemd.cuda -O -i min1.in -p system.prmtop -c system.inpcrd -ref system.inpcrd -o min1.out -r min1.rst -inf min1.info

# Heating (NVT, 0→300K)
pmemd.cuda -O -i heat.in -p system.prmtop -c min1.rst -ref min1.rst -o heat.out -r heat.rst -x heat.nc -inf heat.info

# Equilibration (NPT, 1 atm)
pmemd.cuda -O -i eq1.in -p system.prmtop -c heat.rst -ref heat.rst -o eq1.out -r eq1.rst -x eq1.nc -inf eq1.info
```

Minimization input template:
```
&cntrl
  imin=1, ntx=1, maxcyc=5000, ncyc=2500,
  ntpr=100, ntwr=1000,
  cut=10.0, ntb=1,
  restraintmask='!(:WAT,Na+,Cl-)', restraint_wt=10.0,
/
```

Heating input template:
```
&cntrl
  imin=0, ntx=1, irest=0, nstlim=25000, dt=0.002,
  ntc=2, ntf=2, cut=10.0, ntb=1,
  ntt=3, gamma_ln=2.0, tempi=0.0, temp0=300.0,
  ntpr=500, ntwx=500, ntwr=5000,
  restraintmask='!(:WAT,Na+,Cl-)', restraint_wt=5.0,
  ntr=1,
/
```

Equilibration input template:
```
&cntrl
  imin=0, ntx=5, irest=1, nstlim=500000, dt=0.002,
  ntc=2, ntf=2, cut=10.0, ntb=2, ntp=1, pres0=1.0, taup=2.0,
  ntt=3, gamma_ln=2.0, temp0=300.0,
  ntpr=5000, ntwx=5000, ntwr=50000,
/
```

### 2.3 Production MD

```bash
pmemd.cuda -O -i prod.in -p system.prmtop -c eq1.rst -ref eq1.rst -o prod1.out -r prod1.rst -x prod1.nc -inf prod1.info
```

Production input:
```
&cntrl
  imin=0, ntx=5, irest=1, nstlim=5000000, dt=0.002,   ! 10 ns per chunk
  ntc=2, ntf=2, cut=10.0, ntb=2, ntp=1, pres0=1.0, taup=2.0,
  ntt=3, gamma_ln=2.0, temp0=300.0,
  ntpr=10000, ntwx=10000, ntwr=50000,
  iwrap=1, ioutfm=1,    ! NetCDF trajectory
/
```

---

## Phase 3: Post-MD Analysis (cpptraj)

### 3.1 Basic Trajectory Processing

```bash
cat > analysis.in << 'EOF'
parm system.prmtop
trajin prod*.nc 1 last 10               # every 10th frame
autoimage
rms first mass @CA,C,N out rmsd_bb.dat
strip :WAT,Na+,Cl- outprefix no_solv
trajout dry.nc netcdf
EOF
cpptraj -i analysis.in
```

### 3.2 RMSD Analysis

```bash
cat > rmsd.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
autoimage
rms RMSD_CA first mass @CA out rmsd_ca.dat name CA
rms RMSD_BB first mass @CA,C,N out rmsd_bb.dat name BB
rms RMSD_Lig first mass :LIG&!@H= out rmsd_lig.dat name LIG nofit
rms RMSD_MetalSite first mass (:1-381<:5.0)&!@H= out rmsd_metal.dat name MetalSite nofit
strip :WAT,Na+,Cl-
avg RMSD_* over 1 out avg_rmsd.txt
EOF
cpptraj -i rmsd.in
```

### 3.3 RMSF Analysis

```bash
cat > rmsf.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
rms first mass @CA
average crdset avg
run
rms ref avg
atomicfluct out rmsf_ca.dat @CA byres
EOF
cpptraj -i rmsf.in
```

### 3.4 Metal Coordination Distance Analysis

```bash
cat > metal_coord.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
autoimage
# Zn-S distances (CYS coordination)
distance d_ZN_CYS93 :ZN@ZN :CYS@SG out dist_zn_cys93.dat
distance d_ZN_CYS96 :ZN@ZN :CYS@SG out dist_zn_cys96.dat
distance d_ZN_CYS99 :ZN@ZN :CYS@SG out dist_zn_cys99.dat
distance d_ZN_CYS107 :ZN@ZN :CYS@SG out dist_zn_cys107.dat
# Zn-O distances (THR/GLU/LIG coordination)
distance d_ZN_THR45 :ZN@ZN :THR@OG1 out dist_zn_thr45.dat
distance d_ZN_HID64  :ZN@ZN :HID@NE2 out dist_zn_hid64.dat
distance d_ZN_GLU65  :ZN@ZN :GLU@OE1 out dist_zn_glu65.dat
distance d_ZN_LIG_O1 :ZN@ZN :LIG@O1 out dist_zn_lig.dat
# Coordination number: count atoms within 2.8 Å
nativecontacts :ZN :CYS@SG :THR@OG1 :HID@NE2 :GLU@OE1 distance 2.8 \
  out coord_num.dat name CoordNum writecontacts coord_details.dat
EOF
cpptraj -i metal_coord.in
```

### 3.5 Hydrogen Bond Analysis

```bash
cat > hbond.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
hbond HB_Prot_Lig acceptormask :LIG donormask :1-381 out hbond_prot_lig.dat avgout hbond_avg.dat dist 3.5 angle 135
hbond HB_Prot_LGC acceptormask :LGC donormask :1-381 out hbond_prot_lgc.dat avgout hbond_avg_lgc.dat dist 3.5 angle 135
run
EOF
cpptraj -i hbond.in
```

### 3.6 MM/PBSA Binding Free Energy

```bash
cat > mmpbsa.in << 'EOF'
&general
  startframe=1, endframe=2000, interval=5,
  verbose=1, keep_files=0,
  receptor_mask=":1-381",   # protein only
  ligand_mask=":LIG",        # substrate
  strip_mdcrd=1,
/
&gb
  igb=2, saltcon=0.100,
/
EOF

MMPBSA.py -O -i mmpbsa.in -o mmpbsa_lig.dat -sp system.prmtop -cp complex.prmtop -rp receptor.prmtop -lp ligand.prmtop -y prod*.nc
```

For entropy correction:
```bash
# Add to &general: interaction_entropy=1
# Or run separate mmpbsa entropy decomposition
```

### 3.7 PCA / Essential Dynamics

```bash
cat > pca.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
rms first mass @CA
matrix covar name m_covar @CA out covar.dat
diagmatrix m_covar out evecs.dat vecs 20 name evecs_modes
projection evecs PC1 @CA out pc_proj.dat beg 1 end 3
# Visualize along PC1
crdaction evecs_modes
run
EOF
cpptraj -i pca.in
```

### 3.8 Distance Matrix & Cross-Correlation

```bash
cat > dccm.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
rms first mass @CA
matrix correl name m_correl @CA out correl.dat byres
run
EOF
cpptraj -i dccm.in
```

### 3.9 Cluster Analysis

```bash
cat > cluster.in << 'EOF'
parm system.prmtop
trajin prod*nc 1 last 10
rms first mass @CA
cluster hieragglo epsilon 1.5 clusters 10 linkage averagemode rms @CA \
  repout rep repfmt pdb summary summary.dat info cluster_info.dat
run
EOF
cpptraj -i cluster.in
```

### 3.10 Generate Summary Report

```python
#!/usr/bin/env python3
"""Generate MD analysis summary report"""
import numpy as np

def analyze_rmsd(filename):
    data = np.loadtxt(filename, skiprows=1)
    return {
        'mean': np.mean(data[:,1]),
        'std': np.std(data[:,1]),
        'max': np.max(data[:,1])
    }

def analyze_dist(filename):
    data = np.loadtxt(filename, skiprows=1)
    return {
        'mean': np.mean(data[:,1]),
        'std': np.std(data[:,1]),
        'in_range': np.sum(data[:,1] < 2.8) / len(data[:,1]) * 100
    }

report = f"""
=== MD Simulation Analysis Report ===
RMSD (C_alpha): {analyze_rmsd('rmsd_ca.dat')}
Zn-S coordination: {analyze_dist('dist_zn_cys93.dat')}
"""
```

---

## Quick Reference: Metal Coordination Table

| Metal | Common Ligands | Typical CN | Spin |
|-------|---------------|------------|------|
| Zn²⁺ | CYS-SG, HIS-NE2/ND1, GLU-OE, ASP-OD, H₂O | 4 (tetrahedral) | Singlet (d¹⁰) |
| Fe²⁺ | CYS-SG, HIS-NE2, HEME | 4-6 | Quintet (HS) or Singlet (LS) |
| Fe³⁺ | CYS-SG, HIS-NE2, TYR-O⁻, HEME | 4-6 | Sextet (HS) or Doublet (LS) |
| Cu²⁺ | HIS-NE2, CYS-SG, MET-SD | 4-5 | Doublet (d⁹) |
| Mg²⁺ | ASP-OD, GLU-OE, H₂O, ATP-PO₄ | 6 | Singlet |
| Ca²⁺ | ASP-OD, GLU-OE, H₂O | 6-8 | Singlet |
| Mn²⁺ | ASP-OD, HIS-NE2, H₂O | 6 | Sextet (HS) |

**Zn²⁺ CYS coordination distance**: typical 2.2-2.4 Å (MCPB.py cutoff 2.8 Å is generous)

---

## Files Transfer Checklist

### To Gaussian server:
- `03_mcpb/*_small_opt.com`, `03_mcpb/*_small_fc.com`, `03_mcpb/*_large_mk.com`
- All `03_mcpb/*.mol2`, `03_mcpb/*.frcmod`, `03_mcpb/*.pdb`, `03_mcpb/*.inp`

### To MD server (after Gaussian + MCPB step 3):
- `system.prmtop`, `system.inpcrd` (from tleap)
- `MCPB_Zn.frcmod`, `MCPB_Zn.mol2` (from MCPB step 3)
- Ligand files: `LIG.mol2`, `LIG.frcmod`, `LGC.mol2`, `LGC.frcmod`
- All `md*.in` input files
