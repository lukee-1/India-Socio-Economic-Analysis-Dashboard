# India Socio-Economic Analytics Dashboard

A comprehensive, interactive dashboard analyzing India's socio-economic performance over the last 20 years with global comparisons.

## Project Overview

This dashboard provides policymakers, economists, and international development agencies with data-driven insights into India's socio-economic progress across multiple dimensions:

- **GDP and Income Trends**
- **Education Outcomes** 
- **Health Indicators**
- **Global Comparative Analysis**

## Features

- **Interactive Visualizations**: Tableau/Power BI quality dashboards
- **Time Window Analysis**: Rolling comparisons across 20, 15, 10, 5 years and recent data
- **Global Benchmarking**: India vs World comparative analysis
- **Choropleth Maps**: World maps highlighting India's position
- **Policy Recommendations**: Data-driven insights for decision makers

## Data Sources

- World Bank Open Data
- United Nations Statistics
- Government of India Official Statistics
- International Monetary Fund (IMF)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

1. Run the data collection script:
```bash
python data_collection.py
```

2. Launch the dashboard:
```bash
python app.py
```

3. Open http://localhost:8050 in your browser

## Project Structure

```
├── data/
│   ├── raw/                 # Raw downloaded datasets
│   ├── processed/           # Cleaned and processed data
│   └── final/              # Final datasets for dashboard
├── notebooks/
│   ├── data_analysis.ipynb # Analysis notebooks
│   └── visualization.ipynb # Visualization exploration
├── assets/
│   ├── css/               # Custom styles
│   └── js/                # Custom JavaScript
├── app.py                 # Main dashboard application
├── data_collection.py     # Data collection and processing
├── analysis.py            # Statistical analysis functions
└── utils.py               # Utility functions
```

## Key Indicators Tracked

### Economic Indicators
- GDP (current US$)
- GDP per capita (current US$)
- GNI per capita (current US$)
- Inflation, consumer prices (annual %)
- Unemployment, total (% of total labor force)

### Education Indicators
- School enrollment, primary (% gross)
- School enrollment, secondary (% gross)
- Literacy rate, adult total (% of people ages 15+)
- Government expenditure on education (% of GDP)

### Health Indicators
- Life expectancy at birth (years)
- Infant mortality rate (per 1,000 live births)
- Maternal mortality ratio (per 100,000 live births)
- Health expenditure, total (% of GDP)
- Physicians (per 1,000 people)

## Dashboard Features

- **Time Range Selector**: Analyze specific periods
- **Country/Region Filters**: Compare with specific countries or regions
- **Indicator Selection**: Focus on specific metrics
- **Drill-down Capabilities**: Detailed analysis on demand
- **Animated Transitions**: Smooth year-over-year comparisons
- **Export Functionality**: Download charts and data

## Policy Insights

The dashboard provides actionable insights including:
- Trend analysis and trajectory predictions
- Performance gaps identification
- Best practice benchmarking
- Priority area recommendations

## Technical Stack

- **Backend**: Python with Dash framework
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Dash
- **Mapping**: GeoPandas, Folium
- **Analysis**: Scikit-learn

## Contributing

This project is designed for policy analysis and academic research. Contributions for additional indicators, improved visualizations, or enhanced analytical capabilities are welcome.

## License

This project is open source and available for educational and research purposes.
