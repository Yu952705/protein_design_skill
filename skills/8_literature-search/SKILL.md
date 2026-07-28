---
name: literature-search
description: Use ONLY when user asks to search literature, find papers, query biological/biomedical databases (PubMed, bioRxiv, Europe PMC), or retrieve publication metadata. Handles searching by keywords, authors, DOI, PMID. Use for 文献检索, 查找论文, 生物文献, PubMed, 知网, 文献搜索 and related requests.
---

# Literature Search Skill

Search biological and biomedical literature databases using public APIs.

## Quick Start

```powershell
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "keywords" [options]
```

## Supported Databases (Free)

| Database     | Rate Limit        | Best For             |
| ------------ | ----------------- | -------------------- |
| PubMed       | 3 req/s (no key)  | Biomedical (global)  |
| Europe PMC   | Unlimited         | Biomedical (works from China without VPN) |
| bioRxiv      | Unlimited         | Biology preprints    |
| medRxiv      | Unlimited         | Medicine preprints   |
| arXiv        | Unlimited         | CS/Physics/Math/Stats|

## Usage

```powershell
# Search PubMed via Europe PMC (best from China)
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "CRISPR gene editing" --db eupmc --max 10

# Search bioRxiv
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "machine learning protein" --db biorxiv --max 5

# Fetch paper by PMID
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "39812345" --db pubmed --id-type pmid

# Search with full text filter
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "Alzheimer" --db eupmc --fulltext --max 10

# Search by author
& "E:\CondaSpace\envs\opencode\python.exe" ".opencode/skills/literature-search/search.py" "David Baker" --db pubmed --author
```

## Options

| Flag         | Description                                |
| ------------ | ------------------------------------------ |
| `--db`       | pubmed (default), eupmc, biorxiv, medrxiv, arxiv |
| `--max N`    | Max results (default 10)                   |
| `--recent`   | Sort by most recent first                  |
| `--author`   | Search by author name                      |
| `--fulltext` | Europe PMC: open-access only               |
| `--id-type`  | pmid or doi — fetch specific paper         |
| `--email`    | Your email (recommended for NCBI)           |
| `--ncbi-key` | NCBI API key for higher rate limits         |

## Databases Requiring School Credentials

| Database          | What it is                     |
| ----------------- | ------------------------------ |
| 知网 (CNKI)      | Chinese literature database    |
| Web of Science    | Citation index, impact factors |
| Scopus            | Elsevier abstract database     |
| SciFinder         | Chemistry/biochemistry         |
| Embase            | Biomedical, paid               |

These need **university library proxy or VPN** for access. Ask for school credentials if needed.

## NCBI API Key (Optional)

Register at https://account.ncbi.nlm.nih.gov/ for 10 req/s (vs 3 req/s without).

## Downloading PDFs

For open-access papers found via Europe PMC, download PDFs with:

```python
import requests
pdf_url = f"https://europepmc.org/articles/{pmcid}?pdf=render"
r = requests.get(pdf_url, headers={"User-Agent": "Mozilla/5.0"})
with open(f"PMID_{pmid}.pdf", "wb") as f:
    f.write(r.content)
```
