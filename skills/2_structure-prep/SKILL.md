# structure-prep Skill

## 职责范围
- PDB/CIF 格式互转与结构清洗
- 从 AF3 输出 CIF 中提取蛋白质链 + 配体（DHPP、NMNH/NADH）
- 识别配体周围口袋残基（默认 4Å 半径）
- 结构标准化以供下游工具（CAVER、对接、LigandMPNN、PyRosetta）使用

## 依赖环境
- **WSL** 原生 Python3（无需额外 conda 环境）
- 可选：OpenBabel (obabel) 用于格式转换
- 可选：PyMOL 用于可视化验证

## 关联脚本
| 脚本 | 路径 |
|------|------|
| AF3 CIF 预处理 | `E:\work_project\scripts\structure_prep\preprocess_mdh.py` |

## 典型使用场景

### 场景1：AF3 CIF → 蛋白质 PDB + 口袋残基识别
```powershell
wsl python3 /mnt/e/work_project/01_example/scripts/structure_prep/preprocess_mdh.py
```
输入：`E:\work_project\01_example\02_structure_analysis\AF3_MDH.cif`
输出：
- `AF3_MDH_protein.pdb` — 蛋白部分
- `nearby_residues.json` — 配体 4Å 内残基列表

### 场景2：PDB ↔ CIF 格式互转
```powershell
# PDB → CIF
wsl obabel input.pdb -O output.cif

# CIF → PDB
wsl obabel input.cif -O output.pdb
```

## 输入文件
- AF3/MD 预测的 CIF 格式结构文件
- 标准 PDB 格式蛋白结构

## 常见问题
- **Q**: OpenBabel 不可用？
  - **A**: WSL 中可用 `sudo apt install openbabel` 安装，或在 Windows 端使用 `D:\A_Dock_project\...\obabel.exe`
