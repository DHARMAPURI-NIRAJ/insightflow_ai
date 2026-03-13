# InsightFlow AI — Business Review Intelligence Platform

A fully functional Flask-based SaaS platform that collects reviews from Google Business Profile and Amazon, runs NLP analysis, and generates actionable business insights.

---

## 🚀 Quick Start

### 1. Clone / extract the project
```bash
cd insightflow_ai
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** PyTorch and HuggingFace Transformers are large (~2–4 GB). First run will also download NLP models. Ensure you have enough disk space and a stable internet connection.

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env and set a strong SECRET_KEY
```

### 5. Run the application
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🏗️ Project Structure

```
insightflow_ai/
├── app.py                          # Flask app factory + entry point
├── config.py                       # Configuration classes
├── requirements.txt
├── .env.example
│
├── models/
│   ├── __init__.py                 # SQLAlchemy init + db.create_all()
│   ├── user.py                     # User model (auth)
│   ├── business_profile.py         # Business URLs
│   ├── review.py                   # Review + SurveyData models
│   ├── analysis.py                 # NLP analysis results
│   └── insight.py                  # Generated insights
│
├── routes/
│   ├── auth_routes.py              # Register / Login / Logout
│   ├── dashboard_routes.py         # Dashboard + Insights History
│   ├── profile_routes.py           # Business Profile + Survey Upload
│   └── analysis_routes.py          # API endpoints for pipeline
│
├── services/
│   ├── google_reviews_scraper.py   # Google Maps review scraper
│   ├── amazon_reviews_scraper.py   # Amazon product review scraper
│   ├── survey_parser.py            # CSV/Excel survey parser
│   ├── nlp_pipeline.py             # Sentiment, emotion, topics, keywords
│   └── insight_engine.py           # Insight + recommendation generation
│
├── utils/
│   ├── text_cleaner.py             # Text normalization
│   └── data_preprocessor.py        # DataFrame processing
│
├── templates/
│   ├── base.html                   # Sidebar shell + auth layout
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html              # Main analytics dashboard
│   ├── profile_setup.html
│   ├── survey_upload.html
│   └── insights.html
│
├── static/
│   ├── css/style.css               # Complete design system (dark theme)
│   └── js/dashboard.js             # Chart.js rendering + pipeline trigger
│
└── uploads/                        # Survey file uploads
```

---

## ✨ Features

| Feature | Details |
|---|---|
| **User Auth** | Register, login, logout with bcrypt password hashing |
| **Business Profile** | Connect Google Maps URL, Amazon URL, Flipkart, Twitter, Website |
| **Google Reviews** | Scrapes Google Maps business reviews via requests + BeautifulSoup |
| **Amazon Reviews** | Scrapes product reviews by extracting ASIN from URL |
| **Survey Import** | Upload CSV/Excel files with auto-column detection |
| **Sentiment Analysis** | `distilbert-base-uncased-finetuned-sst-2-english` |
| **Emotion Detection** | `j-hartmann/emotion-english-distilroberta-base` (anger, joy, sadness…) |
| **Topic Modeling** | BERTopic with sentence-transformers embeddings |
| **Keyword Extraction** | KeyBERT with MMR diversity |
| **Insight Engine** | Pain points, strengths, actionable recommendations |
| **Dashboard** | Chart.js: sentiment pie, rating bar, emotion polar, trend line |
| **One-Click Pipeline** | Generate Insights button runs full collect → analyze → insight flow |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/full-pipeline` | Collect + Analyze + Generate (one-click) |
| POST | `/api/collect-reviews` | Collect reviews from configured sources |
| POST | `/api/run-analysis` | Run NLP on unanalyzed reviews |
| POST | `/api/generate-insights` | Generate insights from analysis results |
| GET | `/api/dashboard-data` | Return all chart data as JSON |

---

## 🔒 Notes on Web Scraping

**Google:** Direct scraping of Google Maps is heavily rate-limited. The scraper attempts multiple strategies and gracefully falls back to representative sample data if blocked. For production, integrate the **Google My Business API** or **Places API** for reliable review access.

**Amazon:** Amazon blocks scrapers aggressively. The scraper uses rotating User-Agent headers and request delays. For production, use the **Amazon Product Advertising API** or a service like **Rainforest API**.

---

## 🗄️ Database

Default: **SQLite** (`insightflow.db` in project root)  
For PostgreSQL: set `DATABASE_URL=postgresql://user:pass@host/dbname` in `.env`

---

## 📦 Key Dependencies

- Flask 3.0 + Flask-Login + Flask-SQLAlchemy
- HuggingFace Transformers (DistilBERT, distilroberta)
- BERTopic + sentence-transformers
- KeyBERT
- requests + BeautifulSoup4
- pandas + openpyxl
- Bootstrap 5 + Chart.js
