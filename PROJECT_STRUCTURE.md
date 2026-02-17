# data_scientist_101 Project Structure

```
data_scientist_101/
├── data/                                    # Raw datasets
│   ├── README.md                           # Data directory documentation
│   ├── fear_greed_index.csv               # Bitcoin sentiment data (89 KB)
│   ├── historical_data00.csv              # Trader data part 1 (23 MB)
│   └── historical_data01.csv              # Trader data part 2 (23 MB)
│
├── src/                                    # Source code modules
│   ├── __init__.py                        # Package initialization
│   ├── data_processing.py                 # Data loading and processing utilities
│   └── visualization.py                   # Plotting and visualization functions
│
├── notebooks/                              # Jupyter notebooks
│   └── market_sentiment_analysis.ipynb    # Main analysis notebook
│
├── outputs/                                # Analysis outputs
│   ├── figures/                           # Generated visualizations (8 PNG files, 568 KB)
│   │   ├── sentiment_distribution.png
│   │   ├── pnl_by_sentiment.png
│   │   ├── behavior_by_sentiment.png
│   │   ├── leverage_segment_analysis.png
│   │   ├── frequency_segment_analysis.png
│   │   ├── consistency_segment_analysis.png
│   │   ├── correlation_matrix.png
│   │   └── time_series_analysis.png
│   │
│   └── tables/                            # Summary statistics (3 CSV files, 1.5 KB)
│       ├── sentiment_performance_summary.csv
│       ├── behavior_comparison.csv
│       └── strategy_performance_matrix.csv
│
├── docs/                                   # Documentation
│   ├── INSIGHTS.md                        # Key findings and analysis results
│   ├── project_writeup.md                 # Detailed methodology and write-up
│   └── PROJECT_SUMMARY.md                 # Project delivery summary
│
├── run_analysis.py                        # Standalone execution script
├── requirements.txt                        # Python dependencies
├── README.md                              # Main project documentation
├── QUICKSTART.md                          # Quick start guide
├── LICENSE                                # MIT License
└── .gitignore                            # Git ignore rules

## File Count Summary

- **Python Files**: 4 (.py files + 1 .ipynb)
- **Documentation**: 7 (.md files)
- **Data Files**: 3 CSV input files
- **Output Files**: 8 PNG figures + 3 CSV tables
- **Total Files**: 26

## Size Summary

- **Total Data**: ~46 MB (input CSVs)
- **Total Outputs**: ~570 KB (figures + tables)
- **Total Code**: ~30 KB (Python modules)
- **Project Total**: ~47 MB

## Quick Access

### Run the Analysis
```bash
python run_analysis.py
```

### View Results
- Figures: `outputs/figures/`
- Tables: `outputs/tables/`
- Insights: `docs/INSIGHTS.md`
```
