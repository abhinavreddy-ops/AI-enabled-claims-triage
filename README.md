# 🛡️ AI-Enabled Claims Triage and Settlement Support System

An end-to-end intelligent claims triage, risk assessment, and decision support platform powered by **Multimodal Document Understanding**, **Retrieval-Augmented Generation (RAG)**, and **Human-in-the-Loop AI Governance**.

---

## 📑 Table of Contents

- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Repository Structure](#-repository-structure)
- [Component Deep-Dive](#-component-deep-dive)
  - [1. AI & RAG Engine (`/ai`)](#1-ai--rag-engine-ai)
  - [2. Backend API Service (`/backend`)](#2-backend-api-service-backend)
  - [3. Data & Knowledge Base (`/data`)](#3-data--knowledge-base-data)
  - [4. Frontend Officer Dashboard (`/frontend`)](#4-frontend-officer-dashboard-frontend)
- [Shared Data Contract](#-shared-data-contract)
- [Ethical AI & Safety Guardrails](#-ethical-ai--safety-guardrails)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Configuration](#environment-configuration)
  - [1. Running the Backend API](#1-running-the-backend-api)
  - [2. Running the Frontend Dashboard](#2-running-the-frontend-dashboard)
  - [3. Running AI Tests & Demos](#3-running-ai-tests--demos)
  - [4. Data Validation & Database Seeding](#4-data-validation--database-seeding)
- [API Reference](#-api-reference)
- [License & Acknowledgments](#-license--acknowledgments)

---

## 🌟 Overview

The **AI-Enabled Claims Triage and Settlement Support System** automates the intake, document extraction, policy validation, fraud/risk flagging, and routing of insurance claims across **Motor**, **Health**, **Property**, and **Travel** insurance domains.

### Key Capabilities:
- **Multimodal Document Intake**: Ingests unstructured claim PDFs, scans, photos, and incident notes via Google Gemini vision/document models.
- **RAG-Grounded Evidence Retrieval**: Queries a curated knowledge base of historical claim precedents, policy rule clauses, and settlement decisions using vector similarity search.
- **Dual-Engine Reasoning with 100% Offline Fallback**: High-fidelity reasoning with Google Gemini LLM, backed by a deterministic, rule-based inference engine that works with zero external network dependencies.
- **Human-in-the-Loop Decision Support**: The AI functions strictly as an intelligent advisor providing confidence-scored recommendations, explainability traces, and audit logs. Final approval/rejection authority rests with human claims officers.
- **Safety & Non-Accusatory Governance**: Embedded safety filters prevent discriminatory or accusatory language, flagging potential risk indicators objectively for manual investigation.

---

## 🏛️ System Architecture

```
                                    ┌────────────────────────────────┐
                                    │    Claim Intake & Documents    │
                                    │  (PDFs, Scans, Images, Text)   │
                                    └───────────────┬────────────────┘
                                                    │
                                                    ▼
                                    ┌────────────────────────────────┐
                                    │  Multimodal Document AI (Gemini│
                                    │  / Intelligent Fallback Parser)│
                                    └───────────────┬────────────────┘
                                                    │
                                                    ▼
                                    ┌────────────────────────────────┐
                                    │     Structured Claim JSON      │
                                    └───────┬────────────────┬───────┘
                                            │                │
                    ┌───────────────────────┘                └────────────────────────┐
                    ▼                                                                 ▼
      ┌───────────────────────────┐                                     ┌───────────────────────────┐
      │  RAG Knowledge Retrieval  │                                     │  Deterministic Rules &    │
      │  (pgvector / In-Memory)   │                                     │  Policy Compliance Matrix │
      └─────────────┬─────────────┘                                     └─────────────┬─────────────┘
                    │ (Policy Rules, Precedents, Historical Claims)                   │
                    └───────────────────────┬─────────────────────────────────────────┘
                                            ▼
                              ┌───────────────────────────┐
                              │  Grounded AI Reasoning    │
                              │  (Gemini + Safety Guard)  │
                              └─────────────┬─────────────┘
                                            │
                                            ▼
                              ┌───────────────────────────┐
                              │   Shared Output Contract  │
                              │  • Priority Score (0-100) │
                              │  • Risk Score (0-100)     │
                              │  • Missing Documents      │
                              │  • Grounded Evidence Log  │
                              │  • Recommended Action     │
                              └─────────────┬─────────────┘
                                            │
                    ┌───────────────────────┴───────────────────────┐
                    ▼                                               ▼
      ┌───────────────────────────┐                   ┌───────────────────────────┐
      │      FastAPI Backend      │                   │ React 19 Officer Portal   │
      │  REST API & State Storage │ ◄───────────────► │ Real-Time Audit & Triage  │
      └───────────────────────────┘                   └───────────────────────────┘
```

---

## 📁 Repository Structure

```tree
AI-enabled-claims-triage/
├── ai/                         # AI & RAG Claims Intelligence Engine
│   ├── analyzer.py             # Orchestration pipeline (Intake -> RAG -> Reasoning -> Safety)
│   ├── document_extractor.py   # Multimodal document parsing via Gemini & fallback extractor
│   ├── knowledge_base.py       # In-memory vector store with cosine similarity matching
│   ├── llm_client.py           # Google Gemini API client wrapper & prompt templates
│   ├── models.py               # Shared data models (ClaimInput, ClaimOutput, EvidenceItem)
│   ├── rag_engine.py           # Evidence retrieval across policies, claims, and settlements
│   ├── reasoning.py            # Gemini RAG reasoning engine with deterministic rules fallback
│   ├── rules_engine.py         # Deterministic domain rule engine, sub-limits, routing matrices
│   ├── sample_claims.py        # Reference test cases & fixture generators
│   ├── demo.py                 # Interactive terminal demo across 4 claim scenarios
│   ├── test_ai.py              # Comprehensive unit tests for the AI subsystem
│   ├── README.md               # AI subsystem technical documentation
│   └── SUMMARY.md              # AI subsystem implementation summary
│
├── backend/                    # FastAPI REST Backend Service
│   ├── database/               # Database client and SQL schema
│   │   ├── schema.sql          # PostgreSQL table definitions & pgvector configuration
│   │   └── supabase_client.py  # Supabase client wrapper & connectivity helper
│   ├── models/                 # Pydantic request/response schemas
│   │   └── schemas.py          # API request, claim, and dynamic assessment schemas
│   ├── routers/                # API route handlers
│   │   ├── claims.py           # Claim listing, retrieval, file upload & analysis endpoints
│   │   ├── dashboard.py        # Dashboard statistics & KPI aggregation
│   │   └── health.py           # Service health check endpoint
│   ├── services/               # Core business services
│   │   ├── ai_service.py       # Bridge to /ai module with rule-based fallback
│   │   ├── claims_service.py   # In-memory and persistent claim data store
│   │   ├── document_service.py # Upload processing, temp storage, and dynamic pipeline
│   │   ├── embedding_service.py# Embedding generation (Gemini / sentence-transformers)
│   │   └── rag_service.py      # Backend RAG retrieval integration
│   ├── config.py               # Environment configuration & settings management
│   ├── main.py                 # FastAPI application entrypoint & middleware configuration
│   ├── requirements.txt        # Python backend dependencies
│   ├── test_pipeline.py        # Backend end-to-end pipeline test script
│   └── README.md               # Backend subsystem technical documentation
│
├── data/                       # Synthetic Data & Knowledge Base
│   ├── claims.json             # 15 historical claims with outcomes and reasoning
│   ├── demo_scenarios.json     # 5 curated demo walkthrough scenarios for presentations
│   ├── knowledge_chunks.json   # 43 pre-chunked RAG knowledge units with metadata
│   ├── policies.json           # 13 insurance policy documents (Motor, Health, Property, AI)
│   ├── schema.sql              # Supabase + pgvector database DDL and semantic search procedure
│   ├── seed_supabase.py        # Database seeding script with dry-run support
│   ├── settlement_cases.json   # 15 historical settlement precedents
│   ├── test_claims.json        # 3 unseen test claims for multi-source reasoning evaluation
│   ├── validate_data.py        # Comprehensive data integrity and knowledge-leak validation
│   ├── README.md               # Data subsystem documentation
│   └── SUMMARY.md              # Data subsystem schema & distribution summary
│
├── frontend/                   # React 19 + TypeScript + Vite + Tailwind CSS Dashboard
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   │   ├── Badges.tsx      # Priority, risk, and status badge components
│   │   │   ├── Header.tsx      # Application header & user profile
│   │   │   ├── Layout.tsx      # Main authenticated application shell
│   │   │   └── Sidebar.tsx     # Navigation sidebar
│   │   ├── pages/              # Application views
│   │   │   ├── AddClaimPage.tsx           # Document upload & new claim creation
│   │   │   ├── ClaimAssessmentDashboard.tsx# Comprehensive claim assessment & decision portal
│   │   │   ├── ClaimsPage.tsx             # Filterable claims list & queue management
│   │   │   ├── DashboardPage.tsx          # Officer overview with KPI cards and recent claims
│   │   │   └── LoginPage.tsx              # Claims officer authentication view
│   │   ├── services/
│   │   │   └── api.ts          # Frontend API client with fallback simulation
│   │   ├── types/
│   │   │   └── claim.ts        # TypeScript types & interface definitions
│   │   ├── App.tsx             # Route definitions & authentication state
│   │   ├── index.css           # Global stylesheet & Tailwind directives
│   │   └── main.tsx            # React application entrypoint
│   ├── package.json            # Node.js dependencies & scripts
│   ├── tailwind.config.js      # Tailwind CSS configuration
│   ├── vite.config.ts          # Vite build configuration
│   └── README.md               # Frontend template documentation
│
└── .gitignore                  # Git ignore rules for environments, caches, and artifacts
```

---

## 🔍 Component Deep-Dive

### 1. AI & RAG Engine (`/ai`)

The AI module is responsible for intelligent extraction, knowledge retrieval, and grounded reasoning.

- **Dynamic Multimodal Intake (`document_extractor.py`)**:
  - Handles PDFs, scanned forms, photos, and incident narratives.
  - Utilizes Google Gemini for extraction with regex fallback for offline environments.
  - Automatically identifies missing mandatory documents per claim line.

- **RAG Knowledge Store & Retrieval (`rag_engine.py`, `knowledge_base.py`)**:
  - Loads 43 structured chunks covering policy guidelines, historical case studies, and settlement benchmarks.
  - Computes semantic similarity to retrieve top evidence items for every incoming claim.

- **Grounded Reasoning & Dual Engine (`reasoning.py`, `rules_engine.py`)**:
  - Passes current claim + retrieved evidence to Gemini for context-grounded reasoning.
  - If Gemini is unreachable or unconfigured, falls back to `RulesEngine`, ensuring 100% system availability.

- **Safety Guardrails (`analyzer.py`)**:
  - Sanitizes output language: transforms any accusatory phrasing into objective risk assessments (e.g., *"presents elevated risk indicators; manual investigation recommended"*).

---

### 2. Backend API Service (`/backend`)

The backend is built with **FastAPI** to provide lightweight, asynchronous API endpoints.

- **Dynamic Claim Pipeline (`/api/claims/upload`)**:
  - Ingests uploaded document binaries.
  - Triggers AI extraction, evidence retrieval, and risk scoring.
  - Persists the new claim to the dataset and returns the structured evaluation in real-time.
- **RESTful Endpoints**:
  - `/api/health` — System status.
  - `/api/claims` — List all active claims with filtering.
  - `/api/claims/{id}` — Fetch detailed claim by ID.
  - `/api/claims/analyze` — Run on-demand AI assessment on an existing claim.
  - `/api/dashboard/stats` — Aggregate metrics (Total, Pending, Under Review, Approved, Rejected).
- **Graceful Degradation**:
  - Automatically operates in purely in-memory/JSON fallback mode if database credentials are not present.

---

### 3. Data & Knowledge Base (`/data`)

The data layer provides high-quality, synthetic datasets and PostgreSQL + pgvector schemas.

- **Historical Datasets**:
  - `claims.json`: 15 historical claims covering Motor, Health, and Property lines.
  - `policies.json`: 13 policy clauses covering coverage terms, documentation mandates, and exclusions.
  - `settlement_cases.json`: 15 past settlement precedents with approved amounts and justification logs.
- **RAG Chunks (`knowledge_chunks.json`)**:
  - 43 curated text chunks with domain metadata (`category`, `claim_type`, `evidence_purpose`).
- **Unseen Test Suite (`test_claims.json`)**:
  - 3 complex claims designed to test multi-source reasoning across non-empanelled providers, sub-limits, and policy exclusions.
- **Integrity Validation (`validate_data.py`)**:
  - Enforces schema validity, reference consistency, and prevents knowledge-leak between test claims and the knowledge base.

---

### 4. Frontend Officer Dashboard (`/frontend`)

Built with **React 19**, **TypeScript**, **Vite**, and **Tailwind CSS**, providing a modern interface for claims officers.

- **Officer Dashboard (`/dashboard`)**:
  - High-level KPI metrics (Total Claims, Pending, Under Review, Accepted, Rejected).
  - Sortable, filterable claims table with priority badges and risk indicators.
- **Detailed Assessment View (`/claims/:id`)**:
  - **Section A — Claim Overview**: Core claim attributes, dates, and amounts.
  - **Section B — Extracted Document Data**: Extracted incident specifics and hospital/vehicle parameters.
  - **Section C — Policy Verification**: Coverage limit verification, tenure, and deductible status.
  - **Section D — AI Risk & Priority Analysis**: Visual risk gauge, priority classification, and grounded evidence drawer.
  - **Section E — Document Verification**: Checklist of verified vs. missing mandatory documents.
  - **Section F — Human Decision Action**: Interactive modal to approve or reject claims with custom reason logs.
- **Claim Upload & Intake (`/claims/new`)**:
  - Drag-and-drop file upload with live AI extraction and immediate triage feedback.

---

## 📦 Shared Data Contract

All subsystems adhere to the standardized JSON output schema:

```json
{
  "claim_id": "CLM-1001",
  "claim_type": "Motor",
  "claim_amount": 350000.0,
  "priority": "HIGH",
  "priority_score": 87,
  "risk_level": "MEDIUM",
  "risk_score": 64,
  "missing_documents": [
    "Repair Estimate",
    "FIR"
  ],
  "recommended_action": "Request missing documents",
  "assigned_team": "Motor Senior Claims",
  "summary": "High-priority motor claim requiring additional documentation: Repair Estimate, FIR.",
  "reasons": [
    "High claim amount (₹350,000)",
    "Missing mandatory document: FIR",
    "Missing mandatory document: Repair Estimate",
    "Grounded against precedent CLM-1021: Benchmark comparison noted for highway collision"
  ],
  "retrieved_evidence": [
    {
      "type": "historical_claim",
      "source": "CLM-1021",
      "content": "Historical Claim CLM-1021 (Motor, Amount: INR 320,000, Risk: MEDIUM): Highway collision...",
      "similarity": 0.73
    },
    {
      "type": "policy",
      "source": "Motor Comprehensive Policy Guidelines (Sec 4.2)",
      "content": "For motor collision claims exceeding INR 100,000, an official Police FIR and authorized repair estimate are mandatory...",
      "similarity": 0.53
    }
  ]
}
```

---

## ⚖️ Ethical AI & Safety Guardrails

- **Advisory Role**: The AI strictly provides recommendations and explainable evidence. The system does not execute automated rejections or approvals without officer oversight.
- **Objective Language Policy**: The AI never generates inflammatory terms like *"fraudulent"* or *"scam"*. All anomalies are framed neutrally as *"potential risk indicators requiring manual review"*.
- **Data Privacy & Synthetic Baseline**: All claims, customer identities, and policy details in the repository are synthetic benchmarks.
- **Auditability**: Every AI assessment captures the exact policy rules and historical precedents used in the decision context.

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** and **npm**

---

### Environment Configuration

Create a `.env` file in the root or `backend/` directory:

```env
# Google Gemini API Key (Optional — enables Gemini multimodal & LLM reasoning)
GEMINI_API_KEY=your_gemini_api_key_here

# Supabase Credentials (Optional — enables pgvector persistent search)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key

# Environment Mode
APP_ENV=development
DATA_FALLBACK_PATH=../data/claims.json
```

*(Note: The system runs 100% offline with zero API keys required using built-in deterministic fallbacks).*

---

### 1. Running the Backend API

```bash
# Navigate to the backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn main:app --reload --port 8000
```

- API Base URL: `http://localhost:8000`
- Interactive Swagger UI: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/health`

---

### 2. Running the Frontend Dashboard

```bash
# Open a new terminal and navigate to the frontend directory
cd frontend

# Install Node dependencies
npm install

# Start the Vite development server
npm run dev
```

- Web Portal: `http://localhost:5173`

---

### 3. Running AI Tests & Demos

```bash
# Run the AI unit test suite
python -m unittest ai.test_ai

# Run the interactive AI terminal demo showcasing 4 claims scenarios
python -m ai.demo
```

---

### 4. Data Validation & Database Seeding

```bash
# Run data integrity validation suite
python data/validate_data.py

# Test database seeding in dry-run mode (no external database needed)
python data/seed_supabase.py --dry-run
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status |
| `GET` | `/api/claims` | List all claims with metadata and triage scores |
| `GET` | `/api/claims/{claim_id}` | Retrieve full details of a specific claim |
| `POST` | `/api/claims/upload` | Upload a new claim document (PDF/Image/Text) for dynamic AI analysis |
| `POST` | `/api/claims/analyze` | Trigger AI re-evaluation on an existing claim |
| `GET` | `/api/dashboard/stats` | Retrieve aggregated dashboard counts and recent claims |

---

## 📄 License & Acknowledgments

Developed for the **AI-Enabled Claims Triage Hackathon**. Built with FastAPI, Google Gemini, pgvector, React 19, and Tailwind CSS.
