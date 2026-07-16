# Spreadsheet Comparer - Implementation Guide

## Project Context

**Goal:** Build a hackathon MVP for comparing spreadsheets with AI-powered analysis.

**User:** QA engineers analyzing large test result spreadsheets.

**Timeline:** 3-4 weeks, 2 developers (98 hours MVP work).

**Tech Stack:**
- Frontend: Vue 3 + Vite + TypeScript + Tailwind CSS
- Backend: FastAPI (Python 3.10+)
- AI: Google Gemini API
- Logging: Coralogix
- Deployment: Render.com (backend) + Netlify (frontend)

## 🔐 Credentials & Environment Setup

**Local .env Setup (NEVER commit to git):**

The `.backend/.env` file contains:
- `CORALOGIX_API_KEY_MAIN` - Base64 encoded
- `GCP_VERTEX_SERVICE_ACCOUNT_KEY` - Base64 encoded
- `GOOGLE_GEMINI2_FLASH_MODEL_API_KEY` - Base64 encoded

**In .gitignore:**
```
.env
.env.local
```

**Before Deployment (Render/Netlify):**
- Set environment variables in Render.com dashboard (not in code)
- Set environment variables in Netlify dashboard (not in code)
- Never paste credentials in code or commit history

## 📋 Implementation Checklist

### Phase 0: Environment Setup ✅ DONE
- [x] Backend FastAPI scaffold with health endpoint
- [x] Frontend Vue 3 + Vite + TypeScript scaffold
- [x] Tailwind CSS configured
- [x] Pinia store ready
- [x] .env configuration (local + example)
- [x] CORS middleware configured
- [x] Project structure created

**Next Step:** Run local verification
```bash
# Terminal 1 - Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev

# Terminal 3 - Verify
curl http://localhost:8000/health
# Open http://localhost:3000 in browser
```

---

### Phase 1: File Parsing & Diff Engine (~12-14 hours)

#### 1.1: File Parser Service
**Location:** `backend/app/services/parser/`

**Files to create:**
- `excel_parser.py` - Parse .xlsx files with openpyxl
- `csv_parser.py` - Parse .csv files with pandas
- `ods_parser.py` - Parse .ods files with ezodf
- `base_parser.py` - Abstract base parser interface

**Implementation Details:**
```python
# ExcelParser.parse(file_path) -> Sheet object
# - Read cell values, preserving data types
# - Handle empty cells, merged cells
# - Return normalized Sheet: {rows: [{cells: [...]}]}

# CSVParser.parse(file_path) -> Sheet object
# - Auto-detect encoding
# - Detect headers vs no headers
# - Normalize to Sheet format

# ODSParser.parse(file_path) -> Sheet object
# - Extract data from ODS
# - Handle formatting metadata
# - Normalize to Sheet format
```

**Tests:**
- Create `tests/test_parsers.py`
- Test each format with sample files
- Test edge cases: empty cells, numbers vs strings, special characters

#### 1.2: Diff Engine
**Location:** `backend/app/services/diff/engine.py`

**Core Algorithm:**
```python
class DiffEngine:
    def compare(sheet1: Sheet, sheet2: Sheet) -> DiffResult
    # 1. Row Matching: identify which rows correspond
    #    - Exact match if same row count
    #    - Fuzzy match with Levenshtein distance
    #    - Detect insertions/deletions
    # 2. Cell Diffing: compare matched rows
    #    - Classify: ADDED, REMOVED, MODIFIED, UNCHANGED
    #    - Track old -> new values
    # 3. Statistics: count changes, calculate percentages
```

**Returns:**
```python
DiffResult(
    rows: [
        RowDiff(
            row_number: int,
            row_status: "matched" | "inserted" | "deleted",
            cells: [CellChange(col, before, after, change_type)],
            change_count: int
        )
    ],
    stats: DiffStats(
        total_rows, matched_rows, inserted_rows, deleted_rows,
        total_changes, changed_rows, percent_changed
    )
)
```

**Tests:**
- Create `tests/test_diff_engine.py`
- Test with synthetic spreadsheets
- Test row matching (exact, fuzzy, insertions/deletions)
- Test cell-level changes
- Performance: 1000+ row sheets should process < 5 seconds

#### 1.3: Upload Handler
**Location:** `backend/app/routers/upload.py`

**Endpoints:**
```
POST /api/upload
- Accept: multipart form with 2 files
- Validate: file types (.xlsx, .csv, .ods), sizes (< 10MB each)
- Save: to /tmp/uploads/{session_id}/
- Return: {upload_session_id, file1_name, file2_name}

POST /api/compare
- Accept: {upload_session_id}
- Load: both files from temp storage
- Run: diff algorithm
- Return: DiffResult JSON
- Cleanup: delete temp files after response
```

**Error Handling:**
- 400: Invalid file types
- 413: File too large
- 422: Validation error
- 500: Processing error

**Tests:**
- Upload valid files
- Reject invalid formats
- Reject oversized files
- Verify diff output matches expected format

---

### Phase 2: Frontend UI & Integration (~16 hours)

#### 2.1: File Uploader Component
**Location:** `frontend/src/components/FileUploader.vue`

**Features:**
- Drag-and-drop zone for 2 files
- File type validation (show error for unsupported types)
- File size validation (show error > 10MB)
- Progress bar during upload
- "Compare Files" button (disabled until 2 files selected)
- Error messages with user-friendly text

**State Management (Pinia):**
```typescript
uploadStore:
  - files: [File, File | null]
  - uploading: boolean
  - uploadProgress: 0-100
  - errors: string[]
  - sessionId: string | null
```

#### 2.2: Diff Viewer Component
**Location:** `frontend/src/components/DiffViewer.vue`

**Layout:**
```
┌─────────────────────────────────────┐
│ Original File    │  Modified File   │
├──────────────────┼──────────────────┤
│ Row | Cells...   │ Row | Cells...   │
│ 1   │ A | B      │ 1   │ A | B      │
│ 2   │ C | D      │ 2   │ C | D'     │  <- Modified (yellow)
│ +   │ E | F      │     │            │  <- Added (green)
│     │            │ 3   │ G | H      │  <- New row
├──────────────────┴──────────────────┤
│ Changes: 3 total, 2% changed        │
└─────────────────────────────────────┘
```

**Features:**
- Two-column layout (Original vs Modified)
- Row numbers and row status indicators (✓, +, -)
- Cell data with inline diff highlighting
  - Green: additions
  - Red: deletions
  - Yellow: modifications
- Summary panel (totals, percentages)
- Scrollable with virtualization for 1000+ rows
- Keyboard shortcuts (↑↓ navigate, space scroll-sync)

**State Management:**
```typescript
diffStore:
  - diffResult: DiffResult | null
  - loading: boolean
  - error: string | null
```

#### 2.3: Integration
**Location:** `frontend/src/services/api.ts`

**API Service:**
```typescript
api.upload(file1: File, file2: File) -> {upload_session_id}
api.compare(sessionId: string) -> DiffResult
api.health() -> {status}
```

**Flow:**
1. User uploads 2 files → FileUploader → api.upload()
2. Get session ID, show progress
3. Click "Compare" → api.compare(sessionId)
4. Get DiffResult → DiffViewer displays it

**Error Handling:**
- Network errors → Toast notification
- File size exceeded → Alert + disable upload
- Server errors → Display error message
- CORS errors → Check backend CORS config

---

### Phase 3: AI Analysis Integration (~12 hours)

#### 3.1: Gemini API Service
**Location:** `backend/app/services/ai/gemini_analyzer.py`

**Implementation:**
```python
class GeminiAnalyzer:
    def __init__(api_key: str)
    
    def analyze_changes(diff_result: DiffResult) -> AnalysisResponse
    # 1. Extract change summary from diff_result
    # 2. Build QA-context prompt (see below)
    # 3. Call Gemini API with temperature=0.3 (deterministic)
    # 4. Parse response into structured format
    # 5. Handle API errors: rate limiting, timeouts, failures
    
    def extract_change_summary(diff_result) -> str
    # Convert DiffResult to human-readable text:
    # "Total rows: X, Changes: Y, Change %: Z%, 
    #  New rows: A, Deleted rows: B, Modified rows: C"
```

**Prompt Template:**
```
You are an expert QA analyst specializing in test result analysis.

I'm comparing two QA test result spreadsheets.

Changes Summary:
{SUMMARY}

Please provide (concisely, under 200 words):
1. What tests were affected (new, deleted, modified)?
2. Assessment: Is this a regression (bad), improvement (good), or neutral?
3. Root cause hypothesis (if detectable)?
4. Recommended QA actions

Focus on practical insights for QA teams.
```

**Response Parsing:**
```python
AnalysisResponse(
    summary: str,
    severity: "critical" | "high" | "medium" | "low",
    rootCauses: [str],
    recommendations: [str]
)
```

**Error Handling:**
- Rate limit (15 req/min free tier) → Queue requests
- API errors → Fallback to generic summary
- Timeout → Return partial result + warning
- Logging: All calls logged to Coralogix

#### 3.2: Analysis Endpoint
**Location:** `backend/app/routers/ai.py`

**Endpoint:**
```
POST /api/ai/analyze
- Input: DiffResult (from compare endpoint)
- Call: GeminiAnalyzer.analyze_changes()
- Return: AnalysisResponse
- Rate limit: 15/minute (Gemini free tier)
```

#### 3.3: Analysis Panel (Frontend)
**Location:** `frontend/src/components/AIAnalysisPanel.vue`

**Features:**
- "Get AI Analysis" button (appears after diff loads)
- Loading spinner during API call
- Result sections:
  - Summary (prominent at top)
  - Severity badge (color-coded)
  - Root Causes (bulleted list)
  - Recommendations (actionable items)
- Copy-to-clipboard for each section
- "Regenerate Analysis" button

**Error Handling:**
- Show "Waiting for analysis..." during rate limit
- Display error message if API fails
- Fallback: "Analysis temporarily unavailable"

---

### Phase 4: Deployment & Production Hardening (~10 hours)

#### 4.1: Backend Deployment (Render.com)
**Location:** `backend/Dockerfile`, render.yaml, Render dashboard

**Steps:**
1. Create `Dockerfile`:
   ```dockerfile
   FROM python:3.10-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY app ./app
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. Push to GitHub

3. Create Render.com service:
   - Connect GitHub repo
   - Select Python environment
   - Set build command: `pip install -r backend/requirements.txt`
   - Set start command: `uvicorn app.main:app --host 0.0.0.0`

4. Set environment variables in Render dashboard:
   - CORALOGIX_API_KEY_MAIN
   - GCP_VERTEX_SERVICE_ACCOUNT_KEY
   - GOOGLE_GEMINI2_FLASH_MODEL_API_KEY
   - ENVIRONMENT=production
   - BACKEND_URL=https://your-render-service.onrender.com
   - FRONTEND_URL=https://your-netlify-site.netlify.app

5. Deploy and test `/health` endpoint

#### 4.2: Frontend Deployment (Netlify)
**Location:** `frontend/`, netlify.toml

**Steps:**
1. Create `frontend/netlify.toml`:
   ```toml
   [build]
   command = "npm run build"
   publish = "dist"
   
   [build.environment]
   NODE_VERSION = "18"
   
   [[redirects]]
   from = "/*"
   to = "/index.html"
   status = 200
   ```

2. Push to GitHub

3. Connect Netlify:
   - Connect GitHub repo
   - Set build command: `npm run build` (from frontend/ dir)
   - Set publish directory: `frontend/dist`

4. Set environment variables in Netlify:
   - VITE_API_BASE_URL=https://your-render-service.onrender.com

5. Deploy and verify frontend loads

#### 4.3: Production Hardening
- Enable HTTPS everywhere (Netlify + Render default)
- Configure CORS for production URLs
- Set up error monitoring (Sentry integration optional)
- Rate limiting for Gemini API (already implemented)
- Health check monitoring
- Log aggregation to Coralogix

---

## 🎯 MVP vs Phase 2 Features

**MVP (Phase 0-3):**
- ✅ Local file upload (Excel, CSV)
- ✅ Row-by-row diff comparison
- ✅ Cell-level highlighting
- ✅ Side-by-side viewer
- ✅ Basic AI summary
- ✅ Error handling
- ✅ Public deployment

**Phase 2 (if time):**
- 📌 ODS file support
- 📌 Google Drive/OneDrive links
- 📌 Advanced filtering
- 📌 Diff statistics & export
- 📌 Async processing for large files

---

## ⚡ Performance Targets

- Upload: < 2 seconds for 10MB file
- Diff comparison: < 5 seconds for 1000-row sheet
- UI rendering: < 100ms for 1000-row diff
- Gemini analysis: < 10 seconds (including API call)
- Page load: < 3 seconds (frontend)

---

## 🔧 Useful Commands

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload      # Dev server
pytest                                        # Run tests
black . && ruff check .                       # Format & lint

# Frontend
cd frontend
npm install
npm run dev                                   # Dev server
npm run build                                 # Production build
npm run type-check                            # TypeScript check
npm run lint                                  # Lint and fix

# Testing
curl http://localhost:8000/health             # Backend health
curl -X POST http://localhost:8000/api/upload -F "file=@test.xlsx" # Upload
```

---

## 🚨 Critical Decisions

| What | Choice | Why |
|------|--------|-----|
| Framework | Vue 3 over React | Smaller, faster to ship |
| Hosting | Render over PythonAnywhere | Better performance, always-on |
| Diff Algorithm | Custom over difflib | QA-optimized, simpler output |
| LLM | Gemini over OpenAI | Free tier sufficient |
| Temp Storage | Server filesystem | Simple, no external cost |

---

## 📞 Troubleshooting Guide

**Backend won't start:**
```bash
python --version  # Check 3.10+
pip install --upgrade pip
pip install -r requirements.txt
```

**CORS errors:**
- Check `app/main.py` CORS origins
- Verify frontend URL in backend .env
- Clear browser cache

**Large file processing slow:**
- Implement streaming (Phase 2)
- Reduce max file size temporarily
- Add progress bar for UX

**Gemini API rate limited:**
- Implement request queue
- Cache recent analyses
- Show user "Analysis queued..." message

---

## 📚 References

- FastAPI: https://fastapi.tiangolo.com/
- Vue 3: https://vuejs.org/
- Render.com: https://render.com/docs
- Netlify: https://docs.netlify.com/
- Google Gemini: https://ai.google.dev/
- Coralogix: https://coralogix.com/docs/

---

## 🎉 Success Criteria

✅ MVP Complete When:
- Users can upload 2 spreadsheets
- See side-by-side diff with colors
- Get AI-powered analysis
- All deployed on public URLs
- No console errors
- Handles edge cases gracefully

**Next Steps:** Run Phase 0 verification, then start Phase 1 (Parsers)
