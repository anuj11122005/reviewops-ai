# ReviewOps AI

**Autonomous Multi-Agent AI Software Engineering Platform**

[![CI](https://github.com/anuj11122005/reviewops-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/anuj11122005/reviewops-ai/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-black?logo=next.js&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Docker Compose](https://img.shields.io/badge/Docker_Compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)

## What is ReviewOps AI?

ReviewOps AI is an autonomous Multi-Agent AI Software Engineering Platform that combines static code analysis, machine learning, Large Language Models (LLMs), and MLOps into a single system. It automatically reviews GitHub Pull Requests, predicts bugs, detects security vulnerabilities, explains issues, generates documentation, recommends reviewers, learns from developer feedback, monitors model performance, and retrains itself over time. It is not a single-model AI code reviewer — it is a coordinated system of independent AI agents that together perform a complete, self-improving software engineering review workflow.

---

## Table of Contents

- [What is ReviewOps AI?](#what-is-reviewops-ai)
- [Demo / Screenshots](#demo--screenshots)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Phases](#project-phases)
- [Known Limitations](#known-limitations)
- [Engineering Highlights](#engineering-highlights)
- [Contributing](#contributing)
- [License](#license)

---

## Demo / Screenshots

<!-- TODO: add screenshot -->
*(Add a screenshot or GIF here of the dashboard and an example AI-generated PR comment on GitHub)*

---

## Features

<details>
<summary><strong>GitHub Integration</strong></summary>

- Webhook listener for PR open/update events.
- Automatic file download and metadata extraction.

</details>

<details>
<summary><strong>Code Understanding</strong></summary>

- Code parsing (Tree-sitter).
- Structural feature extraction (complexity, nesting depth, function count, comment ratio, token count, imports).
- Semantic embeddings for similarity search (Qdrant).

</details>

<details>
<summary><strong>Analysis & Prediction</strong></summary>

- Static analysis (Semgrep, Bandit, Pylint, ESLint).
- Bug probability prediction (ML).
- Maintainability scoring.
- Security vulnerability detection (SQLi, XSS, hardcoded secrets, insecure APIs, dangerous system calls).
- Review complexity / effort estimation.

</details>

<details>
<summary><strong>AI-Generated Output</strong></summary>

- Human-readable explanations for every prediction (not just scores).
- AI-generated review comments posted back to GitHub.
- Pull request summaries.
- Auto-generated documentation and release notes.
- Suggested unit tests for new functionality.
- Reviewer recommendations based on repo history.

</details>

<details>
<summary><strong>Feedback & Learning</strong></summary>

- Store accepted/rejected AI suggestions.
- Feed accumulated feedback into retraining pipelines.

</details>

<details>
<summary><strong>MLOps</strong></summary>

- Experiment tracking (MLflow).
- Dataset versioning (DVC).
- Model registry with baseline comparison.
- Drift detection (data + concept drift).
- Automated retraining triggered by degradation/drift.
- Canary deployment + rollback.

</details>

<details>
<summary><strong>Monitoring & Dashboard</strong></summary>

- API latency, inference time, resource usage.
- Model accuracy, acceptance/rejection rate, security precision.
- Live dashboards (Grafana operational, Evidently AI for ML quality).
- Web dashboard: repo management, live AI reviews, agent status, experiment tracking, model registry view, feedback analytics, security alerts, drift reports, deployment history, system config.

</details>

---

## Architecture

### System Diagram

```mermaid
flowchart TD
    Dev[Developer] --> |GitHub PR| Webhook[GitHub Webhook]
    Webhook --> API[FastAPI API Gateway]
    API --> Orchestrator[LangGraph Orchestrator]
    
    Orchestrator --> DA[Data Agent]
    Orchestrator --> VA[Validation Agent]
    Orchestrator --> FEA[Feature Eng. Agent]
    Orchestrator --> EA[Embedding Agent]
    
    DA & VA & FEA & EA --> RA[Review Agent <br/>coordinator]
    
    RA --> BPA[Bug Prediction Agent]
    RA --> SA[Security Agent]
    RA --> XA[Explainability Agent]
    RA --> DocA[Documentation Agent]
    RA --> TGA[Test Gen Agent]
    RA --> RRA[Reviewer Rec. Agent]
    
    BPA & SA & XA & DocA & TGA & RRA --> MG[Model Gateway <br/>routing/caching/fallback]
    
    MG --> HF[Hugging Face Models <br/>+ Static Analysis Tools]
    HF --> DB[(PostgreSQL / Redis <br/>/ Qdrant / MLflow / MinIO)]
    
    DB --> Post[GitHub Review Comment <br/>Posted Back]
    Post --> FA[Feedback Agent <br/>stores accept/reject]
    
    FA --> MA[Monitoring Agent]
    MA --> DD[Drift Detection]
    DD --> RetA[Retraining Agent]
    RetA --> DepA[Deployment Agent]
```

### Design Philosophy

ReviewOps AI follows a **modular monolith** architecture, operating as one deployable FastAPI backend internally split into clearly bounded modules and agents. This approach reduces operational complexity during early stages while preserving clean seams for a future microservices split. The system utilizes **LangGraph** to coordinate agents via shared state, explicitly managing transitions rather than relying on ad-hoc function chains. Crucially, the platform acts as a unified system where static analysis checks, ML predictions, and LLM reasoning run as distinct layers whose outputs are merged contextually, rather than deterministic checks being overwritten by AI probabilism. A central **Model Gateway** isolates model routing, caching, and fallback logic, ensuring agents never call Hugging Face directly.

---

## Tech Stack

<details>
<summary>Click to view the full Tech Stack</summary>

| Layer | Technologies |
|---|---|
| **Frontend** | ![Next.js](https://img.shields.io/badge/-Next.js-black?logo=next.js&logoColor=white) ![TypeScript](https://img.shields.io/badge/-TypeScript-007ACC?logo=typescript&logoColor=white) Tailwind CSS, Shadcn UI, React Query, Framer Motion |
| **Backend** | ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?logo=fastapi&logoColor=white) Python 3.12, SQLAlchemy, Alembic, Pydantic, `uv` |
| **Agent Orchestration** | ![LangChain](https://img.shields.io/badge/-LangGraph-333333?logo=chainlink&logoColor=white) |
| **Machine Learning** | ![Scikit-learn](https://img.shields.io/badge/-Scikit--learn-F7931E?logo=scikit-learn&logoColor=white) ![Hugging Face](https://img.shields.io/badge/-Hugging_Face-FFD21E?logo=huggingface&logoColor=black) (HTTP Inference API) |
| **MLOps** | ![MLflow](https://img.shields.io/badge/-MLflow-0194E2?logo=mlflow&logoColor=white) DVC, Evidently AI, boto3, pandas, scipy |
| **Data Layer** | ![PostgreSQL](https://img.shields.io/badge/-PostgreSQL-4169E1?logo=postgresql&logoColor=white) ![Redis](https://img.shields.io/badge/-Redis-DC382D?logo=redis&logoColor=white) Qdrant, MinIO |
| **Monitoring** | ![Prometheus](https://img.shields.io/badge/-Prometheus-E6522C?logo=prometheus&logoColor=white) ![Grafana](https://img.shields.io/badge/-Grafana-F46800?logo=grafana&logoColor=white) |
| **Infrastructure** | ![Docker](https://img.shields.io/badge/-Docker_Compose-2496ED?logo=docker&logoColor=white) GitHub Actions |

</details>

---

## Getting Started

<details>
<summary>Follow these steps to run ReviewOps AI locally</summary>

### Prerequisites
- Docker & Docker Compose
- Node.js (v20+)
- Python 3.12+ (for local development outside Docker)
- A GitHub account (to act as the repo owner)
- A Hugging Face account (for API inference)

### 1. Clone & Environment Setup
Clone the repository and set up your environment variables:
```bash
git clone https://github.com/anuj11122005/reviewops-ai.git
cd reviewops-ai
```

Create a `.env` file at the root. You will need to provide the following variables (do NOT commit this file):
- `DATABASE_URL`: Connection string to your PostgreSQL DB (e.g. `postgresql://reviewops:reviewops@localhost:5432/reviewops`)
- `GITHUB_TOKEN`: A fine-grained GitHub Personal Access Token (PAT) with "Pull requests: read/write" permissions.
- `HF_TOKEN`: Your Hugging Face API token for model inference.
- `GITHUB_WEBHOOK_SECRET`: A secure string used to verify webhook payloads from GitHub (you set this when creating the webhook).

### 2. Start Infrastructure
Run the core services using Docker Compose:
```bash
docker-compose up -d
```

### 3. Run Migrations
Run Alembic migrations to set up the `reviewops` PostgreSQL schema:
```bash
cd backend
alembic upgrade head
```

### 4. Setup GitHub Webhook (Local Dev)
To receive webhooks locally, expose your backend using `ngrok`:
```bash
ngrok http 8000
```
- Copy the provided `https://<your-id>.ngrok-free.app` URL.
- Go to your GitHub repository -> Settings -> Webhooks.
- Add a new webhook with the Payload URL: `https://<your-id>.ngrok-free.app/api/webhooks/github`
- Set Content type to `application/json`.
- Provide the secret matching `GITHUB_WEBHOOK_SECRET` in your `.env`.
- Select individual events and check **Pull requests**.

</details>

---

## Project Phases

ReviewOps AI was built incrementally across four major phases. Each phase was functionally complete and stable before proceeding to the next.

| Phase | Goal | Status |
|---|---|---|
| **Phase 1** | Platform Foundation: Monorepo setup, database, webhook ingestion, dashboard scaffold | ✅ Complete |
| **Phase 2** | Static Analysis, Embeddings & First AI Review | ✅ Complete |
| **Phase 3** | Multi-Agent Orchestration & MLOps Core (LangGraph, MLflow, drift detection) | ✅ Complete |
| **Phase 4** | Advanced Capabilities & Production Hardening (documentation, tests, reviewer recs) | ✅ Complete |

---

## Known Limitations

In the interest of transparent engineering, we acknowledge the following known limitations:

- **LLM Fallback Routing**: Our multi-provider Model Gateway handles routing and catching failures elegantly, and this routing mechanism is thoroughly verified. However, successfully obtaining a fallback response from secondary providers is currently blocked by free-tier quota limits on those endpoints.
- **Bug Prediction Model**: The `BugPredictionAgent` currently uses a heuristic based on lines of code (LOC), cyclomatic complexity, and comment density rather than a deeply trained semantic ML model. While effective as a baseline, it remains a heuristic and is blind to code content. Future iterations plan to ingest static analysis finding counts to improve prediction scoring.
- **Graceful Degradation Exception**: While our standard agent rule is to fail loudly, `EmbeddingAgent` and `DeploymentAgent` will gracefully skip their operations if Qdrant or MLflow are unavailable, allowing code review to continue without vector embeddings.

---

## Engineering Highlights

Building a coordinated multi-agent system uncovered several unique engineering challenges. Key wins during development include:

- **Taming LLM Hallucinations**: Caught and fixed a hallucinating LLM agent that was fabricating PR analysis instead of using real file content by strictly enforcing context window constraints and structured schemas.
- **Squashing Schema Drift**: Discovered and resolved database schema drift that survived multiple static audits and only surfaced via live end-to-end testing, highlighting the necessity of our unified migration pipeline.
- **Agile API Migration**: Successfully migrated off a deprecated Hugging Face API mid-project without disrupting the core LangGraph orchestrator, thanks to the decoupled Model Gateway architecture.
- **Multi-Provider Fallback**: Designed and built a multi-provider LLM fallback architecture immediately after discovering a single-provider bottleneck during stress testing, ensuring high availability for critical review agents.

---

## Contributing

We welcome contributions! Please review our core engineering standards found in `docs/rules.md`. 
All PRs must pass our strict CI quality gates (Black, Ruff, isort, mypy, Pytest, ESLint, and Secret Scanning) before they can be merged. Static analysis results are never ignored.

---

## License

This project is licensed under the [MIT License](LICENSE).
