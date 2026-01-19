"""
Sample Petroleum Corp - Operational Intelligence Dashboard
A professional oil & gas dashboard demonstrating unified operational intelligence.

Run with: streamlit run app.py

Screenshots (conceptual):
- Page 1: Executive dashboard with 4 KPI cards, production trends, basin comparison
- Page 2: Interactive map of wells, performance distribution histogram, sortable tables
- Page 3: Commodity gauges, scenario analysis, price sensitivity curves
- Page 4: Compliance tracker with color-coded urgency, operational metrics gauges
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from io import BytesIO

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="Sample Petroleum Corp | Operational Intelligence",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# COLOR SCHEME & STYLING
# =============================================================================
COLORS = {
    'primary': '#1f4788',      # Oil blue
    'secondary': '#2e7d32',    # Money green
    'accent': '#f57c00',       # Warning orange
    'danger': '#c62828',       # Alert red
    'background': '#f5f5f5',   # Light gray
    'card': '#ffffff',         # White
    'text': '#212121',         # Dark gray
    'text_light': '#757575',   # Medium gray
    'delaware': '#1976d2',     # Delaware Basin blue
    'midland': '#388e3c',      # Midland Basin green
}

# Custom CSS
st.markdown("""
<style>
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1f4788 0%, #0d2240 100%);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: white;
    }

    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
    }

    /* KPI Card styling */
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 4px solid #1f4788;
        margin-bottom: 1rem;
    }

    .kpi-card h3 {
        margin: 0;
        font-size: 0.85rem;
        color: #757575;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .kpi-card .value {
        font-size: 2rem;
        font-weight: 700;
        color: #212121;
        margin: 0.5rem 0;
    }

    .kpi-card .change {
        font-size: 0.9rem;
        font-weight: 500;
    }

    .kpi-card .change.positive {
        color: #2e7d32;
    }

    .kpi-card .change.negative {
        color: #c62828;
    }

    /* Section headers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1f4788;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e0e0e0;
    }

    /* Company logo placeholder */
    .logo-container {
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 1rem;
        border-bottom: 1px solid rgba(255,255,255,0.2);
    }

    .logo-text {
        color: white;
        font-size: 1.1rem;
        font-weight: 700;
        letter-spacing: 1px;
    }

    .logo-subtitle {
        color: rgba(255,255,255,0.7);
        font-size: 0.75rem;
        margin-top: 0.25rem;
    }

    /* Table styling */
    .dataframe {
        font-size: 0.85rem;
    }

    /* Alert boxes */
    .alert-box {
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
    }

    .alert-warning {
        background: #fff3e0;
        border-left: 4px solid #f57c00;
    }

    .alert-success {
        background: #e8f5e9;
        border-left: 4px solid #2e7d32;
    }

    /* Timestamp */
    .timestamp {
        color: #757575;
        font-size: 0.75rem;
        text-align: right;
        margin-top: 1rem;
    }

    /* Card container */
    .metric-container {
        background: white;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }

    /* Page title */
    .page-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1f4788;
        margin-bottom: 0.5rem;
    }

    .page-subtitle {
        color: #757575;
        font-size: 0.95rem;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# DATA GENERATION FUNCTIONS
# =============================================================================
@st.cache_data
def generate_well_data(seed=42):
    """Generate synthetic well-level data for 447 wells."""
    np.random.seed(seed)

    # Delaware Basin: 287 wells (better economics)
    # Midland Basin: 160 wells
    n_delaware = 287
    n_midland = 160

    wells = []

    # Delaware Basin wells (centered around Loving/Reeves County, TX)
    for i in range(n_delaware):
        drill_date = datetime(2018, 1, 1) + timedelta(days=np.random.randint(0, 2500))
        age_years = (datetime.now() - drill_date).days / 365

        # Production follows decline curve - newer wells produce more
        base_production = np.random.lognormal(5.8, 0.5)
        decline_factor = np.exp(-0.15 * age_years)  # 15% annual decline
        production = base_production * decline_factor
        production = max(50, min(1200, production))  # Cap at realistic bounds

        # Cost per BOE - Delaware slightly better
        cost = np.random.uniform(18, 35) + (age_years * 1.5)  # Older wells cost more

        wells.append({
            'well_id': f'DEL-{str(i+1).zfill(4)}',
            'basin': 'Delaware',
            'latitude': 31.5 + np.random.uniform(-0.8, 0.8),
            'longitude': -103.8 + np.random.uniform(-0.6, 0.6),
            'daily_production_boe': round(production, 1),
            'cost_per_boe': round(cost, 2),
            'drill_date': drill_date,
            'status': 'Active' if np.random.random() > 0.05 else 'Inactive',
            'operator_interest': round(np.random.uniform(0.65, 1.0), 2),
            'well_depth_ft': np.random.randint(9000, 14000),
            'lateral_length_ft': np.random.randint(7500, 12000),
        })

    # Midland Basin wells (centered around Midland County, TX)
    for i in range(n_midland):
        drill_date = datetime(2017, 1, 1) + timedelta(days=np.random.randint(0, 2800))
        age_years = (datetime.now() - drill_date).days / 365

        # Midland slightly lower production on average
        base_production = np.random.lognormal(5.6, 0.55)
        decline_factor = np.exp(-0.18 * age_years)  # Slightly faster decline
        production = base_production * decline_factor
        production = max(40, min(1000, production))

        # Cost per BOE - Midland slightly higher
        cost = np.random.uniform(22, 42) + (age_years * 1.8)

        wells.append({
            'well_id': f'MID-{str(i+1).zfill(4)}',
            'basin': 'Midland',
            'latitude': 32.0 + np.random.uniform(-0.6, 0.6),
            'longitude': -102.1 + np.random.uniform(-0.5, 0.5),
            'daily_production_boe': round(production, 1),
            'cost_per_boe': round(cost, 2),
            'drill_date': drill_date,
            'status': 'Active' if np.random.random() > 0.07 else 'Inactive',
            'operator_interest': round(np.random.uniform(0.55, 1.0), 2),
            'well_depth_ft': np.random.randint(8500, 13000),
            'lateral_length_ft': np.random.randint(7000, 11000),
        })

    df = pd.DataFrame(wells)
    df['drill_date'] = pd.to_datetime(df['drill_date'])
    return df


@st.cache_data
def generate_production_history(seed=42):
    """Generate 90 days of production history."""
    np.random.seed(seed)

    dates = pd.date_range(end=datetime.now(), periods=90, freq='D')

    data = []
    for i, date in enumerate(dates):
        # Base production with slight weekly seasonality
        day_of_week = date.dayofweek
        weekend_factor = 0.97 if day_of_week >= 5 else 1.0

        # Delaware production: ~55,000 BOE/day average
        delaware_base = 55000
        delaware_noise = np.random.normal(0, 1500)
        delaware_trend = 50 * (i / 90)  # Slight upward trend
        delaware = (delaware_base + delaware_noise + delaware_trend) * weekend_factor

        # Midland production: ~30,000 BOE/day average
        midland_base = 30000
        midland_noise = np.random.normal(0, 1000)
        midland_trend = 30 * (i / 90)
        midland = (midland_base + midland_noise + midland_trend) * weekend_factor

        # Commodity prices with realistic correlation
        oil_base = 75 + np.random.normal(0, 3) + (i * 0.05)
        gas_base = 2.8 + np.random.normal(0, 0.15)

        data.append({
            'date': date,
            'delaware_production': round(max(50000, delaware), 0),
            'midland_production': round(max(26000, midland), 0),
            'total_production': round(max(50000, delaware) + max(26000, midland), 0),
            'oil_price': round(oil_base, 2),
            'gas_price': round(max(2.0, gas_base), 2),
        })

    return pd.DataFrame(data)


@st.cache_data
def generate_compliance_data(seed=42):
    """Generate compliance tracker data."""
    np.random.seed(seed)

    today = datetime.now()

    compliance_items = [
        {'requirement': 'H-10 Monthly Production Report', 'category': 'Regulatory', 'owner': 'Operations'},
        {'requirement': 'EPA Methane Emissions Report', 'category': 'Environmental', 'owner': 'HSE'},
        {'requirement': 'TRRC Form W-2 Filing', 'category': 'Regulatory', 'owner': 'Land'},
        {'requirement': 'Lease Renewal - Section 14', 'category': 'Land', 'owner': 'Land'},
        {'requirement': 'Drilling Permit - DEL-0298', 'category': 'Permits', 'owner': 'Engineering'},
        {'requirement': 'BLM APD Renewal', 'category': 'Permits', 'owner': 'Land'},
        {'requirement': 'Air Quality Permit Annual', 'category': 'Environmental', 'owner': 'HSE'},
        {'requirement': 'Water Disposal Permit', 'category': 'Environmental', 'owner': 'Operations'},
        {'requirement': 'Spill Prevention Plan Update', 'category': 'HSE', 'owner': 'HSE'},
        {'requirement': 'Insurance Certificate Renewal', 'category': 'Corporate', 'owner': 'Finance'},
        {'requirement': 'Pipeline ROW Agreement', 'category': 'Land', 'owner': 'Land'},
        {'requirement': 'Well Integrity Test - Q1', 'category': 'Operations', 'owner': 'Operations'},
        {'requirement': 'Safety Training Certification', 'category': 'HSE', 'owner': 'HSE'},
        {'requirement': 'Tax Filing - Severance', 'category': 'Finance', 'owner': 'Finance'},
        {'requirement': 'Surface Damage Payment', 'category': 'Land', 'owner': 'Land'},
    ]

    data = []
    for item in compliance_items:
        # Random due date within next 90 days, some in past
        days_offset = np.random.randint(-10, 75)
        due_date = today + timedelta(days=days_offset)

        # Determine status
        if days_offset < -5:
            status = 'Overdue'
        elif days_offset < 0:
            status = 'Completed' if np.random.random() > 0.3 else 'Overdue'
        elif days_offset < 14:
            status = 'In Progress' if np.random.random() > 0.4 else 'Completed'
        else:
            status = 'Pending' if np.random.random() > 0.2 else 'In Progress'

        data.append({
            'requirement': item['requirement'],
            'category': item['category'],
            'due_date': due_date,
            'status': status,
            'owner': item['owner'],
            'days_until_due': days_offset,
        })

    return pd.DataFrame(data)


@st.cache_data
def generate_economic_scenarios():
    """Generate economic scenario analysis data."""
    scenarios = [
        {
            'scenario': 'Bear Case',
            'oil_price': 60,
            'gas_price': 2.50,
            'revenue_mm': 890,
            'ebitda_mm': 245,
            'margin_pct': 27.5,
        },
        {
            'scenario': 'Base Case',
            'oil_price': 75,
            'gas_price': 3.00,
            'revenue_mm': 1200,
            'ebitda_mm': 420,
            'margin_pct': 35.0,
        },
        {
            'scenario': 'Bull Case',
            'oil_price': 90,
            'gas_price': 3.50,
            'revenue_mm': 1520,
            'ebitda_mm': 610,
            'margin_pct': 40.1,
        },
        {
            'scenario': 'Current (Hedged)',
            'oil_price': 78,
            'gas_price': 2.85,
            'revenue_mm': 1180,
            'ebitda_mm': 395,
            'margin_pct': 33.5,
        },
    ]
    return pd.DataFrame(scenarios)


@st.cache_data
def generate_monthly_actuals(seed=42):
    """Generate 12 months of actual vs forecast data."""
    np.random.seed(seed)

    months = pd.date_range(end=datetime.now(), periods=12, freq='ME')

    data = []
    for month in months:
        forecast = np.random.uniform(2500000, 2700000)
        variance = np.random.uniform(-0.08, 0.06)
        actual = forecast * (1 + variance)

        data.append({
            'month': month,
            'forecast_boe': round(forecast, 0),
            'actual_boe': round(actual, 0),
            'variance_pct': round(variance * 100, 1),
        })

    return pd.DataFrame(data)


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def create_kpi_card(title, value, change, change_label, positive_is_good=True):
    """Create a styled KPI card."""
    # Convert change to float if it's a string
    if isinstance(change, str):
        # Remove all non-numeric characters except the first minus sign and decimal point
        import re
        # Extract the numeric value (including negative sign if present)
        match = re.search(r'-?\d+\.?\d*', change)
        if match:
            change = float(match.group())
        else:
            change = 0.0
    
    if change >= 0:
        change_class = 'positive' if positive_is_good else 'negative'
        change_symbol = '+'
    else:
        change_class = 'negative' if positive_is_good else 'positive'
        change_symbol = ''

    return f"""
    <div class="kpi-card">
        <h3>{title}</h3>
        <div class="value">{value}</div>
        <div class="change {change_class}">{change_symbol}{change} {change_label}</div>
    </div>
    """


def format_number(num, prefix='', suffix='', decimals=0):
    """Format large numbers with K, M, B suffixes."""
    if num >= 1e9:
        return f"{prefix}{num/1e9:.{decimals}f}B{suffix}"
    elif num >= 1e6:
        return f"{prefix}{num/1e6:.{decimals}f}M{suffix}"
    elif num >= 1e3:
        return f"{prefix}{num/1e3:.{decimals}f}K{suffix}"
    else:
        return f"{prefix}{num:.{decimals}f}{suffix}"


def get_performance_tier(production):
    """Categorize well by production tier."""
    if production >= 400:
        return 'High (>400)'
    elif production >= 250:
        return 'Medium (250-400)'
    else:
        return 'Low (<250)'


def get_urgency_color(days):
    """Get color based on days until due."""
    if days < 0:
        return '#c62828'  # Overdue - red
    elif days < 14:
        return '#f57c00'  # Urgent - orange
    elif days < 30:
        return '#ffc107'  # Upcoming - yellow
    else:
        return '#2e7d32'  # OK - green


# =============================================================================
# SIDEBAR
# =============================================================================
with st.sidebar:
    # Company Logo Placeholder
    st.markdown("""
    <div class="logo-container">
        <div class="logo-text">SAMPLE PETROLEUM</div>
        <div class="logo-subtitle">OPERATIONAL INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)

    # Navigation
    st.markdown("### Navigation")
    page = st.radio(
        "Select Page",
        ["Executive Overview", "Asset Performance", "Economics & Commodity", "Operations & Compliance"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Filters
    st.markdown("### Filters")

    # Date range
    date_range = st.selectbox(
        "Time Period",
        ["Last 30 Days", "Last 60 Days", "Last 90 Days", "Year to Date"],
        index=2
    )

    # Basin filter
    basin_filter = st.selectbox(
        "Basin",
        ["All Basins", "Delaware Basin", "Midland Basin"]
    )

    st.markdown("---")

    # Last updated timestamp
    st.markdown(f"""
    <div style="color: rgba(255,255,255,0.6); font-size: 0.75rem; text-align: center;">
        Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} CT
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# LOAD DATA
# =============================================================================
wells_df = generate_well_data()
production_df = generate_production_history()
compliance_df = generate_compliance_data()
scenarios_df = generate_economic_scenarios()
monthly_df = generate_monthly_actuals()

# Apply basin filter
if basin_filter == "Delaware Basin":
    wells_filtered = wells_df[wells_df['basin'] == 'Delaware']
elif basin_filter == "Midland Basin":
    wells_filtered = wells_df[wells_df['basin'] == 'Midland']
else:
    wells_filtered = wells_df

# Apply date filter to production data
days_map = {"Last 30 Days": 30, "Last 60 Days": 60, "Last 90 Days": 90, "Year to Date": 365}
days = days_map.get(date_range, 90)
production_filtered = production_df.tail(min(days, len(production_df)))


# =============================================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =============================================================================
if page == "Executive Overview":
    st.markdown('<div class="page-title">Executive Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Real-time operational intelligence for Sample Petroleum Corp</div>', unsafe_allow_html=True)

    # What is this? Expander
    with st.expander("What is this dashboard?"):
        st.markdown("""
        **This is a demonstration dashboard** showcasing what unified operational intelligence looks like
        for a mid-cap Permian Basin oil & gas operator.

        **Sample Petroleum Corp** is a fictional company with:
        - ~85,000 BOE/day production
        - 447 active wells across Delaware and Midland Basins
        - ~$1.2B annual revenue

        All data shown is **synthetic** and for demonstration purposes only. This dashboard demonstrates
        how executives can get a 30-second view of their entire operation.

        **Interested in a custom version for your company?** Contact us below.
        """)

    # KPI Row
    col1, col2, col3, col4 = st.columns(4)

    # Get latest production
    latest_prod = production_filtered.iloc[-1]['total_production']
    prev_prod = production_filtered.iloc[-2]['total_production']
    prod_change = ((latest_prod - prev_prod) / prev_prod) * 100

    with col1:
        st.markdown(create_kpi_card(
            "Production Today",
            f"{latest_prod/1000:.1f}K BOE",
            f"{prod_change:.1f}%",
            "vs yesterday"
        ), unsafe_allow_html=True)

    with col2:
        # Calculate MTD revenue (simplified)
        mtd_revenue = latest_prod * production_filtered.iloc[-1]['oil_price'] * 0.85 * 30 / 1e6
        budget_var = 3.2  # Simplified
        st.markdown(create_kpi_card(
            "Revenue MTD",
            f"${mtd_revenue:.0f}M",
            f"{budget_var:.1f}%",
            "vs budget"
        ), unsafe_allow_html=True)

    with col3:
        avg_cost = wells_filtered['cost_per_boe'].mean()
        cost_change = -1.25
        st.markdown(create_kpi_card(
            "Operating Cost/BOE",
            f"${avg_cost:.2f}",
            f"${cost_change:.2f}",
            "vs last month",
            positive_is_good=False
        ), unsafe_allow_html=True)

    with col4:
        active_wells = len(wells_filtered[wells_filtered['status'] == 'Active'])
        st.markdown(create_kpi_card(
            "Active Wells",
            f"{active_wells:,}",
            "+3",
            "new this month"
        ), unsafe_allow_html=True)

    st.markdown('<div class="section-header">Production Trend</div>', unsafe_allow_html=True)

    # Production Trend Chart
    fig_prod = go.Figure()

    fig_prod.add_trace(go.Scatter(
        x=production_filtered['date'],
        y=production_filtered['delaware_production'],
        name='Delaware Basin',
        line=dict(color=COLORS['delaware'], width=2),
        fill='tonexty',
        fillcolor='rgba(25, 118, 210, 0.1)',
    ))

    fig_prod.add_trace(go.Scatter(
        x=production_filtered['date'],
        y=production_filtered['midland_production'],
        name='Midland Basin',
        line=dict(color=COLORS['midland'], width=2),
        fill='tozeroy',
        fillcolor='rgba(56, 142, 60, 0.1)',
    ))

    fig_prod.add_trace(go.Scatter(
        x=production_filtered['date'],
        y=production_filtered['total_production'],
        name='Total',
        line=dict(color=COLORS['primary'], width=3, dash='dot'),
    ))

    fig_prod.update_layout(
        height=350,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        xaxis_title='',
        yaxis_title='BOE/day',
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white',
    )
    fig_prod.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    fig_prod.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')

    st.plotly_chart(fig_prod, use_container_width=True)

    # Basin Comparison
    st.markdown('<div class="section-header">Basin Comparison</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # Aggregate by basin
    basin_stats = wells_df.groupby('basin').agg({
        'well_id': 'count',
        'daily_production_boe': 'mean',
        'cost_per_boe': 'mean',
        'operator_interest': 'mean',
    }).reset_index()
    basin_stats.columns = ['Basin', 'Well Count', 'Avg Production', 'Avg Cost/BOE', 'Avg Interest']
    basin_stats['Margin %'] = ((production_filtered['oil_price'].mean() * 0.85 - basin_stats['Avg Cost/BOE']) /
                               (production_filtered['oil_price'].mean() * 0.85) * 100).round(1)

    with col1:
        fig_basin = go.Figure(data=[
            go.Bar(name='Avg Production (BOE/d)', x=basin_stats['Basin'],
                   y=basin_stats['Avg Production'], marker_color=[COLORS['delaware'], COLORS['midland']]),
        ])
        fig_basin.update_layout(
            title='Average Well Production',
            height=300,
            margin=dict(l=0, r=0, t=40, b=0),
            showlegend=False,
            plot_bgcolor='white',
        )
        st.plotly_chart(fig_basin, use_container_width=True)

    with col2:
        fig_cost = go.Figure(data=[
            go.Bar(name='Cost/BOE', x=basin_stats['Basin'],
                   y=basin_stats['Avg Cost/BOE'], marker_color=[COLORS['delaware'], COLORS['midland']]),
        ])
        fig_cost.update_layout(
            title='Operating Cost per BOE',
            height=300,
            margin=dict(l=0, r=0, t=40, b=0),
            showlegend=False,
            plot_bgcolor='white',
        )
        st.plotly_chart(fig_cost, use_container_width=True)

    # Alerts Section
    st.markdown('<div class="section-header">Alerts & Notifications</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Warnings (items due soon)
        urgent_items = compliance_df[
            (compliance_df['days_until_due'] >= 0) &
            (compliance_df['days_until_due'] < 14) &
            (compliance_df['status'] != 'Completed')
        ]
        for _, item in urgent_items.head(3).iterrows():
            st.warning(f"**{item['requirement']}** due in {item['days_until_due']} days - Owner: {item['owner']}")

    with col2:
        # Success (completed items)
        completed = compliance_df[compliance_df['status'] == 'Completed'].head(3)
        for _, item in completed.iterrows():
            st.success(f"**{item['requirement']}** completed - Owner: {item['owner']}")

    # Download sample data
    st.markdown('<div class="section-header">Export Data</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        csv = wells_df.to_csv(index=False)
        st.download_button(
            label="Download Well Data (CSV)",
            data=csv,
            file_name="sample_petroleum_wells.csv",
            mime="text/csv",
        )


# =============================================================================
# PAGE 2: ASSET PERFORMANCE
# =============================================================================
elif page == "Asset Performance":
    st.markdown('<div class="page-title">Asset Performance</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Well-level performance analysis and geographic distribution</div>', unsafe_allow_html=True)

    # Add performance tier to wells
    wells_filtered['performance_tier'] = wells_filtered['daily_production_boe'].apply(get_performance_tier)

    # Map visualization
    st.markdown('<div class="section-header">Well Location Map</div>', unsafe_allow_html=True)

    # Color mapping for performance tiers
    color_map = {
        'High (>400)': '#2e7d32',
        'Medium (250-400)': '#ffc107',
        'Low (<250)': '#c62828'
    }

    fig_map = px.scatter_mapbox(
        wells_filtered,
        lat='latitude',
        lon='longitude',
        color='performance_tier',
        size='daily_production_boe',
        color_discrete_map=color_map,
        hover_name='well_id',
        hover_data={
            'basin': True,
            'daily_production_boe': ':.0f',
            'cost_per_boe': ':.2f',
            'latitude': False,
            'longitude': False,
            'performance_tier': False,
        },
        zoom=6,
        height=450,
        size_max=20,
    )

    fig_map.update_layout(
        mapbox_style='carto-positron',
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(
            title='Performance Tier',
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
    )

    st.plotly_chart(fig_map, use_container_width=True)

    # Basin Summary Table
    st.markdown('<div class="section-header">Basin Summary</div>', unsafe_allow_html=True)

    basin_summary = wells_df.groupby('basin').agg({
        'well_id': 'count',
        'daily_production_boe': ['sum', 'mean'],
        'cost_per_boe': 'mean',
    }).reset_index()
    basin_summary.columns = ['Basin', 'Wells', 'Total Production', 'Avg Production', 'Avg Cost/BOE']
    basin_summary['Margin %'] = (35.2, 32.8)  # Simplified
    basin_summary['YTD Capex ($M)'] = (245, 178)  # Simplified

    # Format for display
    basin_display = basin_summary.copy()
    basin_display['Total Production'] = basin_display['Total Production'].apply(lambda x: f"{x:,.0f}")
    basin_display['Avg Production'] = basin_display['Avg Production'].apply(lambda x: f"{x:.1f}")
    basin_display['Avg Cost/BOE'] = basin_display['Avg Cost/BOE'].apply(lambda x: f"${x:.2f}")
    basin_display['Margin %'] = basin_display['Margin %'].apply(lambda x: f"{x:.1f}%")
    basin_display['YTD Capex ($M)'] = basin_display['YTD Capex ($M)'].apply(lambda x: f"${x:,.0f}M")

    st.dataframe(basin_display, use_container_width=True, hide_index=True)

    # Performance Distribution
    st.markdown('<div class="section-header">Production Distribution</div>', unsafe_allow_html=True)

    fig_hist = px.histogram(
        wells_filtered,
        x='daily_production_boe',
        nbins=40,
        color='basin',
        color_discrete_map={'Delaware': COLORS['delaware'], 'Midland': COLORS['midland']},
        labels={'daily_production_boe': 'Daily Production (BOE)', 'count': 'Number of Wells'},
    )

    # Add median line
    median_prod = wells_filtered['daily_production_boe'].median()
    fig_hist.add_vline(x=median_prod, line_dash='dash', line_color='red',
                       annotation_text=f'Median: {median_prod:.0f}', annotation_position='top right')

    # Add percentile annotations
    p10 = wells_filtered['daily_production_boe'].quantile(0.1)
    p90 = wells_filtered['daily_production_boe'].quantile(0.9)
    fig_hist.add_vline(x=p10, line_dash='dot', line_color='gray', annotation_text='P10')
    fig_hist.add_vline(x=p90, line_dash='dot', line_color='gray', annotation_text='P90')

    fig_hist.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        plot_bgcolor='white',
        barmode='overlay',
    )
    fig_hist.update_traces(opacity=0.7)

    st.plotly_chart(fig_hist, use_container_width=True)

    # Top and Bottom Producers
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Top 10 Producers**")
        top_10 = wells_filtered.nlargest(10, 'daily_production_boe')[
            ['well_id', 'basin', 'daily_production_boe', 'cost_per_boe']
        ].copy()
        top_10.columns = ['Well ID', 'Basin', 'Production (BOE/d)', 'Cost/BOE']
        top_10['Production (BOE/d)'] = top_10['Production (BOE/d)'].apply(lambda x: f"{x:.0f}")
        top_10['Cost/BOE'] = top_10['Cost/BOE'].apply(lambda x: f"${x:.2f}")
        st.dataframe(top_10, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("**Bottom 10 Producers**")
        bottom_10 = wells_filtered[wells_filtered['status'] == 'Active'].nsmallest(10, 'daily_production_boe')[
            ['well_id', 'basin', 'daily_production_boe', 'cost_per_boe']
        ].copy()
        bottom_10.columns = ['Well ID', 'Basin', 'Production (BOE/d)', 'Cost/BOE']
        bottom_10['Production (BOE/d)'] = bottom_10['Production (BOE/d)'].apply(lambda x: f"{x:.0f}")
        bottom_10['Cost/BOE'] = bottom_10['Cost/BOE'].apply(lambda x: f"${x:.2f}")
        st.dataframe(bottom_10, use_container_width=True, hide_index=True)

    # Export
    csv = wells_filtered.to_csv(index=False)
    st.download_button(
        label="Download Full Well Dataset (CSV)",
        data=csv,
        file_name="sample_petroleum_well_performance.csv",
        mime="text/csv",
    )


# =============================================================================
# PAGE 3: ECONOMICS & COMMODITY EXPOSURE
# =============================================================================
elif page == "Economics & Commodity":
    st.markdown('<div class="page-title">Economics & Commodity Exposure</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Price sensitivity, hedging positions, and scenario analysis</div>', unsafe_allow_html=True)

    # Commodity Price Cards
    st.markdown('<div class="section-header">Current Commodity Prices</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    current_oil = production_filtered.iloc[-1]['oil_price']
    current_gas = production_filtered.iloc[-1]['gas_price']
    breakeven = wells_df['cost_per_boe'].mean() / 0.85  # Simplified breakeven

    with col1:
        st.markdown(create_kpi_card(
            "WTI Crude",
            f"${current_oil:.2f}/bbl",
            f"+{((current_oil - 72)/72*100):.1f}%",
            "vs 30-day avg"
        ), unsafe_allow_html=True)

    with col2:
        st.markdown(create_kpi_card(
            "Henry Hub Natural Gas",
            f"${current_gas:.2f}/MMBtu",
            f"+{((current_gas - 2.75)/2.75*100):.1f}%",
            "vs 30-day avg"
        ), unsafe_allow_html=True)

    with col3:
        st.markdown(create_kpi_card(
            "Corporate Breakeven",
            f"${breakeven:.2f}/BOE",
            f"-${(38 - breakeven):.2f}",
            "vs industry avg"
        ), unsafe_allow_html=True)

    # Hedge Position Gauges
    st.markdown('<div class="section-header">Hedge Positions by Quarter</div>', unsafe_allow_html=True)

    hedge_data = [
        ('Q1 2026', 85),
        ('Q2 2026', 72),
        ('Q3 2026', 45),
        ('Q4 2026', 20),
    ]

    cols = st.columns(4)
    for i, (quarter, pct) in enumerate(hedge_data):
        with cols[i]:
            fig_gauge = go.Figure(go.Indicator(
                mode='gauge+number',
                value=pct,
                number={'suffix': '%'},
                title={'text': quarter, 'font': {'size': 14}},
                gauge={
                    'axis': {'range': [0, 100], 'tickwidth': 1},
                    'bar': {'color': COLORS['primary']},
                    'steps': [
                        {'range': [0, 30], 'color': '#ffcdd2'},
                        {'range': [30, 60], 'color': '#fff9c4'},
                        {'range': [60, 100], 'color': '#c8e6c9'},
                    ],
                    'threshold': {
                        'line': {'color': 'red', 'width': 2},
                        'thickness': 0.75,
                        'value': 50,
                    },
                },
            ))
            fig_gauge.update_layout(
                height=200,
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_gauge, use_container_width=True)

    # Scenario Analysis
    st.markdown('<div class="section-header">Scenario Analysis</div>', unsafe_allow_html=True)

    # Style the dataframe
    scenario_display = scenarios_df.copy()
    scenario_display['oil_price'] = scenario_display['oil_price'].apply(lambda x: f"${x}")
    scenario_display['gas_price'] = scenario_display['gas_price'].apply(lambda x: f"${x:.2f}")
    scenario_display['revenue_mm'] = scenario_display['revenue_mm'].apply(lambda x: f"${x:,}M")
    scenario_display['ebitda_mm'] = scenario_display['ebitda_mm'].apply(lambda x: f"${x:,}M")
    scenario_display['margin_pct'] = scenario_display['margin_pct'].apply(lambda x: f"{x:.1f}%")
    scenario_display.columns = ['Scenario', 'WTI Price', 'Gas Price', 'Revenue', 'EBITDA', 'Margin']

    st.dataframe(scenario_display, use_container_width=True, hide_index=True)

    # Price Sensitivity Chart
    st.markdown('<div class="section-header">Revenue Sensitivity to Oil Price</div>', unsafe_allow_html=True)

    # Generate sensitivity data
    oil_prices = np.arange(40, 105, 5)
    base_production = 85000 * 365  # Annual BOE
    revenues = []
    for price in oil_prices:
        # Simplified revenue calculation (85% oil, 15% gas equivalent)
        revenue = (base_production * 0.85 * price + base_production * 0.15 * 3.0 * 6) / 1e6
        revenues.append(revenue)

    fig_sens = go.Figure()
    fig_sens.add_trace(go.Scatter(
        x=oil_prices,
        y=revenues,
        mode='lines+markers',
        name='Revenue',
        line=dict(color=COLORS['primary'], width=3),
        fill='tozeroy',
        fillcolor='rgba(31, 71, 136, 0.1)',
    ))

    # Add breakeven line
    breakeven_oil = 48  # Simplified
    fig_sens.add_vline(x=breakeven_oil, line_dash='dash', line_color='red',
                       annotation_text=f'Breakeven: ${breakeven_oil}', annotation_position='top left')

    # Add current price marker
    fig_sens.add_vline(x=current_oil, line_dash='solid', line_color=COLORS['secondary'],
                       annotation_text=f'Current: ${current_oil:.0f}', annotation_position='top right')

    fig_sens.update_layout(
        height=350,
        margin=dict(l=0, r=0, t=30, b=0),
        xaxis_title='WTI Oil Price ($/bbl)',
        yaxis_title='Annual Revenue ($M)',
        plot_bgcolor='white',
        hovermode='x',
    )
    fig_sens.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    fig_sens.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')

    st.plotly_chart(fig_sens, use_container_width=True)

    # Top Wells by IRR
    st.markdown('<div class="section-header">Top 10 Wells by Estimated IRR</div>', unsafe_allow_html=True)

    # Generate IRR data (simplified calculation)
    np.random.seed(42)
    wells_irr = wells_filtered.copy()
    wells_irr['irr_pct'] = (100 - wells_irr['cost_per_boe']) * 0.8 + np.random.uniform(-5, 10, len(wells_irr))
    wells_irr['cumulative_production'] = wells_irr['daily_production_boe'] * (datetime.now() - wells_irr['drill_date']).dt.days

    top_irr = wells_irr.nlargest(10, 'irr_pct')[['well_id', 'basin', 'irr_pct', 'cumulative_production', 'daily_production_boe']].copy()
    top_irr.columns = ['Well ID', 'Basin', 'IRR %', 'Cumulative Production (BOE)', 'Current Rate (BOE/d)']
    top_irr['IRR %'] = top_irr['IRR %'].apply(lambda x: f"{x:.1f}%")
    top_irr['Cumulative Production (BOE)'] = top_irr['Cumulative Production (BOE)'].apply(lambda x: f"{x:,.0f}")
    top_irr['Current Rate (BOE/d)'] = top_irr['Current Rate (BOE/d)'].apply(lambda x: f"{x:.0f}")

    st.dataframe(top_irr, use_container_width=True, hide_index=True)


# =============================================================================
# PAGE 4: OPERATIONS & COMPLIANCE
# =============================================================================
elif page == "Operations & Compliance":
    st.markdown('<div class="page-title">Operations & Compliance</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Operational metrics, compliance tracking, and regulatory deadlines</div>', unsafe_allow_html=True)

    # Production vs Forecast
    st.markdown('<div class="section-header">Production vs Forecast (Last 12 Months)</div>', unsafe_allow_html=True)

    fig_forecast = go.Figure()
    fig_forecast.add_trace(go.Bar(
        x=monthly_df['month'].dt.strftime('%b %Y'),
        y=monthly_df['forecast_boe'],
        name='Forecast',
        marker_color='rgba(31, 71, 136, 0.3)',
    ))
    fig_forecast.add_trace(go.Bar(
        x=monthly_df['month'].dt.strftime('%b %Y'),
        y=monthly_df['actual_boe'],
        name='Actual',
        marker_color=COLORS['primary'],
    ))

    # Add variance line
    fig_forecast.add_trace(go.Scatter(
        x=monthly_df['month'].dt.strftime('%b %Y'),
        y=monthly_df['variance_pct'],
        name='Variance %',
        yaxis='y2',
        line=dict(color=COLORS['accent'], width=2),
        mode='lines+markers',
    ))

    fig_forecast.update_layout(
        height=350,
        margin=dict(l=0, r=50, t=30, b=0),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        barmode='group',
        plot_bgcolor='white',
        yaxis=dict(title='Production (BOE)', side='left'),
        yaxis2=dict(title='Variance %', side='right', overlaying='y', showgrid=False),
    )

    st.plotly_chart(fig_forecast, use_container_width=True)

    # Compliance Tracker
    st.markdown('<div class="section-header">Compliance Tracker</div>', unsafe_allow_html=True)

    # Sort by days until due
    compliance_sorted = compliance_df.sort_values('days_until_due')

    # Create styled table
    compliance_display = compliance_sorted.copy()
    compliance_display['due_date'] = compliance_display['due_date'].dt.strftime('%Y-%m-%d')

    def style_urgency(val):
        if val < 0:
            return 'background-color: #ffcdd2'
        elif val < 14:
            return 'background-color: #ffe0b2'
        elif val < 30:
            return 'background-color: #fff9c4'
        else:
            return 'background-color: #c8e6c9'

    def style_status(val):
        if val == 'Completed':
            return 'background-color: #c8e6c9'
        elif val == 'Overdue':
            return 'background-color: #ffcdd2'
        elif val == 'In Progress':
            return 'background-color: #fff9c4'
        else:
            return ''

    compliance_display = compliance_display[['requirement', 'category', 'due_date', 'status', 'days_until_due', 'owner']]
    compliance_display.columns = ['Requirement', 'Category', 'Due Date', 'Status', 'Days Until Due', 'Owner']

    st.dataframe(
        compliance_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            'Days Until Due': st.column_config.ProgressColumn(
                'Days Until Due',
                format='%d days',
                min_value=-30,
                max_value=90,
            ),
        }
    )

    # Operational Metrics
    st.markdown('<div class="section-header">Operational Metrics</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Uptime by Basin**")

        # Delaware uptime gauge
        fig_uptime1 = go.Figure(go.Indicator(
            mode='gauge+number',
            value=97.2,
            number={'suffix': '%'},
            title={'text': 'Delaware Basin', 'font': {'size': 14}},
            gauge={
                'axis': {'range': [90, 100]},
                'bar': {'color': COLORS['secondary']},
                'steps': [
                    {'range': [90, 95], 'color': '#ffcdd2'},
                    {'range': [95, 98], 'color': '#fff9c4'},
                    {'range': [98, 100], 'color': '#c8e6c9'},
                ],
            },
        ))
        fig_uptime1.update_layout(height=180, margin=dict(l=20, r=20, t=40, b=10))
        st.plotly_chart(fig_uptime1, use_container_width=True)

        # Midland uptime gauge
        fig_uptime2 = go.Figure(go.Indicator(
            mode='gauge+number',
            value=95.8,
            number={'suffix': '%'},
            title={'text': 'Midland Basin', 'font': {'size': 14}},
            gauge={
                'axis': {'range': [90, 100]},
                'bar': {'color': COLORS['secondary']},
                'steps': [
                    {'range': [90, 95], 'color': '#ffcdd2'},
                    {'range': [95, 98], 'color': '#fff9c4'},
                    {'range': [98, 100], 'color': '#c8e6c9'},
                ],
            },
        ))
        fig_uptime2.update_layout(height=180, margin=dict(l=20, r=20, t=40, b=10))
        st.plotly_chart(fig_uptime2, use_container_width=True)

    with col2:
        st.markdown("**Maintenance Backlog**")
        st.markdown("""
        <div class="metric-container" style="text-align: center; padding: 2rem;">
            <div style="font-size: 3rem; font-weight: 700; color: #f57c00;">23</div>
            <div style="color: #757575;">Work Orders Pending</div>
            <hr style="margin: 1rem 0;">
            <div style="display: flex; justify-content: space-around;">
                <div>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #c62828;">5</div>
                    <div style="font-size: 0.75rem; color: #757575;">Critical</div>
                </div>
                <div>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #f57c00;">8</div>
                    <div style="font-size: 0.75rem; color: #757575;">High</div>
                </div>
                <div>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #ffc107;">10</div>
                    <div style="font-size: 0.75rem; color: #757575;">Medium</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("**Safety Metrics MTD**")
        st.markdown("""
        <div class="metric-container" style="text-align: center; padding: 2rem;">
            <div style="font-size: 3rem; font-weight: 700; color: #2e7d32;">0</div>
            <div style="color: #757575;">Recordable Incidents</div>
            <hr style="margin: 1rem 0;">
            <div style="display: flex; justify-content: space-around;">
                <div>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #2e7d32;">847</div>
                    <div style="font-size: 0.75rem; color: #757575;">Days Since LTI</div>
                </div>
                <div>
                    <div style="font-size: 1.5rem; font-weight: 600; color: #1f4788;">12</div>
                    <div style="font-size: 0.75rem; color: #757575;">Near Misses</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Upcoming Deadlines Calendar View
    st.markdown('<div class="section-header">Upcoming Deadlines (Next 30 Days)</div>', unsafe_allow_html=True)

    upcoming = compliance_df[
        (compliance_df['days_until_due'] >= 0) &
        (compliance_df['days_until_due'] <= 30) &
        (compliance_df['status'] != 'Completed')
    ].sort_values('days_until_due')

    if len(upcoming) > 0:
        # Create a simple timeline
        fig_timeline = go.Figure()

        for i, (_, row) in enumerate(upcoming.iterrows()):
            color = get_urgency_color(row['days_until_due'])
            fig_timeline.add_trace(go.Scatter(
                x=[row['due_date']],
                y=[i],
                mode='markers+text',
                marker=dict(size=20, color=color),
                text=[row['requirement'][:30] + '...' if len(row['requirement']) > 30 else row['requirement']],
                textposition='middle right',
                textfont=dict(size=11),
                hovertemplate=f"<b>{row['requirement']}</b><br>Due: {row['due_date'].strftime('%Y-%m-%d')}<br>Owner: {row['owner']}<extra></extra>",
                showlegend=False,
            ))

        fig_timeline.update_layout(
            height=max(200, len(upcoming) * 40),
            margin=dict(l=0, r=0, t=10, b=10),
            xaxis_title='',
            yaxis=dict(showticklabels=False, showgrid=False),
            plot_bgcolor='white',
        )
        fig_timeline.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')

        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        st.info("No upcoming deadlines in the next 30 days.")

    # Export compliance data
    csv = compliance_df.to_csv(index=False)
    st.download_button(
        label="Download Compliance Report (CSV)",
        data=csv,
        file_name="sample_petroleum_compliance.csv",
        mime="text/csv",
    )


# =============================================================================
# FOOTER - CONTACT SECTION
# =============================================================================
st.markdown("---")

with st.expander("Interested in a custom dashboard for your company?"):
    st.markdown("""
    **This demo showcases what's possible with unified operational intelligence.**

    We can build a custom version for your company that integrates with your:
    - Production data systems (SCADA, historians)
    - Financial systems (ERP, accounting)
    - Regulatory databases (TRRC, BLM, EPA)
    - Land management systems
    - HSE tracking systems

    **Contact us to discuss your needs:**
    
    📧 **Email:** iyanjgodwin@gmail.com
    
    **Or fill out the form below:**
    """)

    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Your Name", key="contact_name")
        st.text_input("Company", key="contact_company")
    with col2:
        st.text_input("Email", key="contact_email")
        st.text_input("Phone", key="contact_phone")

    st.text_area("Tell us about your operational intelligence needs", key="contact_message")

    if st.button("Submit Inquiry", type="primary"):
        # Get form data
        name = st.session_state.get("contact_name", "")
        company = st.session_state.get("contact_company", "")
        email = st.session_state.get("contact_email", "")
        phone = st.session_state.get("contact_phone", "")
        message = st.session_state.get("contact_message", "")
        
        if name and email and message:
            # Create mailto link with form data
            mailto_subject = f"Dashboard Inquiry from {company if company else name}"
            mailto_body = f"""
Name: {name}
Company: {company}
Email: {email}
Phone: {phone}

Message:
{message}
            """
            
            st.success(f"""
            Thank you for your interest! 
            
            Please send your inquiry to: **iyanjgodwin@gmail.com**
            
            You can copy the information below:
            
            ---
            **Name:** {name}  
            **Company:** {company}  
            **Email:** {email}  
            **Phone:** {phone}  
            **Message:** {message}
            """)
        else:
            st.warning("Please fill in at least your name, email, and message.")

# Final timestamp
st.markdown(f"""
<div class="timestamp">
    Sample Petroleum Corp | Operational Intelligence Dashboard<br>
    Data refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} CT | All data is synthetic for demonstration purposes
</div>
""", unsafe_allow_html=True)
