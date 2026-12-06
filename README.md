# Greenhouse Climate Analysis — Final Project

## 👤 Student Info
- Name: [Your Name Here]
- Section/Subject: [Your Subject/Grade Level Here]
- Date: December 6, 2026

## 📋 Project Overview
This project analyzes temperature and humidity data from two greenhouse zones — Enclosed vs. Ventilated — to compare their microclimate conditions.

## 📁 What's in This Folder
| File/Folder | Purpose |
|-------------|---------|
| `analysis/pipeline.py` | Data cleaning, statistics, and graph generation code |
| `data/greenhouse_climate.csv` | Raw sensor data (temperature, humidity, timestamps) |
| `static/*.png` | 3 Generated charts/graphs |
| `static/animations/*.html` | 2 Interactive visualizations |
| `templates/` | Website HTML pages |
| `app.py` | Flask web application |
| `config.py`, `models.py`, `forms.py` | Website configuration & database |

## 🛠️ How to Run the Analysis Pipeline
Open your terminal in the `EDS_1953_Viana` folder and run:

```bash
python -c "from analysis.pipeline import ClimateAnalysisPipeline; p = ClimateAnalysisPipeline(); p.load_data(); p.apply_filter(); p.clean_data(); p.compute_statistics(); p.generate_static_plots(); p.generate_animations()"