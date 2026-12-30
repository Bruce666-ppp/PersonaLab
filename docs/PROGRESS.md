# PersonaLab delivery log

Base main c4bce29. Existing MIT license and project identity retained. Development branch feature/persona-lab-v1.

## 01 · Research and requirements
Read Maze, Browser Use, Playwright, Ollama, axe-core and OWASP references. Verified four non-empty design documents and base branch. Python 3.12 environment prepared. No product tests yet.

## 02 · Foundation
FastAPI with same-origin checks, typed contracts, SQLAlchemy SQLite store, Vite and local launcher. PASS 1 API persistence test, Ruff, TS and production shell build. A Starlette dependency emits an AnyIO deprecation warning. Node dependencies installed with scripts disabled.

## 03 · Browser engine
Playwright driving installed Chrome with a fresh context. PASS 2 tests covering real input, navigation, DOM, scrolling, keys, JPEG, trace and blocked metadata redirect. Windows sandbox blocked Chrome crash handler, so ran with approved process access and workspace pytest temp root. Improved redirect error attribution after an initial assertion failure. Redirects are denied even on the same origin. Use canonical targets.

## 04 · Personas and agents
Five editable scenarios and CRUD, explicit strategy actions, bounded selection from authorized steps, optional local vision capability check and consent-gated external text planner. PASS 3 targeted tests including invalid JSON, limits and persisted persona changes. Adapter tests use controlled responses. Live model calls NOT RUN. Fallback is explicit deterministic relaunch to keep mode labels truthful.

## 05 · Execution and evaluation
PASS 2 integration tests for multi-persona Chrome sessions, distinct strategy steps, real JPEG, HTML, JSON and PDF, restart, comparison, failure, timeout and cancellation. Initial Windows subprocess cleanup warnings prompted a guarded driver startup and draining aborted navigation. Rerun clean apart from third-party AnyIO deprecation. No calibrated UX score.

## 06 · Product UI
React with semantic controls and custom CSS, Chinese local UI, original inline vector portraits, persistent theme, server-backed forms, live polling, export, batch switcher, evidence and trend view. Explicit --demo launcher. PASS TypeScript, ESLint, Vite build and a full UI test with real replay and JSON download. Inspected 1440px light and 390px dark layouts. Screen captures stored outside the repository.

## 07 · QA and product site
Built the static Vite site under /PersonaLab/ with labeled sample data and no API traffic. PASS 44 pytest cases on a fresh Python 3.12 environment using the matching Playwright 1.66 Chromium headless shell, 2 Vitest cases, Ruff, TypeScript, ESLint and both builds. An initial run using the updated runtime had one timing-sensitive recovery failure. The fixture now waits for the first recorded retry before exposing the result. All assertions retained. Added bounded local hypothesis review and capability, consent and budget protocol tests. Real AI inference NOT RUN.

## 08 · Open source and release preparation
Retained the original MIT license. Added bilingual setup, security, contribution, changelog, environment examples, verification and handoff docs. Added Compose and a vendored Playwright seccomp profile, CI and a main-only manual Pages workflow. Hardened the control port guard and condition precedence. Verified CLI startup, graceful shutdown and four persisted no-model sessions after restarting. PASS 45 Python cases, 2 Vitest cases, both linters, format and types, clean npm ci builds, schema checks for Compose and both workflows, and internal documentation links. Live models, Docker execution and public Pages NOT RUN. Candidate only. No release or merge.

## Follow-up · Deployment verification

The [first remote CI run](https://github.com/Bruce666-ppp/PersonaLab/actions/runs/52534765792) passed on Windows and Ubuntu, including 45 pytest cases, 2 Vitest cases, both builds and both Compose configuration checks. Added a Linux image build and a standard-library smoke client to exercise a new demo workspace with no credentials. It checks real Chromium interactions, observable success, four evidence images, zero model calls and three export formats. See the latest PR checks for the container result.

The first native smoke attempt caught a missing initial screenshot. Added a single bounded capture retry and per-step warnings for incomplete evidence. Repeated the unchanged four-image check on a fresh workspace. PASS · deployment client on native demo, 47 local Python cases and Ruff.
