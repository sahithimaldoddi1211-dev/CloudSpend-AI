# CloudSpend AI

**AI-Powered Student Expense Analytics Dashboard**

\---

## Features

* **JWT Authentication** — register, login, secure sessions
* **Expense Tracking** — add, view, delete expenses with category tagging
* **AI Anomaly Detection** — Isolation Forest flags unusual spending in real time
* **Budget Forecasting** — linear extrapolation projects month-end spend per category
* **NLP Chat Interface** — ask questions about your spending in plain English (uses Claude API or rule-based fallback)
* **Interactive Dashboard** — pie charts, bar charts, trend graphs via Recharts
* **Dockerized** — one command to run everything

\---

## Quick Start

### Prerequisites

* [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### 1\. Clone / enter the project folder

```bash
cd cloudspend
```

### 2\. Set your Anthropic API key (optional but enables full NLP)

Edit `.env`:

```
ANTHROPIC\\\_API\\\_KEY=your\\\_key\\\_here
```

If you skip this, the AI assistant uses a smart rule-based fallback — everything still works.

### 3\. Run

```bash
docker-compose up --build
```

### 4\. Open

|Service|URL|
|-|-|
|Frontend|http://localhost:3000|
|Backend API docs|http://localhost:8000/docs|
|Health check|http://localhost:8000/health|

\---

## Architecture

```
cloudspend/
├── docker-compose.yml          # Orchestrates all services
├── .env                        # API keys and secrets
├── backend/                    # FastAPI Python app
│   ├── app/
│   │   ├── main.py             # Entry point, CORS, routes
│   │   ├── database.py         # SQLAlchemy + PostgreSQL
│   │   ├── models/models.py    # User, Expense ORM models
│   │   ├── schemas/schemas.py  # Pydantic request/response models
│   │   ├── services/
│   │   │   └── auth\\\_service.py # JWT auth, bcrypt hashing
│   │   ├── ai/
│   │   │   ├── anomaly.py      # Isolation Forest + forecasting
│   │   │   └── nlp.py          # Claude API NLP + rule-based fallback
│   │   └── routers/
│   │       ├── auth.py         # /api/auth/\\\*
│   │       ├── expenses.py     # /api/expenses/\\\*
│   │       ├── analytics.py    # /api/analytics/\\\*
│   │       └── ai\\\_router.py    # /api/ai/\\\*
└── frontend/                   # React 18 app
    └── src/
        ├── App.js              # Routing
        ├── AuthContext.js      # Auth state
        ├── api/client.js       # Axios API client
        ├── components/
        │   └── Navbar.js
        └── pages/
            ├── LoginPage.js    # Sign in / Sign up
            ├── Dashboard.js    # Overview + charts
            ├── ExpensesPage.js # Add / list / delete expenses
            ├── AnalyticsPage.js# Detailed analytics + anomalies
            └── AIPage.js       # NLP chat interface
```

## Tech Stack

|Layer|Technology|
|-|-|
|Backend|Python 3.11, FastAPI, SQLAlchemy, Alembic|
|Database|PostgreSQL 15 (Docker)|
|Auth|JWT (python-jose), bcrypt (passlib)|
|AI — Anomaly|scikit-learn Isolation Forest|
|AI — Forecast|Linear extrapolation (NumPy)|
|AI — NLP|Anthropic Claude API (claude-haiku-4-5)|
|Frontend|React 18, Recharts, React Router v6, Axios|
|Deployment|Docker Compose|

## API Endpoints

|Method|Path|Description|
|-|-|-|
|POST|/api/auth/register|Create account|
|POST|/api/auth/login|Login, get JWT|
|GET|/api/auth/me|Current user|
|PUT|/api/auth/budget|Update monthly budget|
|GET|/api/expenses/|List expenses (filterable)|
|POST|/api/expenses/|Add expense (auto anomaly-scored)|
|DELETE|/api/expenses/{id}|Delete expense|
|GET|/api/analytics/summary|Monthly summary|
|GET|/api/analytics/forecast|Month-end forecast|
|GET|/api/analytics/trends|Multi-month trends|
|GET|/api/analytics/anomalies|Flagged expenses|
|POST|/api/ai/query|NLP question answering|
|GET|/api/ai/status|AI component status|

\---