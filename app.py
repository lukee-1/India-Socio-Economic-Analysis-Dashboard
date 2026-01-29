"""
India Socio-Economic Analytics Dashboard

A comprehensive, interactive dashboard analyzing India's socio-economic performance 
over the last 20 years with global comparisons.

Built with Dash for high-quality, Tableau/Power BI level visualizations.
"""

import dash
from dash import dcc, html, Input, Output, callback, State, dash_table
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime
import os
import json

# Import our modules
from utils import load_data, get_indicator_categories, format_number, create_policy_insights
from analysis import SocioEconomicAnalyzer

# Initialize the Dash app
app = dash.Dash(__name__, 
                external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.themes.CYBORG],
                meta_tags=[{'name': 'viewport', 'content': 'width=device-width, initial-scale=1'}])

# Load data
print("Loading data...")
datasets = load_data()
if not datasets:
    print("No data found. Please run sample_data_generator.py first")
    exit()

# Use the cleaned dataset
main_data = datasets.get('cleaned', pd.DataFrame())
time_windows_data = datasets.get('time_windows', pd.DataFrame())
comparison_data = datasets.get('india_comparison', pd.DataFrame())

# Initialize analyzer
analyzer = SocioEconomicAnalyzer(main_data)

# Get indicator categories
indicator_categories = get_indicator_categories()

# App Layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("India Socio-Economic Analytics Dashboard", 
                   className="text-center mb-4", 
                   style={'color': '#2c3e50', 'fontWeight': 'bold'}),
            html.H6("20-Year Analysis with Global Comparisons", 
                   className="text-center text-muted mb-4")
        ])
    ]),
    
    # Control Panel
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Dashboard Controls", className="card-title"),
                    
                    # Year Range Selector
                    html.Label("Time Period:", className="form-label fw-bold"),
                    dcc.Dropdown(
                        id='time-window-selector',
                        options=[
                            {'label': 'Last 5 Years (2020-2024)', 'value': 'recent'},
                            {'label': '5 Years Ago (2019-2023)', 'value': '5_years_ago'},
                            {'label': '10 Years Ago (2014-2018)', 'value': '10_years_ago'},
                            {'label': '15 Years Ago (2009-2013)', 'value': '15_years_ago'},
                            {'label': '20 Years Ago (2004-2008)', 'value': '20_years_ago'},
                            {'label': 'All Years (2004-2024)', 'value': 'all'}
                        ],
                        value='recent',
                        className="mb-3"
                    ),
                    
                    # Indicator Category Selector
                    html.Label("Indicator Category:", className="form-label fw-bold"),
                    dcc.Dropdown(
                        id='category-selector',
                        options=[
                            {'label': category, 'value': category} 
                            for category in indicator_categories.keys()
                        ],
                        value='Economic',
                        className="mb-3"
                    ),
                    
                    # Specific Indicator Selector
                    html.Label("Specific Indicator:", className="form-label fw-bold"),
                    dcc.Dropdown(
                        id='indicator-selector',
                        className="mb-3"
                    ),
                    
                    # Comparison Countries
                    html.Label("Comparison Countries:", className="form-label fw-bold"),
                    dcc.Dropdown(
                        id='comparison-selector',
                        options=[
                            {'label': country, 'value': country}
                            for country in ['World Average', 'United States', 'China', 'Brazil', 'South Africa']
                        ],
                        value=['World Average', 'United States', 'China'],
                        multi=True,
                        className="mb-3"
                    ),
                    
                    # View Mode
                    html.Label("View Mode:", className="form-label fw-bold"),
                    dcc.RadioItems(
                        id='view-mode',
                        options=[
                            {'label': 'Trend Analysis', 'value': 'trend'},
                            {'label': 'Country Comparison', 'value': 'comparison'},
                            {'label': 'Performance Ranking', 'value': 'ranking'}
                        ],
                        value='trend',
                        className="mb-3"
                    )
                ])
            ])
        ], width=12, lg=3),
        
        # Main Content Area
        dbc.Col([
            # Key Metrics Cards
            dbc.Row(id='key-metrics-cards', className="mb-4"),
            
            # Main Chart
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5(id='main-chart-title', className="card-title mb-3"),
                            dcc.Graph(id='main-chart', style={'height': '500px'})
                        ])
                    ])
                ])
            ], className="mb-4"),
            
            # Secondary Charts
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("Performance vs World Average", className="card-title"),
                            dcc.Graph(id='performance-chart', style={'height': '300px'})
                        ])
                    ])
                ], width=6),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H6("Growth Rate Analysis", className="card-title"),
                            dcc.Graph(id='growth-chart', style={'height': '300px'})
                        ])
                    ])
                ], width=6)
            ], className="mb-4"),
            
            # Policy Insights Table
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("Policy Insights & Recommendations", className="card-title mb-3"),
                            html.Div(id='policy-insights')
                        ])
                    ])
                ])
            ])
        ], width=12, lg=9)
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P("India Socio-Economic Analytics Dashboard | Data Sources: World Bank, UN, Government of India", 
                   className="text-center text-muted small")
        ])
    ])
    
], fluid=True)

# Callbacks
@app.callback(
    Output('indicator-selector', 'options'),
    Input('category-selector', 'value')
)
def update_indicator_options(selected_category):
    """Update indicator options based on selected category"""
    if selected_category in indicator_categories:
        category_indicators = indicator_categories[selected_category]
        
        # Get indicator names from data
        options = []
        for indicator_code in category_indicators:
            indicator_data = main_data[main_data['indicator_code'] == indicator_code]
            if not indicator_data.empty:
                indicator_name = indicator_data['indicator_name'].iloc[0]
                options.append({'label': indicator_name, 'value': indicator_code})
        
        return options
    return []

@app.callback(
    Output('indicator-selector', 'value'),
    Input('indicator-selector', 'options')
)
def set_default_indicator(options):
    """Set default indicator when options change"""
    if options:
        return options[0]['value']
    return None

@app.callback(
    [Output('key-metrics-cards', 'children'),
     Output('main-chart-title', 'children'),
     Output('main-chart', 'figure'),
     Output('performance-chart', 'figure'),
     Output('growth-chart', 'figure'),
     Output('policy-insights', 'children')],
    [Input('time-window-selector', 'value'),
     Input('category-selector', 'value'),
     Input('indicator-selector', 'value'),
     Input('comparison-selector', 'value'),
     Input('view-mode', 'value')]
)
def update_dashboard(time_window, category, indicator, comparisons, view_mode):
    """Update all dashboard components"""
    
    if not indicator:
        return [], "Select an Indicator", go.Figure(), go.Figure(), go.Figure(), html.Div("Please select an indicator")
    
    # Filter data based on time window
    if time_window == 'all':
        filtered_data = main_data.copy()
    else:
        filtered_data = time_windows_data[time_windows_data['time_window'] == time_window].copy()
    
    # Filter by indicator
    indicator_data = filtered_data[filtered_data['indicator_code'] == indicator]
    
    if indicator_data.empty:
        return [], "No Data Available", go.Figure(), go.Figure(), go.Figure(), html.Div("No data available for selected parameters")
    
    # Get indicator name
    indicator_name = indicator_data['indicator_name'].iloc[0]
    
    # Generate key metrics cards
    metrics_cards = create_metrics_cards(indicator_data, indicator, comparisons)
    
    # Generate main chart based on view mode
    if view_mode == 'trend':
        main_fig, main_title = create_trend_chart(indicator_data, indicator, indicator_name, time_window)
    elif view_mode == 'comparison':
        main_fig, main_title = create_comparison_chart(indicator_data, indicator, indicator_name, comparisons, time_window)
    else:  # ranking
        main_fig, main_title = create_ranking_chart(indicator_data, indicator, indicator_name, time_window)
    
    # Generate performance chart
    performance_fig = create_performance_chart(indicator_data, indicator, comparisons)
    
    # Generate growth chart
    growth_fig = create_growth_chart(indicator_data, indicator)
    
    # Generate policy insights
    policy_insights = create_policy_insights_display(indicator_data, indicator)
    
    return metrics_cards, main_title, main_fig, performance_fig, growth_fig, policy_insights

def create_metrics_cards(indicator_data, indicator, comparisons):
    """Create key metrics cards"""
    
    # Get India data
    india_data = indicator_data[indicator_data['country'] == 'India']
    
    if india_data.empty:
        return []
    
    india_value = india_data['value'].iloc[0]
    
    # Get world average
    world_data = indicator_data[indicator_data['country'] == 'World Average']
    world_avg = world_data['value'].iloc[0] if not world_data.empty else None
    
    # Calculate growth rate
    growth_data = main_data[main_data['indicator_code'] == indicator]
    growth_stats = analyzer.calculate_growth_rates(indicator)
    
    # Create cards
    cards = []
    
    # India Value Card
    cards.append(
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("India", className="card-subtitle text-muted"),
                    html.H4(format_number(india_value, get_indicator_type(indicator)), 
                           className="card-title text-primary"),
                    html.P(f"Latest Value", className="card-text small text-muted")
                ])
            ], color="light")
        ], width=6, md=3)
    )
    
    # World Average Card
    if world_avg:
        cards.append(
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H6("World Average", className="card-subtitle text-muted"),
                        html.H4(format_number(world_avg, get_indicator_type(indicator)), 
                               className="card-title text-info"),
                        html.P(f"Global Benchmark", className="card-text small text-muted")
                    ])
                ], color="light")
            ], width=6, md=3)
        )
    
    # Growth Rate Card
    cards.append(
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Growth Rate", className="card-subtitle text-muted"),
                    html.H4(f"{growth_stats['latest_growth']:.1f}%", 
                           className="card-title text-success" if growth_stats['latest_growth'] > 0 else "card-title text-danger"),
                    html.P(f"Year-over-Year", className="card-text small text-muted")
                ])
            ], color="light")
        ], width=6, md=3)
    )
    
    # Performance Rating Card
    if world_avg:
        rating = get_performance_rating(india_value, world_avg, get_indicator_type(indicator) not in ['mortality', 'unemployment'])
        color_map = {
            'Excellent': 'success',
            'Good': 'info', 
            'Average': 'warning',
            'Below Average': 'danger',
            'Poor': 'dark'
        }
        
        cards.append(
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H6("Performance", className="card-subtitle text-muted"),
                        html.H4(rating, className=f"card-title text-{color_map.get(rating, 'secondary')}"),
                        html.P(f"vs World Average", className="card-text small text-muted")
                    ])
                ], color="light")
            ], width=6, md=3)
        )
    
    return dbc.Row(cards)

def create_trend_chart(indicator_data, indicator, indicator_name, time_window):
    """Create trend analysis chart"""
    
    # Get time series data for India and comparisons
    countries = ['India', 'World Average']
    
    fig = go.Figure()
    
    for country in countries:
        country_data = main_data[(main_data['country'] == country) & 
                                (main_data['indicator_code'] == indicator)]
        
        if not country_data.empty:
            country_data = country_data.sort_values('year')
            
            fig.add_trace(go.Scatter(
                x=country_data['year'],
                y=country_data['value'],
                mode='lines+markers',
                name=country,
                line=dict(width=3),
                marker=dict(size=6)
            ))
    
    fig.update_layout(
        title=f"{indicator_name} - Trend Analysis",
        xaxis_title="Year",
        yaxis_title=indicator_name,
        hovermode='x unified',
        template='plotly_white',
        height=500
    )
    
    return fig, f"{indicator_name} - Trend Analysis"

def create_comparison_chart(indicator_data, indicator, indicator_name, comparisons, time_window):
    """Create country comparison chart"""
    
    # Get latest values for all countries
    countries = ['India'] + comparisons
    
    fig = go.Figure()
    
    values = []
    labels = []
    colors = []
    
    for country in countries:
        country_data = indicator_data[indicator_data['country'] == country]
        
        if not country_data.empty:
            value = country_data['value'].iloc[0]
            values.append(value)
            labels.append(country)
            colors.append('red' if country == 'India' else 'blue')
    
    fig.add_trace(go.Bar(
        x=labels,
        y=values,
        marker_color=colors,
        text=[format_number(v, get_indicator_type(indicator)) for v in values],
        textposition='auto'
    ))
    
    fig.update_layout(
        title=f"{indicator_name} - Country Comparison",
        xaxis_title="Country",
        yaxis_title=indicator_name,
        template='plotly_white',
        height=500
    )
    
    return fig, f"{indicator_name} - Country Comparison"

def create_ranking_chart(indicator_data, indicator, indicator_name, time_window):
    """Create performance ranking chart"""
    
    # Get all countries and rank them
    all_countries = indicator_data['country'].unique()
    
    values = []
    countries = []
    
    for country in all_countries:
        country_data = indicator_data[indicator_data['country'] == country]
        if not country_data.empty:
            value = country_data['value'].iloc[0]
            values.append(value)
            countries.append(country)
    
    # Sort by value
    sorted_data = sorted(zip(countries, values), key=lambda x: x[1], reverse=True)
    
    fig = go.Figure()
    
    sorted_countries = [x[0] for x in sorted_data]
    sorted_values = [x[1] for x in sorted_data]
    
    # Highlight India
    colors = ['red' if country == 'India' else 'lightblue' for country in sorted_countries]
    
    fig.add_trace(go.Bar(
        x=sorted_values,
        y=sorted_countries,
        orientation='h',
        marker_color=colors,
        text=[format_number(v, get_indicator_type(indicator)) for v in sorted_values],
        textposition='auto'
    ))
    
    fig.update_layout(
        title=f"{indicator_name} - Performance Ranking",
        xaxis_title=indicator_name,
        yaxis_title="Country",
        template='plotly_white',
        height=500
    )
    
    return fig, f"{indicator_name} - Performance Ranking"

def create_performance_chart(indicator_data, indicator, comparisons):
    """Create performance vs world average chart"""
    
    # Get India and world data
    india_data = indicator_data[indicator_data['country'] == 'India']
    world_data = indicator_data[indicator_data['country'] == 'World Average']
    
    if india_data.empty or world_data.empty:
        return go.Figure()
    
    india_value = india_data['value'].iloc[0]
    world_value = world_data['value'].iloc[0]
    
    # Calculate performance ratio
    performance_ratio = (india_value / world_value - 1) * 100
    
    fig = go.Figure()
    
    fig.add_trace(go.Indicator(
        mode = "gauge+number+delta",
        value = performance_ratio,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Performance vs World Average (%)"},
        delta = {'reference': 0},
        gauge = {
            'axis': {'range': [-100, 200]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [-100, -20], 'color': "lightgray"},
                {'range': [-20, 20], 'color': "gray"},
                {'range': [20, 100], 'color': "lightblue"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 0
            }
        }
    ))
    
    fig.update_layout(height=300, template='plotly_white')
    
    return fig

def create_growth_chart(indicator_data, indicator):
    """Create growth rate analysis chart"""
    
    # Get growth data for India
    growth_stats = analyzer.calculate_growth_rates(indicator)
    
    # Create growth rate over time
    india_data = main_data[(main_data['country'] == 'India') & 
                          (main_data['indicator_code'] == indicator)]
    
    if len(india_data) < 2:
        return go.Figure()
    
    india_data = india_data.sort_values('year')
    
    # Calculate year-over-year growth
    growth_rates = []
    years = []
    
    for i in range(1, len(india_data)):
        prev_value = india_data.iloc[i-1]['value']
        curr_value = india_data.iloc[i]['value']
        
        if prev_value != 0:
            growth_rate = ((curr_value - prev_value) / prev_value) * 100
            growth_rates.append(growth_rate)
            years.append(india_data.iloc[i]['year'])
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=years,
        y=growth_rates,
        mode='lines+markers',
        name='Growth Rate',
        line=dict(color='green', width=2),
        marker=dict(size=6)
    ))
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="red")
    
    fig.update_layout(
        title="Year-over-Year Growth Rate",
        xaxis_title="Year",
        yaxis_title="Growth Rate (%)",
        template='plotly_white',
        height=300
    )
    
    return fig

def create_policy_insights_display(indicator_data, indicator):
    """Create policy insights display"""
    
    # Generate insights
    insights = create_policy_insights(main_data)
    
    # Filter insights for current indicator
    indicator_insights = [insight for insight in insights if insight['indicator'] == indicator]
    
    if not indicator_insights:
        return html.Div("No policy insights available for this indicator")
    
    insight = indicator_insights[0]
    
    # Create insight card
    insight_card = dbc.Card([
        dbc.CardBody([
            html.H6(f"Analysis: {insight['indicator_name']}", className="card-title"),
            
            dbc.Row([
                dbc.Col([
                    html.P(f"Performance Rating: ", className="fw-bold"),
                    html.Badge(insight['rating'], color=get_rating_color(insight['rating']))
                ], width=6),
                
                dbc.Col([
                    html.P(f"Trend: ", className="fw-bold"),
                    html.Span(f"{insight['trend']:.1f}%", 
                             className=f"text-{get_trend_color(insight['trend'])}")
                ], width=6)
            ], className="mb-3"),
            
            html.Div([
                html.H6("Policy Recommendation:", className="fw-bold"),
                html.P(insight['recommendation'], className="mt-2")
            ])
        ])
    ], color="light")
    
    return insight_card

def get_indicator_type(indicator):
    """Determine indicator type for formatting"""
    if indicator in ['NY.GDP.MKTP.CD', 'NY.GDP.PCAP.CD', 'NY.GNP.PCAP.CD']:
        return 'currency'
    elif indicator in ['SE.ADT.LITR.ZS', 'SE.PRM.ENRR', 'SE.SEC.ENRR', 'SL.UEM.TOTL.ZS', 
                      'SP.URB.TOTL.IN.ZS', 'IT.NET.USER.ZS', 'EG.ELC.ACCS.ZS', 'SH.H2O.SAFE.ZS']:
        return 'percentage'
    elif indicator in ['SP.DYN.IMRT.IN', 'SH.STA.MMRT', 'SH.MED.PHYS.ZS']:
        return 'mortality'
    else:
        return 'general'

def get_performance_rating(india_value, world_avg, higher_is_better=True):
    """Rate India's performance compared to world average"""
    if world_avg == 0:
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

def get_rating_color(rating):
    """Get color for performance rating"""
    color_map = {
        'Excellent': 'success',
        'Good': 'info',
        'Average': 'warning',
        'Below Average': 'danger',
        'Poor': 'dark'
    }
    return color_map.get(rating, 'secondary')

def get_trend_color(trend):
    """Get color for trend"""
    if trend > 5:
        return 'success'
    elif trend > 0:
        return 'info'
    elif trend > -5:
        return 'warning'
    else:
        return 'danger'

# Run the app
if __name__ == '__main__':
    print("Starting dashboard server...")
    print("Open http://localhost:8050 in your browser")
    app.run(debug=True, host='0.0.0.0', port=8050)
