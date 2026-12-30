# 🎾 PointIQ 4.0 — Grand Slam Tennis Analytics & Prediction

**A data-driven tennis analytics platform combining surface-specific Elo ratings, machine learning, and tennis scoring models to analyse players and predict match outcomes.**

[Live Demo](https://tennis-dusky-beta.vercel.app/) · [GitHub Repository](https://github.com/rithik2812/tennis)

---

## Overview

PointIQ is an end-to-end tennis analytics and prediction platform built around historical ATP, WTA, and Grand Slam point-by-point data.

Instead of relying on rankings or a single prediction algorithm, PointIQ combines player-strength ratings, machine learning, and tennis-specific scoring probabilities to produce explainable match forecasts.

The platform also provides player comparisons, match preparation insights, historical Grand Slam tournament backtests, and model evaluation.

## Key Features

### 1. Hybrid Match Prediction
Combines three complementary prediction approaches:

- **Surface-specific Elo:** Estimates player strength while accounting for hard, clay, and grass court performance.
- **Logistic Regression:** Uses historical match and player-performance features to estimate match-winning probabilities.
- **Tennis Scoring Model:** Converts point-winning probabilities into game, set, and match probabilities using tennis scoring rules.

The hybrid model combines these signals into a final probability, with a breakdown showing how the prediction is formed.

### 2. Historical Grand Slam Tournament Forecasts
- Evaluates real 128-player Grand Slam draws.
- Estimates probabilities of reaching each round and winning the title.
- Uses player ratings frozen before each tournament to avoid using results from the event being forecast.
- Includes completed historical events from Wimbledon 2025 through Roland Garros 2026.

These are historical pre-tournament backtests, not forecasts for upcoming tournaments.

### 3. Player Analytics & Match Preparation
Uses Grand Slam point-by-point data from 2018–2024 to provide insights into:

- First-serve and second-serve performance.
- Aces and double faults.
- Serve and return effectiveness.
- Break-point performance.
- Rally-length distributions.
- Player comparisons and tactical insights.

### 4. Model Lab
Provides model evaluation and transparency through:
- Accuracy and log loss comparisons.
- Baseline comparisons against surface Elo.
- Feature importance and model diagnostics.

---

## Model Evaluation

**Evaluation period: 2023 through Roland Garros 2026**

| Tour | Hybrid Accuracy | Hybrid Log Loss | Surface Elo Log Loss |
|---|---:|---:|---:|
| Men's | 64.1% | 0.624 | 0.631 |
| Women's | 64.4% | 0.620 | 0.625 |

The hybrid model achieves lower log loss than the surface Elo baseline on both tours, indicating improved probability estimates over the evaluation period.

Ratings are updated only after a tournament ends, preserving the chronological prediction setup.

---

## Data Sources

PointIQ uses two complementary categories of historical tennis data:

- **ATP/WTA match-level results:** Used for player ratings, historical performance, and match prediction.
- **Grand Slam point-by-point data (2018–2024):** Used for serve, return, rally, and individual-point analysis.

Data attribution: Jeff Sackmann's tennis datasets, distributed under the **CC BY-NC-SA 4.0** license.

Source archive: [Aneeshers/tennis-sackmann-archive](https://github.com/Aneeshers/tennis-sackmann-archive)

---

## Technology Stack

- **Languages:** Python, JavaScript, HTML, CSS
- **Machine Learning:** Scikit-learn, Logistic Regression, Gradient Boosting
- **Data Processing:** Pandas, NumPy
- **Modelling:** Elo Rating Systems, Probability Calibration, Tennis Scoring Models
- **Deployment:** Vercel
- **Version Control:** Git, GitHub

---

## Run Locally

PointIQ is a static web application and can be opened directly without installing dependencies.

1. Clone the repository:

```bash
git clone https://github.com/rithik2812/tennis.git
cd tennis
```

2. Open `index.html` in your browser.

### Run validation checks

```bash
node tests.js
python3 validate.py
```

### Rebuild the data and prediction engine

Install the required Python packages:

```bash
pip install pandas numpy scikit-learn
```

Run:

```bash
python3 build.py
python3 engine_build.py
```

---

## Limitations

- Tournament draws currently cover completed historical events through Roland Garros 2026; no upcoming tournament draw is included.
- The point-level scoring model assumes independent point outcomes.
- Player injuries, fatigue, and other real-time physical conditions are not explicitly modelled.
- Point-by-point data is older than the match-level dataset.
- Predictions are statistical estimates and should not be interpreted as guarantees or betting advice.

---

## Project Goal

PointIQ aims to make professional tennis analytics more accessible and explainable by connecting individual points, player performance, match probabilities, and tournament outcomes in one platform.

**From individual points to Grand Slam predictions — understand the game through data.**
