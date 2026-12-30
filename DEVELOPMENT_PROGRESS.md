# PersonaLab V2 sprint

Read the last dated phase for current state and remaining validation. Continue from feature/persona-lab-v2, based on 83e32f3. Do not merge main. Rebuild with npm --prefix web run build and npm --prefix web run build:pages. Run python -m pytest -q after both builds. Local media and credentials must stay ignored.

## Phase 00 · Audit existing workspace and preserve V1
Clean starting tree. Existing SQLite JSON snapshots, FastAPI queue, React client, Playwright gate, HTML/PDF/JSON exports and manual main-only Pages workflow verified in source. V1 CI passed 47 Python and 2 Vitest cases. Planner can only reorder authorized steps. Windows launcher was untracked and machine-specific. Start with entry points, then goal-driven exploration.
