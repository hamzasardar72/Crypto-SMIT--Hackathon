# ⚡ CryptoPulse: Real-Time Analytics Platform

A professional, high-fidelity crypto analytics dashboard with a "Simple Binance" aesthetic. This platform features a robust ETL pipeline, real-time market telemetry, and interactive data visualizations.

## 🚀 Key Features
- **Binance-Style UI**: A clean, data-first dashboard using official Binance Gold and Dark branding.
- **Dynamic Themes**: Dual-mode support (Light/Dark) with adaptive text and chart templates.
- **Asset Intelligence Pop-ups**: Deep-dive modals providing real-time technical snapshots for individual assets.
- **Robust ETL Pipeline**: Automated data extraction, transformation, and loading into a local SQLite/PostgreSQL node.
- **Advanced Visualization**: High-precision Plotly charts for sector composition, volatility ranking, and comparative performance.

## 🛠️ Tech Stack
- **Frontend**: Streamlit, Plotly, Font Awesome 6.
- **Backend**: Python 3.x, SQLAlchemy, APScheduler.
- **Database**: SQLite (Zero-Setup) or PostgreSQL.

## 🏁 Getting Started

### 1. Prerequisites
- Python 3.8+
- Git

### 2. Installation
```bash
git clone <your-repo-url>
cd crypto-analytics-platform
```

### 3. Quick Start (Windows)
Simply run the launcher to set up the environment, install dependencies, and start all modules automatically:
```powershell
./start.bat
```

## 🏗️ Architecture
The platform follows a modular ETL-Analysis-Dashboard architecture:
1. **Extraction**: Background orchestrator fetches data from external APIs.
2. **Persistence**: Structured data is stored in the local telemetry node.
3. **Analysis**: Core module performs SQL/Pandas-based trend and volatility analysis.
4. **Interface**: Streamlit dashboard visualizes real-time intelligence with interactive reports.

---
*Created for the Hackathon - Built for Performance.*
