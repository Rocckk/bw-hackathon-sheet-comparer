# Spreadsheet Comparer - AI-Powered Sheet Analysis Tool

A web application that helps QA engineers quickly compare large spreadsheets and get AI-powered insights about what changed and why.

## 🎯 Project Overview

**Purpose:** Enable QA teams to compare test result spreadsheets efficiently with intelligent diff analysis and AI-powered regression detection.

**Tech Stack:**
- **Frontend:** Vue 3 + Vite + TypeScript + Tailwind CSS
- **Backend:** FastAPI + Python 3.10+
- **AI/LLM:** Google Gemini API
- **Logging:** Coralogix
- **Deployment:** Netlify (frontend) + Render.com (backend)

## 🚀 Getting Started

### Prerequisites

- Python 3.10+ (backend)
- Node.js 16+ (frontend)
- Git

### Backend Setup

1. **Create Python virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   # Copy and edit the .env file with your API keys
   cp .env.example .env
   ```

4. **Run the backend:**
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   
   Backend will be available at: **http://localhost:8000**
   - API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

### Frontend Setup

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Run the development server:**
   ```bash
   npm run dev
   ```
   
   Frontend will be available at: **http://localhost:3000**

### Verify Local Setup

1. Backend health check:
   ```bash
   curl http://localhost:8000/health
   ```

2. Frontend loads in browser:
   - Visit http://localhost:3000
   - You should see the welcome page

## 📋 Project Structure

```
.
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models/
│   │   ├── services/
│   │   ├── routers/
│   │   ├── utils/
│   │   └── middleware/
│   ├── requirements.txt
│   └── .env (gitignored)
├── frontend/                   # Vue 3 + Vite
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── CLAUDE.md                   # Implementation guide
└── README.md                   # This file
```

## 🔐 Security Notes

- `.env` files are gitignored (never commit credentials)
- Use `.env.example` as template
- API keys stored only locally during development
- Set environment variables through Render/Netlify dashboards before production

## 🛠️ Development Commands

### Backend
```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm run dev
```

## 📚 Implementation Phases

- **Phase 0:** Environment Setup ✅
- **Phase 1:** File Parsing & Diff Engine
- **Phase 2:** UI & Integration
- **Phase 3:** AI Analysis
- **Phase 4:** Deployment

See `CLAUDE.md` for detailed implementation roadmap and task checklist.

## 🌐 Deployment

- **Backend:** Render.com (free tier: 750 hours/month)
- **Frontend:** Netlify (free tier: 300 build minutes/month)

## 📝 API Endpoints (To Be Implemented)

```
POST   /api/upload              - Upload files
POST   /api/compare             - Compare spreadsheets
POST   /api/ai/analyze          - Get AI analysis
GET    /api/health              - Health check
```