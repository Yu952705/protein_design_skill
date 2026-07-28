# consurf-analysis Skill

## 职责范围
解析 ConSurf 服务器保守性分析输出（grades.txt），提取 COLOR 分布、定位 Rossmann 基序、
输出高保守/低保守残基清单，生成可视化图表和中文 PDF 分析报告。

## 依赖环境
- **Windows 原生** Python 3.10 (`D:\python3.10\python.exe`)
- Python 包：matplotlib, numpy（无需额外安装）

## 关联脚本
| 脚本 | 路径 |
|------|------|
| grades.txt 解析 → CSV | `E:\work_project\scripts\consurf\parse_consurf.py` |
| 全分析管线 | `E:\work_project\scripts\consurf\consurf_analysis.py` |
| PDF 报告生成 | `E:\work_project\scripts\consurf\generate_report.py` |

## 典型使用场景

### 场景1：解析 ConSurf grades.txt
```powershell
D:\python3.10\python.exe E:\work_project\scripts\consurf\parse_consurf.py
```
输入：`<任意路径>/P14152_consurf_grades.txt`
输出：`consurf_parsed.csv`（同目录）

### 场景2：全面分析 + 图表
```powershell
D:\python3.10\python.exe E:\work_project\scripts\consurf\consurf_analysis.py
```
输出：
- `figures/color_distribution.png` — COLOR 1-9 柱状图
- `figures/sequence_conservation.png` — 沿序列保守性折线图
- `highly_conserved_residues.csv` — COLOR≥8 残基清单
- `analysis_summary.json` — 完整分析汇总

### 场景3：生成中文 PDF 报告
```powershell
D:\python3.10\python.exe E:\work_project\scripts\consurf\generate_report.py
```
输出：`MDH1_ConSurf分析报告.pdf`

## 输入文件格式
ConSurf grades.txt 标准输出格式（表头 `POS  SEQ  ATOM  SCORE  COLOR  CONFIDENCE INTERVAL  B/E  F/S  MSA DATA  RESIDUE VARIETY`）

## 常见问题
- **Q**: 中文字体显示为方块？
  - **A**: 检查 matplotlib 是否有中文字体。打开 Python 运行：
    ```python
    import matplotlib.font_manager as fm
    print([f.name for f in fm.fontManager.ttflist if 'YaHei' in f.name or 'SimHei' in f.name])
    ```
