"""
Executive Summary Generator for India Socio-Economic Dashboard

Generates comprehensive policy briefs and executive summaries
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple
import json

class ExecutiveSummaryGenerator:
    """Generate executive summaries and policy recommendations"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.india_data = data[data['country'] == 'India']
        self.world_data = data[data['country'] == 'World Average']
    
    def generate_executive_summary(self) -> Dict:
        """Generate comprehensive executive summary"""
        
        summary = {
            'title': 'India Socio-Economic Performance: 20-Year Analysis (2004-2024)',
            'date': datetime.now().strftime('%B %d, %Y'),
            'key_findings': self.get_key_findings(),
            'performance_overview': self.get_performance_overview(),
            'trend_analysis': self.get_trend_analysis(),
            'global_positioning': self.get_global_positioning(),
            'policy_priorities': self.get_policy_priorities(),
            'recommendations': self.get_strategic_recommendations(),
            'outlook': self.get_future_outlook()
        }
        
        return summary
    
    def get_key_findings(self) -> List[Dict]:
        """Extract key findings from the data"""
        
        findings = []
        
        # Economic growth achievement
        gdp_data = self.india_data[self.india_data['indicator_code'] == 'NY.GDP.PCAP.CD']
        if not gdp_data.empty:
            gdp_2004 = gdp_data[gdp_data['year'] == 2004]['value'].iloc[0]
            gdp_2024 = gdp_data[gdp_data['year'] == 2024]['value'].iloc[0]
            gdp_growth = ((gdp_2024 - gdp_2004) / gdp_2004) * 100
            
            findings.append({
                'category': 'Economic Growth',
                'finding': f"India's GDP per capita grew by {gdp_growth:.1f}% over 20 years",
                'significance': 'high',
                'trend': 'positive'
            })
        
        # Education improvement
        literacy_data = self.india_data[self.india_data['indicator_code'] == 'SE.ADT.LITR.ZS']
        if not literacy_data.empty:
            literacy_2004 = literacy_data[literacy_data['year'] == 2004]['value'].iloc[0]
            literacy_2024 = literacy_data[literacy_data['year'] == 2024]['value'].iloc[0]
            literacy_improvement = literacy_2024 - literacy_2004
            
            findings.append({
                'category': 'Education',
                'finding': f"Adult literacy rate improved by {literacy_improvement:.1f} percentage points",
                'significance': 'high',
                'trend': 'positive'
            })
        
        # Health progress
        life_expectancy_data = self.india_data[self.india_data['indicator_code'] == 'SP.DYN.LE00.IN']
        if not life_expectancy_data.empty:
            le_2004 = life_expectancy_data[life_expectancy_data['year'] == 2004]['value'].iloc[0]
            le_2024 = life_expectancy_data[life_expectancy_data['year'] == 2024]['value'].iloc[0]
            le_gain = le_2024 - le_2004
            
            findings.append({
                'category': 'Health',
                'finding': f"Life expectancy increased by {le_gain:.1f} years over 20 years",
                'significance': 'high',
                'trend': 'positive'
            })
        
        # Digital transformation
        internet_data = self.india_data[self.india_data['indicator_code'] == 'IT.NET.USER.ZS']
        if not internet_data.empty:
            internet_2004 = internet_data[internet_data['year'] == 2004]['value'].iloc[0]
            internet_2024 = internet_data[internet_data['year'] == 2024]['value'].iloc[0]
            
            if internet_2004 > 0:
                internet_growth = (internet_2024 / internet_2004)
                findings.append({
                    'category': 'Digital Infrastructure',
                    'finding': f"Internet penetration grew {internet_growth:.1f}x since 2004",
                    'significance': 'high',
                    'trend': 'positive'
                })
        
        return findings
    
    def get_performance_overview(self) -> Dict:
        """Get overall performance overview"""
        
        # Calculate performance scores across categories
        categories = {
            'Economic': ['NY.GDP.PCAP.CD', 'SL.UEM.TOTL.ZS'],
            'Education': ['SE.ADT.LITR.ZS', 'SE.PRM.ENRR'],
            'Health': ['SP.DYN.LE00.IN', 'SP.DYN.IMRT.IN'],
            'Infrastructure': ['IT.NET.USER.ZS', 'EG.ELC.ACCS.ZS']
        }
        
        performance_scores = {}
        
        for category, indicators in categories.items():
            category_scores = []
            
            for indicator in indicators:
                india_latest = self.get_latest_value(indicator, 'India')
                world_latest = self.get_latest_value(indicator, 'World Average')
                
                if india_latest and world_latest and world_latest > 0:
                    ratio = india_latest / world_latest
                    
                    # For indicators where lower is better
                    if indicator in ['SP.DYN.IMRT.IN', 'SL.UEM.TOTL.ZS']:
                        ratio = world_latest / india_latest if india_latest > 0 else 1
                    
                    category_scores.append(ratio)
            
            if category_scores:
                performance_scores[category] = np.mean(category_scores)
        
        # Determine overall performance
        if performance_scores:
            overall_score = np.mean(list(performance_scores.values()))
            
            if overall_score >= 1.1:
                overall_rating = 'Excellent'
            elif overall_score >= 1.0:
                overall_rating = 'Good'
            elif overall_score >= 0.9:
                overall_rating = 'Average'
            elif overall_score >= 0.8:
                overall_rating = 'Below Average'
            else:
                overall_rating = 'Poor'
        else:
            overall_score = 0
            overall_rating = 'No Data'
        
        return {
            'category_scores': performance_scores,
            'overall_score': overall_score,
            'overall_rating': overall_rating,
            'summary': f"India performs {overall_rating.lower()} compared to global averages across key socio-economic indicators"
        }
    
    def get_trend_analysis(self) -> Dict:
        """Analyze key trends"""
        
        trends = {}
        
        # Analyze major indicators
        key_indicators = {
            'GDP per capita': 'NY.GDP.PCAP.CD',
            'Literacy Rate': 'SE.ADT.LITR.ZS',
            'Life Expectancy': 'SP.DYN.LE00.IN',
            'Internet Penetration': 'IT.NET.USER.ZS'
        }
        
        for name, indicator in key_indicators.items():
            trend_data = self.calculate_trend(indicator)
            trends[name] = trend_data
        
        # Identify strongest and weakest areas
        trend_strengths = {}
        for name, trend in trends.items():
            if 'avg_growth' in trend:
                trend_strengths[name] = trend['avg_growth']
        
        if trend_strengths:
            strongest = max(trend_strengths, key=trend_strengths.get)
            weakest = min(trend_strengths, key=trend_strengths.get)
        else:
            strongest = 'No Data'
            weakest = 'No Data'
        
        return {
            'indicator_trends': trends,
            'strongest_area': strongest,
            'weakest_area': weakest,
            'overall_trend': 'positive' if sum(trend_strengths.values()) > 0 else 'mixed'
        }
    
    def get_global_positioning(self) -> Dict:
        """Analyze India's position relative to other countries"""
        
        # Get comparison countries
        comparison_countries = ['United States', 'China', 'Brazil', 'South Africa']
        
        positioning = {}
        
        # GDP per capita comparison
        gdp_comparison = self.compare_with_countries('NY.GDP.PCAP.CD', comparison_countries)
        positioning['gdp_ranking'] = gdp_comparison
        
        # Education comparison
        education_comparison = self.compare_with_countries('SE.ADT.LITR.ZS', comparison_countries)
        positioning['education_ranking'] = education_comparison
        
        # Health comparison
        health_comparison = self.compare_with_countries('SP.DYN.LE00.IN', comparison_countries)
        positioning['health_ranking'] = health_comparison
        
        # Calculate overall positioning
        rankings = []
        for comparison in [gdp_comparison, education_comparison, health_comparison]:
            if 'india_rank' in comparison:
                rankings.append(comparison['india_rank'])
        
        if rankings:
            avg_rank = np.mean(rankings)
            positioning['overall_rank'] = int(avg_rank)
            positioning['total_countries'] = len(comparison_countries) + 2  # +2 for India and World Average
        else:
            positioning['overall_rank'] = 'No Data'
            positioning['total_countries'] = 0
        
        return positioning
    
    def get_policy_priorities(self) -> List[Dict]:
        """Identify key policy priorities"""
        
        priorities = []
        
        # Analyze performance gaps
        performance_overview = self.get_performance_overview()
        
        for category, score in performance_overview['category_scores'].items():
            if score < 0.9:  # Below 90% of world average
                priority_level = 'high' if score < 0.8 else 'medium'
                
                priority = {
                    'area': category,
                    'priority_level': priority_level,
                    'performance_gap': f"{(1-score)*100:.1f}% below world average",
                    'key_actions': self.get_priority_actions(category)
                }
                priorities.append(priority)
        
        # Sort by priority level
        priorities.sort(key=lambda x: x['priority_level'] == 'high', reverse=True)
        
        return priorities[:5]  # Top 5 priorities
    
    def get_strategic_recommendations(self) -> List[Dict]:
        """Generate strategic recommendations"""
        
        recommendations = []
        
        # Economic recommendations
        recommendations.append({
            'category': 'Economic Policy',
            'recommendation': 'Accelerate structural reforms to boost productivity and job creation',
            'rationale': 'Sustained GDP growth requires continued focus on manufacturing, services, and digital economy',
            'timeline': 'Medium-term (2-5 years)',
            'impact': 'High'
        })
        
        # Education recommendations
        recommendations.append({
            'category': 'Education Reform',
            'recommendation': 'Invest in quality education and skill development for the digital economy',
            'rationale': 'Human capital development is crucial for maintaining competitive advantage',
            'timeline': 'Long-term (5-10 years)',
            'impact': 'High'
        })
        
        # Health recommendations
        recommendations.append({
            'category': 'Healthcare System',
            'recommendation': 'Strengthen public healthcare infrastructure and preventive care',
            'rationale': 'Health outcomes directly impact productivity and economic growth',
            'timeline': 'Medium-term (3-7 years)',
            'impact': 'High'
        })
        
        # Infrastructure recommendations
        recommendations.append({
            'category': 'Digital Infrastructure',
            'recommendation': 'Expand digital connectivity and promote digital literacy',
            'rationale': 'Digital transformation is key to inclusive growth and innovation',
            'timeline': 'Short-term (1-3 years)',
            'impact': 'Very High'
        })
        
        # Social protection
        recommendations.append({
            'category': 'Social Protection',
            'recommendation': 'Strengthen social safety nets and reduce inequality',
            'rationale': 'Inclusive growth requires addressing disparities and ensuring basic needs',
            'timeline': 'Medium-term (2-5 years)',
            'impact': 'Medium'
        })
        
        return recommendations
    
    def get_future_outlook(self) -> Dict:
        """Generate future outlook and projections"""
        
        outlook = {
            'short_term': {
                'period': '2025-2027',
                'expectations': 'Continued economic growth with moderate inflation',
                'key_drivers': 'Domestic consumption, digital economy, services sector',
                'risks': 'Global economic slowdown, supply chain disruptions'
            },
            'medium_term': {
                'period': '2028-2032',
                'expectations': 'Structural transformation with increased manufacturing share',
                'key_drivers': 'Make in India, infrastructure development, skill formation',
                'risks': 'Climate change impacts, demographic transition'
            },
            'long_term': {
                'period': '2033-2040',
                'expectations': 'Transition to knowledge-based economy',
                'key_drivers': 'Innovation, technology adoption, human capital',
                'risks': 'Technological disruption, global competition'
            },
            'critical_success_factors': [
                'Policy consistency and implementation',
                'Investment in human capital',
                'Technology adoption and innovation',
                'Infrastructure development',
                'Environmental sustainability'
            ]
        }
        
        return outlook
    
    def get_latest_value(self, indicator_code: str, country: str) -> float:
        """Get latest value for an indicator and country"""
        
        country_data = self.data[(self.data['country'] == country) & 
                                (self.data['indicator_code'] == indicator_code)]
        
        if country_data.empty:
            return None
        
        latest_year = country_data['year'].max()
        latest_data = country_data[country_data['year'] == latest_year]
        
        if latest_data.empty:
            return None
        
        return latest_data['value'].iloc[0]
    
    def calculate_trend(self, indicator_code: str) -> Dict:
        """Calculate trend statistics for an indicator"""
        
        indicator_data = self.india_data[self.india_data['indicator_code'] == indicator_code]
        
        if len(indicator_data) < 2:
            return {'trend': 'insufficient_data'}
        
        # Sort by year
        indicator_data = indicator_data.sort_values('year')
        values = indicator_data['value'].values
        
        # Calculate growth rates
        growth_rates = []
        for i in range(1, len(values)):
            if values[i-1] != 0:
                growth_rate = ((values[i] - values[i-1]) / values[i-1]) * 100
                growth_rates.append(growth_rate)
        
        if not growth_rates:
            return {'trend': 'no_growth_data'}
        
        avg_growth = np.mean(growth_rates)
        recent_growth = growth_rates[-1] if growth_rates else 0
        
        # Determine trend direction
        if avg_growth > 2:
            trend_direction = 'strong_positive'
        elif avg_growth > 0:
            trend_direction = 'positive'
        elif avg_growth > -2:
            trend_direction = 'stable'
        else:
            trend_direction = 'negative'
        
        return {
            'trend': trend_direction,
            'avg_growth': avg_growth,
            'recent_growth': recent_growth,
            'volatility': np.std(growth_rates) if len(growth_rates) > 1 else 0
        }
    
    def compare_with_countries(self, indicator_code: str, countries: List[str]) -> Dict:
        """Compare India with other countries for an indicator"""
        
        comparison_data = {}
        
        # Get latest values for all countries
        for country in ['India'] + countries + ['World Average']:
            value = self.get_latest_value(indicator_code, country)
            if value is not None:
                comparison_data[country] = value
        
        if not comparison_data:
            return {}
        
        # Sort countries by value
        sorted_countries = sorted(comparison_data.items(), key=lambda x: x[1], reverse=True)
        
        # Find India's rank
        india_rank = None
        for i, (country, value) in enumerate(sorted_countries):
            if country == 'India':
                india_rank = i + 1
                break
        
        return {
            'values': comparison_data,
            'sorted_ranking': sorted_countries,
            'india_rank': india_rank,
            'total_countries': len(sorted_countries)
        }
    
    def get_priority_actions(self, category: str) -> List[str]:
        """Get specific actions for policy priority areas"""
        
        actions = {
            'Economic': [
                'Implement labor market reforms',
                'Improve ease of doing business',
                'Promote foreign investment',
                'Develop manufacturing clusters'
            ],
            'Education': [
                'Increase education spending to 6% of GDP',
                'Focus on STEM and digital skills',
                'Improve teacher training',
                'Reduce dropout rates'
            ],
            'Health': [
                'Increase health expenditure to 2.5% of GDP',
                'Strengthen primary healthcare',
                'Expand health insurance coverage',
                'Address malnutrition'
            ],
            'Infrastructure': [
                'Expand broadband connectivity',
                'Invest in renewable energy',
                'Upgrade transportation networks',
                'Develop smart cities'
            ]
        }
        
        return actions.get(category, ['Develop comprehensive strategy', 'Increase investment', 'Monitor progress regularly'])
    
    def generate_report(self, output_file: str = 'executive_summary.json'):
        """Generate and save executive summary report"""
        
        summary = self.generate_executive_summary()
        
        # Save to JSON file
        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        print(f"Executive summary saved to {output_file}")
        
        return summary
    
    def generate_markdown_report(self, output_file: str = 'executive_summary.md'):
        """Generate markdown version of executive summary"""
        
        summary = self.generate_executive_summary()
        
        markdown_content = f"""# {summary['title']}

**Date:** {summary['date']}

## Executive Summary

{summary['performance_overview']['summary']}

## Key Findings

"""
        
        for finding in summary['key_findings']:
            markdown_content += f"- **{finding['category']}:** {finding['finding']}\n"
        
        markdown_content += f"""

## Performance Overview

**Overall Rating:** {summary['performance_overview']['overall_rating']}

"""
        
        for category, score in summary['performance_overview']['category_scores'].items():
            performance_pct = score * 100
            markdown_content += f"- **{category}:** {performance_pct:.1f}% of world average\n"
        
        markdown_content += f"""

## Trend Analysis

**Strongest Area:** {summary['trend_analysis']['strongest_area']}
**Weakest Area:** {summary['trend_analysis']['weakest_area']}
**Overall Trend:** {summary['trend_analysis']['overall_trend']}

## Policy Priorities

"""
        
        for priority in summary['policy_priorities']:
            markdown_content += f"""### {priority['area']} (Priority: {priority['priority_level'].title()})

**Performance Gap:** {priority['performance_gap']}

**Key Actions:**
"""
            for action in priority['key_actions']:
                markdown_content += f"- {action}\n"
            markdown_content += "\n"
        
        markdown_content += """## Strategic Recommendations

"""
        
        for rec in summary.get('strategic_recommendations', []):
            markdown_content += f"""### {rec['category']}

**Recommendation:** {rec['recommendation']}
**Rationale:** {rec['rationale']}
**Timeline:** {rec['timeline']}
**Expected Impact:** {rec['impact']}

"""
        
        future_outlook = summary.get('future_outlook', {})
        if future_outlook:
            markdown_content += """## Future Outlook

### Short-term (2025-2027)
"""
            short_term = future_outlook.get('short_term', {})
            markdown_content += f"**Expectations:** {short_term.get('expectations', 'N/A')}\n"
            markdown_content += f"**Key Drivers:** {short_term.get('key_drivers', 'N/A')}\n"
            markdown_content += f"**Risks:** {short_term.get('risks', 'N/A')}\n\n"
            
            markdown_content += """### Medium-term (2028-2032)
"""
            medium_term = future_outlook.get('medium_term', {})
            markdown_content += f"**Expectations:** {medium_term.get('expectations', 'N/A')}\n"
            markdown_content += f"**Key Drivers:** {medium_term.get('key_drivers', 'N/A')}\n"
            markdown_content += f"**Risks:** {medium_term.get('risks', 'N/A')}\n\n"
            
            markdown_content += """### Long-term (2033-2040)
"""
            long_term = future_outlook.get('long_term', {})
            markdown_content += f"**Expectations:** {long_term.get('expectations', 'N/A')}\n"
            markdown_content += f"**Key Drivers:** {long_term.get('key_drivers', 'N/A')}\n"
            markdown_content += f"**Risks:** {long_term.get('risks', 'N/A')}\n\n"
            
            critical_factors = future_outlook.get('critical_success_factors', [])
            if critical_factors:
                markdown_content += "## Critical Success Factors\n\n"
                for factor in critical_factors:
                    markdown_content += f"- {factor}\n"
        
        # Save markdown file
        with open(output_file, 'w') as f:
            f.write(markdown_content)
        
        print(f"Markdown report saved to {output_file}")
        
        return markdown_content

if __name__ == "__main__":
    # Load data
    import os
    import pandas as pd
    
    # Try to load from final directory first
    data_files = {
        'cleaned': 'data/processed/world_bank_cleaned.csv',
        'time_windows': 'data/final/time_windows_data.csv',
        'india_comparison': 'data/final/india_comparison_data.csv'
    }
    
    datasets = {}
    for name, file_path in data_files.items():
        if os.path.exists(file_path):
            datasets[name] = pd.read_csv(file_path)
            print(f"Loaded {name} data from {file_path}")
        else:
            print(f"Warning: {file_path} not found")
    
    if datasets.get('cleaned') is not None:
        generator = ExecutiveSummaryGenerator(datasets['cleaned'])
        
        # Generate reports
        generator.generate_report()
        generator.generate_markdown_report()
        
        print("Executive summary reports generated successfully!")
    else:
        print("No data available. Please run data collection first.")
