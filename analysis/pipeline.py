import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
from io import BytesIO
import os

# Ensure output folders exist
os.makedirs('outputs/static', exist_ok=True)
os.makedirs('outputs/animations', exist_ok=True)

class ClimateAnalysisPipeline:
    def __init__(self, data_path='data/greenhouse_climate.csv'):
        self.data_path = data_path
        self.df = None
        self.cleaned_df = None
        self.stats = {}
        self.groups = {}

    # STAGE 1: Load
    def load_data(self):
        try:
            self.df = pd.read_csv(self.data_path)
            required = ['timestamp', 'sensor_id', 'temperature_c', 'humidity_rh']
            missing = [c for c in required if c not in self.df.columns]
            if missing:
                raise ValueError(f"Missing columns: {missing}")
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], errors='coerce')
            return True, "Data loaded successfully"
        except Exception as e:
            return False, f"Load error: {str(e)}"

    # STAGE 2 & 3: Filter
    def apply_filter(self):
        # Group A: Sensors 1-3 (Enclosed), Group B: Sensors 4-6 (Ventilated)
        self.df['group'] = np.where(self.df['sensor_id'].between(1, 3), 'Enclosed', 'Ventilated')
        self.groups['Enclosed'] = self.df[self.df['group'] == 'Enclosed'].copy()
        self.groups['Ventilated'] = self.df[self.df['group'] == 'Ventilated'].copy()
        return f"Filter applied. Enclosed: {len(self.groups['Enclosed'])}, Ventilated: {len(self.groups['Ventilated'])} records"

    # STAGE 4: Clean
    def clean_data(self):
        initial_count = len(self.df)
        # Handle missing values
        self.cleaned_df = self.df.dropna(subset=['temperature_c', 'humidity_rh'])
        # Remove duplicates
        self.cleaned_df = self.cleaned_df.drop_duplicates()
        # IQR outlier detection for temperature
        Q1 = self.cleaned_df['temperature_c'].quantile(0.25)
        Q3 = self.cleaned_df['temperature_c'].quantile(0.75)
        IQR = Q3 - Q1
        outliers = self.cleaned_df[(self.cleaned_df['temperature_c'] < Q1-1.5*IQR) | 
                                   (self.cleaned_df['temperature_c'] > Q3+1.5*IQR)]
        self.cleaned_df = self.cleaned_df[(self.cleaned_df['temperature_c'] >= Q1-1.5*IQR) &
                                          (self.cleaned_df['temperature_c'] <= Q3+1.5*IQR)]
        summary = {
            'initial': initial_count,
            'missing_dropped': initial_count - len(self.cleaned_df) - len(outliers),
            'outliers_flagged': len(outliers),
            'final': len(self.cleaned_df)
        }
        return summary

    # STAGE 5: Analyze
    def compute_statistics(self):
        results = {}
        for name, gdf in [('Enclosed', self.cleaned_df[self.cleaned_df['group']=='Enclosed']),
                          ('Ventilated', self.cleaned_df[self.cleaned_df['group']=='Ventilated'])]:
            results[name] = {
                'count': len(gdf),
                'temp_mean': np.mean(gdf['temperature_c']),
                'temp_median': np.median(gdf['temperature_c']),
                'temp_std': np.std(gdf['temperature_c'], ddof=1),
                'temp_var': np.var(gdf['temperature_c'], ddof=1),
                'humidity_mean': np.mean(gdf['humidity_rh']),
                'humidity_std': np.std(gdf['humidity_rh'], ddof=1)
            }
        # Correlation
        corr = np.corrcoef(self.cleaned_df['temperature_c'], self.cleaned_df['humidity_rh'])[0,1]
        self.stats = {'group_stats': results, 'temp_hum_correlation': corr}
        return self.stats

    # STAGE 6: Visualize — 3 Static Graphs
    def generate_static_plots(self):
        # 1: Temperature Distribution — Histogram
        plt.figure(figsize=(8, 5))
        for label, color in [('Enclosed', '#e74c3c'), ('Ventilated', '#3498db')]:
            subset = self.cleaned_df[self.cleaned_df['group']==label]['temperature_c']
            plt.hist(subset, bins=30, alpha=0.5, label=label, color=color)
        plt.title('Temperature Distribution by Zone', fontsize=14)
        plt.xlabel('Temperature (°C)')
        plt.ylabel('Frequency')
        plt.legend()
        plt.tight_layout()
        plt.savefig('outputs/static/1_temperature_distribution.png', dpi=150)
        plt.close()

                # 2: Humidity Boxplot by Group
        plt.figure(figsize=(6, 5))
        box_data = [
            self.cleaned_df[self.cleaned_df['group']=='Enclosed']['humidity_rh'].dropna(),
            self.cleaned_df[self.cleaned_df['group']=='Ventilated']['humidity_rh'].dropna()
        ]
        bp = plt.boxplot(box_data, patch_artist=True)
        plt.xticks([1, 2], ['Enclosed', 'Ventilated'])
        for box in bp['boxes']:
            box.set(facecolor='#a8d8ea')
        plt.title('Relative Humidity Comparison', fontsize=14)
        plt.ylabel('Relative Humidity (%)')
        plt.tight_layout()
        plt.savefig('outputs/static/2_humidity_boxplot.png', dpi=150)
        plt.close()

        # 3: Temp vs Humidity Scatter with Correlation
        plt.figure(figsize=(7, 5))
        for label, color in [('Enclosed', '#e74c3c'), ('Ventilated', '#3498db')]:
            sdf = self.cleaned_df[self.cleaned_df['group']==label]
            plt.scatter(sdf['temperature_c'], sdf['humidity_rh'], alpha=0.4, label=label, color=color)
        plt.xlabel('Temperature (°C)')
        plt.ylabel('Relative Humidity (%)')
        plt.title('Temperature vs. Humidity by Zone', fontsize=14)
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig('outputs/static/3_temp_humidity_scatter.png', dpi=150)
        plt.close()
        return "3 static graphs generated"

        # STAGE 6b: 2 Data Animations
    def generate_animations(self):
        # Ensure hour column exists
        self.cleaned_df['hour'] = self.cleaned_df['timestamp'].dt.hour
        
        # Animation 1: Hourly Temperature Profile progression
        fig1 = px.line(
            self.cleaned_df.sort_values('hour'),
            x='hour',
            y='temperature_c',
            color='group',
            title='Temperature Trend Throughout the Day',
            labels={'hour': 'Hour of Day', 'temperature_c': 'Temperature (°C)'},
            animation_frame='hour',
            range_y=[
                self.cleaned_df['temperature_c'].min() - 1,
                self.cleaned_df['temperature_c'].max() + 1
            ]
        )
        pio.write_html(fig1, 'outputs/animations/hourly_temp_trend.html')

        # Animation 2: Cumulative Sensor Reading Comparison
        daily = self.cleaned_df.copy()
        daily['date'] = daily['timestamp'].dt.date
        daily = daily.groupby(['date', 'group'])['temperature_c'].mean().reset_index()
        daily = daily.sort_values('date')
        
        fig2 = px.bar(
            daily,
            x='group',
            y='temperature_c',
            color='group',
            animation_frame='date',
            title='Daily Average Temperature — Enclosed vs Ventilated',
            labels={'temperature_c': 'Average Temperature (°C)'}
        )
        fig2.update_layout(yaxis_range=[
            daily['temperature_c'].min() - 0.5,
            daily['temperature_c'].max() + 0.5
        ])
        pio.write_html(fig2, 'outputs/animations/daily_temp_comparison.html')
        
        return " 2 animations saved to outputs/animations/"