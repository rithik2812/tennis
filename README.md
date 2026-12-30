# PointIQ 4.0
Open `index.html` (no install). Check the numbers: `node tests.js` and `python3 validate.py`.

- **Forecast:** hybrid of surface Elo, logistic regression and an exact tennis scoring model, with an explanation that adds up to the final number.
- **Historical tournament predictions:** real 128-player Grand Slam draws (Wimbledon 2025 to Roland Garros 2026), with ratings frozen beforehand. These are completed-event backtests, not upcoming tournament forecasts.
- **Match prep:** career statistics from Grand Slam points, 2018-2024.

**Evaluation (2023 to Roland Garros 2026):** men 64.1% accuracy, log loss 0.624 (surface Elo 0.631); women 64.4%, 0.620 (0.625). Ratings update only after a tournament ends.

**Limits:** bundled tournament draws are completed historical events through Roland Garros 2026; no upcoming draw is included. Independent-points scoring model; no injuries or fatigue; point data is older than match data. Not for betting.

**Rebuild:** `pip install pandas numpy scikit-learn`, then `python3 build.py && python3 engine_build.py`.

**Data:** Jeff Sackmann (CC BY-NC-SA 4.0), via github.com/Aneeshers/tennis-sackmann-archive.
