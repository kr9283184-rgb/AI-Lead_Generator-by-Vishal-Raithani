# LeadForge — AI Lead Discovery Platform

Discover businesses worldwide that need digital services. Automatically analyze their websites, score opportunities, generate AI audit reports, and export qualified leads for outreach.

---

## Architecture

```
Frontend (Next.js 14)          Backend (FastAPI)           Services
┌─────────────────┐     ┌─────────────────────┐     ┌──────────────────┐
│  Dashboard       │     │  REST API            │     │  Discovery Engine│
│  Search          │────▶│  Lead CRUD           │────▶│  (Playwright)    │
│  Leads Table     │     │  Audit Endpoints     │     │  Website Analyzer│
│  Analytics       │     │  Export (CSV/XLSX)   │     │  Opportunity     │
│  Outreach        │     │  AI Reports          │     │  Scorer          │
└─────────────────┘     └──────────┬──────────┘     │  AI Reporter     │
                                   │                 │  (Ollama)        │
                                   ▼                 └──────────────────┘
                           ┌────────────────┐
                           │  PostgreSQL     │
                           │  + Redis/Celery │
                           └────────────────┘
```

---

## Prerequisites

| Dependency | Version | Purpose |
|---|---|---|
| Python | ≥3.11 | Backend runtime |
| Node.js | ≥18 | Frontend runtime |
| PostgreSQL | ≥15 | Primary database |
| Redis | ≥7 | Task queue broker |
| Ollama | ≥0.24 | Local LLM inference |

Verify these are installed:

```bash
python3 --version
node --version
psql --version
redis-cli --version
ollama --version
```

---

## Quick Start

### 1. Clone & Enter

```bash
git clone <repo-url> lead-generate
cd lead-generate
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browser (needed for scraping + auditing)
playwright install chromium
```

### 3. Database Setup

```bash
# Start PostgreSQL (if not running)
sudo service postgresql start
# or: pg_ctlcluster 18 main start

# Create the database
createdb lead_generate

# Run migrations
alembic upgrade head
```

If `createdb` gives a socket error, use:
```bash
createdb -h localhost lead_generate
```

### 4. Frontend Setup

```bash
cd ../frontend
npm install
```

### 5. Configuration

Edit `backend/.env` if needed:

```env
DATABASE_URL=postgresql+asyncpg://localhost:5432/lead_generate
DATABASE_URL_SYNC=postgresql://localhost:5432/lead_generate
REDIS_URL=redis://localhost:6379/0
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
PLAYWRIGHT_HEADLESS=true
SCRAPE_DELAY_SECONDS=3
MAX_LEADS_PER_SEARCH=100
DEBUG=true
```

### 6. Verify Dependencies

Check these are all running before starting:

```bash
# Check PostgreSQL
pg_isready -h localhost

# Check Redis
redis-cli ping    # Should return PONG

# Check Ollama
curl http://localhost:11434/api/tags
```

---

## Running the Platform

### Development Mode (4 terminals)

**Terminal 1 — Redis** (if not started as a service):
```bash
redis-server
```

**Terminal 2 — Backend API:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 3 — Celery Worker** (for async discovery + audit jobs):
```bash
cd backend
source venv/bin/activate
celery -A app.tasks.celery_app worker -l info --concurrency=1
```

**Terminal 4 — Frontend:**
```bash
cd frontend
npm run dev
```

The platform is now available at:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs (Swagger UI)
- **Health Check:** http://localhost:8000/health

### Single Terminal (using background processes)

```bash
# Start Redis (if needed)
redis-server --daemonize yes

# Start Backend
cd backend && source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
celery -A app.tasks.celery_app worker -l info --concurrency=1 &

# Start Frontend
cd ../frontend && npm run dev
```

---

## Production Deployment

### Option A: Systemd Services (Linux)

**Backend service** — `/etc/systemd/system/leadforge-api.service`:
```ini
[Unit]
Description=LeadForge API Server
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=youruser
WorkingDirectory=/opt/lead-generate/backend
ExecStart=/opt/lead-generate/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
EnvironmentFile=/opt/lead-generate/backend/.env

[Install]
WantedBy=multi-user.target
```

**Celery service** — `/etc/systemd/system/leadforge-celery.service`:
```ini
[Unit]
Description=LeadForge Celery Worker
After=network.target redis.service

[Service]
Type=simple
User=youruser
WorkingDirectory=/opt/lead-generate/backend
ExecStart=/opt/lead-generate/backend/venv/bin/celery -A app.tasks.celery_app worker -l info --concurrency=2
Restart=always
EnvironmentFile=/opt/lead-generate/backend/.env

[Install]
WantedBy=multi-user.target
```

**Frontend service** — `/etc/systemd/system/leadforge-frontend.service`:
```ini
[Unit]
Description=LeadForge Frontend
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/opt/lead-generate/frontend
ExecStart=/usr/bin/npm run start
Restart=always
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable leadforge-api leadforge-celery leadforge-frontend
sudo systemctl start leadforge-api leadforge-celery leadforge-frontend
```

### Option B: Docker (recommended for production)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: lead_generate
      POSTGRES_USER: leadforge
      POSTGRES_PASSWORD: changeme
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    restart: unless-stopped

  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      DATABASE_URL: postgresql+asyncpg://leadforge:changeme@postgres:5432/lead_generate
      DATABASE_URL_SYNC: postgresql://leadforge:changeme@postgres:5432/lead_generate
      REDIS_URL: redis://redis:6379/0
      OLLAMA_HOST: http://host.docker.internal:11434
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  celery:
    build:
      context: ./backend
      dockerfile: Dockerfile
    command: celery -A app.tasks.celery_app worker -l info --concurrency=2
    environment:
      DATABASE_URL: postgresql+asyncpg://leadforge:changeme@postgres:5432/lead_generate
      DATABASE_URL_SYNC: postgresql://leadforge:changeme@postgres:5432/lead_generate
      REDIS_URL: redis://redis:6379/0
      OLLAMA_HOST: http://host.docker.internal:11434
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    depends_on:
      - api
    restart: unless-stopped

volumes:
  pgdata:
```

**Backend Dockerfile** — `backend/Dockerfile`:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libpq-dev gcc && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    playwright install chromium

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile** — `frontend/Dockerfile`:
```dockerfile
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS run
WORKDIR /app
COPY --from=build /app/.next ./.next
COPY --from=build /app/public ./public
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
CMD ["npm", "run", "start"]
```

### Option C: VPS / Cloud VM (manual)

```bash
# Install dependencies
sudo apt update && sudo apt install -y python3-pip postgresql redis-server nginx

# Clone project
git clone <repo-url> /opt/lead-generate

# Set up Python
cd /opt/lead-generate/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# Set up database
sudo -u postgres createdb lead_generate
sudo -u postgres psql -c "CREATE USER leadforge WITH PASSWORD 'securepass';"
sudo -u postgres psql -c "GRANT ALL ON DATABASE lead_generate TO leadforge;"
source venv/bin/activate && alembic upgrade head

# Build frontend
cd /opt/lead-generate/frontend
npm ci && npm run build

# Set up Nginx reverse proxy — /etc/nginx/sites-available/leadforge
# (see Nginx config below)

# Start services (see systemd section above)
```

**Nginx config** — `/etc/nginx/sites-available/leadforge`:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## API Reference

Once running, full interactive API docs are at http://localhost:8000/docs

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/leads` | List leads (paginated, filterable) |
| `POST` | `/api/v1/leads` | Create lead |
| `GET` | `/api/v1/leads/{id}` | Get lead detail |
| `PATCH` | `/api/v1/leads/{id}` | Update lead |
| `DELETE` | `/api/v1/leads/{id}` | Delete lead |
| `POST` | `/api/v1/leads/batch` | Bulk create leads |
| `POST` | `/api/v1/search/discover` | Start business discovery job |
| `GET` | `/api/v1/search/status/{id}` | Poll discovery job status |
| `GET` | `/api/v1/leads/{id}/audit` | Get website audit results |
| `POST` | `/api/v1/leads/{id}/audit` | Trigger website audit |
| `GET` | `/api/v1/analytics/summary` | Dashboard metrics |
| `GET` | `/api/v1/analytics/by-country` | Leads grouped by country |
| `GET` | `/api/v1/analytics/by-industry` | Leads grouped by industry |
| `GET` | `/api/v1/export/csv` | Download CSV export |
| `GET` | `/api/v1/export/xlsx` | Download Excel export |
| `POST` | `/api/v1/outreach/generate` | Generate AI outreach message |
| `GET` | `/api/v1/outreach/{lead_id}` | Get outreach history |

---

## Usage Guide

### 1. Discover Businesses

1. Navigate to **Search** tab
2. Enter a country (required), city (optional), and industry
3. Optionally add keywords (e.g. "pizza", "luxury", "spa")
4. Click **Discover Businesses**
5. A background job will scrape Google Maps for matching businesses
6. Each discovered business is automatically analyzed

### 2. Review Leads

1. Go to **Leads** tab to see all discovered businesses
2. Filter by status, industry, or search by name
3. Click on any lead to see full details and audit results
4. Change lead status via the dropdown (new → contacted → interested → follow-up → closed)

### 3. Analyze Websites

1. On a lead's detail page, click **Re-audit** to (re)analyze their website
2. The audit checks: SSL, mobile responsiveness, loading speed, UI modernity, SEO, contact form, booking system, WhatsApp, chatbot, online ordering, broken links, and accessibility
3. **Health Score**, **Modernity Score**, and **Conversion Score** are calculated automatically
4. Actionable recommendations are generated for each gap found

### 4. View AI Reports

1. After audit, an AI-generated business analysis appears at the bottom of the audit section
2. Reports are generated locally via Ollama (Llama 3.2 3B)
3. If Ollama is unavailable, a deterministic fallback report is used

### 5. Generate Outreach Messages

1. On any lead detail page, select a **Proposal Type**:
   - **Website Redesign** — for businesses with outdated or no websites
   - **AI Receptionist** — for businesses without chatbots or 24/7 support
   - **Automation** — for businesses needing CRM/WhatsApp automation
   - **Shopify Store** — for businesses needing e-commerce
2. Click **Generate** to create a personalized AI-written proposal
3. Copy the message and use it in your outreach campaigns

### 6. Export Leads

1. From the **Leads** tab, click **CSV** or **Excel** to download
2. Filters (status, industry) are applied to exports
3. Each export includes: Business Name, Industry, Country, City, Website, Website Status, Website Score, Opportunity Score, Public Email, Public Phone, Notes, Status, Source

---

## Configuration Reference

All configuration is in `backend/.env`. Key settings:

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://localhost:5432/lead_generate` | Async PostgreSQL connection string |
| `DATABASE_URL_SYNC` | `postgresql://localhost:5432/lead_generate` | Sync connection (for Alembic migrations) |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection for Celery |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3.2:3b` | LLM model for report + outreach generation |
| `PLAYWRIGHT_HEADLESS` | `true` | Run Playwright in headless mode |
| `SCRAPE_DELAY_SECONDS` | `3` | Delay between scraping requests (respect rate limits) |
| `MAX_LEADS_PER_SEARCH` | `100` | Maximum leads per discovery job |
| `DEBUG` | `true` | Enable SQLAlchemy echo and verbose logging |

---

## Supported Industries

- Restaurants
- Cafes
- Hotels
- Resorts
- Travel Agencies
- Dental Clinics
- Gyms
- Property Dealers
- Local Service Businesses
- Retail Stores

---

## How Scoring Works

### Opportunity Score

| Condition | Score |
|---|---|
| No website | 100 |
| Very poor website (health < 20) | 90 |
| Outdated website (modernity < 30) | 85 |
| No mobile optimization | 80 |
| No booking/appointment system | 75 |
| No WhatsApp integration | 70 |
| No AI chatbot | 65 |
| No automation / contact form | 60 |
| Otherwise | `max(20, 100 - health_score)` |

### Health Score (0-100)

Weighted composite of:
| Factor | Weight |
|---|---|
| SSL Certificate | 5% |
| Mobile Responsiveness | 15% |
| Loading Speed | 20% |
| UI Modernity | 20% |
| SEO Basics | 10% |
| Accessibility | 10% |
| Broken Links | 10% |
| Conversion Elements | 10% |

---

## Compliance

- **Only publicly available business information** is collected
- All scraping respects `robots.txt` via Python's `robotparser`
- Playwright operates with polite delays (configurable via `SCRAPE_DELAY_SECONDS`)
- No authentication bypass, CAPTCHA solving, or access control circumvention
- No collection of private, hidden, or restricted personal information
- Only business contact information that organizations have chosen to publish is stored

---

## Troubleshooting

### "Connection refused" when starting backend
→ Ensure PostgreSQL and Redis are running. Check:
```bash
pg_isready -h localhost
redis-cli ping
```

### "No module named 'app'" when running uvicorn
→ Ensure you're in the `backend/` directory when running the command.

### Playwright errors during audit
→ Install the Chromium browser:
```bash
playwright install chromium
```

### "No audit found" after discovery
→ Discovery queues async Celery tasks. The worker must be running to process them. Start with:
```bash
celery -A app.tasks.celery_app worker -l info
```

### Ollama connection refused
→ Ensure Ollama is running:
```bash
ollama serve
```
And the model is pulled:
```bash
ollama pull llama3.2:3b
```

### Scraping returns no results
→ Google Maps may show a CAPTCHA or rate-limit page. Consider:
1. Increasing `SCRAPE_DELAY_SECONDS` in `.env`
2. Running Playwright in non-headless mode (`PLAYWRIGHT_HEADLESS=false`)
3. Adding a proxy configuration

### How to change the LLM model
```bash
ollama pull your-model  # e.g. qwen2.5:7b, llama3.1:8b
# Then update .env:
OLLAMA_MODEL=your-model
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js 14, React 18, TypeScript, TailwindCSS, Recharts, TanStack Table, Lucide Icons |
| **Backend** | Python 3.13, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2 |
| **Database** | PostgreSQL |
| **Queue** | Redis + Celery |
| **Automation** | Playwright (Chromium) |
| **AI** | Ollama + Llama 3.2 (local, no API key required) |
| **Export** | OpenPyXL (XLSX), CSV |
