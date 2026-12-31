# PersonaLab — AI UX Testing Agent

[Live Website](https://bruce666-ppp.github.io/PersonaLab/) · [Interactive Demo](https://bruce666-ppp.github.io/PersonaLab/#demo) · [Local Workspace](http://127.0.0.1:8000) · [Quick Start](#quick-start) · [Screenshots](USER_GUIDE.md#screenshots)

**Different minds. Better experiences.**

An open-source, local-first AI usability testing platform that simulates diverse user personas, interacts with real websites, and generates evidence-based UX evaluation reports.

[中文说明](README_CN.md) · [Architecture](docs/02-architecture.md) · [Verification](docs/05-verification.md) · [Security](SECURITY.md)

**2.2.0-alpha.1 · Goal-Driven Usability Testing** · [Quick Start / 新手入门](docs/V2.2_QUICK_START.md) · [Validation](docs/V2.2_VALIDATION_REPORT.md) · [Limits](docs/V2.2_KNOWN_LIMITATIONS.md)

Choose New Test → KneeUp · Research Lab on the local workstation. The template requires activation and a stable destination with matching path, title and text. Inspect candidate ranking, verification checks and evidence per step. Rule matching uses templates and aliases. No cloud inference. Existing installations need a rebuild, no new dependencies.

**V2.1 background** · [Research validation](docs/v2.1/FINAL_DELIVERY_REPORT.md) · [Experiment guide](docs/v2.1/USER_GUIDE.md)

Experiment Lab freezes persona snapshots, records decision provenance and supports repeat runs, action restrictions, optional milestones and paired path statistics. Use Settings → Model Diagnostics to inspect an existing local Ollama model. Apply settings and explicitly authorize one structured probe before a bounded session. Vision needs separate consent. This build blocks external inference regardless of configuration. No automatic downloads, paid fallback or inference retries. Nine rule sessions ran. Real AI and vision are unverified. Simulated users cannot establish real usability.

**Resources** · [User guide](USER_GUIDE.md) · [Design](ARCHITECTURE.md) · [Limits](LIMITATIONS.md) · [Validation](DEVELOPMENT_PROGRESS.md)

English, 简体中文 and 繁體中文 workspace. The public demo simulates a journey without visiting the supplied URL. Run the workstation locally for real browser evidence. No API key or GPU required. Model integration has been tested with mocks only.

## Quick start

On Windows double-click Setup-PersonaLab.bat once, then Start-PersonaLab.bat for daily use. Stop-PersonaLab.bat shuts down only this workspace.

Use Python 3.12, Node 24 or a compatible newer Node release, npm and Git. Check out the development branch. For a checkout you already have, start at the virtual environment step.

```sh
git clone --branch feature/persona-lab-v2-1 https://github.com/Bruce666-ppp/PersonaLab.git
cd PersonaLab
python -m venv .venv
```

Activate with `source .venv/bin/activate` on macOS/Linux or `.\.venv\Scripts\Activate.ps1` on Windows PowerShell. On Windows you can instead use `.\.venv\Scripts\python.exe` in place of `python` below.

```sh
python -m pip install -r requirements.txt
python -m playwright install --only-shell chromium
npm ci --prefix web --ignore-scripts --no-audit --no-fund
npm --prefix web run build
python -m lab --demo
```

Open [the workspace](http://127.0.0.1:8000). On Linux you may need Playwright's system packages. Follow the [browser installation guide](https://playwright.dev/python/docs/browsers). Once dependencies and the browser are installed, the included test journey works offline. The demo switch serves Northline on a second port and permits only that specific loopback origin as a development exception. Start with `python -m lab` to keep all loopback targets blocked. Stop with Ctrl+C.

### First real test

1. Select **New Test → Load offline example**. Check **Allow fictional input (Atlas)**. Leave Autonomous Testing and Rule-based selected.
2. Choose one or more personas. Click **Start test**. Inspect the live steps. The browser should locate a search field, enter Atlas and open its trail detail. Verification requires visible text.
3. Open **Reports** and select any run to export its batch (HTML, PDF, JSON or CSV). The classic editor also offers repeat runs, trace capture, evidence deletion and comparisons.
4. For a new site give an authorized final URL, name and objective. Leave verification text blank only for exploratory sessions requiring manual review.

### Classic guided editor

Open [Advanced editor](http://127.0.0.1:8000/?classic). Use **新建项目** to enter an authorized canonical URL. For a local development server, explicitly set `LAB_LOOPBACK=http://127.0.0.1:5173` in the process environment before starting the app without the demo switch. Use the numeric host and matching port. Never allow the PersonaLab control port. Choose **新建任务** to define the starting state, allowed actions, optional failure check, limits and the required outcome. Copy a task to edit its steps without changing historical runs.

Actions accept an exact text label, a simple `#id` or a single `.class` where applicable. Navigation waits take an exact site-relative path. The available inputs are built-in fictional strings. Success checks support visible body text, a visible element, a path or title text. The first observed success ends the session. Use a condition unique to the intended final state. Guided tests use explicit steps. Autonomous tests use bounded live choices.

## Execution and cost

|Mode|Behavior|Operator choice|
|---|---|---|
|DETERMINISTIC|Live DOM ranking or ordered steps with explicit strategies. No visual reasoning or model calls.|Default. CPU only is sufficient.|
|LOCAL_AI|Ollama chooses a remaining action index. Optional vision needs a positive capability response. Optional interpretation uses one extra budgeted text call and produces a hypothesis.|Set LAB_OLLAMA_MODEL to an installed, local-only model on 127.0.0.1 port 11434. Enable LAB_VISION=1 for images. No models are pulled.|
|EXTERNAL_AI|Blocked by V2.1 zero-cost policy.|Adapter retained for isolated protocol testing only.|

Set environment variables in your shell or through a local secret manager. Native Python does not read .env automatically. See [.env.example](.env.example). Never put credentials in the UI or a Git-tracked file. The external request can contain the goal, success condition, persona strategy and assumptions, authorized steps and up to 24 control labels. Its call cap is shared per UTC day per SQLite database. Attempts including retries count and can consume budget. A call limit cannot guarantee a currency limit. Set provider-side spend controls as well.

Invalid model replies and timeouts get at most two attempts per decision. No adapter can add a new URL, issue code or declare a pass. If inference fails, rerun in deterministic mode. Model capability labels in Settings describe configuration. A real connection is checked at execution.

## Local architecture

```mermaid
flowchart LR
  UI[React + TypeScript] --> API[FastAPI]
  API --> SQLite[(SQLite)]
  API --> Queue[Bounded async queue]
  Queue --> Plans[Rules or constrained model]
  Queue --> Browser[Isolated Chromium]
  Browser --> Gate[Origin and DNS checks]
  Gate --> Target[Authorized target]
  Queue --> Evidence[Local steps, trace and images]
  Evidence --> Reports[JSON / HTML / PDF]
```

The API serves the compiled Vite app on one origin. Use a single server process. Default concurrency is 2, configurable from 1 to 4. The queue accepts up to 32 outstanding sessions. A launch supports 5 personas and 5 repeats each. A session is capped at 30 steps, 180 seconds, 120 requests, 2 MB per response, 16 MB of response bodies and 600 KB per saved JPEG. Time limits include startup and exclude queue wait. Slow teardown may extend wall time.

Runtime records live under `.lab/` by default. Set `LAB_RETENTION_DAYS` to 1–365 to clear expired screenshots and trace archives at startup. Zero means manual cleanup. The report page also has a confirmation step for removing a run's media. Steps, DOM excerpts, costs and exported files remain. See [security boundaries](docs/03-security-model.md) before testing sensitive surfaces.

## Docker Compose

Use `docker compose up --build` for the standard app or `docker compose --profile demo up --build demo` for the isolated fixture. Run one variant at a time. Both use the same named local volume and loopback port 8000. Use `docker compose stop` or `docker compose --profile demo stop` to stop. The image runs as pwuser with a [namespace-aware seccomp profile](deploy/NOTICE.md). Host user-namespace support is required. The provided Compose setup exposes no model credentials and runs deterministic tests. Native installation is recommended for local Ollama.

## Static site

`npm --prefix web run build:pages` creates `web/pages-dist/` with base `/PersonaLab/`. Only this directory is eligible for Pages. The gh-pages branch serves [bruce666-ppp.github.io/PersonaLab/](https://bruce666-ppp.github.io/PersonaLab/). Only checked static assets are published. A maintainer can configure GitHub Actions as the Pages source and manually dispatch the workflow on main after review. GitHub Pages cannot run the API, browser queue or SQLite application.

## Limitations and troubleshooting

- **Blank app or 404**. Build the client first and restart Python from the repository root. Open port 8000. Port 8765 serves the isolated example target.
- **Browser unavailable**. Install the browser in the same environment as the server. If Google Chrome is already installed, set LAB_BROWSER=chrome. Check host sandbox support. Keep the Chromium sandbox enabled.
- **Restricted page**. Only sanitized, same-origin GET requests are supported. Redirects, login, downloads, cross-origin CDNs, form submissions and many dynamic features are intentionally unavailable. Use the final direct URL and a staging copy. Automatic checks can miss side effects on poorly designed GET endpoints.
- **Inference unavailable**. The default mode works without a key. Check local model availability and vision capability before requesting local reasoning. Provider-specific compatibility is unverified.
- **Interpretation**. Personas encode assumptions. Automatic DOM checks cannot certify WCAG conformance. Inspect timing and evidence in comparable environments. No composite score is issued.
- **Screenshots**. Input masking is best effort. Review files locally before sharing. The [contribution guide](CONTRIBUTING.md) covers reproducible previews and testing.

Distributed under the existing [MIT license](LICENSE). The vendored Playwright Docker profile has its [own license](deploy/LICENSE.Playwright).
