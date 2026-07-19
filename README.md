# FIFA World Cup AI Stadium Operations Copilot

An enterprise-grade, real-time AI Incident Intelligence system designed for FIFA World Cup stadium commanders and field volunteers.

---

## System Architecture & Tech Stack

- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS, Web Speech API (Voice Dictation).
- **Backend**: FastAPI (Python), Clean Architecture, Pydantic V2, AsyncSQLAlchemy.
- **AI Engine**: Gemini 2.5 Flash (`google-genai` SDK) with single-pass zero-shot structured reasoning.
- **Database**: Supabase PostgreSQL (Async Connection Pool with `asyncpg`).

---

## Quick Start Guide

### Prerequisites
1. **Python**: Python 3.11+ installed.
2. **Node.js**: Node.js 18+ and `npm` installed.
3. **Supabase PostgreSQL**: Active Supabase project connection string.
4. **Gemini API Key**: Valid API Key from Google AI Studio.

---

### Step 1: Database Migration Setup

Run the SQL migration script in your **Supabase SQL Editor** to create the `incidents` table, native enums, indexes, and automated timestamp triggers:

Script location: `database/migrations/001_create_incidents_table.sql`

```sql
CREATE TYPE incident_status AS ENUM ('Open', 'Assigned', 'Resolved');

CREATE TABLE IF NOT EXISTS incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_text TEXT NOT NULL,
    language_detected VARCHAR(10),
    incident_type VARCHAR(100),
    priority VARCHAR(20),
    severity_score INTEGER CHECK (severity_score >= 1 AND severity_score <= 10),
    recommended_team VARCHAR(100),
    assigned_team VARCHAR(100),
    recommended_action TEXT,
    translated_text TEXT,
    operational_summary TEXT,
    status incident_status NOT NULL DEFAULT 'Open',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_incidents_status ON incidents(status);
CREATE INDEX idx_incidents_priority ON incidents(priority);
CREATE INDEX idx_incidents_incident_type ON incidents(incident_type);
CREATE INDEX idx_incidents_created_at ON incidents(created_at DESC);
```

---

### Step 2: Backend Setup & Execution

1. Open PowerShell / Command Prompt and navigate to `backend`:
   ```powershell
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install required Python packages:
   ```powershell
   pip install -r requirements.txt
   ```

4. Configure environment variables in `backend/.env`:
   ```env
   PROJECT_NAME="AI Stadium Operations Copilot"
   ENVIRONMENT="development"
   LOG_LEVEL="INFO"
   API_V1_STR="/api/v1"

   DATABASE_URL="postgresql+asyncpg://postgres:YourPassword@db.your_supabase.supabase.co:5432/postgres"

   CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]

   GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
   GEMINI_MODEL_NAME="gemini-2.5-flash"
   GEMINI_TEMPERATURE=0.1
   GEMINI_MAX_OUTPUT_TOKENS=2048
   GEMINI_TIMEOUT_SECONDS=25.0
   ```

5. Start the FastAPI backend server:
   ```powershell
   python -m uvicorn main:app --reload --port 8000
   ```
   Backend Interactive Documentation will be available at:
   - **OpenAPI Docs**: [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
   - **Health Probe**: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

---

### Step 3: Frontend Setup & Execution

Open a **new terminal window** and run the Next.js development server:

1. Navigate to `frontend`:
   ```powershell
   cd frontend
   ```

2. Install Node dependencies (if required):
   ```powershell
   npm install
   ```

3. Start the Next.js frontend:
   ```powershell
   npm run dev
   ```

4. Open your browser and navigate to:
   👉 **[http://localhost:3000](http://localhost:3000)**

---

## API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/incidents` | Submits volunteer report, triggers Gemini AI triage, persists in Supabase DB |
| `GET` | `/api/v1/incidents` | Returns paginated incident queue with filtering (`status`, `priority`, `incident_type`) and dynamic sorting |
| `GET` | `/api/v1/incidents/{id}` | Retrieves single incident details by UUID |
| `PATCH` | `/api/v1/incidents/{id}` | Allows stadium commanders to assign response teams and update status |
| `GET` | `/api/v1/health` | Health probe checking database connectivity |
