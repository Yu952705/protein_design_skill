# ligandmpnn-design Skill

## 职责范围
通过 WSL 调用 LigandMPNN 进行**配体感知的蛋白质序列设计**。核心能力：
1. **Score 模式**：评估 WT 序列对当前配体环境的适配度（识别"热点"突变位点）
2. **Design 模式**：在指定可设计区域生成新序列（固定高保守区不动）
3. 所有调用自动处理 Windows ↔ WSL 路径转换

## 依赖环境
- **WSL** + **conda 环境 `ligandmpnn`**
  - Python: `/home/yjj/miniconda3/envs/ligandmpnn/bin/python3`
  - LigandMPNN 已安装在该环境中
- Windows 端 Python 3.10 用于输入准备和结果解析

## WSL 路径转换规则
```
Windows:  E:\work_project\01_example\...
   ↓
WSL:      /mnt/e/work_project/01_example/...
```

## 关联脚本
| 脚本 | 路径 | 说明 |
|------|------|------|
| (待创建) 输入准备 | `E:\work_project\scripts\ligandmpnn\prepare_design_input.py` | 固定/可设计残基列表 → LigandMPNN json |
| (待创建) Score 模式 | `E:\work_project\scripts\ligandmpnn\run_score.py` | WT 适配度评估 |
| (待创建) Design 模式 | `E:\work_project\scripts\ligandmpnn\run_design.py` | 序列生成 |
| (待创建) 结果解析 | `E:\work_project\scripts\ligandmpnn\parse_design_output.py` | 输出 → 突变列表/评分汇总 |
| 参考文档 | `E:\work_project\scripts\ligandmpnn\LigandMPNN_使用与分析报告.md` | 7步工作流详细说明 |
| PDF 报告生成 | `E:\work_project\scripts\ligandmpnn\generate_pdf.py` | LigandMPNN 分析报告生成 |

## 典型使用场景

### WSL 调用命令模板
**必须使用以下命令格式**（通过 WSL bash 调用 conda run）：

```powershell
# === Score 模式：评估 WT 序列适配度 ===
wsl -e bash -c "source ~/miniconda3/etc/profile.d/conda.sh && conda run -n ligandmpnn python /mnt/e/work_project/01_example/scripts/ligandmpnn/run_score.py --pdb /mnt/e/work_project/01_example/02_structure_analysis/AF3_MDH.pdb --out /mnt/e/work_project/01_example/05_ligandmpnn_design/01_wt_score/"

# === Design 模式：固定高保守区，设计低保守区 ===
wsl -e bash -c "source ~/miniconda3/etc/profile.d/conda.sh && conda run -n ligandmpnn python /mnt/e/work_project/01_example/scripts/ligandmpnn/run_design.py --pdb /mnt/e/work_project/01_example/02_structure_analysis/AF3_MDH.pdb --fixed_positions '1,2,3,...' --design_positions '74,75,76,171,172,173,174,175,176,177,201,202,203,205,206,207,208,210,211,212,220,221,222' --num_sequences 500 --out /mnt/e/work_project/01_example/05_ligandmpnn_design/02_design_output/"
```

### 设计区域定义（基于 ConSurf 分析结果）
根据 `01_sequence_analysis` 的结论，推荐的固定/可设计残基：

**固定残基**（不可突变）：所有 COLOR≥8 的 117 个残基（见 `highly_conserved_residues.csv`）

**可设计区域**（优先靶点）：
| 优先级 | 位置区间 | 序列 | 平均 COLOR |
|--------|---------|------|-----------|
| 最高 | 201-203 | KLQ | 1.0 |
| 最高 | 205-208 | KEVG | 1.5 |
| 最高 | 210-212 | YEA | 2.3 |
| 高 | 74-76 | EEI | 2.3 |
| 高 | 171-177 | LGVTADD | 2.7 |
| 中 | 220-222 | KGE | 2.3 |
| 中 | 262-266 | PEGEF | 3.4 |

**注意**: LigandMPNN 使用链中残基编号（从 1 开始连续编号），需确保输入 PDB 的残基编号与序列编号对齐。

## 输入文件要求
- PDB 结构必须包含蛋白质和配体的原子坐标
- 配体需在 PDB 中以 HETATM 记录存在
- 链 ID、残基编号需与固定/可设计列表一致

## 常见问题
- **Q**: `conda: command not found`？
  - **A**: 必须在 WSL 命令中先 `source ~/miniconda3/etc/profile.d/conda.sh`
- **Q**: LigandMPNN 报内存不足？
  - **A**: 减小 `--num_sequences` 参数，或增加 WSL 可用内存（`.wslconfig` 中设置）
- **Q**: 残基编号不对应？
  - **A**: 用 `preprocess_mdh.py` 输出的 PDB 确保从 1 连续编号
