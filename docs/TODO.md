# Outstanding Work — ReviewOps AI

Tracked items carried forward from prior work sessions. These are non-blocking and can be addressed in future iterations.

---

## Model Gateway (HIGH PRIORITY)

- [ ] **Fix fallback model — architecture fixed, success path unverified**: The Model Gateway now supports a multi-provider fallback chain (`together` -> `novita` -> `fireworks-ai`). Error propagation (e.g. falling through on 404s) is verified to work correctly. However, a single successful fallback response is NOT verified because every provider hit `402 Payment Required` during testing. 
- [ ] **COMBINED VERIFICATION (Wait for Quota Reset)**: Once Hugging Face / Together credits reset, perform ONE combined run to save quota:
  1. Open a test PR with a real code change.
  2. Confirm Documentation/Explainability/TestGeneration sections show real, grounded content in the live GitHub comment (not just in logs).
  3. In the same session, temporarily point the primary model to a fake name and confirm at least one fallback tier produces a real successful response (not just correct failure handling).

## Agents

- [ ] **BugPredictionAgent blind to actual findings**: The heuristic relies purely on LOC, cyclomatic complexity, and comment density. Consider feeding static analysis findings count (Bandit/Pylint finding counts) as an input feature so files with real findings score higher. Documented in `rules.md` Agent Limitations.

## Frontend

- [ ] **Feedback page mock data**: The feedback dashboard page currently uses hardcoded mock data instead of fetching from the backend API. Wire up to real `/api/feedback` endpoint once backend feedback aggregation is complete.
- [ ] **React Query migrations**: Some frontend pages still use `useEffect` + `fetch` for data loading. Migrate remaining pages to React Query (`useQuery`/`useMutation`) for consistent caching, refetching, and loading states. Pages already migrated: dashboard overview, repositories. Pages remaining: reviews detail, monitoring.

## ML Pipeline

- [ ] **Suppress git warning in ml-pipeline**: The `GIT_PYTHON_REFRESH=quiet` environment variable should be set in the ml-pipeline Dockerfile or docker-compose to suppress the gitpython warning during MLflow runs (cosmetic, not functional).
- [ ] **createbuckets race condition**: The `createbuckets` init container has no healthcheck wait for MinIO. If MinIO is slow to start, bucket creation can silently fail. Consider adding a retry loop or `depends_on: minio: condition: service_healthy` with a MinIO healthcheck.

## Infrastructure

- [ ] **MLflow database auto-creation**: The `mlflow` database in PostgreSQL is assumed to exist. If starting from a clean volume, it needs to be created manually or via an init script. Consider adding a Postgres init script (`/docker-entrypoint-initdb.d/`) to create both `reviewops` and `mlflow` databases.

---

*Last updated: 2026-07-25 (Phase 4 verification — fallback model limitation documented)*
