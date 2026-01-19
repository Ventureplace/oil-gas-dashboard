# Sample Petroleum Corp - Operational Intelligence Dashboard

A professional oil & gas operational intelligence dashboard built with Streamlit, demonstrating unified operational visibility for a mid-cap Permian Basin operator.

## Overview

This dashboard showcases what unified operational intelligence looks like for an oil & gas company, featuring:

- **447 wells** across Delaware and Midland Basins
- **~85,000 BOE/day** production
- **~$1.2B** annual revenue
- Real-time KPIs, interactive maps, and compliance tracking

> **Note:** All data is synthetic and for demonstration purposes only.

## Features

### Page 1: Executive Overview
- Real-time KPI cards (production, revenue, costs, well count)
- 90-day production trend chart with basin breakdown
- Basin comparison metrics
- Alert notifications for compliance items

### Page 2: Asset Performance
- Interactive scatter map of wells colored by performance tier
- Basin summary statistics table
- Production distribution histogram with percentile markers
- Top/bottom producer rankings

### Page 3: Economics & Commodity Exposure
- Current commodity price cards
- Quarterly hedge position gauges
- Scenario analysis (Bear/Base/Bull cases)
- Price sensitivity curves
- Top wells by IRR

### Page 4: Operations & Compliance
- Production vs forecast comparison
- Color-coded compliance tracker
- Operational metrics (uptime, maintenance backlog, safety)
- Upcoming deadline timeline

## Quick Start

### Local Development

```bash
# Clone or download the repository
cd "oil & gas sample"

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

### Deploy to Streamlit Cloud

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select your repository and `app.py` as the main file
5. Click "Deploy"

## Project Structure

```
oil & gas sample/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Dependencies

- `streamlit>=1.28.0` - Web framework
- `pandas>=2.0.0` - Data manipulation
- `numpy>=1.24.0` - Numerical operations
- `plotly>=5.18.0` - Interactive charts
- `python-dateutil>=2.8.2` - Date utilities

## Color Scheme

| Color | Hex | Usage |
|-------|-----|-------|
| Primary | `#1f4788` | Headers, primary actions |
| Secondary | `#2e7d32` | Success states, positive metrics |
| Accent | `#f57c00` | Warnings, attention items |
| Danger | `#c62828` | Errors, negative metrics |
| Delaware Basin | `#1976d2` | Basin-specific charts |
| Midland Basin | `#388e3c` | Basin-specific charts |

## Customization

### Modifying Company Data

Edit the data generation functions in `app.py`:
- `generate_well_data()` - Well-level attributes
- `generate_production_history()` - Daily production
- `generate_compliance_data()` - Compliance items
- `generate_economic_scenarios()` - Scenario analysis

### Adjusting Styling

Custom CSS is defined at the top of `app.py` in the `st.markdown()` block. Key classes:
- `.kpi-card` - KPI card styling
- `.section-header` - Section headers
- `.metric-container` - Metric boxes

## Screenshots

### Executive Overview
```
┌─────────────────────────────────────────────────────────────┐
│  SAMPLE PETROLEUM   │  Production   Revenue   Cost   Wells  │
│  OPERATIONAL        │  85.2K BOE    $98M     $28.50  424    │
│  INTELLIGENCE       │  +2.1%        +3.2%    -$1.25  +3     │
├─────────────────────┼───────────────────────────────────────┤
│  Navigation         │  [90-Day Production Trend Chart]      │
│  ○ Executive        │  ═══════════════════════════════════  │
│  ○ Assets           │                                       │
│  ○ Economics        │  [Basin Comparison Charts]            │
│  ○ Operations       │  Delaware ████████  Midland ██████    │
└─────────────────────┴───────────────────────────────────────┘
```

### Asset Performance
```
┌─────────────────────────────────────────────────────────────┐
│  Well Location Map                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  🟢 High Producer    🟡 Medium    🔴 Low           │   │
│  │      ·  ·                                            │   │
│  │    ·  · ·  ·     ← Delaware Basin                   │   │
│  │      ·  ·  ·                                         │   │
│  │                    ·  ·                              │   │
│  │                  ·  · ·  ← Midland Basin            │   │
│  └─────────────────────────────────────────────────────┘   │
│  [Production Distribution Histogram]                        │
└─────────────────────────────────────────────────────────────┘
```

### Economics & Commodity
```
┌─────────────────────────────────────────────────────────────┐
│  WTI: $78.45    Gas: $2.85    Breakeven: $33.50           │
│                                                             │
│  Hedge Positions                                            │
│  Q1: [████████85%]  Q2: [██████72%]                       │
│  Q3: [████45%    ]  Q4: [██20%      ]                     │
│                                                             │
│  [Price Sensitivity Curve]                                  │
│  Revenue $M                                                 │
│      │    ╱                                                │
│      │  ╱                                                  │
│      │╱                                                    │
│      └────────────────── Oil Price $/bbl                   │
└─────────────────────────────────────────────────────────────┘
```

## License

This is a demonstration project. Feel free to use and modify for your own purposes.

## Contact

For custom implementations or questions about building operational intelligence dashboards for your oil & gas company, use the contact form within the dashboard or reach out directly.
