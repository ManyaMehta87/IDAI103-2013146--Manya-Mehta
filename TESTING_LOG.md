# Testing and Tuning Log

Run each of the 10 features in the live app at each setting, then fill in this table.
Score = 1 to 5 for accuracy, style fit and usefulness (average them).
The app also writes every run to `logs/app_log.csv`, so commit a sample of that file as extra evidence.

## 1. Temperature test (top-p 0.95, top-k 40)

| Feature | Temp 0.3 (notes + score) | Temp 0.7 (notes + score) | Temp 0.9 (notes + score) | Best setting |
|---------|--------------------------|--------------------------|--------------------------|--------------|
| 1 Baroque | | | | |
| 2 Mughal | | | | |
| 3 Sculpture | | | | |
| 4 Tapestry | | | | |
| 5 Abstract | | | | |
| 6 Folk wall | | | | |
| 7 Mural | | | | |
| 8 Manuscript | | | | |
| 9 Symbol | | | | |
| 10 Visitor summary | | | | |

## 2. Top-p and Top-k test (temperature 0.7, one feature of your choice)

| Top-p | Top-k | Observation |
|-------|-------|-------------|
| 0.5 | 20 | |
| 0.95 | 40 | |
| 1.0 | 100 | |

## 3. Prompt versions

| Prompt version | Feature | What was wrong | What I changed | Result |
|----------------|---------|----------------|----------------|--------|
| v0 -> v1.0 | | | | |

## 4. Output validation against real sources

| Feature | Claim checked | Source used | Correct? | Action taken |
|---------|---------------|-------------|----------|--------------|
| | | | | |

## 5. Errors found and fixed

| Date | Problem (e.g. empty response, API error) | Fix |
|------|------------------------------------------|-----|
| | | |
