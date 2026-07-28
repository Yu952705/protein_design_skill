# Codex Skills Lab

这个仓库用于给课题组共享 Codex skills。安装脚本会把 `skills/` 下面的技能复制到本机的 `~/.codex/skills`，安装后重启 Codex 即可重新加载。

## 一键安装

仓库上传到 GitHub 后，把下面命令里的 `YOUR_GITHUB_ACCOUNT/codex-skills-lab` 替换成真实仓库名。

Windows PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/YOUR_GITHUB_ACCOUNT/codex-skills-lab/main/bootstrap.ps1 | iex; Install-CodexSkillsFromGitHub -Repo YOUR_GITHUB_ACCOUNT/codex-skills-lab -Force"
```

macOS / Linux / WSL:

```bash
CODEX_SKILLS_REPO=YOUR_GITHUB_ACCOUNT/codex-skills-lab bash -c "$(curl -fsSL https://raw.githubusercontent.com/YOUR_GITHUB_ACCOUNT/codex-skills-lab/main/bootstrap.sh)"
```

## 手动安装

```bash
git clone https://github.com/YOUR_GITHUB_ACCOUNT/codex-skills-lab.git
cd codex-skills-lab
bash ./install.sh --force
```

Windows 也可以在仓库目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Force
```

## 只安装某几个技能

PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Skills literature-search,pyrosetta-enzyme -Force
```

Bash:

```bash
bash ./install.sh --skill literature-search --skill pyrosetta-enzyme --force
```

## 当前包含的 skills

- `0_paper-writing`
- `1_consurf-analysis`
- `2_structure-prep`
- `3_pocket-tunnel-analysis`
- `4_molecular-docking`
- `5_dlkcat-prediction`
- `6_ligandmpnn-design`
- `7_pyrosetta-enzyme`
- `8_literature-search`
- `9_math-modeling`
- `10_metal-protein-md`
- `dlkcat-inference`
- `literature-search`
- `math-modeling`
- `metal-protein-md`
- `paper-writing`
- `pyrosetta-enzyme`

## 维护方式

1. 在本机更新 `~/.codex/skills` 里的技能。
2. 把更新后的技能同步到本仓库的 `skills/` 目录。
3. 提交并推送到 GitHub。
4. 课题组成员重新运行一键安装命令即可更新。

默认不包含 `.system` 系统技能、`__pycache__` 和 `.pyc` 缓存文件。公开发布前建议补充合适的 LICENSE；课题组内部私有复用可直接使用。

