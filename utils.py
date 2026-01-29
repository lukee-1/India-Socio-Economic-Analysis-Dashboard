"""
Utility functions for the India Socio-Economic Dashboard
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import os

def load_data() -> Dict[str, pd.DataFrame]:
    """
    Load all processed datasets
    Returns dictionary with DataFrames
    """
    data_dir = 'data/final'
    datasets = {}
    
    try:
        # Load time windows data
        time_windows_file = f'{data_dir}/time_windows_data.csv'
        if os.path.exists(time_windows_file):
            datasets['time_windows'] = pd.read_csv(time_windows_file)
        
        # Load India comparison data
        comparison_file = f'{data_dir}/india_comparison_data.csv'
        if os.path.exists(comparison_file):
            datasets['india_comparison'] = pd.read_csv(comparison_file)
        
        # Load cleaned World Bank data
        cleaned_file = f'{data_dir}/world_bank_cleaned.csv'
        if os.path.exists(cleaned_file):
            datasets['cleaned'] = pd.read_csv(cleaned_file)
            
    except Exception as e:
        print(f"Error loading data: {e}")
    
    return datasets

def get_indicator_categories() -> Dict[str, List[str]]:
    """
    Categorize indicators by domain
    """
    return {
        'Economic': [
            'NY.GDP.MKTP.CD',  # GDP
            'NY.GDP.PCAP.CD',  # GDP per capita
            'NY.GNP.PCAP.CD',  # GNI per capita
            'FP.CPI.TOTL.ZG',  # Inflation
            'SL.UEM.TOTL.ZS'   # Unemployment
        ],
        'Education': [
            'SE.SEC.ENRR',     # Secondary enrollment
            'SE.PRM.ENRR',     # Primary enrollment
            'SE.ADT.LITR.ZS',  # Literacy rate
            'SE.XPD.TOTL.GD.ZS'  # Education expenditure
        ],
        'Health': [
            'SP.DYN.LE00.IN',  # Life expectancy
            'SP.DYN.IMRT.IN',  # Infant mortality
            'SH.STA.MMRT',     # Maternal mortality
            'SH.XPD.TOTL.GD.ZS',  # Health expenditure
            'SH.MED.PHYS.ZS'   # Physicians per 1000
        ],
        'Infrastructure': [
            'SP.URB.TOTL.IN.ZS',  # Urban population
            'IT.NET.USER.ZS',     # Internet users
            'EG.ELC.ACCS.ZS',     # Electricity access
            'SH.H2O.SAFE.ZS'      # Water access
        ]
    }

def format_number(value: float, indicator_type: str = 'general') -> str:
    """
    Format numbers for display based on indicator type
    """
    if pd.isna(value):
        return "N/A"
    
    if indicator_type in ['percentage', 'rate']:
        return f"{value:.1f}%"
    elif indicator_type in ['gdp', 'currency']:
        if value >= 1e12:
            return f"${value/1e12:.2f}T"
        elif value >= 1e9:
            return f"${value/1e9:.2f}B"
        elif value >= 1e6:
            return f"${value/1e6:.2f}M"
        else:
            return f"${value:,.0f}"
    elif indicator_type in ['mortality', 'per_1000']:
        return f"{value:.1f}"
    else:
        return f"{value:,.2f}"

def calculate_trend(values: List[float]) -> Dict[str, float]:
    """
    Calculate trend statistics for a series of values
    """
    if len(values) < 2:
        return {'trend': 0, 'change_rate': 0, 'volatility': 0}
    
    # Remove NaN values
    clean_values = [v for v in values if not pd.isna(v)]
    
    if len(clean_values) < 2:
        return {'trend': 0, 'change_rate': 0, 'volatility': 0}
    
    # Calculate trend (slope)
    x = np.arange(len(clean_values))
    trend = np.polyfit(x, clean_values, 1)[0]
    
    # Calculate change rate
    change_rate = (clean_values[-1] - clean_values[0]) / clean_values[0] * 100
    
    # Calculate volatility (standard deviation of changes)
    changes = np.diff(clean_values)
    volatility = np.std(changes) if len(changes) > 0 else 0
    
    return {
        'trend': trend,
        'change_rate': change_rate,
        'volatility': volatility
    }

def get_performance_rating(india_value: float, world_avg: float, higher_is_better: bool = True) -> str:
    """
    Rate India's performance compared to world average
    """
    if pd.isna(india_value) or pd.isna(world_avg) or world_avg == 0:
        return "No Data"
    
    ratio = india_value / world_avg
    
    if higher_is_better:
        if ratio >= 1.2:
            return "Excellent"
        elif ratio >= 1.05:
            return "Good"
        elif ratio >= 0.95:
            return "Average"
        elif ratio >= 0.8:
            return "Below Average"
        else:
            return "Poor"
    else:
        # For indicators where lower is better (mortality, unemployment, etc.)
        if ratio <= 0.8:
            return "Excellent"
        elif ratio <= 0.95:
            return "Good"
        elif ratio <= 1.05:
            return "Average"
        elif ratio <= 1.2:
            return "Below Average"
        else:
            return "Poor"

def create_policy_insights(data: pd.DataFrame) -> List[Dict]:
    """
    Generate policy insights based on data analysis
    """
    insights = []
    
    # Filter for India data
    india_data = data[data['country'] == 'India']
    
    if india_data.empty:
        return insights
    
    # Analyze each indicator
    for indicator in india_data['indicator_code'].unique():
        indicator_data = india_data[india_data['indicator_code'] == indicator]
        
        if len(indicator_data) < 2:
            continue
        
        # Get recent trend
        recent_values = indicator_data.sort_values('year')['value'].tolist()
        trend_stats = calculate_trend(recent_values)
        
        # Get world comparison
        world_data = data[data['country'] == 'World Average']
        world_indicator = world_data[world_data['indicator_code'] == indicator]
        
        if not world_indicator.empty:
            world_avg = world_indicator['value'].mean()
            india_latest = india_data[india_data['year'] == india_data['year'].max()]['value'].iloc[0]
            
            # Determine if higher is better
            higher_is_better = indicator not in ['SP.DYN.IMRT.IN', 'SH.STA.MMRT', 'SL.UEM.TOTL.ZS', 'FP.CPI.TOTL.ZG']
            
            rating = get_performance_rating(india_latest, world_avg, higher_is_better)
            
            insight = {
                'indicator': indicator,
                'indicator_name': indicator_data['indicator_name'].iloc[0],
                'trend': trend_stats['change_rate'],
                'rating': rating,
                'india_value': india_latest,
                'world_avg': world_avg,
                'recommendation': generate_recommendation(indicator, rating, trend_stats['change_rate'])
            }
            
            insights.append(insight)
    
    return insights

def generate_recommendation(indicator: str, rating: str, trend: float) -> str:
    """
    Generate policy recommendations based on performance
    """
    recommendations = {
        'NY.GDP.PCAP.CD': {
            'Poor': 'Accelerate economic reforms, focus on manufacturing and services sector growth',
            'Below Average': 'Implement structural reforms, improve ease of doing business',
            'Average': 'Maintain current policies, focus on inclusive growth',
            'Good': 'Continue growth trajectory, focus on sustainability',
            'Excellent': 'Focus on equitable distribution and quality of growth'
        },
        'SE.ADT.LITR.ZS': {
            'Poor': 'Launch national literacy mission, increase adult education programs',
            'Below Average': 'Strengthen public education system, reduce dropout rates',
            'Average': 'Improve education quality, focus on skill development',
            'Good': 'Enhance higher education, promote research and innovation',
            'Excellent': 'Focus on advanced skills and knowledge economy'
        },
        'SP.DYN.LE00.IN': {
            'Poor': 'Strengthen healthcare infrastructure, increase public health spending',
            'Below Average': 'Expand primary healthcare access, improve sanitation',
            'Average': 'Focus on preventive healthcare, nutrition programs',
            'Good': 'Enhance healthcare quality, address non-communicable diseases',
            'Excellent': 'Focus on advanced healthcare, medical research'
        },
        'SP.DYN.IMRT.IN': {
            'Poor': 'Emergency healthcare intervention, strengthen maternal health services',
            'Below Average': 'Expand immunization programs, improve nutrition',
            'Average': 'Focus on healthcare access, reduce regional disparities',
            'Good': 'Enhance neonatal care, address specific health challenges',
            'Excellent': 'Focus on advanced pediatric care, medical research'
        }
    }
    
    if indicator in recommendations and rating in recommendations[indicator]:
        base_rec = recommendations[indicator][rating]
        
        # Add trend-based modification
        if trend < -5:
            return f"URGENT: {base_rec} - Declining trend requires immediate attention"
        elif trend < -2:
            return f"Priority: {base_rec} - Negative trend needs intervention"
        elif trend > 5:
            return f"Maintain: {base_rec} - Positive trend, continue current approach"
        else:
            return base_rec
    
    # Default recommendation
    if rating in ['Poor', 'Below Average']:
        return "Comprehensive policy review and intervention required"
    elif rating == 'Average':
        return "Continue monitoring, consider targeted improvements"
    else:
        return "Maintain current policies, focus on sustainability"

def export_to_excel(data: Dict[str, pd.DataFrame], filename: str = 'india_dashboard_export.xlsx'):
    """
    Export datasets to Excel file
    """
    try:
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            for sheet_name, df in data.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        print(f"Data exported to {filename}")
    except Exception as e:
        print(f"Error exporting data: {e}")
