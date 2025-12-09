# 🎪 Market Analyzer Web Application

Flask web application for collecting and analyzing market opportunities based on demographic data and cultural events.

## 📋 Features

### ✅ Core Functionality
- **Web Form** for submitting event suggestions
- **Real-time Analysis** using Edmonton census data (2021)
- **International Days Integration** from diainternacionalde.com
- **Multi-source Recommendations** combining:
  - Market analysis (demographic data)
  - User suggestions (crowdsourced)
  - International days (scraped)

### 🔌 API Endpoints
- `GET /` - Web form interface
- `POST /suggest` - Submit event suggestions
- `GET /analyze-suggestions` - Get analyzed recommendations
- `GET /combined-recommendations` - All data sources combined
- `GET /data-explorer` - Browse JSON data

## 🛠️ Technology Stack

- **Backend:** Python, Flask
- **Data Analysis:** market_analyzer library (custom)
- **Data Sources:** Statistics Canada 2021 Census, diainternacionalde.com
- **Frontend:** HTML, CSS, JavaScript
- **Data Format:** JSON, CSV

## 📊 Data Flow
```
User Suggestions → Flask App → Analysis Engine → Recommendations
↑ ↓
Scraped Events → Integration → Combined Output
```

## 🚀 Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Scarleth6o6/market_analyzer_web.git
cd market_analyzer_web

# 2. Install dependencies
pip install flask pandas requests beautifulsoup4

# 3. Run the application
python app.py

# 4. Open in browser
# http://localhost:5000/
``` 
## 🔧 Configuration
1. Market Analyzer Integration: Ensure market_analyzer library is in the same directory level

2. Data Storage: User suggestions are saved in data/events.json

3. Scraped Data: International days saved in data/international_days_formatted.json

## 📁 Project Structure
```
market_analyzer_web/
├── app.py                    # Main Flask application
├── templates/               # HTML templates
│   └── index.html          # Main form interface
├── data/                   # Data storage (gitignored)
├── web_scraper.py          # International days scraper
└── requirements.txt        # Python dependencies
```
## 🎯 Use Cases
Market Research for businesses in Edmonton

- Event Planning based on demographic composition
- Cultural Programming for diverse communities
- Portfolio Project demonstrating full-stack data skills

## 🔗 Related Projects
- **[market_analyzer](https://github.com/Scarleth6o6/market_analyzer_web)** - Core analysis library

## 📄 License
MIT License

## 👤 Author
Scarleth San Martin - Data Analyst| Data Scientist & Developer

