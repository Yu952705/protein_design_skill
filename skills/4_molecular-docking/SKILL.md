# molecular-docking Skill

## 职责范围
使用 AutoDock Vina（Zn 增强版）进行 MDH1 与辅酶（NADH/NMNH）+ 底物（DHPP）的
分子对接。包括受体/配体准备、对接盒子定义、批量运行、结果解析与结合能排序。

本 Skill 使用 AutoDockZn（含 Zn 配位参数优化版 Vina），适合处理含金属离子的酶。

## 依赖环境

| 工具 | 路径 | 说明 |
|------|------|------|
| vina.exe | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\vina.exe` | AutoDockZn 主程序 |
| obabel.exe | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\obabel.exe` | 分子格式转换 |
| autogrid4.exe | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\autogrid4.exe` | 格点图计算 |
| prepare_receptor4.py | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\prepare_receptor4.py` | 受体 PDBQT 准备 |
| prepare_ligand4.py | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\prepare_ligand4.py` | 配体 PDBQT 准备 |
| prepare_gpf4zn.py | `D:\A_Dock_project\3.21 molecule docking\AutodockZn\prepare_gpf4zn.py` | Zn 参数 GPF 准备 |

## 关联脚本
| 脚本 | 项目内路径 | 原始来源 |
|------|-----------|---------|
| prepare_receptor4.py | `scripts/docking/prepare_receptor4.py` | AutodockZn |
| prepare_ligand4.py | `scripts/docking/prepare_ligand4.py` | AutodockZn |
| prepare_gpf4zn.py | `scripts/docking/prepare_gpf4zn.py` | AutodockZn (Zn配位) |
| prepare_gpf.py | `scripts/docking/prepare_gpf.py` | AutodockZn |
| prepare_flexreceptor.py | `scripts/docking/prepare_flexreceptor.py` | AutodockZn |
| mk_prepare_ligand.py | `scripts/docking/mk_prepare_ligand.py` | AutodockZn |
| mk_prepare_receptor.py | `scripts/docking/mk_prepare_receptor.py` | AutodockZn |
| dry.py / wet.py / mapwater.py / zinc_pseudo.py | `scripts/docking/` | AutodockZn |
| AD4_parameters.dat | `scripts/docking/AD4_parameters.dat` | AutodockZn |
| AD4Zn.dat | `scripts/docking/AD4Zn.dat` | AutodockZn (Zn参数) |

> 可执行文件保留在原路径：`D:\A_Dock_project\3.21 molecule docking\AutodockZn\`（vina.exe, obabel.exe, autogrid4.exe）

## 典型工作流

### 步骤1：受体准备（PDB → PDBQT）
```powershell
D:\python3.10\python.exe E:\work_project\scripts\docking\prepare_receptor4.py `
    -r E:\work_project\01_example\02_structure_analysis\AF3_MDH.pdb `
    -A hydrogens `
    -U nphs_lps `
    -o E:\work_project\01_example\04_docking\01_prepared\receptor.pdbqt
```

### 步骤2：配体准备（SMILES → PDB → PDBQT）
```powershell
# SMILES → PDB (使用 obabel)
& "D:\A_Dock_project\3.21 molecule docking\AutodockZn\obabel.exe" `
    -:"C(O)(=O)C(CC1=CC=C(O)C(O)=C1)=O" `
    -O E:\work_project\01_example\04_docking\01_prepared\DHPP.pdb `
    --gen3d

# PDB → PDBQT (使用项目内脚本)
D:\python3.10\python.exe E:\work_project\scripts\docking\prepare_ligand4.py `
    -l E:\work_project\01_example\04_docking\01_prepared\DHPP.pdb `
    -o E:\work_project\01_example\04_docking\01_prepared\DHPP.pdbqt
```

### 步骤3：定义对接盒子
基于口袋残基坐标（可从 `nearby_residues.json` 获取中心坐标）

### 步骤4：运行 Vina
```powershell
& "D:\A_Dock_project\3.21 molecule docking\AutodockZn\vina.exe" `
    --receptor E:\work_project\01_example\04_docking\01_prepared\receptor.pdbqt `
    --ligand E:\work_project\01_example\04_docking\01_prepared\DHPP.pdbqt `
    --center_x 10.0 --center_y 20.0 --center_z 30.0 `
    --size_x 25 --size_y 25 --size_z 25 `
    --out E:\work_project\01_example\04_docking\02_results\DHPP_docked.pdbqt `
    --log E:\work_project\01_example\04_docking\02_results\DHPP_docked.log
```

## 常见问题
- **Q**: prepare_ligand4.py 报错（依赖 Python 2.7）？
  - **A**: 使用 obabel 代替：`obabel ligand.pdb -O ligand.pdbqt --gen3d`
- **Q**: Zn 参数配位问题？
  - **A**: 使用 prepare_gpf4zn.py 而非标准 prepare_gpf.py，确保 Zn 配位几何被正确建模
- **Q**: 对接盒子中心如何确定？
  - **A**: 从 `nearby_residues.json` 中口袋残基坐标计算质心，或从同源模板的辅酶坐标确定
