# PersonaLab V2 sprint

Read the last dated phase for current state and remaining validation. Continue from feature/persona-lab-v2, based on 83e32f3. Do not merge main. Rebuild with npm --prefix web run build and npm --prefix web run build:pages. Run python -m pytest -q after both builds. Local media and credentials must stay ignored.

## Phase 00 · Audit existing workspace and preserve V1
Clean starting tree. Existing SQLite JSON snapshots, FastAPI queue, React client, Playwright gate, HTML/PDF/JSON exports and manual main-only Pages workflow verified in source. V1 CI passed 47 Python and 2 Vitest cases. Planner can only reorder authorized steps. Windows launcher was untracked and machine-specific. Start with entry points, then goal-driven exploration.

## Phase 01 · Separate Windows workspace launch and public interactive simulation
Windows start, repeated start and graceful stop tested. Browser test passed after fixing mobile navigation. Verified target 404 and no existing Pages. Published four scanned static files only (6b24fc8), GitHub automatically started Pages build. Verify live links and About. Next implement research workspace.

## Phase 02 · Add trilingual research workspace and retain classic editor
Live Pages verified in Chromium including hash reload, edited sample and report. About updated. TypeScript passed for six-section shell and session polling. New controls require the following agent, settings and export phases. Classic preserved at /?classic.

## Phase 03 · Discover actions from live DOM and verify independent browser outcomes
Six agent and adapter tests passed, including no-script real Chromium search, navigation, pause/resume, and injection fixture. Guided paths preserved. Open-ended runs require review. Pause takes effect between actions and counts against the time limit. Sensitive operations remain blocked. Next enrich persona assumptions.

## Phase 04 · Extend persona profiles and strategy-aware action ranking
Profile migration preserves existing values. Added editor, copy, JSON, deletion and keyword-based drafts. Two agent tests and TS passed. No behavioral inference from age. Next provider controls.

## Phase 05 · Configure bounded local and compatible providers in memory
Three provider protocol tests passed, including one-call cloud budget, malformed output and vision gating. Real model unavailable. No download or paid request. Next attach behavioral evidence.

## Phase 06 · Link findings and behavioral measures to observed browser events
Added repeated attempts, backtracks, invalid field counts and paths. Optional typed simulated comments kept separate. Four protocol tests passed. Next batch reports.

## Phase 07 · Export comparative studies and evidence in four formats
Two Chromium tests passed including HTML, PDF, CSV and JSON assertions. Added a manual three-site validation driver. Next run it with real pages and rules only.

## Phase 08 · Validate three public sites and reduce redundant navigation
Three personas per site, six observations per final run, 54 local captures. Rule-based only. HK Explorer reached tomorrow, art and design controls after fixing visible label matching. Budget and availability unverified. KneeUp reached Research Lab. Wan reached project pages. No human comprehension or AI completion claim. Nine end states require review. All attempts retained locally. Next run QA.

## Phase 09 · Exercise research UI, model-selected controls and Windows installation
First full pass had four failures. Fixed legacy default viewport and accessible name lookup. Final Pytest 52 passed, Vitest 2 passed. TypeScript, ESLint, Ruff, both builds and Windows setup/start/reuse/stop passed. Captured eight required views and a mobile layout locally. Next document alpha limits and review publication.

## Phase 10 · Document Windows workflows, evidence boundaries and V2 alpha limits
MIT retained. Windows service verified again from an independent local HTTP client, 200, version 2.0.0-alpha.1. Ollama unavailable. Static site built and verified. V2 Docker and cloud inference not run. Next review commits and publish development branch only.

## Phase 11 · Record delivery checks for isolated preview branch
Available preview 2.0.0-alpha.1. Pytest 52/52, Vitest 2/2, Windows startup and static Pages verified. Prior 20 commits passed local artifact and credential scan. Recheck final tree before pushing. No main merge or release. Resume with Start-PersonaLab.bat and see USER_GUIDE.md. Remaining work requires a real model, broader localization and human review of exploratory results.
