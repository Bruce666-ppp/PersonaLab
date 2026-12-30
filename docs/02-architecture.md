# Architecture

```mermaid
flowchart LR
  UI[React with Vite] --> API[FastAPI on loopback]
  API --> DB[(SQLite via SQLAlchemy)]
  API --> Q[Bounded asyncio workers]
  Q --> Plan[Rules / local model / opted-in API]
  Q --> PW[Fresh Chromium context]
  PW --> Gate[Checked HTTP transport]
  Gate --> Site[Exact origin]
  Q --> DB
  Q --> Files[Local screenshots and trace]
  API --> R[JSON / HTML / Print]
  Pages[Static product tour]
```

Use one API process. Serve compiled UI and API on one origin. Keep the static site in a separate build without a control plane. Each project has a URL and many tasks. Each task specifies checks, constraints and allowed operations. Personas hold named strategies and editable assumptions. One batch expands into one run per persona per repetition. Runs persist configuration snapshots, mode, timestamps, status, step evidence, findings and metrics as versionable JSON documents keyed by ID. Store images outside the static mount and address them by run and step. On startup, interrupt abandoned work to avoid duplicate actions or charges.
