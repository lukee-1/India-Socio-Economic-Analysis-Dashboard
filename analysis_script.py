"""
India Socio-Economic Data Analysis Script

A comprehensive analysis script for India's socio-economic performance
over the last 20 years with global comparisons.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime

# Set style
plt.style.use('default')
sns.set_palette("husl")

def load_data():
    """Load all datasets"""
    print("Loading datasets...")
    
    data_files = {
        'cleaned': 'data/processed/world_bank_cleaned.csv',
        'time_windows': 'data/final/time_windows_data.csv',
        'india_comparison': 'data/final/india_comparison_data.csv',
        'country_metadata': 'data/raw/country_metadata.csv'
    }
    
    datasets = {}
    for name, file_path in data_files.items():
        if os.path.exists(file_path):
            datasets[name] = pd.read_csv(file_path)
            print(f"✓ Loaded {name}: {datasets[name].shape}")
        else:
            print(f"✗ Warning: {file_path} not found")
    
    return datasets

def data_overview(df):
    """Provide data overview and quality check"""
    print("\n" + "="*60)
    print("DATA OVERVIEW")
    print("="*60)
    
    print(f"Total records: {len(df):,}")
    print(f"Countries: {df['country'].nunique()}")
    print(f"Indicators: {df['indicator_code'].nunique()}")
    print(f"Year range: {df['year'].min()} - {df['year'].max()}")
    print(f"Missing values: {df.isnull().sum().sum()}")
    
    print("\nCountries covered:")
    countries = df['country'].unique()
    for country in sorted(countries):
        count = df[df['country'] == country]['indicator_code'].nunique()
        print(f"  {country}: {count} indicators")
    
    print("\nIndicators tracked:")
    indicators = df.groupby('indicator_code')['indicator_name'].first()
    for code, name in indicators.items():
        print(f"  {code}: {name}")

def india_performance_analysis(df):
    """Analyze India's performance across all indicators"""
    print("\n" + "="*60)
    print("INDIA PERFORMANCE ANALYSIS")
    print("="*60)
    
    # Extract India and World data
    india_data = df[df['country'] == 'India'].copy()
    world_data = df[df['country'] == 'World Average'].copy()
    
    print(f"India records: {len(india_data)}")
    print(f"World records: {len(world_data)}")
    
    # Get latest values for comparison
    latest_india = india_data.loc[india_data.groupby('indicator_code')['year'].idxmax()]
    latest_world = world_data.loc[world_data.groupby('indicator_code')['year'].idxmax()]
    
    # Create comparison table
    comparison_table = latest_india[['indicator_code', 'indicator_name', 'year', 'value']].copy()
    comparison_table = comparison_table.merge(
        latest_world[['indicator_code', 'value']],
        on='indicator_code',
        suffixes=('_india', '_world')
    )
    
    # Calculate performance ratios
    comparison_table['performance_ratio'] = comparison_table['value_india'] / comparison_table['value_world']
    comparison_table['performance_pct'] = (comparison_table['performance_ratio'] - 1) * 100
    
    print("\nIndia vs World Average Performance:")
    print("-" * 50)
    
    for _, row in comparison_table.iterrows():
        indicator = row['indicator_name']
        india_val = row['value_india']
        world_val = row['value_world']
        performance = row['performance_pct']
        
        # Determine performance rating
        if performance >= 20:
            rating = "Excellent"
        elif performance >= 5:
            rating = "Good"
        elif performance >= -5:
            rating = "Average"
        elif performance >= -20:
            rating = "Below Average"
        else:
            rating = "Poor"
        
        print(f"{indicator}")
        print(f"  India: {india_val:.2f} | World: {world_val:.2f} | Performance: {performance:+.1f}% ({rating})")
        print()
    
    return comparison_table

def growth_analysis(df):
    """Calculate and analyze growth rates for India"""
    print("\n" + "="*60)
    print("GROWTH ANALYSIS (INDIA)")
    print("="*60)
    
    india_data = df[df['country'] == 'India'].copy()
    
    def calculate_growth_metrics(indicator_code):
        indicator_data = india_data[india_data['indicator_code'] == indicator_code].sort_values('year')
        
        if len(indicator_data) < 2:
            return None
        
        values = indicator_data['value'].values
        years = indicator_data['year'].values
        
        # Calculate year-over-year growth rates
        growth_rates = []
        for i in range(1, len(values)):
            if values[i-1] != 0:
                growth_rate = ((values[i] - values[i-1]) / values[i-1]) * 100
                growth_rates.append(growth_rate)
        
        if not growth_rates:
            return None
        
        # Calculate CAGR
        if values[0] > 0:
            years_span = years[-1] - years[0]
            cagr = ((values[-1] / values[0]) ** (1/years_span) - 1) * 100
        else:
            cagr = 0
        
        return {
            'avg_growth': np.mean(growth_rates),
            'cagr': cagr,
            'volatility': np.std(growth_rates),
            'total_change': ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
        }
    
    # Calculate growth for all indicators
    growth_results = []
    
    for indicator_code in india_data['indicator_code'].unique():
        indicator_name = india_data[india_data['indicator_code'] == indicator_code]['indicator_name'].iloc[0]
        growth_metrics = calculate_growth_metrics(indicator_code)
        
        if growth_metrics:
            growth_results.append({
                'indicator': indicator_name,
                'cagr': growth_metrics['cagr'],
                'avg_growth': growth_metrics['avg_growth'],
                'total_change': growth_metrics['total_change'],
                'volatility': growth_metrics['volatility']
            })
    
    # Display results
    print("Growth Metrics (20-year period):")
    print("-" * 50)
    
    for result in growth_results:
        print(f"{result['indicator']}")
        print(f"  CAGR: {result['cagr']:+.2f}% | Avg Growth: {result['avg_growth']:+.2f}%")
        print(f"  Total Change: {result['total_change']:+.1f}% | Volatility: {result['volatility']:.2f}")
        print()
    
    # Find best and worst performers
    if growth_results:
        best_performer = max(growth_results, key=lambda x: x['cagr'])
        worst_performer = min(growth_results, key=lambda x: x['cagr'])
        
        print(f"Best Performer: {best_performer['indicator']} (CAGR: {best_performer['cagr']:+.2f}%)")
        print(f"Worst Performer: {worst_performer['indicator']} (CAGR: {worst_performer['cagr']:+.2f}%)")
    
    return growth_results

def comparative_analysis(df):
    """Compare India with other major economies"""
    print("\n" + "="*60)
    print("COMPARATIVE ANALYSIS WITH MAJOR ECONOMIES")
    print("="*60)
    
    comparison_countries = ['India', 'United States', 'China', 'Brazil', 'South Africa', 'World Average']
    
    # Get latest data for all countries
    latest_data = []
    
    for country in comparison_countries:
        country_data = df[df['country'] == country]
        
        for indicator_code in country_data['indicator_code'].unique():
            indicator_country_data = country_data[country_data['indicator_code'] == indicator_code]
            
            if not indicator_country_data.empty:
                latest_record = indicator_country_data.loc[indicator_country_data['year'].idxmax()]
                latest_data.append({
                    'country': country,
                    'indicator_code': indicator_code,
                    'indicator_name': latest_record['indicator_name'],
                    'value': latest_record['value'],
                    'year': latest_record['year']
                })
    
    comparison_df = pd.DataFrame(latest_data)
    
    # Key indicators for comparison
    key_indicators = {
        'NY.GDP.PCAP.CD': 'GDP per capita (US$)',
        'SE.ADT.LITR.ZS': 'Literacy Rate (%)',
        'SP.DYN.LE00.IN': 'Life Expectancy (years)',
        'IT.NET.USER.ZS': 'Internet Users (%)'
    }
    
    print("Performance Rankings:")
    print("-" * 50)
    
    for indicator_code, indicator_name in key_indicators.items():
        indicator_data = comparison_df[comparison_df['indicator_code'] == indicator_code].copy()
        
        if not indicator_data.empty:
            # Sort by value (descending for most indicators, ascending for mortality)
            if 'mortality' in indicator_name.lower():
                indicator_data = indicator_data.sort_values('value', ascending=True)
            else:
                indicator_data = indicator_data.sort_values('value', ascending=False)
            
            indicator_data['rank'] = range(1, len(indicator_data) + 1)
            
            india_rank = indicator_data[indicator_data['country'] == 'India']['rank'].iloc[0]
            india_value = indicator_data[indicator_data['country'] == 'India']['value'].iloc[0]
            
            print(f"\n{indicator_name}:")
            print(f"  India's Rank: {india_rank}/{len(indicator_data)} (Value: {india_value:.2f})")
            
            # Show top 3
            top_3 = indicator_data.head(3)[['country', 'value', 'rank']]
            print("  Top 3:")
            for _, row in top_3.iterrows():
                print(f"    {row['rank']}. {row['country']}: {row['value']:.2f}")

def time_window_analysis(time_windows_df):
    """Analyze performance across different time windows"""
    print("\n" + "="*60)
    print("TIME WINDOW ANALYSIS")
    print("="*60)
    
    if time_windows_df.empty:
        print("No time window data available")
        return
    
    india_time_windows = time_windows_df[time_windows_df['country'] == 'India']
    
    print(f"Time windows analyzed: {india_time_windows['time_window'].unique()}")
    
    # Key indicators for time window analysis
    key_indicators_tw = ['NY.GDP.PCAP.CD', 'SE.ADT.LITR.ZS', 'SP.DYN.LE00.IN', 'IT.NET.USER.ZS']
    
    print("\nProgress across time periods:")
    print("-" * 50)
    
    for indicator_code in key_indicators_tw:
        indicator_tw_data = india_time_windows[india_time_windows['indicator_code'] == indicator_code]
        
        if len(indicator_tw_data) >= 2:
            indicator_name = indicator_tw_data['indicator_name'].iloc[0]
            
            # Order time windows chronologically
            time_order = ['20_years_ago', '15_years_ago', '10_years_ago', '5_years_ago', 'recent']
            indicator_tw_data['time_window'] = pd.Categorical(
                indicator_tw_data['time_window'], 
                categories=time_order, 
                ordered=True
            )
            indicator_tw_data = indicator_tw_data.sort_values('time_window')
            
            print(f"\n{indicator_name}:")
            for _, row in indicator_tw_data.iterrows():
                window_label = row['time_window'].replace('_', ' ').title()
                print(f"  {window_label}: {row['value']:.2f}")
            
            # Calculate improvement
            earliest = indicator_tw_data[indicator_tw_data['time_window'] == '20_years_ago']['value'].iloc[0]
            latest = indicator_tw_data[indicator_tw_data['time_window'] == 'recent']['value'].iloc[0]
            
            if earliest != 0:
                improvement = ((latest - earliest) / earliest) * 100
                print(f"  20-year improvement: {improvement:+.1f}%")

def policy_insights(df):
    """Generate policy insights and recommendations"""
    print("\n" + "="*60)
    print("POLICY INSIGHTS AND RECOMMENDATIONS")
    print("="*60)
    
    # Get latest India and World data
    india_latest = df[df['country'] == 'India'].groupby('indicator_code').apply(
        lambda x: x.loc[x['year'].idxmax()]
    ).reset_index(drop=True)
    
    world_latest = df[df['country'] == 'World Average'].groupby('indicator_code').apply(
        lambda x: x.loc[x['year'].idxmax()]
    ).reset_index(drop=True)
    
    # Performance assessment
    policy_assessment = []
    
    for _, india_row in india_latest.iterrows():
        indicator_code = india_row['indicator_code']
        indicator_name = india_row['indicator_name']
        india_value = india_row['value']
        
        # Find corresponding world value
        world_row = world_latest[world_latest['indicator_code'] == indicator_code]
        
        if not world_row.empty:
            world_value = world_row['value'].iloc[0]
            
            # Calculate performance ratio
            if world_value != 0:
                ratio = india_value / world_value
                
                # For indicators where lower is better
                if 'mortality' in indicator_name.lower() or 'unemployment' in indicator_name.lower():
                    ratio = world_value / india_value if india_value > 0 else 1
                
                # Determine rating
                if ratio >= 1.2:
                    rating = 'Excellent'
                elif ratio >= 1.05:
                    rating = 'Good'
                elif ratio >= 0.95:
                    rating = 'Average'
                elif ratio >= 0.8:
                    rating = 'Below Average'
                else:
                    rating = 'Poor'
                
                # Calculate trend
                indicator_data = df[(df['country'] == 'India') & (df['indicator_code'] == indicator_code)].sort_values('year')
                if len(indicator_data) >= 2:
                    values = indicator_data['value'].values
                    trend = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
                else:
                    trend = 0
                
                policy_assessment.append({
                    'indicator': indicator_name,
                    'rating': rating,
                    'ratio': ratio,
                    'trend': trend
                })
    
    # Sort by performance (worst first)
    policy_assessment.sort(key=lambda x: x['ratio'])
    
    print("Performance Assessment:")
    print("-" * 50)
    
    for item in policy_assessment:
        print(f"{item['indicator']}: {item['rating']} (Trend: {item['trend']:+.1f}%)")
    
    # Identify priority areas
    priority_areas = [item for item in policy_assessment if item['rating'] in ['Poor', 'Below Average']]
    success_areas = [item for item in policy_assessment if item['rating'] in ['Excellent', 'Good']]
    
    print(f"\nPriority Areas for Policy Intervention ({len(priority_areas)}):")
    for item in priority_areas:
        print(f"  • {item['indicator']} - {item['rating']}")
    
    print(f"\nAreas of Success ({len(success_areas)}):")
    for item in success_areas:
        print(f"  • {item['indicator']} - {item['rating']}")
    
    # Strategic recommendations
    print("\nStrategic Recommendations:")
    print("-" * 50)
    print("1. Focus on areas with Below Average/Poor performance through targeted interventions")
    print("2. Maintain momentum in areas with Good/Excellent performance")
    print("3. Address negative trends through comprehensive policy reforms")
    print("4. Continue investments in human capital development (education, health)")
    print("5. Strengthen digital infrastructure and technology adoption")
    print("6. Implement data-driven monitoring and evaluation systems")

def generate_summary_report(df):
    """Generate final summary report"""
    print("\n" + "="*60)
    print("INDIA SOCIO-ECONOMIC PERFORMANCE SUMMARY")
    print("="*60)
    
    print(f"Analysis Period: 2004-2024")
    print(f"Data Sources: World Bank, UN Statistics")
    print(f"Analysis Date: {datetime.now().strftime('%B %d, %Y')}")
    
    # Calculate overall performance metrics
    india_data = df[df['country'] == 'India']
    world_data = df[df['country'] == 'World Average']
    
    # Key achievements
    print("\nKey Achievements:")
    print("-" * 30)
    
    # GDP growth
    gdp_data = india_data[india_data['indicator_code'] == 'NY.GDP.PCAP.CD']
    if not gdp_data.empty:
        gdp_2004 = gdp_data[gdp_data['year'] == 2004]['value'].iloc[0]
        gdp_2024 = gdp_data[gdp_data['year'] == 2024]['value'].iloc[0]
        gdp_growth = ((gdp_2024 - gdp_2004) / gdp_2004) * 100
        print(f"• GDP per capita grew by {gdp_growth:.1f}% over 20 years")
    
    # Education improvement
    literacy_data = india_data[india_data['indicator_code'] == 'SE.ADT.LITR.ZS']
    if not literacy_data.empty:
        literacy_2004 = literacy_data[literacy_data['year'] == 2004]['value'].iloc[0]
        literacy_2024 = literacy_data[literacy_data['year'] == 2024]['value'].iloc[0]
        literacy_improvement = literacy_2024 - literacy_2004
        print(f"• Adult literacy rate improved by {literacy_improvement:.1f} percentage points")
    
    # Health progress
    life_exp_data = india_data[india_data['indicator_code'] == 'SP.DYN.LE00.IN']
    if not life_exp_data.empty:
        le_2004 = life_exp_data[life_exp_data['year'] == 2004]['value'].iloc[0]
        le_2024 = life_exp_data[life_exp_data['year'] == 2024]['value'].iloc[0]
        le_gain = le_2024 - le_2004
        print(f"• Life expectancy increased by {le_gain:.1f} years")
    
    # Digital transformation
    internet_data = india_data[india_data['indicator_code'] == 'IT.NET.USER.ZS']
    if not internet_data.empty:
        internet_2004 = internet_data[internet_data['year'] == 2004]['value'].iloc[0]
        internet_2024 = internet_data[internet_data['year'] == 2024]['value'].iloc[0]
        if internet_2004 > 0:
            internet_growth = (internet_2024 / internet_2004)
            print(f"• Internet penetration grew {internet_growth:.1f}x since 2004")
    
    print("\nAnalysis completed successfully!")

def main():
    """Main analysis function"""
    print("India Socio-Economic Data Analysis")
    print("=" * 60)
    
    # Load data
    datasets = load_data()
    
    if 'cleaned' not in datasets:
        print("Error: No data available. Please run data collection first.")
        return
    
    df = datasets['cleaned']
    
    # Run analysis
    data_overview(df)
    comparison_table = india_performance_analysis(df)
    growth_results = growth_analysis(df)
    comparative_analysis(df)
    
    if 'time_windows' in datasets:
        time_window_analysis(datasets['time_windows'])
    
    policy_insights(df)
    generate_summary_report(df)
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)

if __name__ == "__main__":
    main()
