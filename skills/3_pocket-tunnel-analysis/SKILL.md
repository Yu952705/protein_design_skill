# pocket-tunnel-analysis Skill

## 职责范围
- **fpocket**: 蛋白质口袋/空腔检测与体积量化，输出各亚位点容积数据
- **CAVER 3.0 (PyMOL Plugin)**: 隧道/通道分析（瓶颈半径、长度、曲率、吞吐量）
- 结果解析、可视化与汇总报告生成

## 依赖环境

| 工具 | 环境 | 安装方式 |
|------|------|---------|
| fpocket | WSL | `conda install -c conda-forge fpocket` (需新装) |
| CAVER 3.0 | Windows PyMOL | 使用 PyMOL CAVER Plugin (无需独立安装) |
| 结果报告生成 | Windows Python 3.10 | fpdf2 + 中文字体 |

## 关联脚本
| 脚本 | 路径 |
|------|------|
| CAVER 报告生成 | `E:\work_project\scripts\pocket_tunnel\generate_report.py` |
| CAVER 输出参考 | `E:\work_project\scripts\pocket_tunnel\summary.txt` |

## 典型使用场景

### 场景1：fpocket 口袋检测
```powershell
# 在 WSL 中运行
wsl -e bash -c "source ~/miniconda3/etc/profile.d/conda.sh && conda run -n base fpocket -f /mnt/e/work_project/01_example/02_structure_analysis/AF3_MDH.pdb"
```
输出：`AF3_MDH_out/` 目录（各口袋 PDB + 体积数据）

### 场景2：CAVER 隧道分析（PyMOL Plugin）
在 PyMOL 中加载 PDB 后：
1. `Plugin → CAVER 3.0`
2. 设置起点（催化残基附近）和探针半径
3. 运行分析
4. 导出 `summary.txt`、`bottlenecks.csv` 等结果

### 场景3：生成 CAVER 分析 PDF 报告
```powershell
D:\python3.10\python.exe E:\work_project\scripts\pocket_tunnel\generate_report.py
```
输入：CAVER 输出目录
输出：`CAVER_MDH_分析报告.pdf`

## 本项目的已知结果
- AF3_MDH 单帧 CAVER 分析：1 个隧道簇，瓶颈半径 2.17 Å，吞吐量 0.948
- 数据位于：`E:\opencode\2026-07-25\19-16\caver_output_2\caver_output_2\`

## 常见问题
- **Q**: fpocket 未安装？
  - **A**: WSL 中 `conda install -c conda-forge fpocket`（注意：fpocket 可能需要特定编译器，如遇问题尝试 `sudo apt install fpocket`）
- **Q**: CAVER PyMOL Plugin 不可用？
  - **A**: 从 https://caver.cz 下载对应 PyMOL 版本的 plugin zip，解压到 PyMOL plugin 目录
