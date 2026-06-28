# Sales Data Analysis System

A Python project that loads, cleans, analyzes, and visualizes sales CSV data.

## Features
- Loads any CSV file automatically
- Cleans messy data (currencies, dates, duplicates)
- Detects columns automatically
- Generates charts (histogram, line, bar, pie)
- Exports reports to CSV

## How to Run
```bash
pip install pandas numpy matplotlib
python main.py
```

## Project Structure
```
├── data/           → put your CSV file here
├── output/         → charts and reports saved here
├── main.py         → run this file
├── data_loader.py
├── data_cleaner.py
├── analyzer.py
├── visualizer.py
└── report_generator.py
```
