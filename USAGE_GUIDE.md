# Horse Racing Data Processor - Updated Guide

## Directory Structure

```
British/
├── data/                          # Place your CSV files here
│   ├── cards_YYYY-MM-DD.csv
│   ├── OR_report_YYYY-MM-DD.csv
│   ├── Weight_report_YYYY-MM-DD.csv
│   ├── StatAttackjockey.csv
│   ├── StatAttackTrainer.csv
│   ├── StatAttackExtra.csv
│   └── StatAttackStallion.csv
├── env/                           # Python virtual environment
├── process_racing_data.py         # Main script
├── Process_Racing_Data.bat        # One-click runner
└── Racing_Output.xlsx             # Generated output
```

## Daily Usage

1. **Download CSV files** to the `data/` folder
2. **Double-click** `Process_Racing_Data.bat`
3. **Review** `Racing_Output.xlsx` (opens automatically)

## What It Does

1. Loads all 7 CSV files from `data/` folder
2. Syncs horses (removes withdrawn horses)
3. Merges all data
4. Calculates scores:
   - Raw Score (age, wins, trainer/jockey stats, OR vs Weight)
   - Breeding Score (stallion stats)
   - Total Score (Raw + Breeding)
5. Outputs to `Racing_Output.xlsx` in same directory

## Output File

**Racing_Output.xlsx** contains:
- **Daily Runners** tab - Main output with 40 columns and calculated scores
- Source data tabs (Cards, OR Report, Weight Report, etc.)

## OR vs Weight Feature

Now includes automatic OR vs Weight calculation:
- Compares horses in the same race carrying the same weight
- +2 points if OR advantage ≥ 10 lb
- +1 point if OR advantage 5-9 lb
- 0 points if OR advantage 0-4 lb
- -1 point if OR disadvantage

## Scoring Summary

**Raw Score includes:**
- Age (3-6): +1
- Track/Distance/Class/Going Wins
- Trainer strike rates (14-day, 30-day, course)
- Jockey strike rates (14-day, 30-day, course, trainer combo)
- OR vs Weight comparison

**Breeding Score includes:**
- Stallion strike rates (overall, age, distance, track, going, class)

**Total Score = Raw Score + Breeding Score**

Higher scores = Better betting prospects
