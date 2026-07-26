<div align="center">
  
# ReviewOps AI
**An autonomous multi-agent engineering teammate for GitHub Pull Requests**

[![CI](https://github.com/anuj11122005/reviewops-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/anuj11122005/reviewops-ai/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Next.js / TypeScript](https://img.shields.io/badge/Next.js-TypeScript-000000.svg?logo=next.js&logoColor=white)](https://nextjs.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED.svg?logo=docker&logoColor=white)](https://docs.docker.com/)
[![Multi-Agent Orchestration](https://img.shields.io/badge/Multi--Agent-LangGraph-333333.svg?logo=chainlink&logoColor=white)](https://python.langchain.com/v0.1/docs/langgraph/)

</div>

---

<details>
<summary><strong>Table of Contents</strong></summary>

- [Overview](#overview)
- [Why This Is Different](#why-this-is-different)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Phases](#project-phases)
- [Engineering Highlights](#engineering-highlights)
- [Known Limitations](#known-limitations)
- [Contributing](#contributing)
- [License](#license)

</details>

## Overview

ReviewOps AI is a complete, self-improving software engineering review workflow, rather than a stateless, single-model AI code reviewer. By combining deterministic static code analysis, semantic embeddings, machine learning, and multi-agent LLM reasoning, it reviews code, explains decisions, monitors its own prediction quality, and continuously learns from team feedback. 

## Why This Is Different

| Approach | Limitations | ReviewOps AI Approach |
|---|---|---|
| **Traditional Static Analysis** | Fast and deterministic, but catches only predefined rule violations with zero semantic understanding of context or intent. | **Hybrid Layering:** Deterministic checks (Semgrep, Bandit) run in parallel with ML/LLM predictions. Outputs are merged, not overwritten. |
| **Single-LLM Assistants** | Stateless, often lack repository context, hallucinates confidently, and requires manual prompting per PR. | **Multi-Agent Orchestration:** 10+ specialized, bounded agents handle distinct tasks (data, validation, security, review). State is explicit and orchestrator-managed. |
| **Fire-and-Forget Tools** | Doesn't learn. If it suggests a bad change today, it will suggest the same bad change tomorrow. | **Continuous Learning MLOps:** Captures accept/reject feedback, tracks data/concept drift, and triggers automated retraining via MLflow and DVC. |

---

## Features

### 🔌 GitHub Integration
- Webhook listener for automatic PR open/update event ingestion
- Automatic file download and PR metadata extraction

### 🧠 Code Understanding
- Code parsing and structural feature extraction via Tree-sitter
- Semantic embeddings for code similarity search using Qdrant
- Computation of metrics like complexity, nesting depth, and comment ratios

### 🔬 Analysis & Prediction
- Parallel static analysis via Semgrep, Bandit, Pylint, and ESLint
- Machine Learning-based bug probability prediction
- Security vulnerability detection (SQLi, XSS, insecure APIs, hardcoded secrets)
- Code maintainability scoring and effort estimation

### 💬 AI-Generated Output
- Human-readable plain-language explanations for all model predictions
- Contextual review comments posted directly to the GitHub PR
- Auto-generated pull request summaries, documentation, and release notes
- Suggested unit tests for new functionality
- Historical reviewer recommendations

### 🔄 Feedback & Learning
- Persistent storage of accepted/rejected AI suggestions
- Accumulated feedback loops feeding directly into model retraining pipelines

### 📊 MLOps & Monitoring
- Experiment tracking and model registry baseline comparisons via MLflow
- Dataset versioning with DVC
- Data and concept drift detection via Evidently AI
- Automated model retraining triggered by degradation or drift
- Canary deployments with rollback support
- Next.js web dashboard for live AI reviews, system config, and feedback analytics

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
    
    DA & VA & FEA & EA --> RA[Review Agent]
    
    RA --> BPA[Bug Prediction Agent]
    RA --> SA[Security Agent]
    RA --> XA[Explainability Agent]
    RA --> DocA[Documentation Agent]
    RA --> TGA[Test Gen Agent]
    RA --> RRA[Reviewer Rec. Agent]
    
    BPA & SA & XA & DocA & TGA & RRA --> MG[Model Gateway]
    
    MG --> HF[Hugging Face Models <br/>+ Static Analysis Tools]
    HF --> DB[(PostgreSQL / Redis <br/>/ Qdrant / MLflow / MinIO)]
    
    DB --> Post[GitHub Review Comment <br/>Posted Back]
    Post --> FA[Feedback Agent]
    
    FA --> MA[Monitoring Agent]
    MA --> DD[Drift Detection]
    DD --> RetA[Retraining Agent]
    RetA --> DepA[Deployment Agent]
```

### Design Philosophy

The backend operates as a **modular monolith** rather than a network of microservices. This preserves clean boundaries and seams for a future service split while drastically reducing early operational complexity. Agents communicate exclusively via a shared state object managed by **LangGraph**, preventing tight coupling. Furthermore, all probabilistic models and LLMs are abstracted behind a unified **Model Gateway**—handling routing, caching, and multi-provider fallback—so agents never call Hugging Face or other endpoints directly.

### AI Agent Architecture

| Agent | Responsibility |
|---|---|
| **Data Agent** | Downloads modified files and extracts PR/commit metadata. |
| **Validation Agent** | Checks file integrity, language support, and file corruption. |
| **Feature Engineering Agent** | Computes raw code metrics (complexity, nesting, ratios). |
| **Embedding Agent** | Generates vector representations and stores them in Qdrant. |
| **Bug Prediction Agent** | Calculates heuristic bug probability for modified code. |
| **Security Agent** | Identifies vulnerabilities like SQLi, XSS, and hardcoded secrets. |
| **Explainability Agent** | Converts raw scores and predictions into plain-language reasoning. |
| **Documentation Agent** | Generates function docs, PR summaries, and release notes. |
| **Test Generation Agent** | Proposes supplementary unit tests for new functionality. |
| **Reviewer Recommendation Agent** | Suggests human reviewers based on repository history. |
| **Review Agent** | Compiles static and ML findings into a unified GitHub review comment. |
| **Feedback Agent** | Captures and persists accepted/rejected suggestions. |
| **Monitoring Agent** | Continuously tracks latency, accuracy, drift, and acceptance rates. |
| **Retraining Agent** | Triggers MLflow/DVC retraining pipelines upon drift/degradation. |
| **Deployment Agent** | Validates candidate models against baselines and executes canary rollouts. |

---

## Tech Stack

<details>
<summary><strong>Full Tech Stack</strong></summary>

| Layer | Technology |
|---|---|
| **Frontend** | Next.js, TypeScript, Tailwind CSS, Shadcn UI, React Query, Framer Motion |
| **Backend** | FastAPI, SQLAlchemy, Alembic, Pydantic, Python 3.12, `uv` package manager |
| **Agent Orchestration** | LangGraph |
| **Machine Learning** | Scikit-learn, Hugging Face HTTP Inference API |
| **MLOps** | MLflow v2, DVC, Evidently AI, boto3, pandas, scipy |
| **Data Layer** | PostgreSQL (`reviewops` + `mlflow` databases), Redis, Qdrant, MinIO |
| **Monitoring** | Prometheus, Grafana |
| **Infrastructure** | Docker, Docker Compose, GitHub Actions |

</details>

---

## Getting Started

<details>
<summary><strong>Expand for local setup instructions</strong></summary>

### Prerequisites
- Docker & Docker Compose
- Node.js (v20+)
- Python 3.12+
- A GitHub account
- A Hugging Face account

### 1. Clone & Environment Setup
```bash
git clone https://github.com/anuj11122005/reviewops-ai.git
cd reviewops-ai
```

Create a `.env` file at the root. You will need to provide the following variables (do not commit this file):
- `DATABASE_URL`: Connection string to PostgreSQL (`postgresql://reviewops:reviewops@localhost:5432/reviewops`).
- `GITHUB_TOKEN`: Fine-grained GitHub PAT with "Pull requests: read/write" permissions.
- `HF_TOKEN`: Hugging Face API token for model inference.
- `GITHUB_WEBHOOK_SECRET`: Secure secret string used to verify webhook payloads from GitHub.

### 2. Start Infrastructure
Start the database, vector store, message brokers, and ML pipeline layers using Docker Compose:
```bash
docker-compose up -d
```

### 3. Run Migrations
Run Alembic migrations to set up the main application database schema:
```bash
cd backend
alembic upgrade head
```

### 4. Setup GitHub Webhook (Local Dev)
Expose your backend port to the internet using ngrok:
```bash
ngrok http 8000
```
- Go to your GitHub repository -> Settings -> Webhooks.
- Add a new webhook with the Payload URL matching your ngrok address: `https://<your-id>.ngrok-free.app/api/webhooks/github`
- Ensure Content type is `application/json` and the Secret matches your `GITHUB_WEBHOOK_SECRET`.
- Select **Pull requests** under individual events to trigger.

</details>

---

## Project Phases

ReviewOps AI was built incrementally across four major phases, with strict CI gates enforcing stability before progression.

| Phase | Goal | Status |
|---|---|---|
| **Phase 1** | Platform Foundation: Monorepo setup, DB scaffold, webhook ingestion, dashboard | ✅ Complete |
| **Phase 2** | Static Analysis, Embeddings & First AI Review via Model Gateway | ✅ Complete |
| **Phase 3** | Multi-Agent Orchestration & MLOps Core (LangGraph, MLflow, drift detection) | ✅ Complete |
| **Phase 4** | Advanced Capabilities & Production Hardening (documentation, tests, reviewer recs) | ✅ Complete |

---

> ## Engineering Highlights
> 
> - **Taming LLM Hallucinations:** Caught and fixed a hallucinating LLM agent that was fabricating PR analysis instead of using real file content by strictly enforcing context window constraints and structured request schemas.
> - **Squashing Schema Drift:** Discovered and resolved database schema drift that survived multiple static audits and only surfaced via live end-to-end testing, proving the necessity of our unified Alembic migration pipeline.
> - **Agile API Migration:** Successfully migrated off a deprecated Hugging Face API mid-project without disrupting the core LangGraph orchestrator, proving the effectiveness of the decoupled Model Gateway architecture.
> - **Multi-Provider Fallback:** Designed and built a multi-provider LLM fallback architecture immediately after discovering a single-provider bottleneck during stress testing, ensuring high availability for critical review agents.

---

## Known Limitations

Transparency is a core engineering principle for this project.

- **LLM Fallback Quota Limits:** Our multi-provider Model Gateway handles routing and catching failures elegantly, and the routing logic is verified live. However, successfully obtaining a fallback response from secondary providers is currently blocked by free-tier quota limits on those endpoints. This is a deployment constraint, not a logic bug.
- **Bug Prediction Heuristic:** The `BugPredictionAgent` currently uses a documented heuristic based on lines of code (LOC), cyclomatic complexity, and comment density rather than a deeply trained semantic ML model. It provides a stable baseline but is blind to code content.
- **Graceful Degradation Exclusions:** The `EmbeddingAgent` and `DeploymentAgent` gracefully skip their operations if Qdrant or MLflow are unavailable, allowing code review to continue without vector embeddings. All other agents fail loudly on errors per our strict error-handling rules.

---

## Contributing

We welcome contributions! Please review our core engineering standards found in `docs/rules.md`. 
All PRs must pass strict CI quality gates via GitHub Actions (Black, Ruff, isort, mypy, Pytest, ESLint, and Secret Scanning) before merging. Merges are blocked if any gate fails, and static analysis results are never bypassed.

---

## License

This project is licensed under the [MIT License](LICENSE).

<div align="center">
  <br />
  <p><em>Built with FastAPI, Next.js, LangGraph, and MLflow</em></p>
</div>
