# TemplateMind AI

**Transform Content, Preserve Design.**

TemplateMind AI is an AI-powered intelligent PDF template editor that understands your existing PDF templates and lets you modify only the content while preserving the original design — fonts, colors, layout, tables, images, and everything else.

## The Problem

- ChatGPT generates content but can't edit PDFs.
- Canva creates from scratch but doesn't understand existing templates.
- PDF editors let you edit but break formatting constantly.
- Users waste hours fixing formatting after editing documents.

## The Solution

TemplateMind AI bridges this gap by understanding your PDF template structure, letting you edit content with AI assistance, and regenerating a professionally formatted document.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React SPA)                      │
│  React 18 + TypeScript + TailwindCSS + Framer Motion        │
│  Zustand (state) + React Query (server state)               │
│  Vite (bundler)                                             │
├─────────────────────────────────────────────────────────────┤
│                    API Gateway (FastAPI)                     │
│  RESTful endpoints + JWT Auth + Rate Limiting               │
├───────────────────┬───────────────────┬─────────────────────┤
│   PDF Engine      │   AI Service      │   Task Queue        │
│   PyMuPDF         │   Gemini API      │   Celery + Redis    │
│   pdfplumber      │   Prompt Engine   │   Async Processing  │
│   ReportLab       │   Tone Analysis   │                     │
├───────────────────┴───────────────────┴─────────────────────┤
│                    Data Layer                                │
│  PostgreSQL + SQLAlchemy 2.0 (async)                        │
│  Alembic (migrations) + S3 (file storage - future)          │
└─────────────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, TailwindCSS, Framer Motion |
| State | Zustand, React Query, React Context |
| Backend | Python 3.11, FastAPI, SQLAlchemy 2.0 (async) |
| Database | PostgreSQL 16 |
| AI | Google Gemini API |
| PDF Processing | PyMuPDF, pdfplumber, ReportLab |
| Auth | JWT, bcrypt, Google OAuth |
| Queue | Celery + Redis |
| Container | Docker, Docker Compose |
| CI/CD | GitHub Actions (configurable) |

## Project Structure

```
TemplateMind-AI/
├── frontend/                    # React SPA
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/             # Reusable UI (Button, Card, Modal, DropZone)
│   │   │   ├── layout/         # Sidebar, TopBar, DashboardLayout
│   │   │   ├── editor/         # EditorCanvas, EditorBlock, EditorToolbar
│   │   │   ├── dashboard/      # Dashboard-specific components
│   │   │   ├── auth/           # Auth forms
│   │   │   └── ai/             # AI Assistant panel
│   │   ├── hooks/              # useDocuments, useEditor, useAI, useExport
│   │   ├── services/           # API client (axios)
│   │   ├── store/              # Zustand stores (editorStore)
│   │   ├── types/              # TypeScript type definitions
│   │   ├── contexts/           # ThemeContext, AuthContext
│   │   ├── pages/              # Route pages
│   │   ├── App.tsx             # Router
│   │   └── main.tsx            # Entry point
│   ├── package.json
│   └── tailwind.config.js
├── backend/                     # FastAPI server
│   ├── app/
│   │   ├── api/routes/         # auth, users, documents, editor, ai, export, templates
│   │   ├── core/               # config, database, security
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # document_processor
│   │   ├── pdf_engine/         # layout_engine, pdf_renderer
│   │   └── ai_service/         # gemini_service
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 16
- Redis 7 (optional, for Celery)

### 1. Clone and Setup

```bash
git clone https://github.com/your-org/templatemind-ai.git
cd templatemind-ai
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your settings (database, API keys)

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 4. Open in Browser

```
Frontend: http://localhost:5173
Backend API: http://localhost:8000
API Docs: http://localhost:8000/docs
```

### Docker (Alternative)

```bash
docker-compose up -d
```

This starts PostgreSQL, Redis, backend, and frontend.

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/signup` | Create account |
| POST | `/api/v1/auth/login` | Sign in |
| POST | `/api/v1/auth/refresh` | Refresh tokens |
| GET | `/api/v1/auth/me` | Current user |

### Documents
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/upload` | Upload PDF |
| GET | `/api/v1/documents` | List documents |
| GET | `/api/v1/documents/{id}` | Get document |
| PATCH | `/api/v1/documents/{id}` | Update document |
| DELETE | `/api/v1/documents/{id}` | Delete document |

### Editor
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/editor/{doc_id}/blocks` | Get blocks |
| PATCH | `/api/v1/editor/blocks/{id}` | Update block |
| POST | `/api/v1/editor/{doc_id}/blocks` | Create block |
| DELETE | `/api/v1/editor/blocks/{id}` | Delete block |

### AI
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/ai/action` | AI text action |
| POST | `/api/v1/ai/generate-section` | Generate section |
| POST | `/api/v1/ai/suggest-improvements` | Get suggestions |
| POST | `/api/v1/ai/auto-fill` | Auto-fill fields |

### Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/export/pdf` | Export PDF |
| GET | `/api/v1/export/download/{id}` | Download file |
| GET | `/api/v1/export/history` | Export history |

## Key Design Decisions

### Why FastAPI over Django?
- Async-native, better for PDF processing that involves I/O
- Automatic OpenAPI docs
- Pydantic integration for validation
- Lighter weight, faster startup

### Why PyMuPDF + ReportLab instead of a single library?
- PyMuPDF: Fast PDF text extraction with position/styling info
- ReportLab: Full control over PDF generation with precise layout
- Separation of concerns: reading vs writing

### Why Gemini over OpenAI?
- Cost-effective for document processing
- Better at structured output
- No data retention concerns
- Competitive quality for text transformation

### Why Zustand over Redux?
- Minimal boilerplate for editor state
- Built-in TypeScript support
- No context provider nesting
- Perfect for real-time editor state

## AI Features

- **Professional Rewrite** — Rewrite text while preserving meaning
- **Grammar Correction** — Fix grammar and spelling
- **Simplify** — Make text more readable
- **Expand/Shorten** — Adjust text length
- **Summarize** — Extract key points
- **Tone Conversion** — Formal, Academic, Business, Technical, Friendly
- **Generate Sections** — AI creates missing document sections
- **Auto-Fill** — Fill placeholder fields intelligently
- **Suggest Improvements** — Analyze and suggest formatting fixes

## Document Understanding

The system automatically detects:
- Text blocks (paragraphs, headings, titles)
- Font properties (family, size, color, weight)
- Layout structure (columns, margins, alignment)
- Tables with borders and colors
- Images, logos, signatures
- Headers, footers, page numbers
- Lists (bulleted and numbered)
- Placeholder fields
- Document type (certificate, invoice, resume, etc.)

## Future Modules

The platform is designed for extensibility:

- **Resume Analyzer** — AI-powered resume review
- **AI Study Planner** — Generate study schedules
- **AI Notes Generator** — Summarize notes
- **Interview Assistant** — Mock interview practice
- **Expense Tracker** — Financial document analysis
- **Attendance Analytics** — Report generation
- **Internship Report Generator** — Auto-generate reports
- **Assignment Generator** — Create assignments

## License

MIT License

Copyright (c) 2024 TemplateMind AI

---

Built with ❤️ by the TemplateMind team.
