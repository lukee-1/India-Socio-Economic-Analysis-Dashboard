"""
Analysis module for India Socio-Economic Dashboard

Contains statistical analysis functions and trend calculations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class SocioEconomicAnalyzer:
    """Main analysis class for socio-economic data"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.india_data = data[data['country'] == 'India'] if 'country' in data.columns else pd.DataFrame()
        self.world_data = data[data['country'] == 'World Average'] if 'country' in data.columns else pd.DataFrame()
    
    def calculate_growth_rates(self, indicator_code: str, country: str = 'India') -> Dict[str, float]:
        """
        Calculate year-over-year growth rates for an indicator
        """
        country_data = self.data[self.data['country'] == country]
        indicator_data = country_data[country_data['indicator_code'] == indicator_code]
        
        if len(indicator_data) < 2:
            return {'avg_growth': 0, 'latest_growth': 0, 'cagr': 0}
        
        # Sort by year
        indicator_data = indicator_data.sort_values('year')
        values = indicator_data['value'].values
        years = indicator_data['year'].values
        
        # Calculate year-over-year growth rates
        growth_rates = []
        for i in range(1, len(values)):
            if values[i-1] != 0 and not np.isnan(values[i-1]) and not np.isnan(values[i]):
                growth_rate = ((values[i] - values[i-1]) / values[i-1]) * 100
                growth_rates.append(growth_rate)
        
        if not growth_rates:
            return {'avg_growth': 0, 'latest_growth': 0, 'cagr': 0}
        
        # Calculate metrics
        avg_growth = np.mean(growth_rates)
        latest_growth = growth_rates[-1] if growth_rates else 0
        
        # Calculate CAGR (Compound Annual Growth Rate)
        if len(values) >= 2 and values[0] > 0:
            years_span = years[-1] - years[0]
            cagr = ((values[-1] / values[0]) ** (1/years_span) - 1) * 100
        else:
            cagr = 0
        
        return {
            'avg_growth': avg_growth,
            'latest_growth': latest_growth,
            'cagr': cagr,
            'volatility': np.std(growth_rates) if len(growth_rates) > 1 else 0
        }
    
    def compare_with_benchmarks(self, indicator_code: str, year: Optional[int] = None) -> Dict[str, float]:
        """
        Compare India's performance with various benchmarks
        """
        if year is None:
            year = self.data['year'].max()
        
        # Get India's value
        india_data = self.data[(self.data['country'] == 'India') & 
                              (self.data['indicator_code'] == indicator_code) & 
                              (self.data['year'] == year)]
        
        if india_data.empty:
            return {}
        
        india_value = india_data['value'].iloc[0]
        
        # Get benchmark values
        benchmarks = {}
        benchmark_countries = ['World Average', 'United States', 'China', 'Brazil', 'South Africa']
        
        for country in benchmark_countries:
            country_data = self.data[(self.data['country'] == country) & 
                                   (self.data['indicator_code'] == indicator_code) & 
                                   (self.data['year'] == year)]
            
            if not country_data.empty:
                benchmarks[country] = country_data['value'].iloc[0]
        
        # Calculate relative performance
        results = {'india_value': india_value}
        
        for country, value in benchmarks.items():
            if value != 0 and not np.isnan(value):
                results[f'{country.lower().replace(" ", "_")}_ratio'] = india_value / value
                results[f'{country.lower().replace(" ", "_")}_diff_pct'] = ((india_value - value) / value) * 100
        
        return results
    
    def calculate_development_index(self, year: Optional[int] = None) -> Dict[str, float]:
        """
        Calculate a composite development index for India
        """
        if year is None:
            year = self.data['year'].max()
        
        # Key indicators for development index
        indicators = {
            'economic': ['NY.GDP.PCAP.CD'],  # GDP per capita
            'education': ['SE.ADT.LITR.ZS', 'SE.PRM.ENRR'],  # Literacy, primary enrollment
            'health': ['SP.DYN.LE00.IN', 'SP.DYN.IMRT.IN'],  # Life expectancy, infant mortality
            'infrastructure': ['IT.NET.USER.ZS', 'EG.ELC.ACCS.ZS']  # Internet, electricity
        }
        
        india_year_data = self.data[(self.data['country'] == 'India') & (self.data['year'] == year)]
        world_year_data = self.data[(self.data['country'] == 'World Average') & (self.data['year'] == year)]
        
        component_scores = {}
        
        for category, indicator_codes in indicators.items():
            category_scores = []
            
            for indicator_code in indicator_codes:
                india_indicator = india_year_data[india_year_data['indicator_code'] == indicator_code]
                world_indicator = world_year_data[world_year_data['indicator_code'] == indicator_code]
                
                if not india_indicator.empty and not world_indicator.empty:
                    india_value = india_indicator['value'].iloc[0]
                    world_value = world_indicator['value'].iloc[0]
                    
                    if world_value > 0 and not np.isnan(india_value) and not np.isnan(world_value):
                        # Normalize to world average (world average = 1.0)
                        score = india_value / world_value
                        
                        # For indicators where lower is better (infant mortality)
                        if indicator_code == 'SP.DYN.IMRT.IN':
                            score = world_value / india_value if india_value > 0 else 1
                        
                        category_scores.append(score)
            
            if category_scores:
                component_scores[category] = np.mean(category_scores)
        
        # Calculate overall development index
        if component_scores:
            overall_index = np.mean(list(component_scores.values()))
            component_scores['overall'] = overall_index
        else:
            component_scores['overall'] = 0
        
        return component_scores
    
    def identify_turning_points(self, indicator_code: str, country: str = 'India') -> List[Dict]:
        """
        Identify significant turning points in indicator trends
        """
        country_data = self.data[(self.data['country'] == country) & 
                               (self.data['indicator_code'] == indicator_code)]
        
        if len(country_data) < 5:
            return []
        
        # Sort by year
        country_data = country_data.sort_values('year')
        years = country_data['year'].values
        values = country_data['value'].values
        
        turning_points = []
        
        # Calculate moving averages
        window_size = min(3, len(values) // 2)
        if window_size < 2:
            return []
        
        moving_avg = pd.Series(values).rolling(window=window_size, center=True).mean().values
        
        # Find turning points
        for i in range(1, len(moving_avg) - 1):
            if np.isnan(moving_avg[i-1]) or np.isnan(moving_avg[i]) or np.isnan(moving_avg[i+1]):
                continue
            
            # Check for direction change
            prev_trend = moving_avg[i] - moving_avg[i-1]
            next_trend = moving_avg[i+1] - moving_avg[i]
            
            if prev_trend * next_trend < 0:  # Sign change indicates turning point
                turning_points.append({
                    'year': years[i],
                    'value': values[i],
                    'type': 'peak' if prev_trend > 0 else 'valley',
                    'magnitude': abs(prev_trend) + abs(next_trend)
                })
        
        # Sort by magnitude and return top 5
        turning_points.sort(key=lambda x: x['magnitude'], reverse=True)
        return turning_points[:5]
    
    def forecast_indicator(self, indicator_code: str, country: str = 'India', years_ahead: int = 5) -> Dict:
        """
        Simple linear forecast for indicator values
        """
        country_data = self.data[(self.data['country'] == country) & 
                               (self.data['indicator_code'] == indicator_code)]
        
        if len(country_data) < 3:
            return {'forecast': [], 'confidence': 'low'}
        
        # Sort by year and get recent data
        country_data = country_data.sort_values('year')
        recent_data = country_data.tail(10)  # Use last 10 years
        
        years = recent_data['year'].values
        values = recent_data['value'].values
        
        # Remove NaN values
        valid_mask = ~np.isnan(values)
        years_clean = years[valid_mask]
        values_clean = values[valid_mask]
        
        if len(years_clean) < 3:
            return {'forecast': [], 'confidence': 'low'}
        
        # Linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(years_clean, values_clean)
        
        # Generate forecast
        last_year = years_clean[-1]
        forecast_years = range(last_year + 1, last_year + years_ahead + 1)
        forecast_values = [slope * year + intercept for year in forecast_years]
        
        # Calculate confidence based on R-squared
        r_squared = r_value ** 2
        if r_squared > 0.8:
            confidence = 'high'
        elif r_squared > 0.5:
            confidence = 'medium'
        else:
            confidence = 'low'
        
        return {
            'forecast': list(zip(forecast_years, forecast_values)),
            'confidence': confidence,
            'r_squared': r_squared,
            'trend_slope': slope
        }
    
    def generate_summary_statistics(self) -> Dict[str, Dict]:
        """
        Generate comprehensive summary statistics for all indicators
        """
        summary = {}
        
        # Get all unique indicators
        indicators = self.data['indicator_code'].unique()
        
        for indicator in indicators:
            indicator_data = self.data[self.data['indicator_code'] == indicator]
            
            # India-specific stats
            india_indicator = indicator_data[indicator_data['country'] == 'India']
            world_indicator = indicator_data[indicator_data['country'] == 'World Average']
            
            indicator_summary = {
                'name': indicator_data['indicator_name'].iloc[0] if not indicator_data.empty else indicator,
                'india_stats': self._calculate_indicator_stats(india_indicator),
                'world_stats': self._calculate_indicator_stats(world_indicator),
                'growth_rates': self.calculate_growth_rates(indicator),
                'benchmarks': self.compare_with_benchmarks(indicator)
            }
            
            summary[indicator] = indicator_summary
        
        return summary
    
    def _calculate_indicator_stats(self, data: pd.DataFrame) -> Dict:
        """Calculate basic statistics for indicator data"""
        if data.empty:
            return {}
        
        values = data['value'].dropna()
        
        if values.empty:
            return {}
        
        return {
            'mean': values.mean(),
            'median': values.median(),
            'std': values.std(),
            'min': values.min(),
            'max': values.max(),
            'latest': values.iloc[-1] if len(values) > 0 else None,
            'trend': self._calculate_simple_trend(values),
            'data_points': len(values)
        }
    
    def _calculate_simple_trend(self, values: pd.Series) -> str:
        """Determine simple trend direction"""
        if len(values) < 2:
            return 'insufficient_data'
        
        # Compare first half with second half
        mid_point = len(values) // 2
        first_half_avg = values.iloc[:mid_point].mean()
        second_half_avg = values.iloc[mid_point:].mean()
        
        if second_half_avg > first_half_avg * 1.05:
            return 'increasing'
        elif second_half_avg < first_half_avg * 0.95:
            return 'decreasing'
        else:
            return 'stable'
    
    def create_policy_scorecard(self) -> Dict[str, Dict]:
        """
        Create a policy scorecard with recommendations
        """
        scorecard = {}
        
        # Key policy areas and their indicators
        policy_areas = {
            'Economic Growth': ['NY.GDP.PCAP.CD', 'SL.UEM.TOTL.ZS'],
            'Education': ['SE.ADT.LITR.ZS', 'SE.PRM.ENRR', 'SE.SEC.ENRR'],
            'Healthcare': ['SP.DYN.LE00.IN', 'SP.DYN.IMRT.IN', 'SH.XPD.TOTL.GD.ZS'],
            'Infrastructure': ['IT.NET.USER.ZS', 'EG.ELC.ACCS.ZS', 'SP.URB.TOTL.IN.ZS']
        }
        
        for area, indicators in policy_areas.items():
            area_scores = []
            
            for indicator in indicators:
                # Get India vs World comparison
                comparison = self.compare_with_benchmarks(indicator)
                
                if 'world_average_ratio' in comparison:
                    ratio = comparison['world_average_ratio']
                    
                    # Score based on performance (1.0 = world average)
                    if ratio >= 1.2:
                        score = 'excellent'
                    elif ratio >= 1.05:
                        score = 'good'
                    elif ratio >= 0.95:
                        score = 'average'
                    elif ratio >= 0.8:
                        score = 'below_average'
                    else:
                        score = 'poor'
                    
                    area_scores.append({
                        'indicator': indicator,
                        'score': score,
                        'ratio': ratio,
                        'trend': self.calculate_growth_rates(indicator)['avg_growth']
                    })
            
            # Calculate overall area score
            if area_scores:
                score_counts = {}
                for item in area_scores:
                    score_counts[item['score']] = score_counts.get(item['score'], 0) + 1
                
                # Determine overall score
                if score_counts.get('excellent', 0) >= len(area_scores) * 0.6:
                    overall_score = 'excellent'
                elif score_counts.get('good', 0) + score_counts.get('excellent', 0) >= len(area_scores) * 0.6:
                    overall_score = 'good'
                elif score_counts.get('poor', 0) >= len(area_scores) * 0.4:
                    overall_score = 'poor'
                else:
                    overall_score = 'average'
                
                scorecard[area] = {
                    'overall_score': overall_score,
                    'indicators': area_scores,
                    'priority': self._calculate_priority(area, overall_score, area_scores)
                }
        
        return scorecard
    
    def _calculate_priority(self, area: str, overall_score: str, indicators: List[Dict]) -> str:
        """Calculate policy priority based on performance and trends"""
        if overall_score in ['poor', 'below_average']:
            return 'high'
        elif overall_score == 'average':
            # Check if trends are negative
            negative_trends = sum(1 for ind in indicators if ind['trend'] < -2)
            if negative_trends >= len(indicators) * 0.5:
                return 'high'
            else:
                return 'medium'
        else:
            return 'low'
