---
name: pyrosetta-enzyme-engineering
description: >
  在用户涉及酶工程改造、蛋白质突变设计、稳定性优化(ddG计算)、
  饱和突变扫描、丙氨酸扫描热点分析、组合突变库设计、催化位点
  几何约束、底物/配体对接、结构能量可视化等任务时使用此技能。
  所有操作基于 PyRosetta，运行环境在 WSL 的 conda "pyrosetta" 环境中。
  触发场景包括但不限于："帮我突变XX位点"、"做个饱和突变扫描"、
  "看看哪些残基是关键位点"、"画个突变前后能量对比图"、
  "底物能不能结合进去"、"加上催化约束再优化"等。
---

# PyRosetta 酶工程改造技能

## 环境规则（每次执行前必读）

所有 Python 脚本必须通过 `scripts/env_run.sh` 执行，它会自动：
1. 进入 WSL
2. 激活 conda 环境 `pyrosetta`
3. 运行指定的 python 脚本

调用格式：
```bash
bash ~/.config/opencode/skills/pyrosetta-enzyme/scripts/env_run.sh \
     <cli脚本路径> [参数...]
```

绝不要直接用系统python运行任何cli脚本，必须经过 env_run.sh。

## 工作目录约定

除非用户指定，否则所有输出（PDB、PNG、CSV报告）默认保存到
用户当前工作目录下的 `./pyrosetta_out/` 文件夹，脚本会自动创建。

## 能力一览与调用映射

| 用户意图（自然语言示例） | 对应脚本 | 关键参数 |
|---|---|---|
| "把26位突变成色氨酸" | cli_mutate.py | --pdb --mutations "26:TRP" |
| "同时突变26和30位" | cli_mutate.py | --mutations "26:TRP,30:ALA" |
| "对26位做饱和突变" | cli_saturation.py | --pdb --resnum 26 |
| "找出活性口袋周围关键残基" | cli_alascan.py | --pdb --center_res <催化残基> --radius |
| "把这几个候选突变组合测试" | cli_combo.py | --pdb --candidates "15:SER,58:PHE" |
| "加上催化三联体的约束再优化" | cli_constraint.py | --pdb --cst_file |
| "看看底物能不能对接进去" | cli_ligand_dock.py | --pdb --params --pocket_res |
| "给我一份完整能量诊断" | cli_report.py | --pdb |
| "画突变前后能量对比图/结构对比图/Rama图" | cli_plot.py | --wt_pdb --mut_pdb --type |

## 执行原则

1. 用户提到残基位点时，默认使用 **Pose编号**（从1开始连续）；
   如果用户给的是PDB原始编号或链号，先用toolkit里的
   `pdb_to_pose_number()` 转换，不要直接假设两者相同。

2. 任何"突变"操作，默认自动执行完整三步：
   MutateResidue → 局部Repack(默认半径6.0埃) → 侧链Minimize。
   不要跳过repack这一步，否则能量对比没有意义。

3. 涉及"稳定性 vs 催化功能"冲突时，主动询问用户是否已提供
   催化残基位点；如果提供了，自动加载/生成约束后再做设计，
   并在报告中同时展示 ddG 和 约束违反程度(constraint_violation)。

4. 涉及配体/底物时，主动提醒用户：非标准分子需要先生成
   .params 文件（用 molfile_to_params.py），并询问是否已有该文件。

5. 每次操作完成后，主动给出：
   - 数值结果摘要（ddG、约束违反度等）
   - 生成的图片文件路径
   - 一句话解读（比如"该突变使结构更稳定，但主链未见明显扰动"）

6. 如果任务涉及超过20个突变组合或饱和扫描，提醒用户这可能
   需要几分钟计算时间，并建议先在小范围测试。
