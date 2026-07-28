---
name: paper-writing
description: Use ONLY when user asks to write academic papers, generate PDF papers, beautify papers, format papers for competitions (数学建模, CUMCM, MCM/ICM), or create publication-ready documents with embedded figures and tables. Use for 写论文, 生成论文, 美化论文, 学术论文, 建模论文 and related requests.
---

# Paper Writing Skill

Generate and beautify academic papers as PDF with Chinese font support, specifically for math modeling competition papers (CUMCM/MCM-ICM).

## Quick Start

```powershell
conda activate opencode
python generate_paper.py
```

## File Structure

```
project/
├── figures/            # PNG figures (300 DPI)
├── paper_text.json     # Text content (all sections)
├── generate_paper.py   # PDF generation script
└── paper_beautified.pdf
```

## Competition Paper Structure

| Section | Content | Typical Weight |
|---------|---------|:-----:|
| Cover | Title, institution, abstract in bordered box | - |
| 1. Problem Restatement | Background + 3 core questions | 10% |
| 2. Problem Analysis | Methodology, approach design | 10% |
| 3. Model Assumptions | Numbered list | 5% |
| 4. Symbol Description | Table of notations | 5% |
| 5. Data Preprocessing | Cleaning, normalization | - |
| 6. Model Building & Solving | EDA + models + comparison + 10 figs | 40% |
| 7. Model Validation | CV, error analysis, sensitivity | 15% |
| 8. Evaluation & Generalization | Strengths, limits, extensions | 10% |
| 9. References | Numbered list | - |
| 10. Appendix | Code snippets | - |

## Critical Typesetting Rules

These rules were established after fixing common PDF layout problems:

### Rule 1: CJK-Latin Mixed Text Justification

**Problem**: Default justify alignment stretches spaces between Latin words in CJK paragraphs, creating enormous gaps. English phrases like "Capital Bikeshare" get split with the two words pushed to opposite margins.

**Fix**: Use `align="L"` (left-alignment) for ALL body text `multi_cell()` calls. Do NOT use default justify alignment. fpdf2 does not have CJK-aware justification.

```python
# CORRECT:
self.multi_cell(w, 6, t, align="L")

# WRONG (causes gaping whitespace with mixed CJK/Latin):
self.multi_cell(w, 6, t)  # default = justify
```

### Rule 2: No Forced Page Breaks Between Sections

**Problem**: `pdf.add_page()` calls between chapters create half-empty pages (4, 9, 16, 18 in original).

**Fix**: Remove ALL `pdf.add_page()` calls except the cover page. Let content flow naturally. Only add a page break when the remaining space is critically small (e.g., <50mm for references).

```python
# CORRECT — only for cover
add_cover()  # has pdf.add_page() inside

# WRONG — removed from original:
# pdf.add_page()  # after each chapter
# pdf.add_page()  # before section 6
# pdf.add_page()  # before section 7
```

### Rule 3: List Item Formatting

**Problem**: Bullet items with parenthetical numbers "(1) text..." wrapped the number onto a separate line, creating visual fragmentation.

**Fix**: For numbered lists, use a hanging indent pattern with fixed indent width (10mm):

```python
def NumList(self, txt):
    self.rx()
    self.cell(10, 6, "\u25cf")  # bullet
    self.set_x(self.l_margin + 10)
    self.multi_cell(self.tw - 10, 6, txt, align="L")
```

Ensure list items have sufficient text width after the bullet. If text still wraps, reduce bullet indent or increase page width.

### Rule 4: Table Width Must Fit Text Area

**Problem**: Table column widths (35+100+65=200mm) exceeded available text width (170mm), causing right-side overflow.

**Fix**: Auto-scale table columns to fit within `tw` (text width = page width - left margin - right margin):

```python
total_w = sum(cw)
if total_w > self.tw:
    scale = self.tw / total_w
    cw = [w * scale for w in cw]
```

### Rule 5: Unified Spacing Variables

**Problem**: Inconsistent spacing — some figures tightly packed, others with large gaps, due to ad-hoc `self.ln()` calls scattered throughout.

**Fix**: Define spacing constants at module level, use them consistently in ALL methods:

```python
SP_BEFORE_H1   = 4.0   # space before H1 heading
SP_AFTER_H1    = 5.0   # after H1 underline
SP_BEFORE_H2   = 4.0   # before H2
SP_AFTER_H2    = 3.0   # after H2
SP_AFTER_P     = 1.5   # between paragraphs
SP_BEFORE_IMG  = 2.0   # above figure
SP_AFTER_IMG   = 3.5   # after figure caption
SP_BEFORE_TBL  = 2.0   # above table
SP_AFTER_TBL   = 4.0   # after table
SP_AFTER_CODE  = 2.5   # after code block
SP_BEFORE_BULLET = 0.5
SP_AFTER_BULLET  = 0.3
```

Never hardcode `self.ln(N)` with arbitrary values in document-building code.

### Rule 6: Prevent Orphan References

**Problem**: Single reference on an otherwise empty page (page 16).

**Fix**: Before rendering references, check remaining page space. If <50mm, push entire block to next page:

```python
if pdf.get_y() > pdf.h - 50:
    pdf.add_page()
```

## Figure Guidelines

- PNG format, 300 DPI recommended
- Width 150-175mm (centered)
- Numbered captions below: "图N  Caption text"
- Consistent spacing: SP_BEFORE_IMG above, SP_AFTER_IMG below

## JSON Content Format

```json
{
  "running_head": "Short title for page header",
  "title": "Full Paper Title",
  "subtitle": "——Subtitle",
  "abstract": ["paragraph1", "paragraph2"],
  "keywords": "Keywords: term1; term2; term3",
  "s1": "1  Section Title",
  "s1_content": ["paragraph1", "paragraph2"],
  "s3_content": ["(1) assumption one", "(2) assumption two"],
  "s4_headers": ["Symbol", "Meaning", "Unit"],
  "s4_rows": [["var", "meaning", "unit"]],
  "s9_content": ["[1] citation...", "[2] citation..."],
  "s10_code": [{"title": "A. Title", "code": "code block"}],
  "fig1_cap": "Figure 1  Caption"
}
```

## Dependencies

```bash
conda create -n opencode python=3.10 pip
pip install fpdf2  # PDF generation
# matplotlib, seaborn, pandas, numpy for figures
```
