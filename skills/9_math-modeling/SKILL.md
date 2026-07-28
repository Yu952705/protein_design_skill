---
name: math-modeling
description: Use ONLY when user asks to do math modeling, competition modeling (数模, 数学建模, CUMCM, MCM/ICM), build predictive models, perform data analysis for competitions, or run machine learning pipelines (regression, classification, clustering). Handles full workflow: EDA, feature engineering, model training, evaluation, visualization, and paper generation. Use for 数学建模, 数模, 建模, 竞赛, 数据科学 and related requests.
---

# Math Modeling Competition Skill

Complete pipeline for mathematical modeling competitions (CUMCM / MCM-ICM).

## Environment

```powershell
conda activate opencode    # E:\CondaSpace\envs\opencode
```

Required packages: `pandas numpy scikit-learn xgboost matplotlib seaborn fpdf2`

## Full Workflow

### Phase 1: EDA & Visualization
```
Data Loading -> Statistical Summary -> Distribution Plots ->
Temporal Analysis -> Correlation Matrix -> Environmental Factor Analysis
```
Generate 5 standard figures: distribution, temporal patterns, weather factors, correlation heatmap, year comparison.

### Phase 2: Model Training
```
Feature Selection -> Train/Test Split -> Model Training ->
Performance Metrics (RMSE, MAE, R2) -> Cross-Validation
```
Three models for comparison:
- **Linear Regression** — baseline, captures linear relationships
- **Random Forest** — Bagging ensemble, handles non-linearity, low overfitting
- **XGBoost** — Boosting ensemble, state-of-the-art performance

### Phase 3: Model Comparison
```
Metric Comparison Table -> Predicted vs Actual Scatter ->
Residual Distribution -> Feature Importance Ranking ->
Hourly Prediction Accuracy
```
Generate 5 evaluation figures.

### Phase 4: Paper Generation
```
paper_text.json (content) + generate_paper.py (layout) -> PDF
```
See `paper-writing` skill for details.

## Standard Analysis Script Template

```python
# EDA + Modeling + Visualization pipeline
import pandas as pd
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# 1. Load data
df = pd.read_csv("data.csv")

# 2. EDA
fig, ax = plt.subplots()
df["target"].hist(ax=ax)
fig.savefig("figures/distribution.png")

# 3. Feature engineering
features = ["feat1", "feat2", "..."]
X = df[features]
y = df["target"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train models
models = {
    "Linear": LinearRegression(),
    "RF": RandomForestRegressor(n_estimators=100, random_state=42),
    "XGB": XGBRegressor(n_estimators=100, random_state=42),
}
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print(f"{name}: R2={r2_score(y_test, pred):.4f}, RMSE={np.sqrt(mean_squared_error(y_test, pred)):.2f}")

# 5. Feature importance
importance = models["XGB"].feature_importances_
for f, imp in sorted(zip(features, importance), key=lambda x: -x[1]):
    print(f"  {f}: {imp:.4f}")
```

## Common Model Hyperparameters

| Model | Key Parameters | Tuning Range |
|-------|---------------|-------------|
| RandomForest | n_estimators=100, max_depth=15 | max_depth: 5-30 |
| XGBoost | n_estimators=100, max_depth=6, lr=0.1 | lr: 0.01-0.3, max_depth: 3-10 |
| Linear | (none) | - |

## Evaluation Metrics

- **RMSE**: Root Mean Squared Error — in original units, penalizes large errors
- **MAE**: Mean Absolute Error — robust to outliers
- **R²**: Coefficient of Determination — proportion of variance explained (0 to 1)

## Typical Workflow Timings

| Task | Estimated Time |
|------|:---:|
| Data loading + EDA + 5 figures | ~30 sec |
| Model training (3 models) | ~10 sec |
| Evaluation + 5 figures | ~20 sec |
| PDF generation (18 pages) | ~15 sec |
| **Total** | **~75 sec** |

## Figure Checklist

- [ ] fig1 — Distribution histogram (raw + log)
- [ ] fig2 — Temporal patterns (season/month/hour/weekday)
- [ ] fig3 — Weather/environmental factors
- [ ] fig4 — Correlation heatmap
- [ ] fig5 — Year-over-year comparison
- [ ] fig6 — Model RMSE/R2 bar chart
- [ ] fig7 — Predicted vs Actual scatter
- [ ] fig8 — Residual distribution
- [ ] fig9 — Feature importance
- [ ] fig10 — Hourly prediction accuracy

## Tips

1. **Always use random_state=42** for reproducibility
2. **Start with EDA** — understand the data before modeling
3. **Compare at least 3 models** — shows depth of analysis
4. **Include feature importance** — judges love interpretability
5. **Cross-validation is essential** — proves model generalizes
6. **Figures > Tables** — visual results are more impactful
7. **Set matplotlib backend to Agg** — avoids GUI dependency issues on servers
