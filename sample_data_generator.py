"""
Sample Data Generator for India Socio-Economic Dashboard

Creates realistic sample data when World Bank API is not available
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

class SampleDataGenerator:
    """Generate realistic sample socio-economic data"""
    
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, 'data')
        self.raw_dir = os.path.join(self.data_dir, 'raw')
        self.processed_dir = os.path.join(self.data_dir, 'processed')
        self.final_dir = os.path.join(self.data_dir, 'final')
        
        # Ensure directories exist
        for dir_path in [self.raw_dir, self.processed_dir, self.final_dir]:
            os.makedirs(dir_path, exist_ok=True)
    
    def generate_country_metadata(self) -> pd.DataFrame:
        """Generate country metadata"""
        
        countries = [
            {'country_code': 'IND', 'country_name': 'India', 'income_level': 'Lower middle income', 'region': 'South Asia', 'lending_type': 'IBRD'},
            {'country_code': 'USA', 'country_name': 'United States', 'income_level': 'High income', 'region': 'North America', 'lending_type': 'IBRD'},
            {'country_code': 'CHN', 'country_name': 'China', 'income_level': 'Upper middle income', 'region': 'East Asia & Pacific', 'lending_type': 'IBRD'},
            {'country_code': 'BRA', 'country_name': 'Brazil', 'income_level': 'Upper middle income', 'region': 'Latin America & Caribbean', 'lending_type': 'IBRD'},
            {'country_code': 'ZAF', 'country_name': 'South Africa', 'income_level': 'Upper middle income', 'region': 'Sub-Saharan Africa', 'lending_type': 'IBRD'},
            {'country_code': 'GBR', 'country_name': 'United Kingdom', 'income_level': 'High income', 'region': 'Europe & Central Asia', 'lending_type': 'IBRD'},
            {'country_code': 'DEU', 'country_name': 'Germany', 'income_level': 'High income', 'region': 'Europe & Central Asia', 'lending_type': 'IBRD'},
            {'country_code': 'JPN', 'country_name': 'Japan', 'income_level': 'High income', 'region': 'East Asia & Pacific', 'lending_type': 'IBRD'},
            {'country_code': 'RUS', 'country_name': 'Russia', 'income_level': 'Upper middle income', 'region': 'Europe & Central Asia', 'lending_type': 'IBRD'},
            {'country_code': 'CAN', 'country_name': 'Canada', 'income_level': 'High income', 'region': 'North America', 'lending_type': 'IBRD'},
        ]
        
        country_df = pd.DataFrame(countries)
        
        # Save metadata
        metadata_file = os.path.join(self.raw_dir, 'country_metadata.csv')
        country_df.to_csv(metadata_file, index=False)
        print(f"✓ Country metadata saved to {metadata_file}")
        
        return country_df
    
    def generate_indicator_data(self, country_metadata: pd.DataFrame) -> pd.DataFrame:
        """Generate realistic indicator data for all countries"""
        
        # Define indicators with base values and growth patterns
        indicators = {
            # Economic indicators
            'NY.GDP.MKTP.CD': {
                'name': 'GDP (current US$)',
                'base_values': {
                    'India': 1.2e12,    # $1.2 trillion base in 2004
                    'United States': 12e12,  # $12 trillion base in 2004
                    'China': 2e12,      # $2 trillion base in 2004
                    'Brazil': 0.6e12,   # $600 billion base in 2004
                    'South Africa': 0.3e12,  # $300 billion base in 2004
                    'United Kingdom': 2.5e12,
                    'Germany': 3e12,
                    'Japan': 4.5e12,
                    'Russia': 0.8e12,
                    'Canada': 1.2e12
                },
                'growth_rates': {
                    'India': 0.07,      # 7% annual growth
                    'United States': 0.03,
                    'China': 0.09,
                    'Brazil': 0.04,
                    'South Africa': 0.025,
                    'United Kingdom': 0.02,
                    'Germany': 0.015,
                    'Japan': 0.01,
                    'Russia': 0.035,
                    'Canada': 0.025
                },
                'volatility': 0.15
            },
            'NY.GDP.PCAP.CD': {
                'name': 'GDP per capita (current US$)',
                'base_values': {
                    'India': 1200,
                    'United States': 42000,
                    'China': 1500,
                    'Brazil': 3500,
                    'South Africa': 6500,
                    'United Kingdom': 42000,
                    'Germany': 36000,
                    'Japan': 35000,
                    'Russia': 5500,
                    'Canada': 38000
                },
                'growth_rates': {
                    'India': 0.065,
                    'United States': 0.02,
                    'China': 0.085,
                    'Brazil': 0.03,
                    'South Africa': 0.02,
                    'United Kingdom': 0.015,
                    'Germany': 0.012,
                    'Japan': 0.008,
                    'Russia': 0.03,
                    'Canada': 0.018
                },
                'volatility': 0.12
            },
            'SE.ADT.LITR.ZS': {
                'name': 'Literacy rate, adult total (% of people ages 15+)',
                'base_values': {
                    'India': 61,
                    'United States': 99,
                    'China': 91,
                    'Brazil': 89,
                    'South Africa': 92,
                    'United Kingdom': 99,
                    'Germany': 99,
                    'Japan': 99,
                    'Russia': 99,
                    'Canada': 99
                },
                'growth_rates': {
                    'India': 0.015,  # 1.5% annual improvement
                    'United States': 0.001,
                    'China': 0.008,
                    'Brazil': 0.005,
                    'South Africa': 0.003,
                    'United Kingdom': 0.001,
                    'Germany': 0.001,
                    'Japan': 0.001,
                    'Russia': 0.001,
                    'Canada': 0.001
                },
                'volatility': 0.05,
                'max_value': 100
            },
            'SP.DYN.LE00.IN': {
                'name': 'Life expectancy at birth (years)',
                'base_values': {
                    'India': 62,
                    'United States': 77,
                    'China': 72,
                    'Brazil': 71,
                    'South Africa': 52,
                    'United Kingdom': 78,
                    'Germany': 79,
                    'Japan': 82,
                    'Russia': 65,
                    'Canada': 80
                },
                'growth_rates': {
                    'India': 0.008,  # 0.8% annual improvement
                    'United States': 0.002,
                    'China': 0.01,
                    'Brazil': 0.006,
                    'South Africa': 0.015,  # Recovery from HIV epidemic
                    'United Kingdom': 0.002,
                    'Germany': 0.0015,
                    'Japan': 0.001,
                    'Russia': 0.003,
                    'Canada': 0.002
                },
                'volatility': 0.03
            },
            'SP.DYN.IMRT.IN': {
                'name': 'Infant mortality rate (per 1,000 live births)',
                'base_values': {
                    'India': 68,
                    'United States': 7,
                    'China': 32,
                    'Brazil': 25,
                    'South Africa': 55,
                    'United Kingdom': 5,
                    'Germany': 4,
                    'Japan': 3,
                    'Russia': 12,
                    'Canada': 5
                },
                'growth_rates': {
                    'India': -0.06,  # 6% annual reduction
                    'United States': -0.02,
                    'China': -0.08,
                    'Brazil': -0.07,
                    'South Africa': -0.05,
                    'United Kingdom': -0.015,
                    'Germany': -0.01,
                    'Japan': -0.01,
                    'Russia': -0.04,
                    'Canada': -0.015
                },
                'volatility': 0.15,
                'min_value': 1
            },
            'SE.PRM.ENRR': {
                'name': 'School enrollment, primary (% gross)',
                'base_values': {
                    'India': 93,
                    'United States': 98,
                    'China': 108,
                    'Brazil': 115,
                    'South Africa': 92,
                    'United Kingdom': 99,
                    'Germany': 103,
                    'Japan': 102,
                    'Russia': 97,
                    'Canada': 99
                },
                'growth_rates': {
                    'India': 0.003,
                    'United States': 0.001,
                    'China': 0.002,
                    'Brazil': 0.001,
                    'South Africa': 0.004,
                    'United Kingdom': 0.001,
                    'Germany': 0.001,
                    'Japan': 0.001,
                    'Russia': 0.002,
                    'Canada': 0.001
                },
                'volatility': 0.08,
                'max_value': 150
            },
            'SL.UEM.TOTL.ZS': {
                'name': 'Unemployment, total (% of total labor force)',
                'base_values': {
                    'India': 7.5,
                    'United States': 5.5,
                    'China': 4.2,
                    'Brazil': 8.5,
                    'South Africa': 25.5,
                    'United Kingdom': 4.8,
                    'Germany': 10.5,
                    'Japan': 4.7,
                    'Russia': 7.8,
                    'Canada': 7.2
                },
                'growth_rates': {
                    'India': 0.01,
                    'United States': 0.005,
                    'China': 0.002,
                    'Brazil': 0.008,
                    'South Africa': 0.003,
                    'United Kingdom': 0.004,
                    'Germany': -0.01,
                    'Japan': 0.001,
                    'Russia': 0.006,
                    'Canada': 0.003
                },
                'volatility': 0.25,
                'min_value': 0.5,
                'max_value': 30
            },
            'IT.NET.USER.ZS': {
                'name': 'Individuals using the Internet (% of population)',
                'base_values': {
                    'India': 3.5,
                    'United States': 65,
                    'China': 7.5,
                    'Brazil': 15,
                    'South Africa': 8,
                    'United Kingdom': 60,
                    'Germany': 65,
                    'Japan': 60,
                    'Russia': 20,
                    'Canada': 68
                },
                'growth_rates': {
                    'India': 0.25,  # Rapid internet adoption
                    'United States': 0.08,
                    'China': 0.22,
                    'Brazil': 0.18,
                    'South Africa': 0.20,
                    'United Kingdom': 0.07,
                    'Germany': 0.06,
                    'Japan': 0.05,
                    'Russia': 0.15,
                    'Canada': 0.06
                },
                'volatility': 0.15,
                'max_value': 95
            }
        }
        
        # Generate data for 20 years (2004-2024)
        years = list(range(2004, 2025))
        all_data = []
        
        for indicator_code, indicator_info in indicators.items():
            for country in country_metadata['country_name']:
                base_value = indicator_info['base_values'][country]
                growth_rate = indicator_info['growth_rates'][country]
                volatility = indicator_info['volatility']
                max_value = indicator_info.get('max_value', None)
                min_value = indicator_info.get('min_value', None)
                
                current_value = base_value
                
                for year in years:
                    # Apply growth with random variation
                    random_factor = 1 + np.random.normal(0, volatility)
                    year_growth = growth_rate * random_factor
                    
                    current_value = current_value * (1 + year_growth)
                    
                    # Apply bounds
                    if max_value is not None:
                        current_value = min(current_value, max_value)
                    if min_value is not None:
                        current_value = max(current_value, min_value)
                    
                    # Add some noise for realism
                    noise = np.random.normal(0, current_value * 0.02)
                    final_value = current_value + noise
                    
                    # Apply bounds again after noise
                    if max_value is not None:
                        final_value = min(final_value, max_value)
                    if min_value is not None:
                        final_value = max(final_value, min_value)
                    
                    all_data.append({
                        'country': country,
                        'year': year,
                        'indicator_code': indicator_code,
                        'indicator_name': indicator_info['name'],
                        'value': final_value
                    })
        
        df = pd.DataFrame(all_data)
        
        # Save raw data
        raw_file = os.path.join(self.raw_dir, 'world_bank_data.csv')
        df.to_csv(raw_file, index=False)
        print(f"✓ Sample data saved to {raw_file}")
        
        return df
    
    def create_world_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create world average data"""
        
        world_data = []
        
        for indicator_code in df['indicator_code'].unique():
            indicator_data = df[df['indicator_code'] == indicator_code]
            
            for year in indicator_data['year'].unique():
                year_data = indicator_data[indicator_data['year'] == year]
                
                # Calculate world average (excluding extremes)
                values = year_data['value'].values
                q25, q75 = np.percentile(values, [25, 75])
                iqr = q75 - q25
                
                # Filter outliers (beyond 1.5*IQR)
                filtered_values = values[(values >= q25 - 1.5*iqr) & (values <= q75 + 1.5*iqr)]
                
                world_avg = np.mean(filtered_values) if len(filtered_values) > 0 else np.mean(values)
                
                world_data.append({
                    'country': 'World Average',
                    'year': year,
                    'indicator_code': indicator_code,
                    'indicator_name': year_data['indicator_name'].iloc[0],
                    'value': world_avg
                })
        
        world_df = pd.DataFrame(world_data)
        
        # Combine with original data
        combined_df = pd.concat([df, world_df], ignore_index=True)
        
        return combined_df
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process and clean the data"""
        
        # Sort data
        df = df.sort_values(['country', 'year', 'indicator_code'])
        
        # Remove any remaining NaN values
        df = df.dropna(subset=['value'])
        
        # Save cleaned data
        cleaned_file = os.path.join(self.processed_dir, 'world_bank_cleaned.csv')
        df.to_csv(cleaned_file, index=False)
        print(f"✓ Cleaned data saved to {cleaned_file}")
        
        return df
    
    def create_time_windows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create rolling time windows for analysis"""
        
        current_year = 2024
        
        time_windows = {
            '20_years_ago': (2004, 2008),
            '15_years_ago': (2009, 2013),
            '10_years_ago': (2014, 2018),
            '5_years_ago': (2019, 2023),
            'recent': (2020, 2024)
        }
        
        windowed_data = []
        
        for window_name, (start_year, end_year) in time_windows.items():
            mask = (df['year'] >= start_year) & (df['year'] <= end_year)
            
            if mask.any():
                # Group by country and indicator, calculate mean
                window_avg = df[mask].groupby(['country', 'indicator_code', 'indicator_name'])['value'].mean().reset_index()
                window_avg['time_window'] = window_name
                windowed_data.append(window_avg)
        
        if windowed_data:
            final_window_df = pd.concat(windowed_data, ignore_index=True)
            
            # Save windowed data
            windowed_file = os.path.join(self.final_dir, 'time_windows_data.csv')
            final_window_df.to_csv(windowed_file, index=False)
            print(f"✓ Time windows data saved to {windowed_file}")
            
            return final_window_df
        else:
            return pd.DataFrame()
    
    def create_india_comparison_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create dataset focused on India vs World comparisons"""
        
        # Filter for India and global aggregates
        india_data = df[df['country'] == 'India'].copy()
        
        # Create regional averages
        comparison_data = []
        
        # World average
        world_avg = df[df['country'] == 'World Average'].copy()
        if not world_avg.empty:
            world_avg['comparison_group'] = 'World'
            world_avg['country'] = 'World Average'
            comparison_data.append(world_avg)
        
        # Combine India data
        india_data['comparison_group'] = 'Country'
        final_comparison_df = pd.concat([india_data] + comparison_data, ignore_index=True)
        
        # Save comparison data
        comparison_file = os.path.join(self.final_dir, 'india_comparison_data.csv')
        final_comparison_df.to_csv(comparison_file, index=False)
        print(f"✓ India comparison data saved to {comparison_file}")
        
        return final_comparison_df
    
    def run_sample_data_generation(self):
        """Main method to run complete sample data generation"""
        
        print("=" * 60)
        print("GENERATING SAMPLE DATA FOR DASHBOARD")
        print("=" * 60)
        
        # Step 1: Generate country metadata
        country_metadata = self.generate_country_metadata()
        
        # Step 2: Generate indicator data
        indicator_data = self.generate_indicator_data(country_metadata)
        
        # Step 3: Add world averages
        data_with_world = self.create_world_averages(indicator_data)
        
        # Step 4: Process and clean data
        cleaned_data = self.process_data(data_with_world)
        
        # Step 5: Create time windows
        time_windows_data = self.create_time_windows(cleaned_data)
        
        # Step 6: Create India comparison dataset
        comparison_data = self.create_india_comparison_dataset(cleaned_data)
        
        print("=" * 60)
        print("SAMPLE DATA GENERATION COMPLETED")
        print("=" * 60)
        
        # Print summary
        print(f"Total records generated: {len(cleaned_data):,}")
        print(f"Countries covered: {cleaned_data['country'].nunique():,}")
        print(f"Indicators generated: {cleaned_data['indicator_code'].nunique():,}")
        print(f"Year range: {cleaned_data['year'].min()} - {cleaned_data['year'].max()}")
        
        return cleaned_data

if __name__ == "__main__":
    generator = SampleDataGenerator()
    generator.run_sample_data_generation()
