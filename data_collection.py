"""
Data Collection Module for India Socio-Economic Dashboard

This module handles collection, cleaning, and integration of data from:
- World Bank Open Data
- United Nations Statistics  
- Government of India Official Statistics
"""

import pandas as pd
import numpy as np
import wbdata
import requests
from datetime import datetime, timedelta
import json
import os
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

class DataCollector:
    """Main class for collecting and processing socio-economic data"""
    
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, 'data')
        self.raw_dir = os.path.join(self.data_dir, 'raw')
        self.processed_dir = os.path.join(self.data_dir, 'processed')
        self.final_dir = os.path.join(self.data_dir, 'final')
        
        # Ensure directories exist
        for dir_path in [self.raw_dir, self.processed_dir, self.final_dir]:
            os.makedirs(dir_path, exist_ok=True)
    
    def get_world_bank_indicators(self) -> pd.DataFrame:
        """
        Collect key socio-economic indicators from World Bank
        Focus on last 20 years (2004-2024) with global coverage
        """
        
        # Key indicators for analysis
        indicators = {
            # Economic indicators
            'NY.GDP.MKTP.CD': 'GDP (current US$)',
            'NY.GDP.PCAP.CD': 'GDP per capita (current US$)',
            'NY.GNP.PCAP.CD': 'GNI per capita (current US$)',
            'FP.CPI.TOTL.ZG': 'Inflation, consumer prices (annual %)',
            'SL.UEM.TOTL.ZS': 'Unemployment, total (% of total labor force)',
            
            # Education indicators
            'SE.SEC.ENRR': 'School enrollment, secondary (% gross)',
            'SE.PRM.ENRR': 'School enrollment, primary (% gross)',
            'SE.ADT.LITR.ZS': 'Literacy rate, adult total (% of people ages 15+)',
            'SE.XPD.TOTL.GD.ZS': 'Government expenditure on education (% of GDP)',
            
            # Health indicators
            'SP.DYN.LE00.IN': 'Life expectancy at birth (years)',
            'SP.DYN.IMRT.IN': 'Infant mortality rate (per 1,000 live births)',
            'SH.STA.MMRT': 'Maternal mortality ratio (per 100,000 live births)',
            'SH.XPD.TOTL.GD.ZS': 'Health expenditure, total (% of GDP)',
            'SH.MED.PHYS.ZS': 'Physicians (per 1,000 people)',
            
            # Infrastructure and development
            'SP.URB.TOTL.IN.ZS': 'Urban population (% of total population)',
            'IT.NET.USER.ZS': 'Individuals using the Internet (% of population)',
            'EG.ELC.ACCS.ZS': 'Access to electricity (% of population)',
            'SH.H2O.SAFE.ZS': 'Improved water source (% of population with access)',
        }
        
        # Get data for last 20 years
        end_date = datetime.now()
        start_date = end_date - timedelta(days=20*365)
        
        print("Collecting World Bank data...")
        
        # Collect data for all indicators
        all_data = []
        
        for indicator_code, indicator_name in indicators.items():
            try:
                # Download data
                data_df = wbdata.get_dataframe(
                    {indicator_code: indicator_name},
                    country='all',  # All countries
                    data_date=(start_date.year, end_date.year),
                    convert_date=True,
                    keep_levels=True
                )
                
                # Reset index to make country and date columns
                data_df = data_df.reset_index()
                data_df = data_df.rename(columns={
                    'country': 'country',
                    'date': 'year'
                })
                
                # Add indicator code column
                data_df['indicator_code'] = indicator_code
                data_df['indicator_name'] = indicator_name
                
                all_data.append(data_df)
                print(f"✓ Collected {indicator_name}")
                
            except Exception as e:
                print(f"✗ Error collecting {indicator_name}: {str(e)}")
                continue
        
        # Combine all data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            
            # Save raw data
            raw_file = os.path.join(self.raw_dir, 'world_bank_data.csv')
            combined_df.to_csv(raw_file, index=False)
            print(f"✓ World Bank data saved to {raw_file}")
            
            return combined_df
        else:
            print("✗ No World Bank data collected")
            return pd.DataFrame()
    
    def get_country_metadata(self) -> pd.DataFrame:
        """Get country information and regional classifications"""
        
        try:
            # Get country list from World Bank
            countries = wbdata.get_countries()
            
            # Convert to DataFrame
            country_df = pd.DataFrame(countries)
            
            # Clean and standardize
            country_df = country_df[['id', 'name', 'incomeLevel', 'region', 'lendingType']]
            country_df.columns = ['country_code', 'country_name', 'income_level', 'region', 'lending_type']
            
            # Save metadata
            metadata_file = os.path.join(self.raw_dir, 'country_metadata.csv')
            country_df.to_csv(metadata_file, index=False)
            print(f"✓ Country metadata saved to {metadata_file}")
            
            return country_df
            
        except Exception as e:
            print(f"✗ Error collecting country metadata: {str(e)}")
            return pd.DataFrame()
    
    def clean_world_bank_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize World Bank data"""
        
        print("Cleaning World Bank data...")
        
        # Make a copy
        clean_df = df.copy()
        
        # Convert year to datetime and extract year
        clean_df['year'] = pd.to_datetime(clean_df['year']).dt.year
        
        # Remove rows with missing values in key columns
        clean_df = clean_df.dropna(subset=['country', 'year', 'value'])
        
        # Convert value to numeric, coerce errors to NaN
        clean_df['value'] = pd.to_numeric(clean_df['value'], errors='coerce')
        
        # Remove extreme outliers (more than 5 standard deviations from mean)
        for indicator in clean_df['indicator_code'].unique():
            mask = clean_df['indicator_code'] == indicator
            values = clean_df.loc[mask, 'value']
            
            if len(values) > 0 and not values.isna().all():
                mean_val = values.mean()
                std_val = values.std()
                
                if std_val > 0:
                    # Keep values within 5 standard deviations
                    clean_mask = mask & (clean_df['value'].abs() <= mean_val + 5*std_val)
                    clean_df = clean_df[clean_mask]
        
        # Sort by country, year, and indicator
        clean_df = clean_df.sort_values(['country', 'year', 'indicator_code'])
        
        # Save cleaned data
        cleaned_file = os.path.join(self.processed_dir, 'world_bank_cleaned.csv')
        clean_df.to_csv(cleaned_file, index=False)
        print(f"✓ Cleaned data saved to {cleaned_file}")
        
        return clean_df
    
    def create_time_windows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create rolling time windows for analysis"""
        
        print("Creating time windows...")
        
        # Get current year
        current_year = datetime.now().year
        
        # Define time windows
        time_windows = {
            '20_years_ago': (current_year - 20, current_year - 16),
            '15_years_ago': (current_year - 15, current_year - 11),
            '10_years_ago': (current_year - 10, current_year - 6),
            '5_years_ago': (current_year - 5, current_year - 1),
            'recent': (current_year - 4, current_year)
        }
        
        # Create window labels for each year
        window_df = df.copy()
        window_df['time_window'] = None
        
        for window_name, (start_year, end_year) in time_windows.items():
            mask = (window_df['year'] >= start_year) & (window_df['year'] <= end_year)
            window_df.loc[mask, 'time_window'] = window_name
        
        # Calculate averages for each window
        windowed_data = []
        
        for window_name in time_windows.keys():
            mask = window_df['time_window'] == window_name
            
            if mask.any():
                # Group by country and indicator, calculate mean
                window_avg = window_df[mask].groupby(['country', 'indicator_code', 'indicator_name'])['value'].mean().reset_index()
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
            print("✗ No time window data created")
            return pd.DataFrame()
    
    def create_india_comparison_dataset(self, df: pd.DataFrame, country_metadata: pd.DataFrame) -> pd.DataFrame:
        """Create dataset focused on India vs World comparisons"""
        
        print("Creating India comparison dataset...")
        
        # Filter for India and global aggregates
        india_data = df[df['country'] == 'India'].copy()
        
        # Create global averages by income level and region
        comparison_data = []
        
        # Get income levels and regions from metadata
        income_levels = country_metadata['income_level'].dropna().unique()
        regions = country_metadata['region'].dropna().unique()
        
        # World average
        world_avg = df.groupby(['indicator_code', 'indicator_name', 'year'])['value'].mean().reset_index()
        world_avg['comparison_group'] = 'World'
        world_avg['country'] = 'World Average'
        comparison_data.append(world_avg)
        
        # Income level averages
        for income_level in income_levels:
            if pd.notna(income_level):
                countries_in_group = country_metadata[country_metadata['income_level'] == income_level]['country_code'].tolist()
                group_data = df[df['country'].isin(countries_in_group)]
                
                if not group_data.empty:
                    group_avg = group_data.groupby(['indicator_code', 'indicator_name', 'year'])['value'].mean().reset_index()
                    group_avg['comparison_group'] = 'Income Level'
                    group_avg['country'] = f'{income_level} Average'
                    comparison_data.append(group_avg)
        
        # Regional averages
        for region in regions:
            if pd.notna(region):
                countries_in_group = country_metadata[country_metadata['region'] == region]['country_code'].tolist()
                group_data = df[df['country'].isin(countries_in_group)]
                
                if not group_data.empty:
                    group_avg = group_data.groupby(['indicator_code', 'indicator_name', 'year'])['value'].mean().reset_index()
                    group_avg['comparison_group'] = 'Region'
                    group_avg['country'] = f'{region} Average'
                    comparison_data.append(group_avg)
        
        # Combine all comparison data
        if comparison_data:
            comparison_df = pd.concat(comparison_data, ignore_index=True)
            
            # Add India data
            india_data['comparison_group'] = 'Country'
            final_comparison_df = pd.concat([india_data, comparison_df], ignore_index=True)
            
            # Save comparison data
            comparison_file = os.path.join(self.final_dir, 'india_comparison_data.csv')
            final_comparison_df.to_csv(comparison_file, index=False)
            print(f"✓ India comparison data saved to {comparison_file}")
            
            return final_comparison_df
        else:
            print("✗ No comparison data created")
            return pd.DataFrame()
    
    def run_data_collection(self):
        """Main method to run complete data collection pipeline"""
        
        print("=" * 60)
        print("STARTING DATA COLLECTION PIPELINE")
        print("=" * 60)
        
        # Step 1: Collect World Bank data
        wb_data = self.get_world_bank_indicators()
        
        if wb_data.empty:
            print("✗ Failed to collect World Bank data")
            return
        
        # Step 2: Get country metadata
        country_metadata = self.get_country_metadata()
        
        # Step 3: Clean data
        cleaned_data = self.clean_world_bank_data(wb_data)
        
        # Step 4: Create time windows
        time_windows_data = self.create_time_windows(cleaned_data)
        
        # Step 5: Create India comparison dataset
        if not country_metadata.empty:
            comparison_data = self.create_india_comparison_dataset(cleaned_data, country_metadata)
        
        print("=" * 60)
        print("DATA COLLECTION PIPELINE COMPLETED")
        print("=" * 60)
        
        # Print summary
        print(f"Total records collected: {len(cleaned_data):,}")
        print(f"Countries covered: {cleaned_data['country'].nunique():,}")
        print(f"Indicators collected: {cleaned_data['indicator_code'].nunique():,}")
        print(f"Year range: {cleaned_data['year'].min()} - {cleaned_data['year'].max()}")

if __name__ == "__main__":
    collector = DataCollector()
    collector.run_data_collection()
